import os
from load_dotenv import load_dotenv
import datetime

load_dotenv()  # Charger les variables d'environnement depuis le fichier .env, le fichier doit être dans le même répertoire que ce script ou dans le répertoire parent

url_maglist = 'https://www.leroymerlin.fr/plan-de-site-magasin.html'
repertoire = os.getenv("LOCAL_DATA_DIRECTORY")  # Répertoire pour stocker les fichiers récupérés, par défaut "data"
subrepertoire = "scrapmag" # Sous-répertoire pour les fichiers de scraping dans azure data lake

# Chemins des fichiers de configuration et de données,
# les chemins sont relatifs au répertoire de données local car le script est exécuté depuis un autre répertoire
datedoc = datetime.date.today().strftime('%Y-%m-%d')

csv_maglist = os.path.join(repertoire, f'{datedoc}_liste_magasins.csv')
json_maglist = os.path.join(repertoire, f'{datedoc}_mags.json')
csv_data_mag = os.path.join(repertoire, f'{datedoc}_data_magasins.csv')
#filepath_json = os.path.join(repertoire, f'{datedoc}_mags.json')

user_agent_list = "scrapmag_todb/scraper/user_agent_list.csv" # Chemin vers le fichier contenant la liste des User-Agents (exécution du script depuis le répertoire parent)
#user_agent_list = os.path.abspath("user_agent_list.csv") # Chemin vers le fichier contenant la liste des User-Agents (exécution du script depuis le répertoire local)
