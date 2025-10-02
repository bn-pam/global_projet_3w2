# --- Variables (à personnaliser) ---
variable "resource_group_name" {
  description = "Nom du groupe de ressources existant ou à créer"
  type        = string
  default     = "rg-datalake-security" # A remplacer par votre nom de RG
}

variable "location" {
  description = "Localisation Azure pour les ressources"
  type        = string
  default     = "West Europe" # Adaptez à votre région
}

variable "key_vault_name_prefix" {
  description = "Préfixe pour le nom du Key Vault (sera complété par un hash)"
  type        = string
  default     = "kv-datalake"
}

variable "adls_storage_account_name" {
  description = "Nom de votre compte Azure Data Lake Storage Gen2 existant"
  type        = string
  # IMPORTANT: Remplacez par le nom réel de votre compte de stockage ADLS Gen2
  default     = "<VOTRE_NOM_COMPTE_ADLS_GEN2>"
}

variable "application_display_name" {
  description = "Nom d'affichage de l'application Azure AD (Service Principal)"
  type        = string
  default     = "sp-datalake-connector" # Un nom descriptif pour votre SP
}

variable "allowed_principal_object_id" {
  description = "ObjectID de l'identité qui aura accès en lecture au Key Vault (ex: votre Managed Identity Airflow ou votre propre ObjectID pour le dev)"
  type        = string
  # IMPORTANT: Trouvez l'ObjectID de votre Managed Identity Airflow (si Astro est déjà déployé)
  # Ou utilisez votre propre ObjectID pour les tests: az ad signed-in-user show --query objectId --output tsv
  default     = "<OBJECT_ID_DE_VOTRE_IDENTITE_LECTRICE_KEYVAULT>"
}