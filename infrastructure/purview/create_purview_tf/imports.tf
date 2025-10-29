import {
id = "/subscriptions/${var.subscription_id}/resourceGroups/${var.resource_group}/providers/Microsoft.Purview/accounts/${var.purview_account_name}"
to = azapi_resource.purview_main
}