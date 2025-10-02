from .script_bdd import export_azure_db_to_csv
from .config import OUTPUT_CSV as output_csv, directory, subrepertoire
import os

def main():
        print("Démarrage du script d'exportation...")
        try :
            export_azure_db_to_csv()
            local_filepath_cat = output_csv
            filename_category = local_filepath_cat.split("/")[-1]
            local_file_path_category = os.path.join(directory, filename_category)  # Chemin local du fichier récupéré
            distant_file_path_category = os.path.join(directory, subrepertoire, filename_category)  # structure du chemin distant dans le Data Lake
            return {"local_file_path_category": local_file_path_category,
                    "distant_file_path_category": distant_file_path_category}  # retourner les chemins local et distant du fichier
        except Exception as e:
            print(f"Une erreur s'est produite lors de l'exécution du script : {e}")
        print("Script terminé.")

if __name__ == "__main__":
    main()  # Appeler la fonction principale pour démarrer l'exécution du script