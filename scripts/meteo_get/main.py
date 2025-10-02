from .api_call_day import call_api, load_coordinates_from_csv
from .api_call_day_multi import call_api_multithreaded, load_geo_metadata
from .pipeline import save_results_to_csv, save_results_to_csv2, save_results_to_json, save_results_to_ndjson
from .config import local_directory, subrepertoire, IRIS_CONTOURS_FILE
from datetime import datetime
#from datalake_save import save_to_datalake
import os  # pour gérer les chemins de fichiers et répertoires
from dotenv import load_dotenv  # pour charger les variables d'environnement depuis un fichier .env

date = datetime.now()  # obtenir la date actuelle
datetime = date.strftime("%Y-%m-%d")  # formater la date pour l'utiliser dans le nom du fichier

load_dotenv()

def main(): # fonction principale pour exécuter le script
    datejour = date.strftime("%Y-%m-%d")  # formater la date pour l'utiliser dans le nom du fichier

    ####### Chargement des métadonnées géographiques INSEE #######
    ### version classique (un appel API par ville de façon linéaire) ###
    #api_requests = load_coordinates_from_csv() # charger mes coordonnées csv pour chaque ville
    ####### Appels API pour récupérer les données météo #######
    #results2 = call_api(api_requests) # appeler la fonction call_api pour chaque date et ville pour obtenir mes résultats, tels une liste results2


    ### version multi-threadée (plusieurs appels API en parallèle) ###
    ####### Chargement des métadonnées géographiques INSEE #######
    api_requests = load_geo_metadata() # charger mes coordonnées csv pour chaque ville, avec les métadonnées géographiques
    ####### Appels API pour récupérer les données météo #######
    results2 = call_api_multithreaded(api_requests) # appeler la fonction call_api_multithreaded pour chaque date et ville pour obtenir mes résultats, tels une liste results2

    ######### à debunker + tard : formats  #########
    # 4 possibilités, 1 choix pour la sauvegarde des résultats:
    # # cette fonction est bien et marche mais les données sont dans le désordre (headers générés automatiquement)
    #save_results_to_csv2(results2, "data/tests/resultats2.csv") # sauvegarder mes résultats dans un fichier CSV
    # # cette fonction (ci dessous) est bien et marche mais la génération des headers est manuelle (implique de la gestion future)

    #### variables pour envoi vers le DL
    local_file_path_meteo = save_results_to_csv(results2, f"{local_directory}/{datejour}_data_meteo.csv")  # sauvegarder mes résultats dans un fichier CSV et récup le filepath local
    ######## local_file_path_meteo = "data/2025-08-04_data_meteo.csv" # seulement pour test datalake, remplacer le filepath par celui du fichier souhaité pour le test (remplacer par la ligne ci-dessus pour la version sans test)
    filename_meteo = local_file_path_meteo.split("/")[-1]  # récupérer le nom du fichier à partir du chemin local

    ## ces fonctionq sont bien et marchent mais les données sont non structurées (pas de headers)
    #save_results_to_json(results2, "data/tests/resultats.json") # sauvegarder mes résultats dans un fichier JSON
    #save_results_to_ndjson(results2, "data/tests/resultats.ndjson") # sauvegarder mes résultats dans un fichier NDJSON

    ##### création du path pour envoi du fichier dans le Data Lake #####
    distant_file_path_meteo = os.path.join(local_directory, subrepertoire, filename_meteo)  # structure du chemin distant dans le Data Lake

    return {"local_file_path_meteo" : local_file_path_meteo,
            "distant_file_path_meteo" : distant_file_path_meteo}  # retourner les chemins local et distant du fichier

"""
    return {"local_filepath_meteo": local_filepath_meteo,
            "distant_file_path_meteo": distant_file_path }  # retourner les chemins local et distant du fichier

        print(f"Tentative d'envoi du fichier '{filename_meteo}' dans le Data Lake sous le chemin '{distant_file_path}'...")  # afficher le chemin du fichier distant
        try:
            # Appeler la fonction factorisée pour l'upload
            save_to_datalake(local_filepath_meteo, distant_file_path)
            print(
                f"Fichier de données '{local_filepath_meteo}' envoyé avec succès dans le sous-dossier '{distant_file_path}' du Data Lake.")
        except Exception as e:
            print(f"Échec de l'envoi du fichier de données au Data Lake: {e}")
            raise  # Rélève l'erreur pour propager l'échec
    """

if __name__ == "__main__": # si le script est exécuté directement
    main() # appeler la fonction principale