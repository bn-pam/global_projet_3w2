# Configure le fournisseur Azure Resource Manager
provider "azurerm" {
  features {}
  # version = "~> 3.0" # Optionnel si déjà dans versions.tf ou autres
}

# Inputs pour les identifiants du Service Principal, venant de `versions.tf`
variable "sp_client_id" {
  description = "Client ID du Service Principal."
  type        = string
}

variable "sp_object_id" {
  description = "Object ID du Service Principal."
  type        = string
}

variable "sp_client_secret_value" {
  description = "Client Secret du Service Principal."
  type        = string
  sensitive   = true
}

variable "sp_tenant_id" {
  description = "Tenant ID du Service Principal."
  type        = string
}


# Groupe de ressources (optionnel, si vous ne l'avez pas déjà)
# Supprimez si le RG est déjà géré ailleurs et n'est pas créé ici
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group_name
  location = var.location
}

# Génère un suffixe aléatoire pour le nom du Key Vault (doit être globalement unique)
resource "random_string" "suffix" {
  length  = 8
  special = false
  upper   = false
  numeric = true
}

# Création de l'Azure Key Vault
resource "azurerm_key_vault" "kv" {
  name                       = "${var.key_vault_name_prefix}${random_string.suffix.result}"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  tenant_id                  = var.sp_tenant_id # Utilise le tenant ID du SP
  sku_name                   = "standard"
  enabled_for_disk_encryption = false
  purge_protection_enabled   = false
  soft_delete_retention_days = 7
}

# Stocker les secrets du Service Principal dans Azure Key Vault
resource "azurerm_key_vault_secret" "sp_client_id_kv" {
  name         = "sp-datalake-client-id"
  value        = var.sp_client_id
  key_vault_id = azurerm_key_vault.kv.id
}

resource "azurerm_key_vault_secret" "sp_tenant_id_kv" {
  name         = "sp-datalake-tenant-id"
  value        = var.sp_tenant_id
  key_vault_id = azurerm_key_vault.kv.id
}

resource "azurerm_key_vault_secret" "sp_client_secret_kv" {
  name         = "sp-datalake-client-secret"
  value        = var.sp_client_secret_value
  key_vault_id = azurerm_key_vault.kv.id
  content_type = "application/x-microsoft-container-registry.password"
}

# Récupère l'ID de ressource du compte de stockage ADLS Gen2 existant
data "azurerm_storage_account" "adls" {
  name                = var.adls_storage_account_name
  resource_group_name = var.resource_group_name
}

# Attribuer au Service Principal les permissions sur le Data Lake Gen2
resource "azurerm_role_assignment" "adls_data_contributor_role" {
  scope                = data.azurerm_storage_account.adls.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = var.sp_object_id
}

# Accorder les permissions de lecture de secrets sur le Key Vault
resource "azurerm_key_vault_access_policy" "kv_access_policy" {
  key_vault_id = azurerm_key_vault.kv.id
  tenant_id    = var.sp_tenant_id
  object_id    = var.allowed_principal_object_id

  secret_permissions = [
    "Get",
  ]
}
