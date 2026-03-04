#!/bin/bash

source .env

echo "Récupération de la clé depuis Azure Key Vault..."

# 1. Le script demande la clé au coffre-fort
CLE_ACCES=$(az keyvault secret show --vault-name "$KEYVAULT_NAME" --name "$SECRET_NAME" --query "value" -o tsv)

if [ -z "$CLE_ACCES" ]; then
    echo "Erreur : Impossible de récupérer la clé depuis le Key Vault. Vérifiez le nom du coffre, du secret et vos permissions."
    exit 1
fi

echo "Clé récupérée. Début de l'upload..."

# 2. Le script utilise la clé pour l'upload
az storage blob upload-batch \
  --source "$SOURCE_DOSSIER" \
  --destination "$NOM_CONTENEUR/$DEST_DOSSIER" \
  --account-name "$COMPTE_STOCKAGE" \
  --account-key "$CLE_ACCES" \
  --overwrite true

echo "Upload terminé."