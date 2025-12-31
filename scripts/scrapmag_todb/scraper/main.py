from .pipeline_mag import clean_json_data, assign_unique_ids_to_maglist, pipeline
from .config import url_maglist, json_maglist
from .config import repertoire, subrepertoire, csv_data_mag #imports spécifiques pour les chemins de fichiers et répertoires
from .mag_list import scrape_mag_list
from .mag_url_scrap import scrape_url_page, configure_driver, load_user_agents
#from datalake_save import save_to_datalake
import os
from dotenv import load_dotenv  # Importer la fonction pour charger les variables d'environnement depuis le fichier .env
from .mag_list import dateheurefinscraping
import json
import pandas as pd


def main_maglist(): # Fonction principale de l'application qui appelle les fonctions de scraping et de nettoyage pour créer un fichier csv avec les données des magasins
    load_dotenv() # forcer le chargement des variables d'environnement depuis le fichier .env
    driver = configure_driver() # Configurer le driver Selenium avec options dont un User-Agent aléatoire
    local_file_maglist = scrape_mag_list(driver, url=url_maglist) # Récupérer la liste complète des magasins
    driver.quit()  # Fermer le navigateur Selenium
    print(f"✅ Scraping de la liste des magasins terminé et sauvegardée localement : {local_file_maglist}")  # Afficher un message de succès
    local_file_path_maglist = local_file_maglist  # Chemin complet du fichier local
    filename_maglist = local_file_path_maglist.split("/")[-1]  # récupérer le nom du fichier à partir du chemin local
    distant_file_path_maglist = os.path.join(repertoire, subrepertoire, filename_maglist)  # structure du chemin distant dans le Data Lake

    return {
        "local_file_path_maglist": local_file_path_maglist,
        "distant_file_path_maglist": distant_file_path_maglist,
    }

def main_magasins():
    dateheurefinscraping(180) # Afficher la date et l'heure de fin du scraping estimés env 3h
    load_dotenv() # forcer le chargement des variables d'environnement depuis le fichier .env
    scrape_url_page() # Récupérer les adresses des magasins grâce à chaque URL
    print("🔄 Récupération des adresses des magasins...")  # Afficher un message de début de récupération des adresses

    #version sans l'assignation des IDs uniques :
    #local_csv_magasins = clean_json_data(json_maglist)  # Nettoyer les données et les exporter en CSV
    #au lieu de json_maglist_cleaned, json_maglist_cleaned_ids, et local_csv_magasins

    #version avec l'assignation des IDs uniques :
    # charger le JSON manuellement (car clean_json_data le ferait mais sauvegarderait trop vite)
    try:
        with open(json_maglist, "r", encoding="utf-8") as f:
            data_raw = json.load(f)
    except FileNotFoundError:
        print(f"❌ Erreur : Le fichier {json_maglist} est introuvable.")
        return

    # 2. On applique le pipeline de nettoyage (récupéré depuis pipeline_mag.py)
    data_cleaned = pipeline(data_raw)

    # 3. On ajoute les IDs uniques (maintenant ça marche car data_cleaned est bien une liste)
    data_with_ids = assign_unique_ids_to_maglist(data_cleaned)

    # 4. On sauvegarde le CSV final ici via Pandas
    df = pd.DataFrame(data_with_ids)
    df.to_csv(csv_data_mag, index=False, encoding="utf-8", sep='|', lineterminator="\n")

    local_csv_magasins = csv_data_mag  # Le chemin du fichier généré
    # ------------------------------------

    print(f"✅ Scraping des adresses des magasins terminé et sauvegardée localement : {local_csv_magasins}")

    local_file_path_magasins = local_csv_magasins
    filename_magasins = local_file_path_magasins.split("/")[-1]
    distant_file_path_magasins = os.path.join(repertoire, subrepertoire, filename_magasins)

    return {
        "local_file_path_magasins": local_file_path_magasins,
        "distant_file_path_magasins": distant_file_path_magasins
    }
    print(f"✅ Scraping des adresses des magasins terminé et sauvegardée localement : {local_csv_magasins}")
    local_file_path_magasins = local_csv_magasins  # Chemin complet du fichier local des magasins ######>>>>>>> ptt supprimer cette ligne
    filename_magasins = local_file_path_magasins.split("/")[-1]  # récupérer le nom du fichier à partir du chemin local
    distant_file_path_magasins = os.path.join(repertoire, subrepertoire, filename_magasins)  # structure du chemin distant dans le Data Lake

    return {
        "local_file_path_magasins": local_file_path_magasins,
        "distant_file_path_magasins": distant_file_path_magasins
    }

""" # ancienne version avec l'envoi du fichier dans le Data Lake depuis ce script
##### Envoi du fichier dans le Data Lake #####
distant_file_path = os.path.join(local_directory, subrepertoire,
                                 filename_maglist)  # structure du chemin distant dans le Data Lake
print(
    f"Tentative d'envoi du fichier '{filename_maglist}' dans le Data Lake sous le chemin '{distant_file_path}'...")  # afficher le chemin du fichier distant
try:
    # Appeler la fonction factorisée pour l'upload
    save_to_datalake(local_filepath_maglist, distant_file_path)
    print(
        f"Fichier de scraping '{filename_maglist}' envoyé avec succès dans le sous-dossier '{distant_file_path}' du Data Lake.")
except Exception as e:
    print(f"Échec de l'envoi du fichier de scraping au Data Lake: {e}")
    raise  # Rélève l'erreur pour propager l'échec
print("🔄 Récupération des adresses des magasins...")  # Afficher un message de début de récupération des adresses
"""

if __name__ == "__main__":
    #main_maglist()  # Appel de la fonction principale pour récupérer la liste des magasins
    main_magasins() # Appel de la fonction principale pour récupérer les adresses des magasins