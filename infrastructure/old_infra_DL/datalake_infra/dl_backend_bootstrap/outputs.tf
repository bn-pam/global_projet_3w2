output "backend_resource_group_name" {
  description = "Le nom du groupe de ressources créé pour héberger le backend Terraform."
  value       = azurerm_resource_group.backend_rg.name
}

output "backend_storage_account_name" {
  description = "Le nom du compte de stockage créé pour héberger le backend Terraform."
  value       = azurerm_storage_account.backend_sa.name
}

output "backend_storage_container_name" {
  description = "Le nom du conteneur Blob créé pour héberger les fichiers d'état Terraform."
  value       = azurerm_storage_container.backend_container.name
}