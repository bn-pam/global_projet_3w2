# =============================================================================
# Terraform - Étape 2 : Création de la structure du Datalakestorage
# =============================================================================

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.100.0" # Version à jour recommandée
    }
  }
  required_version = ">= 1.2.0"

  # Backend pour stocker l'état de CETTE étape (étape 2)
  # Utilise le même conteneur que l'étape 1, mais un fichier différent
  backend "azurerm" {
    resource_group_name  = "RG_PBO_TFBE" # Nom du RG contenant le compte de stockage du backend
    key                  = "step2_dirs.tfstate"              # Fichier d'état spécifique à l'étape 2
  }
}

provider "azurerm" {
  features {}
  # tenant_id = var.tenant_id # Si nécessaire explicitement
}

# --- Lecture de l'état de l'Étape 1 ---

data "terraform_remote_state" "step1" {
  backend = "azurerm"
  config = {
    resource_group_name  = var.backend_resource_group_name
    storage_account_name = var.backend_storage_account_name
    container_name       = var.backend_storage_container_name
    key                  = var.step1_backend_key
  }
}

# --- Création des Ressources de l'Étape 2 ---

# Création des répertoires de base en utilisant les outputs de l'étape 1
resource "azurerm_storage_data_lake_gen2_path" "base_dirs" {
  for_each = toset(var.base_directories)

  path               = each.key
  # Lecture des valeurs depuis l'état distant de l'étape 1
  filesystem_name    = data.terraform_remote_state.step1.outputs.datalake_container
  storage_account_id = data.terraform_remote_state.step1.outputs.storage_account_id
  resource           = "directory"
}

