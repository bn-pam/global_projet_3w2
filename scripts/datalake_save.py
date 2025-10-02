import logging
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential # Pour l'authentification avec Azure AD
import os

# Configurer le logger pour ce module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def save_to_datalake(local_file_path, distant_file_path=None):

    storage_account = os.getenv("STORAGE_ACCOUNT")
    container_name = os.getenv("CONTAINER_NAME")

    blob_name = distant_file_path  # Nom du chemin complet dans le conteneur Azure Data Lake

    try:
        # Créer un client de service Blob
        blob_service_client = BlobServiceClient(credential=DefaultAzureCredential(), account_url=f"https://{storage_account}.blob.core.windows.net")

        # Obtenir le client du conteneur
        container_client = blob_service_client.get_container_client(container_name) # obtient le client du conteneur
        try:
            container_client.create_container() # Crée le conteneur s'il n'existe pas
            print(f"Conteneur '{container_name}' créé.")
        except:
            print(f"Le conteneur '{container_name}' existe déjà.")

        # Ouvrir le fichier local et le télécharger dans le conteneur
        with open(local_file_path, "rb") as data:
            container_client.upload_blob(name=blob_name, data=data, overwrite=True) # uploader le fichier dans le conteneur défini ci dessus

        logger.info(f"Fichier {local_file_path} enregistré dans le conteneur {container_name} sous le nom {blob_name}.")

    except Exception as e:
        logger.error(f"Erreur lors de l'enregistrement du fichier {local_file_path} dans Azure Data Lake : {e}")
        raise