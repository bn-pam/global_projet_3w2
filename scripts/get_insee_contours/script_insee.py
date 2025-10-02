from datetime import date
import requests
import re
from datetime import datetime
import pandas as pd
from .config import fichier_histo, fichier_log, directory
import logging
from load_dotenv import load_dotenv


# ce fichier pour ramasser de manière automatisée le fichier des codes postaux de France, à un niveau fin : commune.
# configurer le niveau de logging pour afficher les messages d'information, avec l'heure
logging.basicConfig(filename=fichier_log, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

load_dotenv()

def verifie_fichiers_historisation(fichiers):
    for fichier in fichiers:
        try:
            with open(fichier, 'x', encoding='utf-8') as f:  # Créer le fichier s'il n'existe pas
                pass
            logging.info(f"{fichier} créé")
        except FileExistsError:
            logging.info(f"{fichier} existe déjà")


def recuperer_url_redirigee(url_stable):
    try :
        response = requests.head(url_stable, allow_redirects=True)  # effectuer une requête GET sur l'URL pour récupérer l'en-tête, et suivre la redection de la page
        response.raise_for_status()  # Vérifier si la requête a réussi (code de statut HTTP 200)
        url_redirigee = response.url  # ensuite récupérer l'URL redirigée
        logging.info(f"URL redirigée : {url_redirigee}") # Afficher l'URL redirigée dans les logs
        return(url_redirigee) # Retourner l'URL redirigée
    except requests.exceptions.RequestException as e:  # Si une exception est levée lors de la requête
        raise Exception (f"Erreur lors de la récupération de l'URL : {e}")  # Si la requête a échoué, lever une exception avec le code de statut HTTP

def recuperer_nom_fichier(url_redirigee):
    # Extraire le nom du fichier à partir de l'URL
    nom_fichier = url_redirigee.split('/') # créer une liste d'éléments séparés par le caractère '/' dans l'URL
    nom_fichier = nom_fichier[-1]  # Prendre le dernier élément de la liste
    return nom_fichier


def verifie_date_fichier(nom_fichier):
    pattern_date_fichier = re.search(r'(\d{4})(\d{2})(\d{2})', nom_fichier)  # Rechercher le motif de la date dans le nom du fichier
    if pattern_date_fichier: # Si le motif est trouvé
        date_fichier = datetime.strptime(pattern_date_fichier.group(), "%Y%m%d")  # Convertir la date en objet date
        date_fichier_format = date_fichier.date()  # Stocker l'objet datetime en objet date
        date_fichier_str = date_fichier_format.strftime("%Y-%m-%d")  # Convertir la date en format "YYYY-MM-DD"
        #logging.info(f"Date du fichier : {date_fichier_str}") # Afficher la date du fichier
        if date.today() > date_fichier_format:  # Comparer la date du fichier avec la date actuelle (si la date du fichier est antérieure à la date actuelle)
            # ramasse_le_fichier()
            if verifie_ramassage(nom_fichier): # Vérifier si le fichier a déjà été ramassé
                return None # Si le fichier a déjà été ramassé, ne pas le ramasser à nouveau
            else:
                logging.info(f"Le fichier {nom_fichier} est à ramasser.") # Afficher un message d'information que le fichier est à ramasser
                return date_fichier_format # Si le fichier n'a pas été ramassé, retourner la date du fichier
        else:
            logging.info("Le fichier ne doit pas être ramassé.")
            return None
    else:
        logging.info("Aucune date trouvée dans le nom du fichier.")
        return None
    # Convertir la date du fichier en timestamp pour la comparaison
    # Convertir la date en objet date

def verifie_ramassage(nom_fichier): #vérifier dans les logs si le fichier a déjà été ramassé
    if nom_fichier in open(fichier_histo).read(): # Vérifier si le nom du fichier est dans le fichier de log
        logging.info(f"Le fichier {nom_fichier} a déjà été ramassé.")
        return True # Si le fichier a déjà été ramassé, retourner True
    else:
        logging.info(f"Le fichier {nom_fichier} n'a pas encore été ramassé.")
        return False


def ramasse_le_fichier(url_redirigee, date_fichier_format, nom_fichier): # Ramasser le fichier si nécessaire
    # Implémentez la logique pour ramasser le fichier ici
    if date_fichier_format :
        try :
            df = pd.read_csv(url_redirigee) # récupère les données du fichier CSV à partir de l'URL stable
            nom_fichier_local = f"{date_fichier_format}_cp_lat_lon.csv" #modifier le nom du fichier pour inclure la date
            fichier_local = f"{directory}/{nom_fichier_local}"  # Chemin du fichier local
            df.to_csv(fichier_local, index=False, encoding='utf-8') # Enregistrer le DataFrame dans un fichier CSV local sans l'index
            #save_to_datalake(fichier_local, container_name, f"data/insee/{nom_fichier_local}")
            logging.info(f"✅ Fichier ramassé et enregistré sous {fichier_local}")  # Afficher un message de confirmation avec le nom du fichier local
            # inscrire dans le fichier log que le fichier a été ramassé et enregistré
            with open(fichier_histo, "a") as f:
                f.write(f"{datetime.now()} - SUCCES - {nom_fichier}\n")

            return nom_fichier_local
        except Exception as e:
            logging.error(f"❌ Erreur lors du ramassage du fichier {nom_fichier} : {e}")