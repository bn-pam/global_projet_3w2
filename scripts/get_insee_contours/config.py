import os
from load_dotenv import load_dotenv

load_dotenv()  # Charger les variables d'environnement depuis le fichier .env

url_stable = "https://www.data.gouv.fr/fr/datasets/r/dbe8a621-a9c4-4bc3-9cae-be1699c5ff25"
#url = "https://www.data.gouv.fr/fr/datasets/communes-de-france-base-des-codes-postaux/" (url de la page web de référence)
directory = os.getenv("LOCAL_DATA_DIRECTORY")  # Répertoire pour stocker les fichiers récupérés, par défaut "data"
subrepertoire = "insee"  # Sous-répertoire pour stocker les fichiers récupérés, par défaut "insee"

fichier_histo = f"{directory}/ramassage_fichiers.txt"  # Nom du fichier d'historisation pour enregistrer les codes postaux et les noms des communes
#fichier_histo = "ramassage_fichiers.txt" # Nom du fichier d'historisation pour enregistrer les ramassages du fichier
fichier_log = f"{directory}/logs_insee.log"  # Nom du fichier de log pour enregistrer les actions du script
fichiers = [fichier_log, fichier_histo]  # Liste des fichiers à vérifier