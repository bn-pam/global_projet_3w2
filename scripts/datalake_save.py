import logging
import os
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.storage.blob import BlobServiceClient
from azure.storage.blob import ContainerClient
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def get_secret_from_keyvault():
    """Récupère la connection string depuis Azure Key Vault"""
    key_vault_url = os.getenv("KEY_VAULT_URL")
    secret_name = os.getenv("SECRET_NAME")

    if not key_vault_url or not secret_name:
        raise ValueError("❌ Configuration Key Vault manquante dans le .env")

    print(f"🔐 Connexion au Key Vault : {key_vault_url}...")

    # On utilise mon identité locale (az login) pour ouvrir le coffre
    credential = DefaultAzureCredential()
    client = SecretClient(vault_url=key_vault_url, credential=credential)

    # Récupération du secret
    secret = client.get_secret(secret_name)
    return secret.value


def save_to_datalake(local_file_path, distant_file_path=None):
    container_name = os.getenv("CONTAINER_NAME")
    dist_dir = os.getenv("DIST_DATA_DIRECTORY", "raw")  # Répertoire dans le Data Lake, par défaut vide
    sas_url = get_secret_from_keyvault()

    if distant_file_path is None:
        distant_file_path = os.path.basename(local_file_path)

    # Si le chemin "distant" commence par le nom du container, on l'enlève.
    # Cela évite l'effet "pboastroconteneur/pboastroconteneur/..."
    if container_name and distant_file_path.startswith(f"{container_name}/"):
        distant_file_path = distant_file_path.replace(f"{container_name}/", "", 1)

    blob_name = distant_file_path.replace("data/", f"{dist_dir}/", 1) # On remplace le préfixe local par le préfixe distant)

    try:
        # 1. On récupère la clé secrète via le Key Vault (Sécurisé)
        #connection_string = get_secret_from_keyvault()

        # Création du client BlobService avec la SAS URL
        ##blob_service_client = BlobServiceClient(account_url=sas_url)
        # 2. On se connecte au Blob Storage avec cette clé
        #blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        ##container_client = blob_service_client.get_container_client(container_name)
        container_client = ContainerClient.from_container_url(sas_url)
        # 3. Création / Upload
        try:
            if not container_client.exists():
                container_client.create_container()
        except Exception:
            pass

        print(f"Envoi de {local_file_path} vers Azure...")
        with open(local_file_path, "rb") as data:
            container_client.upload_blob(name=blob_name, data=data, overwrite=True)

        logger.info(f"✅ Succès : {blob_name} uploadé via Key Vault.")

    except Exception as e:
        logger.error(f"❌ Erreur : {e}")
        raise e