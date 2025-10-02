output "resource_group_id" {
  value = azurerm_resource_group.rg.id
}

output "storage_account_id" {
  value = azurerm_storage_account.datalake.id
}

output "databricks_workspace_url" {
  value = azurerm_databricks_workspace.databricks_ws.workspace_url
}

output "key_vault_uri" {
  value = azurerm_key_vault.key_vault.vault_uri
}

output "purview_account_id" {
  value = azurerm_purview_account.purview_account.id
}

output "purview_catalog_endpoint" {
  value = azurerm_purview_account.purview_account.catalog_endpoint
}