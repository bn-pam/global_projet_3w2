import pandas as pd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect, exc, select
from .db_models import Base, Ville, Magasins, DataMeteo, CatProduits, ConditionsMeteo, ProduitConditionMeteo, DataMeteoCondition
from .db_config import CODE_POSTAL_MAPPING
from .db_connection import get_engine # On utilise le moteur, pas la session
from datetime import datetime

# Configuration du logging (peut être déplacée dans un fichier de configuration)
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')  # Ajout du format et datefmt
logger = logging.getLogger(__name__)

def convert_date(date_str):
    """Convertit une chaîne YYYYMMDD en objet datetime, gère les erreurs."""
    if pd.isna(date_str) or date_str == '' or str(date_str) == '00000000':
        return None  # Gérer les cas vides/nuls
    try:
        return datetime.strptime(str(date_str), '%Y%m%d') #str() au cas où
    except (ValueError, TypeError):
        return None

class DatabaseLoader:
    def __init__(self, engine):
        self.engine = engine
        self.inspector = inspect(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def create_tables(self):
        try:
            if not self.inspector.has_table("villes"):
                Base.metadata.create_all(self.engine)
                logger.info("✅ Toutes les tables ont été créées.")
            else:
                logger.info("✅ Les tables existent déjà.")
        except Exception as e:
            logger.exception(f"❌ Erreur lors de la création des tables : {e}")

    def get_valid_postal_codes(self) -> set:
        """Récupère l'ensemble des codes postaux valides depuis la table Villes."""
        session = self.Session()
        try:
            stmt = select(Ville.code_postal)
            results = session.execute(stmt).scalars().all()  # scalars() pour obtenir juste la colonne
            valid_codes = set(results)
            logger.info(f"Récupéré {len(valid_codes)} codes postaux valides depuis la table Villes.")
            return valid_codes
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération des codes postaux valides: {e}")
            return set()  # Retourne un set vide en cas d'erreur
        finally:
            session.close()


    def insert_data(self, model, df):
        """Insère les données, gère les erreurs, et retourne le nb de lignes insérées."""
        session = self.Session()
        try:
            logger.info(f"⏳ Insertion des données dans la table '{model.__tablename__}' en cours...")
            df.to_sql(model.__tablename__, self.engine, if_exists='append', index=False)
            row_count = len(df)
            logger.info(f"✅ {row_count} lignes insérées dans la table '{model.__tablename__}'.")
            return row_count  # Retourne le nombre de lignes insérées

        except exc.IntegrityError as e:
            session.rollback()
            logger.error(f"❌ Erreur d'intégrité lors de l'insertion dans {model.__tablename__}: {e}")
            return 0  # Retourne 0 en cas d'erreur
        except Exception as e:
            session.rollback()
            logger.error(f"❌ Erreur lors de l'insertion dans {model.__tablename__}: {e}")
            return 0  # Retourne 0 en cas d'erreur
        finally:
            session.close()
            # On n'appelle plus row_count ici.


class DataframeLoader:
    def __init__(self, file_path):
        self.file_path = file_path
        self.separator = None  # Initialisation à None
        self.df = None

        # Détection du séparateur et chargement SEULEMENT si file_path n'est pas vide
        if file_path:
            self.separator = self.detect_separator()
            if self.separator:
                self.df = self.load_data()
        #Si le filepath est vide, on ne fait rien.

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
            df = pd.read_csv(self.file_path, sep=self.separator, quotechar='"', encoding='utf-8',low_memory=False)  # On utilise le séparateur trouvé
            logger.info(f"✅ Fichier {self.file_path} chargé avec succès.  Séparateur: '{self.separator}'")
            logger.info(f"Colonnes: {list(df.columns)}")
            print(df.head())  # Pour debug
            return df

        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement du fichier CSV : {e}")
            return None

    def transform(self, model, db_loader=None, villes_dict=None):
        """Transforme le DataFrame."""
        df = self.df.copy() if self.df is not None else None  # Copie du DataFrame

        try:
            if model == Ville:
                df.columns = df.columns.str.strip()

                # VERIFICATION des colonnes
                expected_columns = ['code_postal', 'nom_commune_postal', 'longitude', 'latitude']

                if not all(col in df.columns for col in expected_columns):
                    missing_cols = [col for col in expected_columns if col not in df.columns]
                    logger.error(f"❌ Colonnes manquantes dans le CSV pour Ville: {missing_cols}")
                    return None  # Arrêt si colonnes manquantes

                # Conversions
                df['code_postal'] = df['code_postal'].astype(int)
                df['commune'] = df['nom_commune_postal'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',regex=True)
                df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
                df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')

                # Suppression des doublons (sur code_postal)
                df.drop_duplicates(subset=['code_postal'], keep='first', inplace=True)

                df = df[['code_postal', 'commune', 'longitude', 'latitude']]
                return df

            elif model == Magasins:
                logger.info(f"Début transformation pour {model.__tablename__}...")  # Ajout log
                colonnes_attendues = ['adresse', 'code_postal', 'ville', 'telephone', 'url']
                if not all(col in df.columns for col in colonnes_attendues):
                    # ... (gestion erreur colonnes manquantes) ...
                    return None

                # 1. Conversion initiale du Code Postal
                df['code_postal'] = pd.to_numeric(df['code_postal'], errors='coerce').astype('Int64')

                # 2. **** AJOUT ICI : Application du Mapping ****
                logger.info("Application du mapping des codes postaux...")  # Ajout log
                df['code_postal_corrige'] = df['code_postal'].apply(
                    lambda cp: CODE_POSTAL_MAPPING.get(cp, cp) if pd.notna(cp) else cp
                )
                # Logguer les changements (optionnel)
                changed_cps = df[df['code_postal'] != df['code_postal_corrige']]
                if not changed_cps.empty:
                    logger.info(
                        f"Codes postaux mappés ({len(changed_cps)} lignes) : \n{changed_cps[['code_postal', 'code_postal_corrige', 'ville']].head()}")

                df['adresse'] = df['adresse'].astype(str)
                df['telephone'] = df['telephone'].astype(str)
                df['url'] = df['url'].astype(str)
                df['ville'] = df['ville'].astype(str)
                df['code_postal'] = df['code_postal_corrige']

                df = df[['adresse', 'code_postal', 'ville', 'telephone', 'url']]
                logger.info(f"Fin transformation pour {model.__tablename__}.") # Ajout log
                return df # Retourne le DF avec la nouvelle colonne

            elif model == DataMeteo:
                logger.info(f"--- Traitement pour {model.__tablename__} (Basé sur code existant) ---")
                df_final_insert = None  # Pour stocker le résultat final

                try:
                    # === 1. Transformation Initiale (Votre code existant, légèrement nettoyé) ===
                    logger.info("   1. Transformation initiale (nettoyage, types)...")

                    # Colonnes attendues pour dropna et conversions
                    colonnes_non_nullables = ['code_postal', 'date', 'temp_day', 'temp_min', 'temp_max', 'pressure',
                                              'humidity']
                    date_formats = {'request_date': '%Y-%m-%d', 'date': '%Y-%m-%d', 'sunset': '%Y-%m-%d %H:%M:%S',
                                    'sunrise': '%Y-%m-%d %H:%M:%S'}
                    int_cols = ['population', 'wind_deg', 'weather_id', 'pressure', 'humidity', 'clouds', 'timezone']
                    float_cols = ['coord_lat', 'coord_lon', 'temp_day', 'temp_min', 'temp_max', 'temp_night',
                                  'temp_eve', 'temp_morn', 'feels_like_day', 'feels_like_night',
                                  'feels_like_eve', 'feels_like_morn', 'wind_speed', 'wind_gust', 'rain', 'snow', 'pop']
                    str_cols = ['weather_main', 'weather_description']
                    colonnes_finales = [  # Ordre final souhaité
                        'code_postal', 'coord_lat', 'coord_lon', 'population', 'request_date', 'date',
                        'sunset', 'sunrise', 'temp_day', 'temp_min', 'temp_max', 'temp_night',
                        'temp_eve', 'temp_morn', 'feels_like_day', 'feels_like_night', 'feels_like_eve',
                        'feels_like_morn', 'pressure', 'humidity', 'weather_main', 'weather_description',
                        'weather_id', 'wind_speed', 'wind_gust', 'wind_deg', 'rain', 'snow', 'clouds', 'pop'
                    ]

                    # --- Votre code commence ici ---
                    df = df.dropna(subset=colonnes_non_nullables)

                    for col, fmt in date_formats.items():
                        if col in df.columns:  # Vérifier si la colonne existe
                            df[col] = pd.to_datetime(df[col], format=fmt, errors='coerce')
                        else:
                            logger.warning(f"Colonne date '{col}' non trouvée pour conversion.")

                    for col in int_cols:
                        if col in df.columns:
                            df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
                        else:
                            logger.warning(f"Colonne int '{col}' non trouvée pour conversion.")

                    for col in float_cols:
                        if col in df.columns:
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        else:
                            logger.warning(f"Colonne float '{col}' non trouvée pour conversion.")

                    for col in str_cols:
                        if col in df.columns:
                            df[col] = df[col].astype(str)
                        else:
                            logger.warning(f"Colonne str '{col}' non trouvée pour conversion.")

                    # --- Suppression de l'ancienne déduplication (celle avec temp_day) ---
                    # df.drop_duplicates(subset=['code_postal', 'request_date', 'date', 'temp_day'], keep='first', inplace=True)
                    logger.info("   (Ancienne déduplication basée sur temp_day ignorée)")

                    # Sélection et ordonnancement des colonnes
                    missing_cols = [col for col in colonnes_finales if col not in df.columns]
                    if missing_cols:
                        raise ValueError(f"Colonnes manquantes après transformation: {missing_cols}")
                    df = df[colonnes_finales]
                    # --- Votre code se termine ici ---

                    if df.empty:
                        logger.warning("   DataFrame vide après transformation initiale.")
                        df_final_insert = df  # Assigner le df vide
                    else:
                        logger.info(f"   Transformation initiale terminée ({len(df)} lignes).")

                        # === 2. Déduplication Finale (Ajoutée) ===
                        logger.info("   2. Déduplication finale (basée sur code_postal, date, request_date)...")
                        key_columns = ['code_postal', 'date', 'request_date']
                        # Vérifier si les colonnes clés existent avant de dédupliquer
                        missing_keys = [col for col in key_columns if col not in df.columns]
                        if missing_keys:
                            logger.error(
                                f"      Colonnes clés {missing_keys} manquantes pour déduplication. Étape sautée.")
                            # Pas d'erreur levée, on continue avec les données potentiellement dupliquées
                        else:
                            initial_rows_dedup = len(df)
                            # Utiliser l'assignation est plus sûr que inplace=True
                            df = df.drop_duplicates(subset=key_columns, keep='first')
                            removed_dedup = initial_rows_dedup - len(df)
                            if removed_dedup > 0: logger.info(f"      Supprimé {removed_dedup} lignes dupliquées.")
                            logger.info(f"      Après déduplication: {len(df)} lignes.")

                        if df.empty:
                            logger.warning("   DataFrame vide après déduplication.")
                            df_final_insert = df  # Assigner le df vide
                        else:
                            # === 3. Validation Clé Étrangère (FK) (Ajoutée) ===
                            logger.info("   3. Validation FK (code_postal vs 'villes')...")

                            # !!! Assurez-vous que db_loader.get_valid_postal_codes_from_villes() existe !!!
                            valid_ville_codes_set = db_loader.get_valid_postal_codes()

                            if not valid_ville_codes_set:
                                # Si on ne peut pas valider, il est dangereux d'insérer. Lever une erreur.
                                raise ValueError(
                                    "Impossible de valider FK: Liste des codes postaux de 'villes' vide ou non récupérée.")
                            else:
                                initial_rows_fk = len(df)
                                # Vérifier que la colonne code_postal existe
                                if 'code_postal' not in df.columns:
                                    raise KeyError("Colonne 'code_postal' non trouvée pour validation FK.")

                                # Filtrer directement le DataFrame 'df' pour ne garder que les lignes valides
                                df = df[df['code_postal'].isin(valid_ville_codes_set)]
                                removed_fk = initial_rows_fk - len(df)
                                if removed_fk > 0:
                                    logger.warning(
                                        f"      Supprimé {removed_fk} lignes car code_postal absent de 'villes'.")
                                logger.info(f"      Après validation FK: {len(df)} lignes.")

                            # Le résultat final des 3 étapes est maintenant dans 'df'
                            #df_final_insert = df
                            # === 4. Filtrage Incrémental (Ajouté) ===
                            # vérifie l'existence en base avant insertion
                            logger.info("   4. Filtrage Incrémental (Vérification existence en BDD)...")

                            # Si db_loader est disponible et qu'on a des données
                            if not df.empty and db_loader and hasattr(db_loader, 'engine'):
                                try:
                                    # A. On récupère les dates présentes dans le CSV
                                    dates_csv = df['date'].astype(str).unique()
                                    dates_sql = "', '".join(dates_csv)

                                    # B. On interroge la BDD pour ces dates uniquement
                                    query = f"SELECT code_postal, date, request_date FROM data_meteo WHERE date IN ('{dates_sql}')"
                                    df_existants = pd.read_sql(query, db_loader.engine)

                                    if not df_existants.empty:
                                        # C. Conversion de sécurité pour la comparaison
                                        for col in ['date', 'request_date']:
                                            df[col] = pd.to_datetime(df[col])
                                            df_existants[col] = pd.to_datetime(df_existants[col])

                                        # D. Soustraction : (CSV) - (BDD)
                                        df_merge = pd.merge(df, df_existants,
                                                            on=['code_postal', 'date', 'request_date'], how='left',
                                                            indicator=True)

                                        # On garde seulement les 'left_only' (ceux qui sont dans le CSV mais PAS dans la BDD)
                                        df_final_insert = df_merge[df_merge['_merge'] == 'left_only'].drop(
                                            columns=['_merge'])

                                        nb_ignores = len(df) - len(df_final_insert)
                                        if nb_ignores > 0:
                                            logger.info(
                                                f"      ✅ {nb_ignores} doublons BDD ignorés. Reste {len(df_final_insert)} lignes à insérer.")
                                    else:
                                        df_final_insert = df  # Rien trouvé en base, on insère tout
                                except Exception as e:
                                    logger.warning(
                                        f"⚠️ Erreur lors du filtrage incrémental SQL (on insère tout par précaution) : {e}")
                                    df_final_insert = df
                            else:
                                df_final_insert = df

                except KeyError as e:
                    logger.error(f"❌ Erreur de colonne manquante pendant le traitement de {model.__tablename__}: {e}")
                    df_final_insert = pd.DataFrame(
                        columns=colonnes_finales)  # Crée un df vide avec les colonnes attendues
                except ValueError as e:
                    logger.error(
                        f"❌ Erreur de validation ou de données pendant le traitement de {model.__tablename__}: {e}")
                    df_final_insert = pd.DataFrame(columns=colonnes_finales)
                except Exception as e:
                    logger.error(f"❌ Erreur inattendue pendant le traitement de {model.__tablename__}: {e}")
                    logger.exception("Traceback:")  # Log le traceback complet pour le débogage
                    df_final_insert = pd.DataFrame(columns=colonnes_finales)

                # Assurer que df_final_insert n'est jamais None
                if df_final_insert is None:
                    logger.error(
                        f"   État inattendu: df_final_insert est None à la fin du traitement de {model.__tablename__}.")
                    df_final_insert = pd.DataFrame(columns=colonnes_finales)

                logger.info(
                    f"--- Fin Traitement pour {model.__tablename__}. Prêt pour insertion: {len(df_final_insert)} lignes ---")

            elif model == CatProduits:
                df['sous_cat'] = df['sous_cat'].astype(str)
                df['url_sous_cat'] = df['url_sous_cat'].astype(str)
                df['cat'] = df['cat'].astype(str)
                df['univers_produit'] = df['univers_produit'].astype(str)
                df['type_condition'] = df['type_condition'].astype(str)
                df = df[['sous_cat', 'url_sous_cat', 'cat', 'univers_produit', 'type_condition']]

            elif model == ConditionsMeteo:
                df['type_condition'] = df['type_condition'].astype(str)
                df['champ_meteo'] = df['champ_meteo'].astype(str)
                df['seuil_min'] = pd.to_numeric(df['seuil_min'], errors='coerce').astype('Int64')
                df['seuil_max'] = pd.to_numeric(df['seuil_max'], errors='coerce').astype('Int64')
                df['unite'] = df['unite'].astype(str)
                df = df[['type_condition', 'champ_meteo', 'seuil_min', 'seuil_max', 'unite']]


            # Les tables de jointure (pas de CSV, donc pas de transformation)
            elif model in [ProduitConditionMeteo, DataMeteoCondition]:  # Ajout/Modif condition
                logger.warning(f"Pas de transformation CSV définie pour {model.__tablename__}")  # Ajout log
                return None  # Ajout retour
            else:  # Ajout bloc else
                logger.warning(f"Modèle {model.__name__} non géré dans la fonction transform.")  # Ajout log
                return None  # Ajout retour


            nan_counts = df.isna().sum()  # Ou df.isnull().sum(), c'est équivalent
            if nan_counts.any():  # Plus efficace que .sum() > 0
                logger.warning("⚠️ Valeurs manquantes après transformation:")
                logger.warning(nan_counts[nan_counts > 0])
            return df

        except Exception as e:
            logger.error(f"❌ Erreur generale lors de la transformation pour la table {model.__tablename__}: {e}")
            return None

        '''''''''
            elif model == Deces:
               expected_columns = ['nom','prénoms','sexe','date_naissance','CP_naissance','commune_naissance','pays_naissance','date_deces','CP_deces','acte_deces']
               if not all(col in df.columns for col in expected_columns):
                   missing_cols = [col for col in expected_columns if col not in df.columns]
                   logger.error(f"❌ Colonnes manquantes dans le CSV pour deces: {missing_cols}")
                   return None  # Arrêt si colonnes manquantes
    
               # Conversions, normalisations
               df['nom'] = df['nom'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',regex=True)
               df['prenoms'] = df['prénoms'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',regex=True)
               df['sexe'] = pd.to_numeric(df['sexe'], errors='coerce').astype('Int64')
               df['date_naissance'] = df['date_naissance'].apply(convert_date)
               df['CP_naissance'] = df['CP_naissance'].astype(str)
               df['commune_naissance'] = df['commune_naissance'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',regex=True)
               df['pays_naissance'] = df['pays_naissance'].astype(str).str.upper().str.replace(r'^(LE|LA|LES)\s+', '',regex=True)
               df['date_deces'] = pd.to_datetime(df['date_deces'], errors='coerce')
               df['CP_deces'] = df['CP_deces'].astype(str)
               df['acte_deces'] = pd.to_numeric(df['acte_deces'], errors='coerce').astype('Int64')
    
               # Suppression des doublons (sur nom prenom et date_naissance)
               df.drop_duplicates(subset=['nom', 'prenoms', 'date_naissance'], keep='first', inplace=True)
    
               df = df[['nom','prenoms','sexe','date_naissance','CP_naissance','commune_naissance','pays_naissance','date_deces','CP_deces','acte_deces']]
               return df
           '''''''''
