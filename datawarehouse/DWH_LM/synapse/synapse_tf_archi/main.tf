# Configure the Azure provider
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0.0"
    }
  }
  required_version = ">= 0.14.9"
}

provider "azurerm" {
  features {}
}

# 1. Groupe de Ressources (via import)
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group
  location = "North Europe"
}

# 2. Compte de Stockage (Data Lake Gen2) (via data)
data "azurerm_storage_account" "datalake_gen2" {
  name                     = var.datalakegen2
  resource_group_name      = var.resource_group
}

# 3. Fichier Système (Conteneur) (via data)
data "azurerm_storage_container" "datalakefilesystem" {
  name               = var.adlsgen2
  storage_account_name = data.azurerm_storage_account.datalake_gen2.name
}

# 4. Crée l'espace de travail Synapse
resource "azurerm_synapse_workspace" "synapse_ws" {
  name                                 = var.synapse_name
  resource_group_name                  = azurerm_resource_group.rg.name
  location                             = "North Europe"
  storage_data_lake_gen2_filesystem_id = "${data.azurerm_storage_account.datalake_gen2.primary_dfs_endpoint}${data.azurerm_storage_container.datalakefilesystem.name}"
  sql_administrator_login              = var.login
  sql_administrator_login_password     = var.password

  identity {
    type = "SystemAssigned"
  }
}

# 5. Crée le Dedicated SQL Pool
resource "azurerm_synapse_sql_pool" "dwh_pool" {
  name                 = var.dwh_pool_name
  synapse_workspace_id = azurerm_synapse_workspace.synapse_ws.id
  sku_name             = "DW100c"
  create_mode          = "Default"
}