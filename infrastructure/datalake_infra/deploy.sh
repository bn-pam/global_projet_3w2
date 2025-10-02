#!/bin/bash

# Arrêter le script immédiatement si une commande échoue
set -e
# Traiter les variables non définies comme des erreurs
set -u
# Assurer que les erreurs dans les pipelines (ex: | jq) sont détectées
set -o pipefail

# --- Configuration (A AJUSTER) ---

# Répertoires des configurations Terraform
BOOTSTRAP_DIR="dl_backend_bootstrap"
STEP1_DIR="dl_infra_part1"
STEP2_DIR="dl_infra_part2"

# Clés pour les fichiers d'état dans le backend distant
# Note: L'état Bootstrap est LOCAL, il n'a pas de clé distante.
STEP1_STATE_KEY="step1_infra.tfstate"
STEP2_STATE_KEY="step2_dirs.tfstate" # Ajustez si besoin

# Fichiers de variables (si vous en utilisez)
# Adaptez si vous passez des variables différemment
BOOTSTRAP_TFVARS="terraform.tfvars" # Chemin relatif depuis BOOTSTRAP_DIR
STEP1_TFVARS="terraform.tfvars"     # Chemin relatif depuis STEP1_DIR
STEP2_TFVARS="terraform.tfvars"     # Chemin relatif depuis STEP2_DIR

# Option pour passer des variables supplémentaires via la ligne de commande
# EXTRA_TF_ARGS="-var='key=value'" # Laisser vide si non utilisé

# --- Fonctions Utilitaires ---

# Fonction pour afficher les messages de log
log() {
  echo "$(date +'%Y-%m-%d %H:%M:%S') - INFO - $1"
}

# Fonction pour afficher les messages d'erreur et quitter le script
error() {
  echo "$(date +'%Y-%m-%d %H:%M:%S') - ERROR - $1" >&2
  exit 1
}

# --- Étape 0: Bootstrap Backend ---
log "--- Démarrage Étape 0: Bootstrap Backend ---"
cd "$BOOTSTRAP_DIR" || error "Répertoire $BOOTSTRAP_DIR introuvable."

log "Initialisation Terraform pour Bootstrap..."
terraform init -input=false

log "Validation Terraform pour Bootstrap..."
terraform validate

log "Application Terraform pour Bootstrap..."
terraform apply -auto-approve -input=false # passer outre la validation interactive

log "Récupération des outputs du Backend..."
# Utilisation de jq pour parser le JSON - assurez-vous que jq est installé (apt install jq / brew install jq)
OUTPUTS_JSON=$(terraform output -json)
BACKEND_RG_NAME=$(echo "$OUTPUTS_JSON" | jq -r '.backend_resource_group_name.value')
BACKEND_SA_NAME=$(echo "$OUTPUTS_JSON" | jq -r '.backend_storage_account_name.value')
BACKEND_CONTAINER_NAME=$(echo "$OUTPUTS_JSON" | jq -r '.backend_storage_container_name.value')

# Vérification simple que les valeurs ont été récupérées
if [ -z "$BACKEND_RG_NAME" ] || [ -z "$BACKEND_SA_NAME" ] || [ -z "$BACKEND_CONTAINER_NAME" ]; then
  error "Impossible de récupérer les outputs du backend depuis l'étape Bootstrap."
fi

log "Outputs Backend: RG='$BACKEND_RG_NAME', SA='$BACKEND_SA_NAME', Container='$BACKEND_CONTAINER_NAME'"

output_filename_for_destroy="bootstrap_outputs.sh" # Nom simple du fichier

log "Sauvegarde des détails du backend dans ${PWD}/${output_filename_for_destroy} pour le script de destruction..."

cat << EOF > "${output_filename_for_destroy}"
#!/bin/bash
# Ce fichier est généré automatiquement par le script de déploiement (deploy.sh).
# Il contient les détails du backend Terraform pour être utilisé par le script de destruction.

export TF_BACKEND_RESOURCE_GROUP_NAME="${BACKEND_RG_NAME}"
export TF_BACKEND_STORAGE_ACCOUNT_NAME="${BACKEND_SA_NAME}"
export TF_BACKEND_CONTAINER_NAME="${BACKEND_CONTAINER_NAME}"
EOF

# chmod +x "${output_filename_for_destroy}" # Optionnel

log "Détails du backend exportés avec succès dans ${PWD}/${output_filename_for_destroy}."


cd .. # Retour à la racine
log "--- Fin Étape 0: Bootstrap Backend ---"

# --- Étape 1: Infrastructure Principale ---
log "--- Démarrage Étape 1: Infrastructure Principale ---"
cd "$STEP1_DIR" || error "Répertoire $STEP1_DIR introuvable."

log "Initialisation Terraform pour Étape 1 (Backend distant)..."
terraform init -input=false \
  -backend-config="resource_group_name=$BACKEND_RG_NAME" \
  -backend-config="storage_account_name=$BACKEND_SA_NAME" \
  -backend-config="container_name=$BACKEND_CONTAINER_NAME" \
  -backend-config="key=$STEP1_STATE_KEY"

