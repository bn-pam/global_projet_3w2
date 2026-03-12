# --- Variables (à définir dans un fichier terraform.tfvars) ---
variable "tenant_id" {
  description = "Nom du locataire Azure"
  type        = string
  default     = "locataire_id_azure" # Remplacez par votre ID de locataire
}

variable "resource_group_name" {
  description = "Nom du groupe de ressources"
  type        = string
  default     = "rg-meteo-datalake-project"
}

variable "user_object_id" {
  description = "ID de l'utilisateur Azure (pour les permissions keyvault)"
  type        = string
  default     = "user_object_id_azure"
}

variable "location" {
  description = "Région Azure"
  type        = string
  default     = "France Central"
}

variable "storage_account_name" {
  description = "Nom unique globalement pour le compte de stockage ADLS Gen2"
  type        = string
  # Par exemple: "stdatalakemeteoproj" - doit être unique et en minuscules/chiffres
  default     = "stdatalakemeteoproj"
}

variable "container_name" {
  description = "Nom du conteneur principal dans ADLS Gen2"
  type        = string
  default     = "datalake"
}

variable "base_directories" {
  description = "Liste des répertoires de base à créer dans le conteneur"
  type        = list(string)
  default     = ["raw/weather", "raw/insee", "raw/stores"]
}

variable "tags" {
    description = "Tags à appliquer aux ressources créées."
    type        = map(string)
    default = {
        environment = "dev"
        project     = "datalake"
        owner  = "terraform"
    }
}
variable "databricks_workspace_name" {
  description = "Nom du workspace Azure Databricks"
  type        = string
  default     = "dbw-meteo-datalake"
}

variable "key_vault_name" {
  description = "Nom unique globalement pour le Key Vault"
  type        = string
  # Ex: "kv-meteo-datalake-secrets" - doit être unique globalement
  default     = "kvmeteodatalakesecrets"
}

variable "purview_account_name" {
  description = "Nom unique globalement pour le compte Purview"
  type        = string
  # Ex: "purview-meteo-datalake" - doit être unique globalement
  default     = "purviewmeteodatalake"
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