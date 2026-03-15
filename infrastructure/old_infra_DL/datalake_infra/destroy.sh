#!/bin/bash

# destroy_all.sh (Version corrigée des erreurs de quotes)
# Script pour détruire l'infrastructure Terraform gérée en plusieurs étapes.

# Arrêter le script immédiatement si une commande échoue
set -e
# Traiter les variables non définies comme des erreurs
set -u
# Assurer que les erreurs dans les pipelines (ex: | jq) sont détectées
set -o pipefail

# --- Configuration (A AJUSTER SELON VOTRE PROJET) ---

# Répertoires des configurations Terraform (chemins relatifs à l'emplacement de ce script)
BOOTSTRAP_DIR="dl_backend_bootstrap"
STEP1_DIR="dl_infra_part1"
STEP2_DIR="dl_infra_part2"
STEP3_DIR="dl_infra_part3"

# Clés pour les fichiers d'état dans le backend distant (doivent correspondre à votre configuration)
STEP1_STATE_KEY="step1_infra.tfstate"
STEP2_STATE_KEY="step2_dirs.tfstate"
STEP3_STATE_KEY="step3_acls.tfstate"

# Nom du fichier tfvars dans chaque répertoire (utilisé s'il existe)
TFVARS_FILENAME="terraform.tfvars"

TF_BACKEND_RESOURCE_GROUP_NAME="RG_PBO_TFBE"
TF_BACKEND_STORAGE_ACCOUNT_NAME="tfbackendpbo"
TF_BACKEND_CONTAINER_NAME="tfbackendcontainerpbo"


# --- Fonctions Utilitaires ---
log() {
  # Utilisation de la date actuelle
  echo "$(date +'%Y-%m-%d %H:%M:%S') - INFO - $1"
}

error() {
  echo ""
  # Utilisation de la date actuelle
  echo -e "\033[0;31m$(date +'%Y-%m-%d %H:%M:%S') - ERROR - $1\033[0m" >&2
  exit 1
}

