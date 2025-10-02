variable "filesystem_name" {
  type = string
}
variable "storage_account_id" {
  type = string
}
variable "data_engineers_group_id" {
  type = string
}

variable databricks_principal_id {
  type = string
}

variable purview_principal_id {
  type = string
}

variable "bronze_path_name" {
  type = string
  default = "bronze"
}
variable "silver_path_name" {
  type = string
  default = "silver"
}
variable "gold_path_name" {
  type = string
  default = "gold"
}


# Variables pour pointer vers l'état de l'étape 1
variable "backend_resource_group_name" {
  description = "Resource group name of the Step 1 remote state backend"
  type        = string
  default     = "<RG_BACKEND>" # À remplacer
}

variable "backend_storage_account_name" {
  description = "Storage account name of the Step 1 remote state backend"
  type        = string
  default     = "<COMPTE_STOCKAGE_BACKEND>" # À remplacer
}

variable "backend_storage_container_name" {
  description = "Container name of the Step 1 remote state backend"
  type        = string
  default     = "<CONTENEUR_BACKEND>" # À remplacer
}

variable "step1_backend_key" {
  description = "State file key for Step 1"
  type        = string
  default     = "step1_backend_key" # Nom du fichier d'état de l'étape 1
}