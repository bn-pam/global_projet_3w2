#!/bin/bash

# ====================================================
# SCRIPT DE GOUVERNANCE AUTOMATISÉE - PROJET CATMETEO
# Objectif : Provisionner les accès Purview via Azure AD
# ====================================================

# CONFIGURATION
CSV_FILE="./users.csv"
GROUP_NAME="PURVIEW_GRP_CATMETEO_ANALYSTS_PBO"

# 1. Vérification du groupe cible
echo "🔍 Recherche du groupe de sécurité : $GROUP_NAME..."
GROUP_ID=$(az ad group show --group "$GROUP_NAME" --query id -o tsv 2>/dev/null)

if [ -z "$GROUP_ID" ]; then
    echo "❌ Erreur : Le groupe '$GROUP_NAME' n'existe pas."
    exit 1
else
    echo "✅ Groupe trouvé. ID : $GROUP_ID"
fi

# 2. Lecture du CSV et Ajout des membres
echo "🔄 Début du traitement des utilisateurs..."

# 'sed 1d' permet de sauter la première ligne (l'en-tête UserEmail)
sed 1d "$CSV_FILE" | while IFS=, read -r user_email
do
    # Nettoyage des caractères invisibles (retour chariot Windows \r) au cas où
    user_email=$(echo "$user_email" | tr -d '\r')

    if [ -n "$user_email" ]; then
        # Récupération de l'ID technique de l'utilisateur (Object ID)
        USER_ID=$(az ad user show --id "$user_email" --query id -o tsv 2>/dev/null)

        if [ -n "$USER_ID" ]; then
            # Ajout au groupe
            az ad group member add --group "$GROUP_ID" --member-id "$USER_ID"
            if [ $? -eq 0 ]; then
                echo "   ✅ Ajouté : $user_email"
            else
                echo "   ⚠️  Échec lors de l'ajout de $user_email"
            fi
        else
            echo "   ❌ Introuvable dans Azure AD : $user_email"
        fi
    fi
done

echo "🚀 Gouvernance appliquée avec succès."