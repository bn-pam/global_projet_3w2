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

variable "script_executor_principal_id" {
  description = "Object ID de l'utilisateur, groupe ou Service Principal qui exécutera le script ACL et a donc besoin du rôle 'Storage Blob Data Owner' sur le compte de stockage."
  type        = string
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