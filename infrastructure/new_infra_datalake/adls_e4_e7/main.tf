# configuration for Azure Data Lake Storage Gen2 with Terraform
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

data "azurerm_client_config" "current" {}

# 1. resource group
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group
  location = var.location
}

# 2. storage account (adls gen2)
resource "azurerm_storage_account" "datalake" {
  name                     = var.datalakegen2
  resource_group_name      = azurerm_resource_group.rg.name # Référence directe à la ressource ci-dessus
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  account_kind             = "StorageV2" # Nécessaire pour Gen2
  is_hns_enabled           = true # Activer le namespace hiérarchique pour Gen2
}

# 3. container in storage account

resource "azurerm_storage_data_lake_gen2_filesystem" "datalake_fs" {
  name               = var.adlsgen2
  storage_account_id = azurerm_storage_account.datalake.id
}


# 4. keyvault to store secrets (dagster)

resource "azurerm_key_vault" "kv" {
  name                        = var.keyvault_name
  location                    = azurerm_resource_group.rg.location
  resource_group_name         = azurerm_resource_group.rg.name
  enabled_for_disk_encryption = true
  tenant_id = data.azurerm_client_config.current.tenant_id # Terraform trouve le bon Tenant tout seul
  soft_delete_retention_days  = 7
  purge_protection_enabled    = false

  sku_name = "standard"

  # donner les droits à mon login d'accéder au keyvault
  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = var.client_obj_id

   key_permissions = [
      "Get", "List", "Create", "Delete", "Update",
    ]

    secret_permissions = [
      "Get", "List", "Set", "Delete",
    ]

    storage_permissions = [
      "Get", "List",
    ]
  }
}

# 5. sql server
resource "azurerm_mssql_server" "sqlserver" {
  name                         = var.sql_server_name
  resource_group_name          = azurerm_resource_group.rg.name
  location                     = azurerm_resource_group.rg.location
  version                      = "12.0"
  administrator_login          = var.sql_admin_username
  administrator_login_password = var.sql_admin_password
}

# 6. sql database
resource "azurerm_mssql_database" "sqldb" {
  name                = var.sql_database_name
  server_id = azurerm_mssql_server.sqlserver.id
  sku_name = "Basic"
  max_size_gb    = 2
}

resource "azurerm_mssql_firewall_rule" "allow_azure_services" {
  name             = "AllowAzureServices"
  server_id        = azurerm_mssql_server.sqlserver.id
  start_ip_address = "0.0.0.0"
  end_ip_address   = "0.0.0.0"
}

# ---------------------------------------------------------
# (Optionnel) Règle Pare-feu : autoriser une IP spécifique
# ---------------------------------------------------------
# par exemple pour connecter DBeaver
# resource "azurerm_mssql_firewall_rule" "allow_my_ip" {
#   name             = "AllowMyHomeIP"
#   server_id        = azurerm_mssql_server.sqlserver.id
#   start_ip_address = "82.xxx.xxx.xxx" # Remplace par ton IP publique
#   end_ip_address   = "82.xxx.xxx.xxx"
# }