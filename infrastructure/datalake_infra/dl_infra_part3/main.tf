# =============================================================================
# Terraform - Étape 3 : Gestion des Droits et Permissions
# - Applique les ACLs POSIX au Data Lake (racine et sous-dossiers).
# - Crée les dossiers bronze, silver, gold avec leurs ACLs.
# - Attribue les rôles RBAC Azure nécessaires.
# - Configure les stratégies d'accès au Key Vault.
# =============================================================================

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.9.0" # Assurez-vous que cette version est compatible avec les ACEs
    }
    azuread = { # Nécessaire si vous découvrez des Object IDs
      source  = "hashicorp/azuread"
      version = "~> 2.40"
    }


  }
  required_version = ">= 1.2.0"

  backend "azurerm" {
    # Ces valeurs doivent être fournies lors de 'terraform init' pour cette étape
    # et pointent vers le même stockage backend que les étapes précédentes.
    resource_group_name  = "RG_PBO_TFBE" # Nom du RG contenant le compte de stockage
    key                  = "step3_perms.tfstate" # Clé d'état spécifique
  }
}

provider "azurerm" {
  features {}
  # tenant_id = var.tenant_id # Si besoin
}

provider "azuread" {
  # S'authentifie en utilisant les mêmes méthodes que le provider azurerm
}




# --- Lecture des Outputs de l'Étape 1 pour obtenir le tfstate ---
# --- Lecture de l'état de l'Étape 1 ---

data "terraform_remote_state" "etape1" {
  backend = "azurerm"
  config = {
    resource_group_name  = var.backend_resource_group_name
    storage_account_name = var.backend_storage_account_name
    container_name       = var.backend_storage_container_name
    key                  = var.step1_backend_key
  }
}

data "terraform_remote_state" "etape2" {
  backend = "azurerm"
  config = {
    resource_group_name  = var.backend_resource_group_name
    storage_account_name = var.backend_storage_account_name
    container_name       = var.backend_storage_container_name
    key                  = var.step2_backend_key
  }
}

# --- Valeurs Locales (récupérées de l'Étape 1 et 2) ---
locals {
  # Assurez-vous que ces noms d'outputs correspondent à ceux de votre Étape 1
  resource_group_name                 = data.terraform_remote_state.etape1.outputs.resource_group_name
  storage_account_id                  = data.terraform_remote_state.etape1.outputs.storage_account_id
  datalake_filesystem_name            = data.terraform_remote_state.etape1.outputs.datalake_container
  databricks_sp_object_id             = data.terraform_remote_state.etape1.outputs.databricks_accessor_sp_object_id
  purview_msi_principal_id            = data.terraform_remote_state.etape1.outputs.purview_msi_principal_id
  key_vault_id                        = data.terraform_remote_state.etape1.outputs.key_vault_id
  created_directory_paths   = data.terraform_remote_state.etape2.outputs.created_directory_paths
}

# ==============================================================================
# SECTION 1: Attributions de Rôles RBAC Azure
# ==============================================================================

# Exemple: Donner à Purview le rôle "Storage Blob Data Reader" sur le compte ADLS
# pour lui permettre de scanner les métadonnées.
resource "azurerm_role_assignment" "purview_adls_reader" {
  count = local.purview_msi_principal_id != "" ? 1 : 0

  scope                = local.storage_account_id
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = local.purview_msi_principal_id
}

# Exemple: Donner à Databricks le rôle "Storage Blob Data Contributor" sur le compte ADLS
# (Alternative ou complément aux ACLs, selon la stratégie d'accès de Databricks)
# Si Databricks utilise son identité managée pour accéder aux données via des rôles RBAC.
resource "azurerm_role_assignment" "databricks_adls_contributor" {
  count = local.databricks_sp_object_id != "" ? 1 : 0

  scope                = local.storage_account_id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = local.databricks_sp_object_id
}

# ==============================================================================
# SECTION 2: Gestion des ACLs POSIX sur ADLS Gen2
# ==============================================================================

# --- Gestion des ACLs pour la RACINE du Data Lake ---
resource "azurerm_storage_data_lake_gen2_path" "datalake_root_acls" {
  path               = ""
  filesystem_name    = local.datalake_filesystem_name
  storage_account_id = local.storage_account_id
  resource           = "directory"

  # ACEs pour le groupe Data Engineers à la racine
  ace {
    type        = "group"
    id          = var.data_engineers_group_object_id
    permissions = "r-x"  # Lecture et Exécution pour traverser et lister
    scope       = "access"
  }

  ace { # Permissions par défaut pour les Data Engineers à la racine
    type        = "group"
    id          = var.data_engineers_group_object_id
    permissions = "r-x"
    scope       = "default"
  }

  # ACEs pour Purview à la racine (dynamique, évite les erreurs si non défini)
  dynamic "ace" {
    for_each = local.purview_msi_principal_id != "" ? [1] : []
    content {
      type        = "user"
      id          = local.purview_msi_principal_id
      permissions = "r-x"  # Lecture et Exécution pour scanner
      scope       = "access"
    }
  }

  dynamic "ace" {
    for_each = local.purview_msi_principal_id != "" ? [1] : []
    content {
      type        = "user"
      id          = local.purview_msi_principal_id
      permissions = "r-x"
      scope       = "default"
    }
  }

  # ACEs pour Databricks à la racine
  dynamic "ace" {
    for_each = local.databricks_sp_object_id != "" ? [1] : [] # Éviter les erreurs si non défini
    content {
      type        = "user"
      id          = local.databricks_sp_object_id
      permissions = "--x"  # Exécution pour traverser les dossiers
      scope       = "access"
    }
  }

  # ACEs obligatoires pour la racine
  ace {
    type        = "user"
    permissions = "rwx"
    scope       = "access"
  }
  ace {
    type        = "group"
    permissions = "rwx"
    scope       = "access"
  }
  ace {
    type        = "mask"
    permissions = "rwx"
    scope       = "access"
  }
  ace {
    type        = "other"
    permissions = "---"
    scope       = "access"
  }

  ace {
    type        = "user"
    permissions = "rwx"
    scope       = "default"
  }
  ace {
    type        = "group"
    permissions = "rwx"
    scope       = "default"
  }
  ace {
    type        = "mask"
    permissions = "rwx"
    scope       = "default"
  }
  ace {
    type        = "other"
    permissions = "---"
    scope       = "default"
  }
}

# ==============================================================================
# SECTION 3: Stratégies d'Accès au Key Vault
# ==============================================================================

# Exemple: Donner à l'identité managée de Databricks l'accès pour lire les secrets
resource "azurerm_key_vault_access_policy" "databricks_kv_access" {
  count = local.databricks_sp_object_id != "" ? 1 : 0

  key_vault_id = local.key_vault_id
  tenant_id    = data.terraform_remote_state.etape1.outputs.tenant_id # Assurez-vous que l'Étape 1 exporte tenant_id
  object_id    = local.databricks_sp_object_id

  secret_permissions = [
    "Get", "List"
  ]
}

# Exemple: Donner à l'identité managée de Purview l'accès pour lire les secrets (si besoin)
resource "azurerm_key_vault_access_policy" "purview_kv_access" {
  count = local.purview_msi_principal_id != "" ? 1 : 0

  key_vault_id = local.key_vault_id
  tenant_id    = data.terraform_remote_state.etape1.outputs.tenant_id # Assurez-vous que l'Étape 1 exporte tenant_id
  object_id    = local.purview_msi_principal_id

  secret_permissions = [
    "Get", "List"
  ]
}
