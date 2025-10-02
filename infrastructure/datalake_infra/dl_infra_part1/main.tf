# --- Configuration Terraform & Provider Azure ---
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      # Utiliser une version plus récente est recommandé, ex: ~> 3.100.0
      # Vérifier la dernière version compatible avec les ressources utilisées
      version = "~> 3.100.0"
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 2.52.0" # Vérifiez la dernière version compatible
    }
  }
  # Mettre à jour la version minimale de Terraform (bonne pratique)
  required_version = ">= 1.2.0"

  # Utiliser le container distant pour le stockage d'état (fichier tfstate) pour pouvoir le récupérer à l'étape 2
  backend "azurerm" {
    resource_group_name  = "RG_PBO_TFBE" # Nom du RG contenant le compte de stockage
    key                 = "step1_infra.tfstate" # Nom du fichier d'état
  }
}

provider "azurerm" {
  features {}
  # Pour le Key Vault, il est nécessaire de connaître l'ID du Tenant Azure AD
  # Vous pouvez le récupérer via la commande Azure CLI: az account show --query tenantId -o tsv
  # Ou le définir en variable d'environnement ARM_TENANT_ID
  tenant_id = var.tenant_id
}


# --- Création des Ressources ---

# 1. Groupe de Ressources
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group_name
  location = var.location
}

# 2. Compte de stockage ADLS Gen2
resource "azurerm_storage_account" "datalake" {
  name                     = var.storage_account_name # Nom du compte de stockage (doit être unique)
  resource_group_name      = azurerm_resource_group.rg.name # Référence directe au RG
  location                 = azurerm_resource_group.rg.location # Référence directe au RG
  account_tier             = "Standard"
  account_replication_type = "LRS"
  is_hns_enabled           = true  # Activation ADLS Gen2

  # Il est utile d'activer l'identité managée système pour le compte de stockage aussi
  identity {
    type = "SystemAssigned"
  }

  blob_properties {
    delete_retention_policy {
      days = 7
    }
    # Autres options possibles: versioning_enabled, change_feed_enabled...
  }

  tags = var.tags
}

# 3. Conteneur ADLS Gen2
resource "azurerm_storage_container" "datalake_container" {
  name                  = var.container_name # Nom du conteneur
  storage_account_name  = azurerm_storage_account.datalake.name # Référence directe au compte de stockage
  container_access_type = "private"
}

# Attribution du rôle "Storage Blob Data Owner" à l'exécuteur du script ACL
# sur le compte de stockage créé ci-dessus.
resource "azurerm_role_assignment" "acl_script_executor_datalake_sbd_owner" {
  scope                = azurerm_storage_account.datalake.id # Cible : le compte de stockage
  role_definition_name = "Storage Blob Data Owner"           # Rôle à attribuer
  principal_id         = var.script_executor_principal_id    # A qui attribuer le rôle
}


# 4. Workspace Azure Databricks (Plan Standard)
resource "azurerm_databricks_workspace" "databricks_ws" {
  name                = var.databricks_workspace_name
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "standard" # Choix du plan Standard


  tags = var.tags # Tags à appliquer

  # Note: Pas d'assignation à un Metastore UC ici, car nous partons sur l'approche Purview seul.
  # Des configurations réseau plus avancées (VNet Injection) sont possibles mais non incluses ici.
}

# 5. Azure Key Vault (pour stocker les secrets, ex: clé du Service Principal)
resource "azurerm_key_vault" "key_vault" {
  name                        = var.key_vault_name
  location                    = azurerm_resource_group.rg.location
  resource_group_name         = azurerm_resource_group.rg.name
  enabled_for_disk_encryption = true
  tenant_id                   = data.azurerm_client_config.current.tenant_id # Récupère l'ID Tenant actuel
  soft_delete_retention_days  = 7
  purge_protection_enabled    = false # Mettre à true en production

  sku_name = "standard" # ou "premium"

  # Politique d'accès basique - à affiner selon vos besoins
  # Permet à l'utilisateur exécutant Terraform de gérer les secrets
  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = var.user_object_id # ID de l'utilisateur spécifié dans terraform.tfvars
    # L'object_id est celui de l'utilisateur spécifié dans les variables terraform.tfvars

    secret_permissions = [
      "Get",
      "List",
      "Set",
      "Delete",
      "Purge",
      "Recover"
    ]
  }

  tags = var.tags # Tags à appliquer
}

# Data source pour obtenir les informations du client Azure actuel (Tenant ID, Object ID)
data "azurerm_client_config" "current" {}


# 6. Compte Microsoft Purview
resource "azurerm_purview_account" "purview_account" {
  name                = var.purview_account_name
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location

  # L'identité managée système est requise/recommandée pour Purview
  identity {
    type = "SystemAssigned"
  }

  # Purview crée son propre groupe de ressources managé
  managed_resource_group_name = "managed-rg-${var.purview_account_name}"
  public_network_enabled = true # Ajuster selon la politique réseau
  tags = var.tags
}

# --- Définition du Principal de Service pour Databricks ---

# 1. Création de l'Application Azure AD
resource "azuread_application" "databricks_accessor_app" {
  display_name = "sp-databricks-datalake-accessor"
  owners       = [data.azurerm_client_config.current.object_id]
}

# 2. Création du Principal de Service lié à l'application
resource "azuread_service_principal" "databricks_accessor_sp" {
  client_id = azuread_application.databricks_accessor_app.application_id
  owners = [data.azurerm_client_config.current.object_id] # Optionnel mais bonne pratique

  depends_on = [
    azuread_application.databricks_accessor_app
  ]
}

# 3. Création d'un secret client pour le Principal de Service
resource "azuread_service_principal_password" "databricks_accessor_sp_password" {
  service_principal_id = azuread_service_principal.databricks_accessor_sp.id
  end_date_relative    = "8760h" # Exemple: 8760h expire dans 1 an. A ajuster.
}

# --- Stockage du Secret dans Azure Key Vault ---
# Assurez-vous que votre ressource Key Vault "azurerm_key_vault.key_vault" est définie AVANT ce bloc.

resource "azurerm_key_vault_secret" "databricks_sp_secret_in_kv" {
  name         = "databricks-sp-client-secret" # Nom du secret dans Key Vault
  value        = azuread_service_principal_password.databricks_accessor_sp_password.value
  key_vault_id = azurerm_key_vault.key_vault.id

  # Le secret sera toujours dans l'état Terraform, mais ici il est aussi dans Key Vault
  # pour une gestion plus sécurisée et une récupération par Databricks.

  tags = {
    description = "Client secret for Databricks SP to access Data Lake"
  }

  depends_on = [
    # S'assurer que le SP et son mot de passe sont créés avant de stocker le secret
    azuread_service_principal_password.databricks_accessor_sp_password,
    # S'assurer que l'utilisateur/principal exécutant Terraform a les droits d'écrire des secrets dans CE Key Vault.
    # Ceci est généralement géré par une access_policy sur azurerm_key_vault.key_vault
    # pour data.azurerm_client_config.current.object_id avec les permissions de secrets "Set".
    # Votre bloc 'access_policy' existant pour l'utilisateur semble déjà avoir "Set".
    azurerm_key_vault.key_vault
  ]
}

