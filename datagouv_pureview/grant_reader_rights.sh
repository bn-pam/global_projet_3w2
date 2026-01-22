#!/bin/bash

# ====================================================
# SCRIPT D'ATTRIBUTION DES DROITS (RBAC) - PURVIEW
# Donner l'accès "Lecture" au Groupe entier
# ====================================================

# --- 1. CONFIGURATION ---
# Le nom du groupe que tu as utilisé dans le script précédent
GROUP_NAME="PURVIEW_GRP_CATMETEO_ANALYSTS_PBO"

# Le nom du compte Purview cible dans Azure
PURVIEW_ACCOUNT_NAME="pbo-purview2"

# Le nom du Resource Group Azure où se trouve le compte Purview
RESOURCE_GROUP="RG_PBONNEAU"

# Le rôle exact pour la lecture seule dans le catalogue
ROLE_NAME="Reader"

# ------------------------------------

echo "⚙️  Initialisation de la procédure d'attribution de rôle..."

# 2. Récupération de l'ID du Groupe (Object ID)
echo "🔍 Récupération de l'ID du groupe '$GROUP_NAME'..."
GROUP_ID=$(az ad group show --group "$GROUP_NAME" --query id -o tsv 2>/dev/null)

if [ -z "$GROUP_ID" ]; then
    echo "❌ Erreur : Le groupe '$GROUP_NAME' est introuvable."
    exit 1
fi
echo "   ✅ ID Groupe trouvé : $GROUP_ID"

# 3. Récupération du "Scope" (L'identifiant unique du compte Purview)
echo "🔍 Récupération de l'ID de la ressource Purview..."
PURVIEW_SCOPE=$(az purview account show --name "$PURVIEW_ACCOUNT_NAME" --resource-group "$RESOURCE_GROUP" --query id -o tsv 2>/dev/null)

if [ -z "$PURVIEW_SCOPE" ]; then
    echo "❌ Erreur : Compte Purview introuvable. Vérifie le nom et le Resource Group."
    exit 1
fi
echo "   ✅ Scope Purview identifié."

# 4. Attribution du Rôle (Le cœur du script)
echo "🛡️  Attribution du rôle '$ROLE_NAME' au groupe..."

# La commande magique qui lie le Groupe au Rôle sur la Ressource
az role assignment create \
    --assignee-object-id "$GROUP_ID" \
    --assignee-principal-type "Group" \
    --role "$ROLE_NAME" \
    --scope "$PURVIEW_SCOPE" \
    --output none

if [ $? -eq 0 ]; then
    echo "✅ SUCCÈS : Le groupe '$GROUP_NAME' a maintenant les droits de LECTURE sur Purview."
    echo "   👥 Tous les utilisateurs ajoutés à ce groupe hériteront de cet accès immédiatement."
else
    echo "⚠️  Attention : L'attribution a peut-être échoué (ou existe déjà)."
fi

