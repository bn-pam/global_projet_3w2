# Configure le fournisseur Azure
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.75.0"
    }
  }
  required_version = ">= 1.5.0"
}

provider "azurerm" {
  features {}
  skip_provider_registration = true # TF ne peut pas vérifier avec mon role contributeur

}

# --- Lecture des Prérequis ---
resource "azurerm_resource_group" "rg" {
  name = var.resource_group_name
  location = var.location
}

# --- Création de l'Infrastructure ---

# 1. Key Vault
resource "azurerm_key_vault" "kv" {
  name                = var.key_vault_name
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  tenant_id           = var.tenant_id
  sku_name            = "standard"
}

# 2. Data Lake Gen2 (Compte de Stockage pour les fichiers et tables cibles)
resource "azurerm_storage_account" "datalake" {
  name                     = var.datalake_name
  resource_group_name      = azurerm_resource_group.rg.name
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  is_hns_enabled           = true
}

# 3. Créer les conteneurs destination (filesystems)
resource "azurerm_storage_data_lake_gen2_filesystem" "adls_containers" {
  # Crée un conteneur pour chaque élément dans la variable "containers"
  for_each = toset(var.containers)

  name               = each.key
  storage_account_id = azurerm_storage_account.datalake.id

  # Dépend du compte de stockage
  depends_on = [
    azurerm_storage_account.datalake
  ]
}

# 4. Workspace Databricks
resource "azurerm_databricks_workspace" "dbr" {
  name                = var.databricks_workspace_name
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "standard"
}

# 5. lier le Key Vault à Databricks via un secret scope
resource "azurerm_databricks_secret_scope" "keyvault_scope" {
  name                     = var.keyvault_scope_name
  databricks_workspace_id  = azurerm_databricks_workspace.dbr.id
  key_vault_id             = azurerm_key_vault.kv.id
}