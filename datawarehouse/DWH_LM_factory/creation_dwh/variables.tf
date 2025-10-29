
variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
}

variable "location" {
  description = "Azure region for the Data Factory."
  type        = string
}

variable "data_factory_name" {
  description = "Name for the new Azure Data Factory."
  type        = string
}

variable "databricks_workspace_name" {
  description = "Name of the existing Databricks workspace."
  type        = string
}

variable "databricks_access_token" {
  description = "Access token for Databricks (Personal Access Token)."
  type        = string
  sensitive   = true # Mark as sensitive so it's not shown in logs
}
