# --- Variables d'Entrée (à placer dans variables.tf de l'Étape 3) ---

variable "backend_resource_group_name" {
  description = "Nom du groupe de ressources du backend Terraform."
  type        = string
}

variable "backend_storage_account_name" {
  description = "Nom du compte de stockage du backend Terraform."
  type        = string
}

variable "backend_storage_container_name" {
  description = "Nom du conteneur du backend Terraform."
  type        = string
}

variable "step1_backend_key" {
  description = "Clé du fichier d'état de l'Étape 1 dans le backend."
  type        = string
  default     = "stepX_infra.tfstate" # Doit correspondre à la clé de l'Étape 1
}

variable "step2_backend_key" {
  description = "Clé du fichier d'état de l'Étape 1 dans le backend."
  type        = string
  default     = "stepX_dirs.tfstate" # Doit correspondre à la clé de l'Étape 2
}

# Pour un principal générique (ex: groupe de data engineers)
variable "data_engineers_group_object_id" {
  description = "Object ID du groupe Azure AD des Data Engineers."
  type        = string
  # Fournir via terraform.tfvars pour l'Étape 3
}

variable "storage_account_name" {
  description = "Nom du système de fichiers ADLS Gen2."
  type        = string
  # Fournir via terraform.tfvars pour l'Étape 3
}

variable "container_name" {
  description = "Nom du conteneur ADLS Gen2."
  type        = string
  # Fournir via terraform.tfvars pour l'Étape 3
}

variable "resource_group_name" {
  description = "Nom du ressource groupe Azure."
  type        = string
  # Fournir via terraform.tfvars pour l'Étape 3
}

