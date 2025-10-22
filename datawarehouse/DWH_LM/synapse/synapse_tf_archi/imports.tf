import {
  to = azurerm_resource_group.rg
  id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group}"
}

import {
  to = azurerm_storage_account.datalake_gen2
  id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group}/providers/Microsoft.Storage/storageAccounts/${var.datalakegen2}"
}

import {
  to = azurerm_storage_data_lake_gen2_filesystem.datalakefilesystem
  id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group}/providers/Microsoft.Storage/storageAccounts/${var.datalakegen2}/blobServices/default/containers/${var.adlsgen2}"
}