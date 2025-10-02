# --- Outputs (informations utiles après déploiement) ---

output "service_principal_client_id" {
  description = "Client ID du Service Principal créé"
  value       = azuread_application.app.application_id
  sensitive   = true # Ne pas afficher dans les logs Terraform
}

output "service_principal_object_id" {
  description = "Object ID du Service Principal créé"
  value       = azuread_service_principal.sp.object_id
}


output "service_principal_client_secret" {
  description = "Client Secret du Service Principal créé."
  value       = azuread_application_password.app_password.value
  sensitive   = true # Ne pas afficher dans les logs Terraform
}

output "service_principal_tenant_id" {
  description = "Tenant ID de l'abonnement Azure."
  value       = data.azurerm_client_config.current.tenant_id
}