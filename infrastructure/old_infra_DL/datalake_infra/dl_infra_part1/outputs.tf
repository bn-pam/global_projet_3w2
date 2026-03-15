output "tenant_id" {
  value = data.azurerm_client_config.current.tenant_id
}

output "resource_group_id" {
  value = azurerm_resource_group.rg.id
}

output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}

# --- Sorties relatives au datalake ---

output "datalake_container" {
  value = azurerm_storage_container.datalake_container.name
}

output "storage_account_id" {
  value = azurerm_storage_account.datalake.id
}

output "storage_account_name" {
  value = azurerm_storage_account.datalake.name
}

# --- Sorties relatives à databricks ressources ---
output "databricks_workspace_url" {
  value = azurerm_databricks_workspace.databricks_ws.workspace_url
}

# --- Sorties relatives à pureview ---
output "purview_msi_principal_id" {
  description = "Principal ID de l'identité managée système du compte Purview."
  value       = azurerm_purview_account.purview_account.identity[0].principal_id
    # Mettez une condition si l'identité est optionnelle :
    # value       = try(azurerm_purview_account.purview_account.identity[0].principal_id, null)
}

output "purview_account_id" {
  value = azurerm_purview_account.purview_account.id
}

output "purview_catalog_endpoint" {
  value = azurerm_purview_account.purview_account.catalog_endpoint
}

# --- Sorties relatives au keyvault ---
output "key_vault_uri" { # URI du Key Vault
  value = azurerm_key_vault.key_vault.vault_uri
}
output "key_vault_id" { # ID du Key Vault
  value = azurerm_key_vault.key_vault.id
}

# --- Sorties databricks app et SP ---
output "databricks_accessor_app_application_id" {
  description = "L'ID d'application (Client ID) de l'App Registration."
  value       = azuread_application.databricks_accessor_app.application_id
}

output "databricks_accessor_app_object_id" {
  description = "L'Object ID de l'App Registration."
  value       = azuread_application.databricks_accessor_app.object_id
}

output "databricks_accessor_sp_object_id" {
  description = "L'Object ID du Principal de Service."
  value       = azuread_service_principal.databricks_accessor_sp.object_id
}

output "databricks_accessor_sp_secret_value" {
  description = "La valeur du secret client pour le SP (à stocker en lieu sûr !)."
  value       = azuread_service_principal_password.databricks_accessor_sp_password.value
  sensitive   = true
}

