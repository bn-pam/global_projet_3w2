#!/bin/bash

# ====================================================
# GOUVERNANCE C21 : ACCÈS SILVER (CORRIGÉ)
# ====================================================

# --- TES VARIABLES ---
PURVIEW_ACCOUNT="pbo-purview2"
COLLECTION_NAME="silver"
GROUP_OBJECT_ID="2c6fae84-aa29-43cf-a02e-4b543fcbf2ef" # Ton groupe Analysts
# ---------------------

# 1. Génération d'un ID unique (UUID) pour l'attribution
# Sur Mac/Linux, uuidgen est standard.
ASSIGNMENT_NAME=$(uuidgen)
echo "🔑 ID d'attribution généré : $ASSIGNMENT_NAME"

# 2. Création du fichier JSON temporaire
# On passe par un fichier pour éviter les erreurs de guillemets dans le terminal
cat <<EOF > body.json
{
  "roleId": "7ff99913-27c1-4b1b-81af-236b2801e0c5",
  "principalId": "$GROUP_OBJECT_ID",
  "principalType": "Group"
}
EOF

echo "📝 Fichier JSON de configuration créé."

# 3. Construction de l'URL (LA VRAIE, CELLE DE PYTHON)
# Note : Pas de /account ni de /catalog ici.
URL="https://${PURVIEW_ACCOUNT}.purview.azure.com/collections/${COLLECTION_NAME}/roleAssignments/${ASSIGNMENT_NAME}?api-version=2019-11-01-preview"

echo "📡 Envoi de la requête PUT..."
echo "   Cible : $URL"

# 4. Exécution de la commande
az rest --method put \
  --url "$URL" \
  --resource "https://purview.azure.net" \
  --body @body.json

# 5. Vérification du résultat
if [ $? -eq 0 ]; then
    echo ""
    echo "✅✅ SUCCÈS TOTAL !"
    echo "   Le groupe '$GROUP_OBJECT_ID' a maintenant accès en LECTURE à la collection '$COLLECTION_NAME'."
else
    echo ""
    echo "❌ Échec. Vérifie le message d'erreur ci-dessus."
fi

# Nettoyage
rm body.json