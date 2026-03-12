#!/bin/bash

# On récupère TOUTES les régions disponibles
echo "⏳ Récupération de la liste des régions (environ 5 sec)..."
regions=$(az account list-locations --query "[].name" -o tsv)

echo "🚀 Démarrage du scan mondial (Simplifié et Robuste)..."
echo "---------------------------------------------------"

# On définit les cibles sous format "Famille|Machine" pour éviter les erreurs de syntaxe
targets=(
    "Standard DSv3 Family|Standard_DS3_v2"
    "Standard DSv2 Family|Standard_DS3_v2"
    "Standard Dsv4 Family|Standard_D4ds_v4"
    "Standard FSv2 Family|Standard_F4s_v2"
)

found=0

for region in $regions; do
    # Pour ne pas spammer l'écran, on affiche un point par région scannée
    echo -n "."

    for target in "${targets[@]}"; do
        # On sépare le nom de la famille et le nom de la machine
        family="${target%%|*}"
        machine="${target##*|}"

        # Commande simplifiée pour éviter les erreurs de parsing
        # On force la récupération de la limite
        limit=$(az vm list-usage --location "$region" --query "[?localName=='$family'].limit" -o tsv 2>/dev/null)

        # Si le résultat est vide, on le force à 0
        if [[ -z "$limit" ]]; then limit=0; fi

        # Vérification numérique stricte
        if [[ "$limit" =~ ^[0-9]+$ ]] && (( limit >= 4 )); then
            echo ""
            echo ""
            echo "✅ VICTOIRE ! Région : $region"
            echo "   -> Quota dispo : $limit vCPUs ($family)"
            echo "   -> Créez votre Databricks ici : $region"
            echo "   -> Type de nœud à choisir : $machine"
            echo "---------------------------------------------------"
            found=1
        fi
    done
done

echo ""
echo "Fin du scan."

if (( found == 0 )); then
    echo "❌ RÉSULTAT : Absolument aucun quota trouvé (0 partout)."
    echo "   Votre abonnement est bloqué. Il faut passer en Pay-As-You-Go."
fi