#!/bin/bash

# --- Paramètres ---
SOURCE_DOSSIER="./data_sources"    # Le dossier local contenant vos fichiers
COMPTE_STOCKAGE="pboastro"         # Le nom de votre compte de stockage
NOM_CONTENEUR="pboastroconteneur"  # Le nom de votre conteneur
DEST_DOSSIER="raw"                 # Le dossier de destination dans le conteneur

echo "Début de l'upload vers le Data Lake..."

# Commande pour uploader tous les fichiers du dossier source vers le dossier de destination
az storage blob upload-batch \
  --source "$SOURCE_DOSSIER" \
  --destination "$NOM_CONTENEUR/$DEST_DOSSIER" \
  --account-name "$COMPTE_STOCKAGE" \
  --auth-mode login \
  --overwrite true

echo "Upload terminé avec succès !"