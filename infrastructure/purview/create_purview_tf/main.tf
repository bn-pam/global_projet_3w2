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

resource "azurerm_purview_account" "main" {
  name                = var.purview_account_name
  resource_group_name = var.resource_group
  location            = var.location
  identity {
    type = "SystemAssigned" # Identité managée pour l'authentification
  }
}