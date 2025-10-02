variable "resource_group" {
  default = "RG_DEFAULT"
  type    = string
}

variable "location" {
  default = "francecentral"
  type    = string
}

variable "sqlservername" {
  default = "sqlserver_default"
  type    = string
}

variable "firewallrule" {
  default = "allow_access_to_sqldb"
  type    = string
}

variable "startipaddress" {
  default = "0.0.0.0"
  type    = string
}

variable "endipaddress" {
  default = "0.0.0.0"
  type    = string
}

variable "dbname" {
    default = "DB_name"
    type    = string
}

variable "dbpass" {
    default = "DB_pass"
    type    = string
    sensitive   = true  # masque la valeur dans les logs Terraform
}

variable "servername" {
    default = "sqladminuser"
    type    = string
}

variable "serverpass" {
    default = "default_password"
    type    = string
    sensitive   = true  # masque la valeur dans les logs Terraform
}

variable "key_vault_name" {
    default = "keyvault1234"
    type    = string
}

variable "tenant_id" {
    default = "tenant_id"
    type    = string
    sensitive   = true  # masque la valeur dans les logs Terraform
}