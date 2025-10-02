import requests
from bs4 import BeautifulSoup
import os
import re
import csv
import logging
from dotenv import load_dotenv
from urllib.parse import urljoin

# Chargement des variables d'environnement
load_dotenv()

# Configuration du logging
LOG_FILE = os.getenv("LOG_FILE", "bis_app_v1.log")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

## à remplacer par logging configuration pour Airflow ensuite :
# logger = logging.getLogger("airflow.task")

logging.basicConfig(
    filename=LOG_FILE,
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)

# Paramètres de téléchargement
URL = os.getenv("URL")
PATTERN = os.getenv("PATTERN")
DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "../downloaded_files")
HISTORY_FILE = os.getenv("HISTORY_FILE", "downloaded_files.csv")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1024))

# Création du dossier de téléchargement s'il n'existe pas
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def read_downloaded_files():
    """Lit les fichiers déjà traités et historisés dans un fichier CSV."""
    if not os.path.exists(HISTORY_FILE):
        return set()

    with open(HISTORY_FILE, mode="r", encoding="utf-8") as file:
        reader = csv.reader(file)
        return {row[0] for row in reader}  # Retourne un ensemble des URLs téléchargées


def add_to_downloaded_files(url, file_name):
    """Ajoute une URL et son nom de fichier à l'historique des téléchargements."""
    with open(HISTORY_FILE, mode="a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([url, file_name])
    logger.info(f"Ajouté à l'historique : {file_name} ({url})")


def download_file(url, file_name):
    """Télécharge un fichier et l'enregistre localement avec gestion des erreurs."""
    file_path = os.path.join(DOWNLOAD_DIR, file_name)

    if os.path.exists(file_path):
        logger.warning(f"⚠️  Déjà présent localement : {file_name}")
        return

    try:
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()
        with open(file_path, "wb") as file:
            for chunk in response.iter_content(CHUNK_SIZE):
                file.write(chunk)
        logger.info(f"✅ Téléchargé : {file_name}")
        add_to_downloaded_files(url, file_name)  # Ajout à l'historique après succès
    except requests.RequestException as e:
        logger.error(f"❌ Erreur lors du téléchargement de {url} : {e}")


def extract_data():
    """Scrape la page, télécharge les nouveaux fichiers et met à jour l'historique."""
    downloaded_files = read_downloaded_files()

    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"❌ Erreur lors de l'accès à la page {URL} : {e}")
        return

    soup = BeautifulSoup(response.text, "html.parser")

    for link in soup.find_all("a", href=True):
        file_url = link["href"]

        if re.search(PATTERN, file_url):
            full_url = urljoin(URL, file_url)
            file_name = os.path.basename(file_url)

            if full_url in downloaded_files:
                logger.info(f"🔄 Déjà téléchargé : {file_name}")
            else:
                download_file(full_url, file_name)


if __name__ == "__main__":
    logger.info("🚀 Début de l'extraction des fichiers...")
    extract_data()
    logger.info("✅ Extraction terminée.")
