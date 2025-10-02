variable "location" {
  description = "Région Azure où créer les ressources pour le backend Terraform."
  type        = string
  default     = "France Central"
}

variable "backend_resource_group_name" {
  description = "Nom du groupe de ressources qui contiendra les ressources du backend Terraform."
  type        = string
}

variable "backend_storage_account_name" {
  description = "Nom du compte de stockage pour héberger les fichiers d'état Terraform. Doit être globalement unique."
  type        = string
  # Ajouter une validation si souhaité pour la longueur/caractères
}

variable "backend_container_name" {
  description = "Nom du conteneur Blob dans le compte de stockage où les fichiers .tfstate seront stockés."
  type        = string
  default     = "tfstate" # Nom commun et simple
}

variable "tags" {
  description = "Tags à appliquer aux ressources créées."
  type        = map(string)
  default = {
    environment = "tf-backend"
    managed_by  = "terraform"
  }
}