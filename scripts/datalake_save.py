import logging
import os
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.storage.blob import BlobServiceClient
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
    sas_url = get_secret_from_keyvault()

    if distant_file_path is None:
        distant_file_path = os.path.basename(local_file_path)

    blob_name = distant_file_path

    try:
        # 1. On récupère la clé secrète via le Key Vault (Sécurisé)
        #connection_string = get_secret_from_keyvault()

        # Création du client BlobService avec la SAS URL
        blob_service_client = BlobServiceClient(account_url=sas_url)
        # 2. On se connecte au Blob Storage avec cette clé
        #blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        container_client = blob_service_client.get_container_client(container_name)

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