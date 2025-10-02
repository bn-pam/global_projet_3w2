from db_config import FILE_DIRECTORY, MODEL_TO_FILE
from db_insert import DatabaseLoader, DataframeLoader
from db_models import DataMeteo, Ville, Magasins, Deces, ConditionsMeteo, CatProduits
from db_connection import get_engine
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')  # Ajout du format et datefmt
logger = logging.getLogger(__name__)

def process_model(model, db_loader, file_directory, villes_df=None):
    """Fonction pour traiter un modèle : chargement, transformation et insertion."""
    try:
        # Utiliser get() avec la *classe* du modèle comme clé
        file_name = MODEL_TO_FILE.get(model)  # <---  Utilisation correcte de MODEL_TO_FILE
        if file_name is None:
            file_name = f"{model.__tablename__}.csv"  # Convention par défaut
            logger.warning(f"⚠️  Aucun fichier CSV trouvé pour {model.__name__} dans MODEL_TO_FILE.  Utilisation de '{file_name}'.")
        file_path = os.path.join(file_directory, file_name)


        # 2. Vérifier si le fichier existe *avant* de créer le DataframeLoader
        if not os.path.exists(file_path):
            logger.error(f"❌ Fichier introuvable : {file_path}")
            return  # Quitte la fonction si le fichier n'existe pas


        # 3. Créer une instance de DataframeLoader *seulement* si le fichier existe
        df_loader = DataframeLoader(file_path)

        # 4. Transformer le DataFrame
        df_transformed = df_loader.transform(model, villes_df)

        # 5. Insérer les données si la transformation a réussi
        if df_transformed is not None:
            db_loader.insert_data(model, df_transformed)
        else:
            logger.warning(f"⚠️ Aucune donnée à insérer pour {model.__tablename__} (transformation a échoué).")

    except Exception as e:
        logger.exception(f"❌ Erreur lors du traitement du modèle {model.__name__}: {e}") #Utilisation de logger.exception

def main():
    """Fonction principale."""
    engine = get_engine()
    db_loader = DatabaseLoader(engine)
    db_loader.create_tables()

    # Chargement et insertion des villes (une seule fois!)
    villes_file_path = os.path.join(FILE_DIRECTORY, 'villes.csv')
    villes_loader = DataframeLoader(villes_file_path)
    villes_df = villes_loader.transform(Ville)
    if villes_df is not None:
        db_loader.insert_data(Ville, villes_df)
        # Création d'un DataFrame pour la jointure (une seule fois)
        villes_join_df = villes_df[['code_insee', 'nom_ville']].copy()  # Créez une copie !
        villes_join_df['code_insee'] = villes_join_df['code_insee'].astype(str)
        print("----villes_join_df-----")
        print(villes_join_df.head())
        print(villes_join_df.dtypes)
        print(villes_join_df.shape)

    else:  # Ajout d'une gestion d'erreur
        logger.error("Erreur lors du chargement/transformation des villes. Arrêt.")
        return


    # Liste des modèles à traiter (SANS Ville)
    models = [Magasins, ConditionsMeteo, CatProduits, DataMeteo, Deces]

    for model in models:
        print(f"⚙️ Traitement du modèle {model.__name__} en cours...")
        if model == Deces:
            process_model(model, db_loader, FILE_DIRECTORY, villes_join_df)  # Passe villes_join_df
        else:
            process_model(model, db_loader, FILE_DIRECTORY)  # Pas de villes_df pour les autres

    print("✅ Fin du traitement.")

if __name__ == "__main__":
    main()