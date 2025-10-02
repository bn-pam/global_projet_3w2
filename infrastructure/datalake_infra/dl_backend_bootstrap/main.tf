terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0" # Utilisez une version récente et stable
    }
  }
  required_version = ">= 1.0"

  # IMPORTANT : PAS de bloc 'backend' ici !
  # Cette configuration utilise le backend LOCAL par défaut.
}

provider "azurerm" {
  features {}
  # S'authentifie via Azure CLI, Variables d'environnement, etc.
}

# Crée le groupe de ressources pour le backend
resource "azurerm_resource_group" "backend_rg" {
  name     = var.backend_resource_group_name
  location = var.location
  tags     = var.tags
}

# Crée le compte de stockage pour le backend
resource "azurerm_storage_account" "backend_sa" {
  name                     = var.backend_storage_account_name
  resource_group_name      = azurerm_resource_group.backend_rg.name
  location                 = azurerm_resource_group.backend_rg.location
  account_tier             = "Standard"        # Standard est requis pour tfstate
  account_replication_type = "LRS"             # LRS est généralement suffisant et moins cher
  min_tls_version          = "TLS1_2"          # Bonne pratique de sécurité
  tags                     = var.tags

  # Pourrait être restreint davantage via network_rules si nécessaire,
  # mais l'accès public est souvent nécessaire pour l'exécution depuis des postes/pipelines divers.
}

# Crée le conteneur Blob pour stocker les fichiers d'état (tfstate)
resource "azurerm_storage_container" "backend_container" {
  name                  = var.backend_container_name
  storage_account_name  = azurerm_storage_account.backend_sa.name
  container_access_type = "private" # Important pour la sécurité du tfstate
}