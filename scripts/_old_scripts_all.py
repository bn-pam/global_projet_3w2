from script_bdd_cat_lrm.main import main as run_get_cat
from meteo_get.main import main as run_meteo
from scrapmag_todb.scraper.main import main_magasins as run_scraping_magasins
from scrapmag_todb.scraper.main import main_maglist as run_scraping_maglist
from get_insee_contours.main import main as run_insee
from datalake_save_old import save_to_datalake  # fonction de sauvegarde sur le Data Lake
import os
import logging
from dotenv import load_dotenv  # Importer la fonction pour charger les variables d'environnement depuis le fichier .env

# Configurer le logging pour afficher les messages d'information, avec l'heure
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_directory(directory="data"):
    """
    Crée un répertoire pour stocker les données récupérées, s'il n'existe pas déjà.
    """
    try:
        os.makedirs(directory, exist_ok=True)  # Crée le répertoire, sans erreur s'il existe déjà
        logging.info(f"Répertoire créé ou déjà existant : {directory}")
    except Exception as e:
        logging.error(f"❌ Erreur lors de la création du répertoire {directory} : {e}")
    return directory

def clean_local_repo(directory):
    """
    Nettoie le répertoire local 'data' en supprimant tous les fichiers qu'il contient.
    """
    logging.info(f"Début du nettoyage du répertoire : {directory}")
    try:
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)  # Supprimer le fichier
                logging.info(f"Fichier supprimé : {file_path}")
        logging.info(f"✅ Répertoire {directory} nettoyé avec succès.")
        if not os.listdir(directory): # Vérifie si le répertoire est vide après suppression des fichiers
            os.rmdir(directory) # Supprime le répertoire s'il est vide
            logging.info(f"✅ Répertoire vide supprimé : {directory}")
    except Exception as e:
        logging.error(f"❌ Erreur lors du nettoyage du répertoire {directory} : {e}")


def process_data_source(source_name, run_function, local_key, distant_key):
    """
    Fonction générique qui exécute une collecte, puis en sauvegarde le résultat.
    """
    logging.info(f"- Démarrage du traitement pour la source : {source_name} -")

    try:
        # Collecte des données localement
        dict_filepaths = run_function() # Exécute la fonction de collecte et récupère les chemins des fichiers sous forme de dictionnaire
        local_path = dict_filepaths[local_key] # Chemin local du fichier collecté, récupéré depuis le dictionnaire
        distant_path = dict_filepaths[distant_key] # Chemin distant du fichier sur le Data Lake, idem
        logging.info(f"Fichier local créé : {local_path}")

        # Import des données sur le Data Lake
        save_to_datalake(local_path, distant_path)
        logging.info(f"✅ Fichier sauvegardé sur le Data Lake : {distant_path}")

    except Exception as e:
        # Si une étape échoue, on enregistre l'erreur et on s'arrête pour cette source.
        logging.error(f"❌ Échec lors du traitement de {source_name} : {e}")

def main():
    logging.info("Démarrage de l'exécution des scripts de collecte de données")

    process_data_source("INSEE", run_insee, 'local_file_path_insee', 'distant_file_path_insee')
    process_data_source("Catégories", run_get_cat, 'local_file_path_category', 'distant_file_path_category')
    process_data_source("Météo", run_meteo, 'local_file_path_meteo', 'distant_file_path_meteo')
    process_data_source("Liste Magasins", run_scraping_maglist, 'local_file_path_maglist', 'distant_file_path_maglist')
    process_data_source("Détails Magasins", run_scraping_magasins, 'local_file_path_magasins','distant_file_path_magasins')

    logging.info("✅ Exécution des scripts de collecte de données terminée, consultez le fichier de log pour obtenir plus de détails.")


if __name__ == "__main__":
    load_dotenv()  # Charge les variables d'environnement depuis le fichier .env
    local_data_directory = os.getenv('LOCAL_DATA_DIRECTORY', 'data')  # Utilise 'data' par défaut
    create_directory(local_data_directory)
    main()
    clean_local_repo(local_data_directory)