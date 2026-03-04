# Configure the Azure provider
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0.0"
    }
  }
  required_version = ">= 0.14.9"
}
provider "azurerm" {
  features {}
}

# 1. Création du serveur SQL Azure
resource "azurerm_sql_server" "sql_server" {
  name                         = var.sqlservername  # Le nom doit être unique dans Azure
  resource_group_name          = var.resource_group
  location                     = var.location
  version                      = "12.0"  # Version actuelle d'Azure SQL
  administrator_login          = var.servername  # Nom d'utilisateur administrateur
  administrator_login_password = var.serverpass # Mot de passe (garde-le complexe)
}

# 2. Création d'une règle de pare-feu pour autoriser l'accès à partir d'une IP
resource "azurerm_sql_firewall_rule" "sql_firewall_rule" {
  depends_on = [azurerm_sql_server.sql_server]
  name                = var.firewallrule
  resource_group_name = var.resource_group
  server_name         = var.sqlservername
  start_ip_address    = var.startipaddress  # Autoriser toutes les IPs (ne pas utiliser en prod)
  end_ip_address      = var.endipaddress
}

# 3. Création de la base de données SQL
resource "azurerm_sql_database" "sql_database" {
  depends_on = [azurerm_sql_server.sql_server, azurerm_sql_firewall_rule.sql_firewall_rule]
  name                = var.dbname
  location            = var.location
  resource_group_name = var.resource_group
  server_name         = var.sqlservername
  edition            = "Basic"  # edition la moins chere
  requested_service_objective_name = "Basic" #niveau tarifaire basique
  max_size_gb         = 2        # Taille max de la base de données en Go, la moins chere ici
}