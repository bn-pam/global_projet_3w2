import logging
import os
from google.cloud import storage
from script_deces import file_name

GOOGLE_CLOUD_BUCKET = os.getenv('GOOGLE_CLOUD_BUCKET')
GOOGLE_CLOUD_BUCKET_PATH = os.getenv('GOOGLE_CLOUD_BUCKET_PATH')
SOURCE_FILE_NAME = file_name
####### voir comment accéder directement au téléchargement du fichier plutot que de passer par le dossier local

def upload_file_on_bucket():
    """Upload a file to a Google Cloud Storage bucket."""

    # Initialize a client
    storage_client = storage.Client()

    # Get the bucket
    bucket = storage_client.bucket(GOOGLE_CLOUD_BUCKET)

    # Create a blob object
    blob = bucket.blob(SOURCE_FILE_NAME)

    # Upload the file
    blob.upload_from_filename(SOURCE_FILE_NAME)

    logging.info(f"File {SOURCE_FILE_NAME} uploaded to {GOOGLE_CLOUD_BUCKET}.")


