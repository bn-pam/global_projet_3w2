variable "subscription_id" {
  default = "SUBSCRIPTION_ID_DEFAULT"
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

variable "adlsgen2" {
  default = "datalakegen2_default_container"
  type        = string
}

variable "purview_account_name" {
  default = "purviewaccountdefault"
  type        = string
}

variable "purview_collection_name" {
  default = "purviewcollectiondefault"
  type        = string
}