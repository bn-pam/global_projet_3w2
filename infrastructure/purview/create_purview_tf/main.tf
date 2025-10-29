# Configure the Azure provider and the azapi provider
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0.0"
    }
    azapi = {
      source  = "Azure/azapi"
      version = "~>1.0"
    }
  }
  required_version = ">= 0.14.9"
}
provider "azurerm" {
  features {}

}


resource "azapi_resource" "purview_main" {
  name      = var.purview_account_name
  type      = "Microsoft.Purview/accounts@2024-04-01-preview" #ou une version d'API plus récente
  location  = var.location
  parent_id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group}"

  identity {
    type = "SystemAssigned"
  }

  body = jsonencode({
    properties = {
      publicNetworkAccess                 = "Enabled"
      managedResourcesPublicNetworkAccess = "NotSpecified"
      managedEventHubState                = "Disabled"
      tenantEndpointState                 = "Disabled"
      cloudConnectors                     = {}
      ingestionStorage = {
        publicNetworkAccess = "Enabled"
      }
    }
    sku = {
      name     = "Standard"
      capacity = 1
    }
  })

  lifecycle {
    ignore_changes = [
      identity, # Ignorer les champs auto-générés de l'identité
      body     # Ignorer les "diffs fantômes" sur le JSON du body
    ]
  }


  ignore_casing             = false
  ignore_missing_property   = true
  schema_validation_enabled = true
}