# --- Fonction Principale de Destruction ---
destroy_infrastructure() {
    log "COMMANDE DE DESTRUCTION DE L'INFRASTRUCTURE DEMANDEE"
    echo ""
    echo -e "\033[0;31mATTENTION : Cette action va tenter de détruire TOUTES les ressources Terraform\033[0m"
    echo "gérées par les configurations dans les répertoires suivants (dans cet ordre de destruction) :"
    echo "Ordre :"
    echo "1. ${STEP3_DIR}"
    echo "2. ${STEP2_DIR}"
    echo "3. ${STEP1_DIR}"
    echo "4. ${BOOTSTRAP_DIR} (ceci inclut le compte de stockage contenant les fichiers d'état Terraform)"
    echo ""

    local confirmation
    read -r -p "Êtes-vous absolument certain de vouloir continuer ? Tapez 'oui' pour confirmer : " confirmation

    # Utilise 'tr' pour compatibilité avec anciennes versions de Bash
    if [[ "$(echo "$confirmation" | tr '[:upper:]' '[:lower:]')" != "oui" ]]; then
        log "Destruction annulée par l'utilisateur."
        return 1
    fi

    echo ""
    log "Confirmation reçue. Début de la destruction..."
    echo ""

    # Vérification que les variables d'environnement du backend sont bien présentes
    # Si une variable manque, le script s'arrêtera ici avec le message indiqué.

    : "${TF_BACKEND_RESOURCE_GROUP_NAME:?Variable denvironnement TF_BACKEND_RESOURCE_GROUP_NAME non définie. Utilisez export TF_BACKEND_RESOURCE_GROUP_NAME=...}"
    : "${TF_BACKEND_STORAGE_ACCOUNT_NAME:?Variable denvironnement TF_BACKEND_STORAGE_ACCOUNT_NAME non définie. Utilisez export TF_BACKEND_STORAGE_ACCOUNT_NAME=...}"
    : "${TF_BACKEND_CONTAINER_NAME:?Variable denvironnement TF_BACKEND_CONTAINER_NAME non définie. Utilisez export TF_BACKEND_CONTAINER_NAME=...}"
    log "Variables d'environnement pour le backend vérifiées." # CORRECTION: Syntaxe log standard

    # --- Détruire l'étape 3 ---
    log "--- Destruction de l'Étape 3 (depuis ${STEP3_DIR}) ---"
    if [ -d "$STEP3_DIR" ]; then # vérifie que le répertoire existe
        (
            cd "$STEP3_DIR" || error "Impossible d'accéder à ${STEP3_DIR}"
            log "Initialisation Terraform pour destruction Étape 3..." # chargement des variables d'environnement du backend
            terraform init -input=false \
                -backend-config="resource_group_name=${TF_BACKEND_RESOURCE_GROUP_NAME}" \
                -backend-config="storage_account_name=${TF_BACKEND_STORAGE_ACCOUNT_NAME}" \
                -backend-config="container_name=${TF_BACKEND_CONTAINER_NAME}" \
                -backend-config="key=${STEP3_STATE_KEY}" \
                -reconfigure

            destroy_args_s3=(-auto-approve)
            if [ -f "${TFVARS_FILENAME}" ]; then
                log "Utilisation du fichier de variables ${TFVARS_FILENAME} pour la destruction de l'Étape 3."
                destroy_args_s3+=("-var-file=${TFVARS_FILENAME}")
            fi

            log "Destruction Étape 3 avec args: ${destroy_args_s3[*]}"
            terraform destroy "${destroy_args_s3[@]}"
            log "Étape 3 détruite avec succès."
        )
        echo ""
    else
        log "Répertoire ${STEP3_DIR} non trouvé. Étape 3 ignorée."
    fi

    # --- Détruire l'Étape 2 ---
    log "--- Destruction de l'Étape 2 (depuis ${STEP2_DIR}) ---"
    if [ -d "$STEP2_DIR" ]; then
        ( # Exécuter dans un sous-shell
            cd "$STEP2_DIR" || error "Impossible d'accéder à ${STEP2_DIR}"
            log "Initialisation de Terraform pour la destruction de l'Étape 2..."
            # Utilise directement les variables d'environnement pour -backend-config
            terraform init -input=false \
                -backend-config="resource_group_name=${TF_BACKEND_RESOURCE_GROUP_NAME}" \
                -backend-config="storage_account_name=${TF_BACKEND_STORAGE_ACCOUNT_NAME}" \
                -backend-config="container_name=${TF_BACKEND_CONTAINER_NAME}" \
                -backend-config="key=${STEP2_STATE_KEY}" \
                -reconfigure

            destroy_args=(-auto-approve)
            if [ -f "${TFVARS_FILENAME}" ]; then
                 log "Utilisation du fichier de variables ${TFVARS_FILENAME} pour la destruction de l'Étape 2."
                 destroy_args+=("-var-file=${TFVARS_FILENAME}")
            fi
            log "Lancement de terraform destroy pour l'Étape 2 avec args: ${destroy_args[*]}"
            if terraform destroy "${destroy_args[@]}"; then
                log "Étape 2 détruite avec succès."
            else
                error "ERREUR lors de la destruction de l'Étape 2."
            fi
        )
        echo ""
    else
        log "Répertoire ${STEP2_DIR} non trouvé. Ignoré."
    fi

    # --- Détruire l'Étape 1 ---
    log "--- Destruction de l'Étape 1 (depuis ${STEP1_DIR}) ---"
    if [ -d "$STEP1_DIR" ]; then
        ( # Sous-shell
            cd "$STEP1_DIR" || error "Impossible d'accéder à ${STEP1_DIR}"
            log "Initialisation de Terraform pour la destruction de l'Étape 1..."
            # Utilise directement les variables d'environnement pour -backend-config
            terraform init -input=false \
                -backend-config="resource_group_name=${TF_BACKEND_RESOURCE_GROUP_NAME}" \
                -backend-config="storage_account_name=${TF_BACKEND_STORAGE_ACCOUNT_NAME}" \
                -backend-config="container_name=${TF_BACKEND_CONTAINER_NAME}" \
                -backend-config="key=${STEP1_STATE_KEY}" \
                -reconfigure

            destroy_args_s1=(-auto-approve)
            if [ -f "${TFVARS_FILENAME}" ]; then
                 log "Utilisation du fichier de variables ${TFVARS_FILENAME} pour la destruction de l'Étape 1."
                 destroy_args_s1+=("-var-file=${TFVARS_FILENAME}")
            fi
            log "Lancement de terraform destroy pour l'Étape 1 avec args: ${destroy_args_s1[*]}"
            if terraform destroy "${destroy_args_s1[@]}"; then
                log "Étape 1 détruite avec succès."
            else
                error "ERREUR lors de la destruction de l'Étape 1."
            fi
        )
        echo ""
    else
        log "Répertoire ${STEP1_DIR} non trouvé. Ignoré."
    fi

    # --- Détruire les ressources du Backend (Étape Bootstrap) ---
    log "--- Destruction des ressources du Backend (depuis ${BOOTSTRAP_DIR}) ---"
    if [ -d "$BOOTSTRAP_DIR" ]; then
        ( # Sous-shell
            cd "$BOOTSTRAP_DIR" || error "Impossible d'accéder à ${BOOTSTRAP_DIR}"
            log "Initialisation de Terraform pour la destruction du Backend (état local)..."
            terraform init -input=false -reconfigure

            destroy_args_bs=(-auto-approve)
            if [ -f "${TFVARS_FILENAME}" ]; then
                 log "Utilisation du fichier de variables ${TFVARS_FILENAME} pour la destruction du Bootstrap."
                 destroy_args_bs+=("-var-file=${TFVARS_FILENAME}")
            fi
            log "Lancement de terraform destroy pour les ressources du Backend avec args: ${destroy_args_bs[*]}"
            if terraform destroy "${destroy_args_bs[@]}"; then
                log "Ressources du Backend détruites avec succès."
            else
                error "ERREUR lors de la destruction des ressources du Backend."
            fi
        )
        echo ""
    else
        log "Répertoire ${BOOTSTRAP_DIR} non trouvé. Ignoré."
    fi

    # CORRECTION: Apostrophe correcte
    log "FIN DE LA DESTRUCTION DE L'INFRASTRUCTURE"
    echo "########################################################################"
    return 0 # Indique le succès global si on arrive ici
}


# --- Exécution Principale du Script ---
log "Lancement du script de destruction..."

# Vérifier si l'utilisateur est connecté à Azure
if ! az account show > /dev/null 2>&1; then
    error "Non connecté à Azure. Exécutez 'az login' avant de lancer ce script."
fi

# Appeler la fonction de destruction et gérer son code de retour
if destroy_infrastructure; then
    log "Script de destruction terminé avec succès."
    exit 0
else
    log "Le processus de destruction a été annulé ou a rencontré une erreur (gérée par 'set -e' ou 'error()')."
    exit 1
fi