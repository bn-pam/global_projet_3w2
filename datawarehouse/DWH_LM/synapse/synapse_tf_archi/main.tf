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

# 2. Récupérer les informations du groupe de ressources EXISTANT
data "azurerm_resource_group" "rg" {
  name = var.resource_group # On suppose que votre variable contient "RG_PBONNEAU"
}

# 3. Récupérer les informations du compte de stockage EXISTANT
data "azurerm_storage_account" "datalake" {
  name                = var.datalakegen2 # Votre variable doit contenir "pboastro"
  resource_group_name = data.azurerm_resource_group.rg.name
}

# 4. Récupérer les informations du conteneur existant dans le compte de stockage
data "azurerm_storage_container" "datalake_container" {
  name                 = var.adlsgen2
  storage_account_name = data.azurerm_storage_account.datalake.name
}

# 5. Espace de travail Synapse
resource "azurerm_synapse_workspace" "synapse_ws" {
  name                                 = var.synapse_name
  resource_group_name                  = data.azurerm_resource_group.rg.name
  location                             = data.azurerm_resource_group.rg.location
  storage_data_lake_gen2_filesystem_id = data.azurerm_storage_container.datalake_container.resource_manager_id
  sql_administrator_login              = var.login
  sql_administrator_login_password     = var.password

  identity {
    type = "SystemAssigned"
  }
}

# 6. Dedicated SQL Pool (DWH) dans Synapse
resource "azurerm_synapse_sql_pool" "dwh_pool" {
  name                 = var.dwh_pool_name
  synapse_workspace_id = azurerm_synapse_workspace.synapse_ws.id
  sku_name             = "DW100c"
  create_mode          = "Default"
}