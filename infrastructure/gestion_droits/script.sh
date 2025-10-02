#!/bin/bash

# ==================================================
# Script modularisé pour assigner des ACLs ADLS Gen2
# Utilise un fichier .env pour la configuration
# ==================================================

# --- Chargement des variables depuis .env ---
ENV_FILE=".env"
if [ -f "$ENV_FILE" ]; then
    echo "Chargement des variables depuis $ENV_FILE..."
    # Charge les variables dans l'environnement SANS utiliser 'export' dans le fichier .env
    # Gère les commentaires et les lignes vides
    set -o allexport
    source $ENV_FILE
    set +o allexport
else
    echo "ERREUR: Fichier de configuration $ENV_FILE non trouvé."
    exit 1
fi

# --- Vérification des variables essentielles ---
required_vars=("STORAGE_ACCOUNT_NAME" "FILESYSTEM_NAME" "PRINCIPAL_IDENTIFIER" "PRINCIPAL_TYPE" "ROOT_ACCESS_PERMS" "BRONZE_ACCESS_PERMS" "SILVER_ACCESS_PERMS")
missing_var=0
for var in "${required_vars[@]}"; do
    # Utilisation indirecte pour vérifier si la variable est définie
    if [ -z "${!var+x}" ]; then
        echo "ERREUR: Variable '$var' non définie ou vide dans $ENV_FILE."
        missing_var=1
    fi
done
if [ $missing_var -eq 1 ]; then
    exit 1
fi

# --- Fonction pour récupérer l'Object ID ---
# Prend en argument l'identifiant (email, nom groupe, AppID SP) et le type
get_principal_oid() {
    local principalIdentifier=$1
    local principalType=$2
    local objectId_cmd_output
    local az_cmd_exit_code

    # Afficher les messages informatifs sur stderr (sortie d'erreur)
    echo "Récupération de l'Object ID pour $principalIdentifier (Type: $principalType)..." >&2

    case "$principalType" in
        user)
            objectId_cmd_output=$(az ad user show --id "$principalIdentifier" --query id --output tsv 2>/dev/null) # Redirige l'erreur de az vers null
            az_cmd_exit_code=$?
            ;;
        group)
            objectId_cmd_output=$(az ad group show --group "$principalIdentifier" --query id --output tsv 2>/dev/null)
            az_cmd_exit_code=$?
            ;;
        servicePrincipal)
            objectId_cmd_output=$(az ad sp show --id "$principalIdentifier" --query id --output tsv 2>/dev/null)
            az_cmd_exit_code=$?
            ;;
        *)
            echo "ERREUR: Type de principal '$principalType' non supporté." >&2
            return 1
            ;;
    esac

    if [[ $az_cmd_exit_code -ne 0 ]] || [[ -z "$objectId_cmd_output" ]]; then
        echo "ERREUR : Impossible de trouver l'Object ID pour $principalIdentifier (Type: $principalType). L'identifiant est-il correct et valide dans ce tenant Azure AD ?" >&2
        return 1
    fi

    # Afficher UNIQUEMENT l'Object ID sur stdout (sortie standard)
    echo "$objectId_cmd_output"
    return 0
}

# --- Fonction pour appliquer/modifier une ACL sur un chemin ---
# Usage: apply_acl <ObjectID> <Chemin> <PermissionsAcces> <PermissionsDefaut>
apply_acl() {
    local principalId=$1
    local targetPath=$2
    local accessPerms=$3
    local defaultPerms=$4 # Peut être vide pour ne pas définir de défaut

    local aclString="user:$principalId:$accessPerms"
    local logMessage="ACL Accès '$accessPerms'"

    # Ajoute les permissions par défaut si elles sont fournies
    if [[ -n "$defaultPerms" && "$defaultPerms" != "\"\"" && "$defaultPerms" != "''" ]]; then
        aclString+=",default:user:$principalId:$defaultPerms"
        logMessage+=" et Défaut '$defaultPerms'"
    else
         logMessage+=". Pas de défaut appliqué."
    fi

    echo "Application $logMessage sur chemin '$targetPath'..."

    az storage fs access set --acl "$aclString" -p "$targetPath" -f "$FILESYSTEM_NAME" --account-name "$STORAGE_ACCOUNT_NAME" --auth-mode login

    if [ $? -ne 0 ]; then
        echo "ERREUR lors de l'application de l'ACL sur '$targetPath'."
        return 1 # Code d'erreur
    else
        echo "Permissions appliquées avec succès sur '$targetPath'."
        return 0 # Succès
    fi
}

# --- Script Principal ---

echo "-----------------------------------------------------"
echo "Début de l'assignation des ACLs pour : $PRINCIPAL_IDENTIFIER"
echo "Compte Stockage : $STORAGE_ACCOUNT_NAME | Filesystem: $FILESYSTEM_NAME"
echo "-----------------------------------------------------"

# 1. Obtenir l'OID du principal cible
targetObjectId=$(get_principal_oid "$PRINCIPAL_IDENTIFIER" "$PRINCIPAL_TYPE")
if [ $? -ne 0 ]; then exit 1; fi # Arrête si l'OID n'est pas trouvé
echo "Utilisation de l'Object ID : $targetObjectId"

# 2. Appliquer les permissions définies dans .env
echo ""
apply_acl "$targetObjectId" "/" "$ROOT_ACCESS_PERMS" "$ROOT_DEFAULT_PERMS" || exit 1 # Execute sur Racine

echo ""
apply_acl "$targetObjectId" "bronze" "$BRONZE_ACCESS_PERMS" "$BRONZE_DEFAULT_PERMS" || exit 1 # Permissions Bronze

echo ""
apply_acl "$targetObjectId" "silver" "$SILVER_ACCESS_PERMS" "$SILVER_DEFAULT_PERMS" || exit 1 # Permissions Silver

# Ajoutez ici d'autres appels à apply_acl si vous avez défini plus de chemins/perms dans .env
# Exemple:
# if [ -n "$GOLD_ACCESS_PERMS" ]; then
#    echo ""
#    apply_acl "$targetObjectId" "gold" "$GOLD_ACCESS_PERMS" "$GOLD_DEFAULT_PERMS" || exit 1
# fi

echo "-----------------------------------------------------"
echo "Script terminé avec succès."
echo "Vérifiez les ACLs via le Portail Azure, Storage Explorer ou Azure CLI."
echo "-----------------------------------------------------"

exit 0