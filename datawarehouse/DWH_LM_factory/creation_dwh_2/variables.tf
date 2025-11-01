# --- Variables (à définir dans terraform.tfvars) ---
# (Toutes les variables restent les mêmes)
variable "resource_group_name" {
  type = string
}
variable "location" {
  type = string
}
variable "tenant_id" {
  type = string
}
variable "databricks_workspace_name" {
  type = string
}
variable "data_factory_name" {
  type = string
}
variable "key_vault_name" { type = string }
variable "synapse_workspace_name" { type = string }
variable "dwh_pool_name" { type = string }
variable "datalake_name" { type = string }
variable "synapse_sql_admin_login" { type = string }
variable "synapse_sql_admin_password" {
  type = string
  sensitive = true
}
variable "containers" {
  description = "La liste des dossiers pour l'architecture Médaillon."
  type        = set(string)
  default     = ["bronze", "silver", "gold"]
}
variable subscription_id { type = string }
variable token_df {type = string}