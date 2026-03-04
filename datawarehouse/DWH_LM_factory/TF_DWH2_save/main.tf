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

# 5. Data Factory
resource "azurerm_data_factory" "adf" {
  name                = var.data_factory_name
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  identity {
    type = "SystemAssigned"
  }
}

# 6. Synapse Workspace
resource "azurerm_synapse_workspace" "synapse_ws" {
  name                                 = var.synapse_workspace_name
  resource_group_name                  = azurerm_resource_group.rg.name
  location                             = azurerm_resource_group.rg.location
  storage_data_lake_gen2_filesystem_id = azurerm_storage_data_lake_gen2_filesystem.adls_containers["bronze"].id
  sql_administrator_login              = var.synapse_sql_admin_login
  sql_administrator_login_password     = var.synapse_sql_admin_password
  identity {
    type = "SystemAssigned"
  }
}


/*
# cher et non nécessaire, le serverless est suffisant pour mon datawarehouse.
# 7. Synapse Dedicated SQL Pool
resource "azurerm_synapse_sql_pool" "dwh_pool" {
  name                 = var.dwh_pool_name
  synapse_workspace_id = azurerm_synapse_workspace.synapse_ws.id
  sku_name             = "DW100c"
  create_mode          = "Default"
}
*/

# --- Liaisons (Services Liés) ---

# 8. Service Lié ADF -> Key Vault

resource "azurerm_data_factory_linked_service_key_vault" "ls_kv" {
  name            = "ls_key_vault"
  data_factory_id = azurerm_data_factory.adf.id
  key_vault_id    = azurerm_key_vault.kv.id
}

# 9. Service Lié ADF -> Databricks
resource "azurerm_data_factory_linked_service_azure_databricks" "ls_dbr" {
  name            = "ls_databricks_${var.databricks_workspace_name}"
  data_factory_id = azurerm_data_factory.adf.id

  # Authentification (jeton depuis Key Vault, comme dans ton script complet)
  key_vault_password {
    linked_service_name = azurerm_data_factory_linked_service_key_vault.ls_kv.name
    secret_name         = var.token_df
  }

  # URL du workspace
  adb_domain = azurerm_databricks_workspace.dbr.workspace_url

  # --- CORRECTION CI-DESSOUS ---
  # On dit à ADF de créer un nouveau cluster pour chaque job
  new_cluster_config {
    node_type                 = "Standard_DS3_v2" # Un type de machine standard
    cluster_version           = "13.3.x-scala2.12"  # Met la version de runtime que tu utilises
    min_number_of_workers   = 1
    max_number_of_workers   = 2

  }
}