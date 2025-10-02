data "azurerm_client_config" "current" {}


output "tenant_id" {
  description = "L'ID du Tenant Azure AD actuel."
  value       = data.azurerm_client_config.current.tenant_id
}

# --- répertoires créés ---

output "created_directory_paths" {
  description = "Chemins des répertoires créés dans l'étape 2."
  # Utilisation de try pour éviter une erreur si base_dirs est vide
  value = [for k, v in azurerm_storage_data_lake_gen2_path.base_dirs : try(v.path, k)]
}

output "azurerm_storage_data_lake_gen2_path" {
  description = "Chemins des répertoires créés dans l'étape 2."
  value       = azurerm_storage_data_lake_gen2_path.base_dirs
}