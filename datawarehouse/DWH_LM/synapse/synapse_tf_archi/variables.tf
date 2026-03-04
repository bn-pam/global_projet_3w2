variable "subscription_id" {
  default = "00000000-0000-0000-0000-000000000000" # Remplacez par votre ID d'abonnement par défaut
  type        = string
}

variable "resource_group" {
  default = "RG_DEFAULT"
  type        = string
}

variable "location" {
  default = "francecentral"
  type        = string
}

variable "datalakegen2" {
  default = "datalakegen2_default"
  type        = string
}

variable "datalakegen2_location" {
  default = "France Central"
  type        = string
}

variable "adlsgen2" {
  default = "datalakegen2_default_container"
  type        = string
}

variable "login" {
  default = "DefaultLogin"
  type        = string
}

variable "password" {
  default = "synapseCOMPL3xpassword123!"
  type        = string
}

variable "dwh_pool_name" {
  default = "dwhpooldefault"
  type        = string
}

variable "synapse_name" {
  default = "synapseworkspacedefault"
  type        = string
}

variable "storage_account_type" {
  default = "Gen2"
  type        = string
}