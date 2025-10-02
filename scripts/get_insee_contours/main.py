from .script_insee import verifie_fichiers_historisation, recuperer_url_redirigee, recuperer_nom_fichier, verifie_date_fichier, ramasse_le_fichier
from .config import url_stable, fichiers, subrepertoire, directory
#from datalake_save import save_to_datalake
from load_dotenv import load_dotenv
import os
# Charger les variables d'environnement depuis le fichier .env

load_dotenv()

#storage_account = os.getenv("STORAGE_ACCOUNT")  # Nom du compte de stockage Azure
#container_name = os.getenv("CONTAINER_NAME")  # Nom du conteneur dans Azure Data Lake

# ce fichier pour ramasser de manière automatisée le fichier des codes postaux de France, à un niveau fin : commune.

def main():
    load_dotenv() # forcer le chargement des variables d'environnement depuis le fichier .env
    url_redirigee=recuperer_url_redirigee(url_stable) # Récupérer l'URL redirigée
    nom_fichier=recuperer_nom_fichier(url_redirigee) # Récupérer le nom du fichier à partir de l'URL
    verifie_fichiers_historisation(fichiers) # Vérifier l'existence des fichiers d'historisation, sinon les créer
    date_fichier_format = verifie_date_fichier(nom_fichier) # Vérifier si le fichier est à ramasser et récupérer la date du fichier
    fichier_local = ramasse_le_fichier(url_redirigee, date_fichier_format, nom_fichier) # Ramasser le fichier si nécessaire et récupérer le nom du fichier local
    local_file_path_insee = os.path.join(directory, fichier_local) # Chemin local du fichier récupéré
    distant_file_path_insee = os.path.join(directory, subrepertoire, fichier_local)  # structure du chemin distant dans le Data Lake
    return {
        "local_file_path_insee": local_file_path_insee,
        "distant_file_path_insee": distant_file_path_insee
    }

if __name__ == "__main__":
    main()  # Exécuter la fonction principale