# Configure le fournisseur Azure AD
provider "azuread" {
  version = "2.35.0" # Gardez la version que vous utilisez pour éviter les avertissements
}

# Création de l'application Azure AD (qui deviendra le Service Principal)
resource "azuread_application" "app" {
  display_name = var.application_display_name
}

# Création du mot de passe (secret) pour l'application Azure AD
resource "azuread_application_password" "app_password" {
  application_object_id = azuread_application.app.object_id
  end_date              = "2026-12-31T00:00:00Z" # Date d'expiration du secret (à renouveler)
}

# Création du Service Principal à partir de l'application
resource "azuread_service_principal" "sp" {
  application_id               = azuread_application.app.application_id
  app_role_assignment_required = false
}


# Permet de récupérer le Tenant ID de l'abonnement actuel
data "azurerm_client_config" "current" {}