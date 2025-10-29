# Configure the Azure provider
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0" # Use a recent version
    }
  }
  required_version = ">= 1.2.0"
}

provider "azurerm" {
  features {}
}


# Look up the existing resource group
data "azurerm_resource_group" "rg" {
  name = var.resource_group_name
}

# Look up the existing Databricks workspace
data "azurerm_databricks_workspace" "dbr" {
  name                = var.databricks_workspace_name
  resource_group_name = data.azurerm_resource_group.rg.name
}

# --- Create new resources ---

# 1. Create the Azure Data Factory
resource "azurerm_data_factory" "adf" {
  name                = var.data_factory_name
  location            = data.azurerm_resource_group.rg.location # Use RG location
  resource_group_name = data.azurerm_resource_group.rg.name
}

# 2. Create the Linked Service to connect ADF to Databricks
resource "azurerm_data_factory_linked_service_databricks" "ls_dbr" {
  name            = "ls_databricks_${var.databricks_workspace_name}" # Give it a descriptive name
  data_factory_id = azurerm_data_factory.adf.id

  # Use Access Token authentication (Personal Access Token)
  access_token = var.databricks_access_token

  # Reference the existing Databricks workspace using its ID
  existing_cluster_id = data.azurerm_databricks_workspace.dbr.workspace_id # Note: This might need adjustment based on how you run jobs

  # More specific details for Databricks connection
  adb_domain_url = data.azurerm_databricks_workspace.dbr.workspace_url
}