variable "application_display_name" {
  description = "Nom d'affichage de l'application Azure AD (Service Principal)"
  type        = string
  default     = "sp-datalake-connector" # Un nom descriptif pour votre SP
}