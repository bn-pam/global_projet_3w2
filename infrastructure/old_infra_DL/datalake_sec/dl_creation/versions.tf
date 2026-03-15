terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0" # Utilisez une version récente et stable
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "2.35.0" # Ou la version spécifique que vous utilisez
    }
    random = { # Utilisé pour random_string dans le module secrets_and_permissions
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
  }
  required_version = ">= 1.0"
}