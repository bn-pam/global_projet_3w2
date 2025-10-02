# your-terraform-project/main.tf

# 1. Configuration des fournisseurs (Providers)
# Ces blocs indiquent à Terraform quels fournisseurs utiliser et leur configuration.
# Les versions des fournisseurs sont définies dans 'versions.tf'.
provider "azurerm" {
  features {} # Ce bloc est obligatoire pour le fournisseur 'azurerm'
}

provider "azuread" {
  # Aucune configuration spécifique ici ; le fournisseur utilise l'authentification via 'az login'.
}

provider "random" {
  # Aucune configuration particulière nécessaire pour ce fournisseur.
}


# 2. Déclaration des variables globales
# Ces variables sont les points d'entrée configurables de votre infrastructure.
# Leurs valeurs seront fournies dans 'terraform.tfvars'.
variable "resource_group_name" {
  description = "Nom du groupe de ressources Azure existant ou à créer pour les ressources."
  type        = string
}

variable "location" {
  description = "Localisation Azure (région) pour le déploiement des ressources (ex: West Europe, France Central)."
  type        = string
}

variable "key_vault_name_prefix" {
  description = "Préfixe pour le nom du Key Vault. Un suffixe unique sera ajouté automatiquement."
  type        = string
}

variable "adls_storage_account_name" {
  description = "Nom du compte Azure Data Lake Storage Gen2 existant sur lequel le Service Principal aura des droits."
  type        = string
}

variable "application_display_name" {
  description = "Nom d'affichage de l'application Azure AD qui représente le Service Principal."
  type        = string
}

variable "allowed_principal_object_id" {
  description = "Object ID de l'identité qui aura les permissions de lecture des secrets dans le Key Vault. (Ex: Managed Identity de votre environnement Airflow Astro)."
  type        = string
}


# 3. Source de données pour le Tenant ID Azure AD
# Cela permet de récupérer l'ID de votre tenant Azure Active Directory, qui est souvent nécessaire pour l'authentification et l'affectation des rôles.
data "azurerm_client_config" "current" {}


# 4. Définition du Groupe de Ressources
# Cette ressource crée le groupe de ressources si vous ne l'avez pas déjà.
# Si le groupe de ressources existe déjà et que vous ne voulez pas que Terraform le gère,
# vous pouvez commenter ce bloc et utiliser une data source pour le référencer.
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group_name
  location = var.location
}


# 5. Instanciation des modules enfants
# C'est ici que les modules que vous avez définis dans le dossier 'modules/' sont appelés.
# Les outputs d'un module (comme les identifiants du Service Principal) sont passés en tant qu'inputs à d'autres modules.

# Module 'identity': Responsable de la création de l'Application Azure AD et du Service Principal.
module "identity" {
  source = "./identity" # Chemin relatif vers votre dossier de module 'identity'

  # Passage des variables du module racine vers les inputs du module 'identity'
  application_display_name = var.application_display_name
  tenant_id                = data.azurerm_client_config.current.tenant_id
}

# Module 'secrets_and_permissions': Gère la création du Key Vault, le stockage des secrets du SP,
# et l'attribution des permissions sur le Data Lake et le Key Vault.
module "secrets_and_permissions" {
  source = "./secrets_and_permissions" # Chemin relatif vers votre dossier de module 'secrets_and_permissions'

  # Inputs provenant des variables globales du module racine
  resource_group_name         = azurerm_resource_group.rg.name # Référence au nom du groupe de ressources créé ci-dessus
  location                    = var.location
  key_vault_name_prefix       = var.key_vault_name_prefix
  adls_storage_account_name   = var.adls_storage_account_name
  allowed_principal_object_id = var.allowed_principal_object_id

  # Inputs provenant des outputs du module 'identity'
  sp_client_id          = module.identity.client_id
  sp_object_id          = module.identity.object_id
  sp_client_secret_value = module.identity.client_secret
  sp_tenant_id          = module.identity.tenant_id
}


# 6. Outputs du projet principal
# Ces outputs affichent des informations clés après l'exécution réussie de Terraform,
# ce qui peut être utile pour la configuration de vos applications ou pour la documentation.
output "key_vault_uri" {
  description = "URI du Key Vault créé. À utiliser pour l'accès aux secrets depuis les applications (ex: https://<nom_kv>.vault.azure.net)."
  value       = module.secrets_and_permissions.key_vault_uri
}

output "key_vault_name" {
  description = "Nom du Key Vault créé."
  value       = module.secrets_and_permissions.key_vault_name
}

output "service_principal_client_id" {
  description = "Client ID (Application ID) du Service Principal créé. Marqué comme sensible."
  value       = module.identity.client_id
  sensitive   = true # Important : masque la valeur dans la sortie du terminal et les logs de l'état
}

output "service_principal_object_id" {
  description = "Object ID du Service Principal créé (utilisé pour les attributions de rôle Azure)."
  value       = module.identity.object_id
}

output "service_principal_tenant_id" {
  description = "Tenant ID Azure AD associé au Service Principal."
  value       = module.identity.tenant_id
}