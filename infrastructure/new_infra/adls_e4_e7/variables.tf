variable "resource_group" {
  default = "RG_DEFAULT"
  type        = string
}

variable "location" {
  default = "France Central"
  type        = string
}

variable "datalakegen2" {
  default = "datalakegen2_default"
  type        = string
}

variable "adlsgen2" {
  default = "datalakegen2_default_container"
  type        = string
}

variable "storage_account_type" {
  default = "Gen2"
  type        = string
}

variable "subscription_id" {
  default = "00000000-0000-0000-0000-000000000000" # Remplacez par votre ID d'abonnement par défaut
  type        = string
}

variable "keyvault_name" {
  default = "kv-default-name" # Doit être unique globalement
  type        = string
}

variable "client_obj_id" {
    default = "00000000-0000-0000-0000-000000000000" # Remplacez par votre client ID par défaut
    type        = string
}

variable "sql_server_name" {
  default = "sqlserverdefaultname" # Doit être unique globalement
  type        = string
}

variable "sql_database_name" {
  default = "sqldatabasedefaultname"
  type        = string
}

variable "sql_admin_username" {
  default = "sqladmindefault"
  type        = string
}

variable "sql_admin_password" {
  default = "DefaultP4ssword!@#"
  type        = string
}
