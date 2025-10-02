# --- Outputs (informations utiles après déploiement) ---
output "key_vault_uri" {
  description = "URI du Key Vault"
  value       = azurerm_key_vault.kv.vault_uri
}

output "key_vault_name" {
  description = "Nom du Key Vault créé."
  value       = azurerm_key_vault.kv.name
}