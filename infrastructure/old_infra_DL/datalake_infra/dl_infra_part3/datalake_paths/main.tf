data "terraform_remote_state" "etape1" {
  backend = "azurerm"
  config = {
    resource_group_name  = var.backend_resource_group_name
    storage_account_name = var.backend_storage_account_name
    container_name       = var.backend_storage_container_name
    key                  = var.step1_backend_key
  }
}


locals {
  storage_account_id                  = data.terraform_remote_state.etape1.outputs.storage_account_id
  datalake_filesystem_name            = data.terraform_remote_state.etape1.outputs.storage_account_name
}

resource "azurerm_storage_data_lake_gen2_path" "bronze" {
  path               = "/"
  filesystem_name    = local.datalake_filesystem_name
  storage_account_id = local.storage_account_id
  resource           = "directory" // Indique que c'est un dossier

  // Exemple d'ACL
  ace {
    scope       = "access"
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
  ace {
    scope       = "default" // Pour l'héritage
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
}

resource "azurerm_storage_data_lake_gen2_path" "silver" {
  path               = var.silver_path_name
  filesystem_name    = local.datalake_filesystem_name
  storage_account_id = local.storage_account_id
  resource           = "directory"

  ace {
    scope       = "access"
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
  ace {
    scope       = "default" // Pour l'héritage
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
}

resource "azurerm_storage_data_lake_gen2_path" "gold" {
  path               = var.gold_path_name
  filesystem_name    = local.datalake_filesystem_name
  storage_account_id = local.storage_account_id
  resource           = "directory" // Indique que c'est un dossier
  // Exemple d'ACL
  ace {
    scope       = "access"
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
  ace {
    scope       = "default" // Pour l'héritage
    type        = "group"
    id          = var.data_engineers_group_id
    permissions = "rwx"
  }
}