log "Validation Terraform pour Étape 1..."
terraform validate

log "Application Terraform pour Étape 1..."
# Assurez-vous que step1/terraform.tfvars contient les variables nécessaires pour l'infra
# Ou passez-les via EXTRA_TF_ARGS si configuré
terraform apply -auto-approve -input=false -var-file="$STEP1_TFVARS" # ${EXTRA_TF_ARGS:-}

cd .. # Retour à la racine
log "--- Fin Étape 1: Infrastructure Principale ---"

# --- Étape 2: Dépendances & Permissions ---
log "--- Démarrage Étape 2: Dépendances & Permissions ---"
cd "$STEP2_DIR" || error "Répertoire $STEP2_DIR introuvable."

log "Initialisation Terraform pour Étape 2 (Backend distant)..."
# Note: L'étape 2 utilise le MÊME backend RG/SA/Container mais une CLÉ DIFFÉRENTE pour son propre état.
# La configuration pour lire l'état de l'étape 1 est dans le bloc `data "terraform_remote_state"`
# et doit être fournie via des variables Terraform normales (dans STEP2_TFVARS ou -var).
terraform init -input=false \
  -backend-config="resource_group_name=$BACKEND_RG_NAME" \
  -backend-config="storage_account_name=$BACKEND_SA_NAME" \
  -backend-config="container_name=$BACKEND_CONTAINER_NAME" \
  -backend-config="key=$STEP2_STATE_KEY"

log "Validation Terraform pour Étape 2..."
terraform validate

log "Application Terraform pour Étape 2..."
# Assurez-vous que step2/terraform.tfvars contient les variables nécessaires, y compris
# celles pour configurer le bloc `data "terraform_remote_state"` (qui pointent vers le backend de l'étape 1)
# Par exemple, step2.tfvars pourrait contenir :
# step1_backend_rg_name = "valeur_de_BACKEND_RG_NAME"
# step1_backend_storage_account_name = "valeur_de_BACKEND_SA_NAME"
# etc... (le script pourrait même générer ce fichier ou passer via -var)
terraform apply -auto-approve -input=false -var-file="$STEP2_TFVARS" # ${EXTRA_TF_ARGS:-}

cd .. # Retour à la racine
log "--- Fin Étape 2: Dépendances & Permissions ---"

log "--- Déploiement Terminé ---"
exit 0

# --- Étape 3: Gestion des Droits (ACLs) ---
STEP3_DIR="dl_infra_part3"
STEP3_STATE_KEY="step3_acls.tfstate"
STEP3_TFVARS="terraform.tfvars"

log "--- Démarrage Étape 3: Gestion des Droits ---"
cd "$STEP3_DIR" || error "Répertoire $STEP3_DIR introuvable."

log "Initialisation Terraform pour Étape 3 (Backend distant)..."
terraform init -input=false \
  -backend-config="resource_group_name=$BACKEND_RG_NAME" \
  -backend-config="storage_account_name=$BACKEND_SA_NAME" \
  -backend-config="container_name=$BACKEND_CONTAINER_NAME" \
  -backend-config="key=$STEP3_STATE_KEY"

log "Validation Terraform pour Étape 3..."
terraform validate

# === EXTRACTION dynamique depuis terraform.tfvars ===
log "Extraction du storage account et du container depuis $STEP3_TFVARS..."
STORAGE_ACCOUNT_NAME=$(grep '^storage_account_name' "$STEP3_TFVARS" | awk -F'=' '{gsub(/[" ]/, "", $2); print $2}')
CONTAINER_NAME=$(grep '^container_name' "$STEP3_TFVARS" | awk -F'=' '{gsub(/[" ]/, "", $2); print $2}')

if [ -z "$STORAGE_ACCOUNT_NAME" ] || [ -z "$CONTAINER_NAME" ]; then
  error "Impossible d'extraire storage_account_name ou container_name depuis $STEP3_TFVARS"
fi

# === Construction de l'ID et nom de ressource ===
RESOURCE_NAME="azurerm_storage_data_lake_gen2_path.datalake_root_acls"
RESOURCE_ID="https://${STORAGE_ACCOUNT_NAME}.dfs.core.windows.net/${CONTAINER_NAME}/"

log "Vérification de la présence de la ressource $RESOURCE_NAME dans le state..."
if ! terraform state show "$RESOURCE_NAME" > /dev/null 2>&1; then
  log "Ressource non présente dans le state. Import en cours avec ID: $RESOURCE_ID"
  terraform import "$RESOURCE_NAME" "$RESOURCE_ID"
else
  log "Ressource déjà présente dans le state. Aucun import nécessaire."
fi

log "Application Terraform pour Étape 3..."
terraform apply -auto-approve -input=false -var-file="$STEP3_TFVARS"

cd .. # Retour à la racine
log "--- Fin Étape 3: Gestion des Droits ---"
