import pandas as pd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect, exc  # Importez exc
from db_models import Base, Ville, Magasins, DataMeteo, CatProduits, ConditionsMeteo, Deces, ProduitConditionMeteo, DataMeteoCondition, MagasinVilleDataMeteo
from db_connection import get_engine # On utilise le moteur, pas la session

# Configuration du logging (peut être déplacée dans un fichier de configuration)
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')  # Ajout du format et datefmt
logger = logging.getLogger(__name__)


class DatabaseLoader:
    def __init__(self, engine):
        self.engine = engine
        self.inspector = inspect(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def create_tables(self):
        # Utiliser self.inspector pour vérifier l'existence de la table
        if not self.inspector.has_table("villes"):
            Base.metadata.create_all(self.engine)
            logger.info("✅ Toutes les tables ont été créées.")
        else:
            logger.info("✅ Les tables existent déjà.")

    def insert_data(self, model, df):
      """Insère les données dans la table correspondante, en gérant les erreurs."""
      session = self.Session()  # Crée une *nouvelle* session pour chaque insertion
      try:
          # Message indiquant que l'insertion va commencer
          logger.info(f"⏳ Insertion des données dans la table '{model.__tablename__}' en cours...")

          # Insertion des données
          df.to_sql(model.__tablename__, self.engine, if_exists='append', index=False)
          logger.info(f"✅ {len(df)} lignes insérées dans la table '{model.__tablename__}'.")

          # Vérification du nombre de lignes *après* l'insertion
          with self.engine.connect() as connection:
              result = connection.execute(model.__table__.select())
              row_count = len(result.fetchall())
          logger.info(f"✅ Nombre total de lignes dans la table '{model.__tablename__}': {row_count}.")

      except exc.IntegrityError as e:
          session.rollback()
          logger.error(f"❌ Erreur d'intégrité lors de l'insertion dans {model.__tablename__}: {e}")
          # Vous pourriez ici, si nécessaire, inspecter 'e.orig.args' pour obtenir
          # des détails plus précis sur la violation de contrainte.

      except Exception as e:
          session.rollback()
          logger.error(f"❌ Erreur lors de l'insertion dans {model.__tablename__}: {e}")

      finally:
          session.close()


class DataframeLoader:
    def __init__(self, file_path):  # Supprimez le paramètre separator
        self.file_path = file_path
        self.separator = self.detect_separator()  # Détecte le séparateur à l'initialisation
        self.df = self.load_data()  # Charge les données *après* avoir détecté le séparateur

    def detect_separator(self):
        """Détecte automatiquement le séparateur du fichier CSV."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                first_line = f.readline()
                if ';' in first_line:
                    return ';'
                elif '|' in first_line:
                    return '|'
                elif '\t' in first_line:
                    return '\t'
                else:
                    return ','  # Virgule par défaut
        except Exception as e:
            logger.error(f"❌ Erreur lors de la détection du séparateur : {e}")
            return None

    def load_data(self):
        """Charge les données à partir du fichier CSV."""
        if self.separator is None:  # Vérifie si le séparateur a été détecté
            logger.error(f"❌ Aucun séparateur détecté pour {self.file_path}.")
            return None

        try:
            df = pd.read_csv(self.file_path, sep=self.separator, quotechar='"', encoding='utf-8',
                             low_memory=False)  # On utilise le séparateur trouvé
            logger.info(f"✅ Fichier {self.file_path} chargé avec succès.  Séparateur: '{self.separator}'")
            logger.info(f"Colonnes: {list(df.columns)}")
            print(df.head())  # Pour debug
            return df

        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement du fichier CSV : {e}")
            return None

    def transform(self, model, villes_df=None):
        """Transforme le DataFrame en fonction du modèle."""
        if self.df is None:
            return None

        df = self.df.copy()
        df.columns = df.columns.str.strip()

        try:
            if model == Ville:
                # Correction pour villes.csv : renommage des colonnes
                df.columns = df.columns.str.strip()

                # VERIFICATION (On garde cette vérification)
                expected_columns = ['INSEE_COM', 'NOM_COM', 'IRIS', 'CODE_IRIS', 'NOM_IRIS', 'TYP_IRIS', 'CENTER_LON',
                                    'CENTER_LAT']
                if not all(col in df.columns for col in expected_columns):
                    missing_cols = [col for col in expected_columns if col not in df.columns]
                    logger.error(f"❌ Colonnes manquantes dans le CSV pour Ville: {missing_cols}")
                    return None

                # Renommage des colonnes (On garde)
                df = df.rename(columns={
                    'INSEE_COM': 'code_insee',
                    'NOM_COM': 'nom_ville',
                    'IRIS': 'iris',
                    'CODE_IRIS': 'code_iris',
                    'NOM_IRIS': 'nom_iris',  # Correction ici
                    'TYP_IRIS': 'typ_iris',
                    'CENTER_LON': 'center_lon',
                    'CENTER_LAT': 'center_lat'
                })

                # Conversions (On garde)
                df['code_insee'] = df['code_insee'].astype(str)
                df['nom_ville'] = df['nom_ville'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',
                                                                                      regex=True)
                df['iris'] = pd.to_numeric(df['iris'], errors='coerce').astype('Int64')
                df['code_iris'] = df['code_iris'].astype(str)
                df['typ_iris'] = df['typ_iris'].astype(str)
                df['center_lon'] = pd.to_numeric(df['center_lon'], errors='coerce')
                df['center_lat'] = pd.to_numeric(df['center_lat'], errors='coerce')
                df = df[['code_insee', 'nom_ville', 'iris', 'code_iris', 'typ_iris', 'center_lon', 'center_lat']]

            elif model == Magasins:
                # Assurez-vous d'avoir les bonnes colonnes dans le CSV !
                colonnes_attendues = ['adresse', 'code_postal', 'telephone', 'url', 'ville']
                if not all(col in df.columns for col in colonnes_attendues):
                    manquantes = [col for col in colonnes_attendues if col not in df.columns]
                    logger.error(f"❌ Colonnes manquantes dans le CSV pour Magasins: {manquantes}")
                    return None  # Arrêt si colonnes manquantes
                df['adresse'] = df['adresse'].astype(str)
                df['code_postal'] = pd.to_numeric(df['code_postal'], errors='coerce').astype('Int64')
                df['telephone'] = df['telephone'].astype(str)
                df['url'] = df['url'].astype(str)  # Assurez-vous que 'url' existe
                df['ville'] = df['ville'].astype(str)  # Assurez-vous que 'ville' existe
                df = df[['adresse', 'code_postal', 'telephone', 'url']]



            elif model == DataMeteo:

                colonnes_non_nullables = ['date', 'temp_day', 'temp_min', 'temp_max', 'pressure', 'humidity', 'city_id']
                df = df.dropna(subset=colonnes_non_nullables)
                # Convertir les timestamps UNIX (en secondes) en objets datetime

                if 'request_date' in df.columns:
                    df['request_date'] = pd.to_datetime(df['request_date'], format='%Y-%m-%d',
                                                        errors='coerce')  # format correct
                df['date'] = pd.to_datetime(df['date'], format='%Y-%m-%d',
                                          errors='coerce')  # Utilisation de la colonne 'date'
                df['sunset'] = pd.to_datetime(df['sunset'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
                df['sunrise'] = pd.to_datetime(df['sunrise'], format='%Y-%m-%d %H:%M:%S', errors='coerce')

                # Conversions numériques

                for col in ['population', 'wind_deg', 'weather_id', 'pressure', 'humidity', 'clouds', 'timezone']:
                    df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
                for col in ['coord_lat', 'coord_lon', 'temp_day', 'temp_min', 'temp_max', 'temp_night',
                            'temp_eve', 'temp_morn', 'feels_like_day', 'feels_like_night',
                            'feels_like_eve', 'feels_like_morn', 'wind_speed', 'wind_gust', 'rain', 'snow', 'pop']:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

                df['country'] = df['country'].astype(str)
                df['weather_main'] = df['weather_main'].astype(str)
                df['weather_description'] = df['weather_description'].astype(str)
                df['city_name'] = df['city_name'].astype(str)
                df['city_id'] = df['city_id'].astype(str)

                # Sélection des colonnes

                df = df[['city_id', 'city_name', 'coord_lat', 'coord_lon', 'country', 'population',

                         'request_date', 'date', 'sunset', 'sunrise', 'temp_day', 'temp_min', 'temp_max',

                         'temp_night', 'temp_eve', 'temp_morn', 'feels_like_day', 'feels_like_night',

                         'feels_like_eve', 'feels_like_morn', 'pressure', 'humidity', 'weather_main',

                         'weather_description', 'weather_id', 'wind_speed', 'wind_gust', 'wind_deg',

                         'rain', 'snow', 'clouds', 'pop', 'timezone']]

                # Suppression des colonnes inutiles

                df = df.drop(columns=['wind_speed', 'wind_gust', 'wind_deg'], errors='ignore')






            elif model == Deces:
                # Jointure avec le DataFrame des villes *passé en paramètre*
                if villes_df is None:
                    logger.error("❌ villes_df n'est pas fourni pour la transformation de Deces.")
                    return None

                # On copie le df des villes
                villes_df_copy = villes_df.copy()

                # On renomme la colonne 'id' du df villes EN 'ville_id'
                villes_df_copy = villes_df_copy.rename(columns={'id': 'ville_id'})

                # VERIFICATIONS AVANT JOINTURE
                print("===== AVANT JOINTURE (Deces) =====")
                print("Colonnes de df (Deces):", df.columns)
                print("Colonnes de villes_df_copy:", villes_df_copy.columns)
                print("Types de CP_deces:", df['CP_deces'].dtype)
                print("Types de code_insee (villes_df_copy):", villes_df_copy['code_insee'].dtype)
                print("Premières lignes de df (Deces):")
                print(df.head())
                print("Premières lignes de villes_df_copy:")
                print(villes_df_copy.head())

                # Jointure.
                df = pd.merge(df, villes_df_copy, left_on='CP_deces', right_on='code_insee', how='left')

                # VERIFICATIONS APRES JOINTURE
                print("\n===== APRÈS JOINTURE (Deces) =====")
                print("Colonnes de df:", df.columns)
                print("Premières lignes de df (après jointure):")
                print(df.head())
                print("Nombre de lignes après jointure:", len(df))
                print("Nombre de lignes où ville_id est NULL:", df['ville_id'].isnull().sum())
                # Affiche les lignes ou la jointure a potentiellement échoué
                if df['ville_id'].isnull().any():  # Vérifie s'il y a des NaN
                    print("Lignes où ville_id est NULL (jointure a potentiellement échoué):")
                    print(df[df['ville_id'].isnull()])

                # Si la jointure a fonctionné on a ville_id sinon il faut gérer l'erreur
                if 'ville_id' not in df.columns:
                    logger.error("❌ La jointure pour Deces a échoué. ville_id est manquante.")
                    return None

                # On supprime les colonnes code_insee et nom_ville(doublon après jointure)
                df = df.drop(columns=['code_insee', 'nom_ville'], errors='ignore')

                df['date_naissance'] = pd.to_datetime(df['date_naissance'], errors='coerce', format='%Y%m%d')
                df['date_deces'] = pd.to_datetime(df['date_deces'], errors='coerce', format='%Y%m%d')
                df['CP_naissance'] = pd.to_numeric(df['CP_naissance'], errors='coerce').astype('Int64')
                # CP_deces est déjà un entier.
                df['sexe'] = pd.to_numeric(df['sexe'], errors='coerce').astype('Int64')
                df['acte_deces'] = pd.to_numeric(df['acte_deces'], errors='coerce').astype('Int64')
                df['noms'] = df['nom'].astype(str)
                df['prenoms'] = df['prénoms'].astype(str)
                df['commune_naissance'] = df['commune_naissance'].astype(str)
                df['pays_naissance'] = df['pays_naissance'].astype(str)

                # Sélection des colonnes, SANS 'code_insee'
                df = df[['noms', 'prenoms', 'sexe', 'date_naissance', 'CP_naissance',
                         'commune_naissance', 'pays_naissance', 'date_deces', 'CP_deces',
                         'acte_deces', 'ville_id']]


            elif model == ConditionsMeteo:
                #df['id'] = pd.to_numeric(df['id'], errors='coerce').astype('Int64')  # Lecture de l'ID
                df['type_condition'] = df['type_condition'].astype(str)
                df['champ_meteo'] = df['champ_meteo'].astype(str)
                df['seuil_min'] = pd.to_numeric(df['seuil_min'], errors='coerce').astype('Int64')
                df['seuil_max'] = pd.to_numeric(df['seuil_max'], errors='coerce').astype('Int64')
                df['unite'] = df['unite'].astype(str)
                df = df[['type_condition', 'champ_meteo', 'seuil_min', 'seuil_max', 'unite']]  # Exclure 'id'

            # Les tables de jointure (pas de CSV, donc pas de transformation)
            elif model in [ProduitConditionMeteo, DataMeteoCondition, MagasinVilleDataMeteo]:
                return None

            nan_counts = df.isna().sum()
            if nan_counts.sum() > 0:
                logger.warning("⚠️ Valeurs manquantes après transformation:")
                logger.warning(nan_counts[nan_counts > 0])

        except Exception as e:
            logger.error(f"❌ Erreur generale lors de la transformation pour la table {model.__tablename__}: {e}")
            return None

        return df