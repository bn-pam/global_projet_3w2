# --- Configuration Terraform & Provider Azure ---
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      # Utiliser une version plus récente est recommandé, ex: ~> 3.100.0
      # Vérifiez la dernière version compatible avec les ressources utilisées
      version = "~> 3.0.0"
    }
  }
  # Mettre à jour la version minimale de Terraform est aussi une bonne pratique
  required_version = ">= 1.0"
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
  name                     = var.storage_account_name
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

  tags = {
    environment = "dev" # Exemple de tag
  }
}

# 3. Conteneur ADLS Gen2
resource "azurerm_storage_container" "datalake_container" {
  name                  = var.container_name
  storage_account_name  = azurerm_storage_account.datalake.name # Référence directe au compte de stockage
  container_access_type = "private"
}

# 4. Répertoires de base dans le conteneur ADLS Gen2
resource "azurerm_storage_data_lake_gen2_path" "base_dirs" {
  # Crée un répertoire pour chaque élément de la variable `base_directories`
  for_each = toset(var.base_directories)

  path               = each.key # Ex: "silver/weather"
  filesystem_name    = azurerm_storage_container.datalake_container.name
  storage_account_id = azurerm_storage_account.datalake.id
  resource           = "directory"

  # Assure que le conteneur existe avant de créer des chemins
  depends_on = [azurerm_storage_container.datalake_container]
}

# 5. Workspace Azure Databricks (Plan Standard)
resource "azurerm_databricks_workspace" "databricks_ws" {
  name                = var.databricks_workspace_name
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "standard" # Choix du plan Standard

  tags = {
    environment = "dev"
  }

  # Note: Pas d'assignation à un Metastore UC ici, car nous partons sur l'approche Purview seul.
  # Des configurations réseau plus avancées (VNet Injection) sont possibles mais non incluses ici.
}

# 6. Azure Key Vault (pour stocker les secrets, ex: clé du Service Principal)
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

  tags = {
    environment = "dev"
  }
}

# Data source pour obtenir les informations du client Azure actuel (Tenant ID, Object ID)
data "azurerm_client_config" "current" {}


# 7. Compte Microsoft Purview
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

  tags = {
    environment = "dev"
  }
}