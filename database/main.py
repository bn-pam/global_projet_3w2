import os
import logging
import glob # fonction d'aide à la recherche de fichier
from sqlalchemy import text
import pandas as pd # Ajout de l'import pandas ici pour la préparation finale
from .db_config import FILE_DIRECTORY, MODEL_TO_FILE
from .db_insert import DatabaseLoader, DataframeLoader
from .db_models import *
from .db_connection import get_engine
from dotenv import load_dotenv


load_dotenv(override=True)

#degug
print(f"DEBUG - HOST: {os.getenv('DB_HOST')}")
print(f"DEBUG - DATABASE: {os.getenv('DB_NAME')}")


# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
logger = logging.getLogger(__name__)

import os
import logging
import glob
from sqlalchemy import text
import pandas as pd
from .db_config import FILE_DIRECTORY, MODEL_TO_FILE
from .db_insert import DatabaseLoader, DataframeLoader
from .db_models import *
from .db_connection import get_engine
from dotenv import load_dotenv

load_dotenv(override=True)

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S')
logger = logging.getLogger(__name__)


# --- FONCTIONS UTILITAIRES ---

def get_latest_file_by_suffix(directory, suffix):
    """
    Cherche dans 'directory' le fichier le plus récent (alphabétiquement)
    qui se termine par 'suffix'.
    Ex: suffix='data_meteo.csv' -> Trouvera '2025-08-07_data_meteo.csv'
    """
    # Pattern de recherche : n'importe quoi (*) + le suffixe
    pattern = os.path.join(directory, f"*{suffix}")

    # Récupère tous les fichiers qui correspondent
    files = glob.glob(pattern)

    if not files:
        return None

    # L'ASTUCE : max() sur des dates YYYY-MM-DD prend forcément la plus récente !
    # '2025-08-07' > '2023-08-23'
    latest_file = max(files)

    return latest_file

# --- ÉTAPE 1 : RÉFÉRENTIELS (Villes, Magasins, Produits) ---

# --- ÉTAPE 1 : RÉFÉRENTIELS (Villes, Magasins, Produits) ---

def insert_referentiels():
    """
    ÉTAPE 1 : Insertion des données 'statiques' (Villes, Magasins, Catégories).
    Nouveau découpage pour l'asset Dagster 'insertion_referentiels'.
    """
    logger.info("🚀 ÉTAPE 1 : Insertion des référentiels (Villes, Magasins, Catégories)")
    engine = get_engine()
    db_loader = DatabaseLoader(engine)

    # 🛡️ NETTOYAGE PRÉALABLE (Cible uniquement les tables de jointures/petits référentiels)
    # On évite DELETE sur Villes et Magasins pour ne pas casser l'intégrité référentielle
    with engine.connect() as conn:
        with conn.begin():
            logger.info("🧹 Nettoyage des tables de jointures et catégories...")

            # Liste des tables à vider dans l'ordre (Enfants d'abord)
            # On utilise .__tablename__ pour être sûr du nom SQL
            tables_to_clean = [
                ProduitConditionMeteo.__tablename__,
                DataMeteoCondition.__tablename__,  # C'est celle-ci qui posait problème
                CatProduits.__tablename__,
                ConditionsMeteo.__tablename__
            ]

            for table in tables_to_clean:
                try:
                    # On vérifie si la table existe avant de tenter un DELETE
                    conn.execute(text(f"DELETE FROM {table}"))
                    logger.info(f"   ✅ Table {table} vidée.")
                except Exception as e:
                    # Si la table n'existe pas, on ignore l'erreur et on continue
                    logger.warning(f"   ⚠️ Impossible de vider {table} (elle n'existe peut-être pas encore).")

    # LISTE ORDONNÉE (Crucial pour les Foreign Keys)
    PROCESSING_ORDER = [Ville, ConditionsMeteo, CatProduits, Magasins]

    for model in PROCESSING_ORDER:
        file_suffix = MODEL_TO_FILE.get(model)
        file_path = get_latest_file_by_suffix(FILE_DIRECTORY, file_suffix)

        if file_path:
            filename = os.path.basename(file_path)
            logger.info(f"🚀 Traitement de : {filename} (pour la table {model.__tablename__})")

            loader = DataframeLoader(file_path)
            df_transformed = loader.transform(model, db_loader=db_loader)

            if df_transformed is None or df_transformed.empty:
                continue

            # 🔄 SYNCHRONISATION VIA MERGE POUR LES VILLES (Évite l'IntegrityError)
            if model == Ville:
                with engine.connect() as conn:
                    with conn.begin():
                        logger.info("🏙️  Synchronisation MERGE : Villes")
                        df_transformed.to_sql('#temp_villes', conn, if_exists='replace', index=False)
                        conn.execute(text("""
                            MERGE INTO villes AS target
                            USING #temp_villes AS source
                            ON (target.code_postal = source.code_postal)
                            WHEN MATCHED THEN 
                                UPDATE SET target.commune = source.commune
                            WHEN NOT MATCHED THEN 
                                INSERT (code_postal, commune) VALUES (source.code_postal, source.commune);
                        """))
                continue

            # **Cas Spécifique pour Magasins : Validation FK post-transformation**
            if model == Magasins:
                logger.info("Validation FK post-transformation pour Magasins...")
                valid_codes_set = db_loader.get_valid_postal_codes()

                # --- SÉCURITÉ : Vérifier si la colonne corrigée existe ---
                cp_col = 'code_postal_corrige' if 'code_postal_corrige' in df_transformed.columns else 'code_postal'

                if valid_codes_set:
                    mask_invalid = ~df_transformed[cp_col].isin(valid_codes_set)
                    inconsistent = df_transformed[mask_invalid | df_transformed[cp_col].isnull()]

                    if not inconsistent.empty:
                        logger.warning(f"‼️ {len(inconsistent)} Magasins avec CP incohérents ignorés.")

                    df_final_insert = df_transformed[~mask_invalid].copy()

                    # --- FIX : Renommage sécurisé ---
                    if cp_col == 'code_postal_corrige':
                        df_final_insert = df_final_insert.drop(columns=['code_postal']).rename(
                            columns={'code_postal_corrige': 'code_postal'}
                        )

                    # On s'assure de ne garder que les colonnes attendues par la table SQL
                    df_final_insert = df_final_insert[['adresse', 'code_postal', 'ville', 'telephone', 'url']]

                    # 🔄 SYNCHRONISATION VIA MERGE POUR LES MAGASINS (Évite l'erreur DELETE sur FK ventes)
                    with engine.connect() as conn:
                        with conn.begin():
                            logger.info("🏪 Synchronisation MERGE : Magasins")
                            df_final_insert.to_sql('#temp_magasins', conn, if_exists='replace', index=False)
                            conn.execute(text("""
                                MERGE INTO magasins AS target
                                USING #temp_magasins AS source
                                ON (target.adresse = source.adresse AND target.code_postal = source.code_postal)
                                WHEN MATCHED THEN 
                                    UPDATE SET target.telephone = source.telephone, target.url = source.url
                                WHEN NOT MATCHED THEN 
                                    INSERT (adresse, code_postal, ville, telephone, url) 
                                    VALUES (source.adresse, source.code_postal, source.ville, source.telephone, source.url);
                            """))

                else:
                    logger.warning("⚠️ Validation FK impossible (DB), nettoyage minimal avant insertion.")
                    df_fallback = df_transformed.copy()
                    if 'code_postal_corrige' in df_fallback.columns:
                        df_fallback = df_fallback.drop(columns=['code_postal']).rename(
                            columns={'code_postal_corrige': 'code_postal'}
                        )
                    db_loader.insert_data(model, df_fallback[['adresse', 'code_postal', 'ville', 'telephone', 'url']])

            else:
                # Pour les autres modèles (CatProduits, ConditionsMeteo)
                # On peut utiliser insert_data car on a fait un DELETE préalable pour ces tables spécifiques
                db_loader.insert_data(model, df_transformed)

    # Table de liaison Produits <-> Conditions
    populate_match_produits_conditions(engine, db_loader)


# --- ÉTAPE 2 : MÉTÉO ACTUELLE (Filtrage Incrémental) ---

def insert_meteo_data():
    """
    ÉTAPE 2 : Insertion de la météo du jour avec FULL REFRESH.
    Nouveau découpage pour l'asset Dagster 'insertion_meteo_actuelle'.
    """
    logger.info("🚀 ÉTAPE 2 : Insertion de la météo quotidienne (Anti-Join)")
    engine = get_engine()
    db_loader = DatabaseLoader(engine)
    # DELETE PRÉALABLE pour éviter les doublons (on peut aussi faire un upsert, mais ici on part sur du full refresh pour la météo)
    table_meteo = DataMeteo.__tablename__
    query = f"DELETE FROM {table_meteo}"  # table_meteo est récupéré dynamiquement dans le code de filtrage
    with engine.connect() as conn:
        logger.info(f"🧹 Nettoyage de la table {table_meteo} avant insertion...")
        conn.execute(text(query))
        conn.commit()
        logger.info(f"🧹 Nettoyage de la table {table_meteo} effectué !")

    file_path = get_latest_file_by_suffix(FILE_DIRECTORY, MODEL_TO_FILE.get(DataMeteo))
    
    if file_path:
        loader = DataframeLoader(file_path)
        df_transformed = loader.transform(DataMeteo, db_loader=db_loader)

        if df_transformed is not None:
            key_columns = ['code_postal', 'date', 'request_date']
            logger.info(f"🔍 Traitement DataMeteo : Déduplication et Filtrage Incrémental...")

            # 1. Déduplication interne (CSV seul)
            df_clean = df_transformed.drop_duplicates(subset=key_columns, keep='first')

            # 2. FILTRAGE CONTRE LA BDD (L'étape anti-doublon)
            dates_csv = df_clean['date'].astype(str).unique()
            if len(dates_csv) > 0:
                dates_sql = "', '".join(dates_csv)
                try:
                    table_meteo = DataMeteo.__tablename__  # Récupère "data_meteo" automatiquement
                    query = f"SELECT code_postal, date, request_date FROM {table_meteo} WHERE date IN ('{dates_sql}')"
                    df_existants = pd.read_sql(query, con=engine)

                    if not df_existants.empty:
                        # Conversion pour comparaison propre
                        for col in ['date', 'request_date']:
                            df_clean[col] = pd.to_datetime(df_clean[col])
                            df_existants[col] = pd.to_datetime(df_existants[col])

                        # ANTI-JOIN : On ne garde que ce qui n'est pas déjà en base
                        df_merge = pd.merge(df_clean, df_existants, on=key_columns, how='left', indicator=True)
                        df_final_insert = df_merge[df_merge['_merge'] == 'left_only'].drop(columns=['_merge'])
                        logger.info(f"   ⏭️ {len(df_clean) - len(df_final_insert)} lignes déjà en base ignorées.")
                    else:
                        df_final_insert = df_clean

                    if not df_final_insert.empty:
                        db_loader.insert_data(DataMeteo, df_final_insert)
                        # Taggage météo avec les conditions
                        populate_match_data_meteo_conditions(engine, db_loader, df_new_meteo=df_final_insert)
                except Exception as e:
                    logger.error(f"⚠️ Erreur filtrage SQL : {e}")


# --- ÉTAPE 3 : BIG DATA (Parquet) ---

def insert_stats_climat():
    """
    ÉTAPE 3 : Insertion des statistiques historiques (Big Data).
    Nouveau découpage pour l'asset Dagster 'insertion_meteo_stats'.
    """
    logger.info("🚀 ÉTAPE 3 : Traitement Big Data (Stats Climatiques)")
    engine = get_engine()
    db_loader = DatabaseLoader(engine)
    # Appel de ta fonction de traitement Parquet
    process_historical_stats(engine, db_loader, FILE_DIRECTORY)

# --- FONCTIONS DE PEUPLEMENT (Jointures & Big Data) ---

#--------TABLES DE JOINTURE --------#
def populate_match_produits_conditions(engine, db_loader: DatabaseLoader):
    """
    Peuple la table de jointure match_produits_conditions_meteo en liant
    cat_produits et conditions_meteo sur la colonne 'type_condition'.
    """
    logger.info("--- Début Peuplement Table Jointure: match_produits_conditions_meteo ---")

    # Vérifier que les modèles nécessaires sont importés
    if 'CatProduits' not in globals() or 'ConditionsMeteo' not in globals() or 'ProduitConditionMeteo' not in globals():
         logger.error("❌ Modèles CatProduits, ConditionsMeteo ou ProduitConditionMeteo non importés/définis.")
         return

    try:
        # 1. Lire cat_produits depuis la DB (ID et type_condition)
        logger.info("   Lecture de cat_produits depuis la DB...")
        # Utilisation de pd.read_sql pour lire directement dans un DataFrame
        # Assurez-vous que les noms de table et colonnes sont corrects
        query_cat_prod = f"SELECT id, type_condition FROM {CatProduits.__tablename__}"
        df_cat_prod = pd.read_sql(query_cat_prod, engine)
        # Renommer la colonne id pour éviter les conflits lors du merge
        df_cat_prod = df_cat_prod.rename(columns={'id': 'cat_produit_id_source'}) # Nouveau nom temporaire
        logger.info(f"      {len(df_cat_prod)} enregistrements lus depuis cat_produits.")

        if df_cat_prod.empty:
            logger.warning("   La table cat_produits est vide ou n'a pas pu être lue. Arrêt.")
            return

        # 2. Lire conditions_meteo depuis la DB (ID et type_condition)
        logger.info("   Lecture de conditions_meteo depuis la DB...")
        query_cond_meteo = f"SELECT id, type_condition FROM {ConditionsMeteo.__tablename__}"
        df_cond_meteo = pd.read_sql(query_cond_meteo, engine)
        # Renommer la colonne id
        df_cond_meteo = df_cond_meteo.rename(columns={'id': 'condition_meteo_id_source'}) # Nouveau nom temporaire
        logger.info(f"      {len(df_cond_meteo)} enregistrements lus depuis conditions_meteo.")

        if df_cond_meteo.empty:
            logger.warning("   La table conditions_meteo est vide ou n'a pas pu être lue. Arrêt.")
            return

        # 3. Joindre les deux DataFrames sur 'type_condition'
        logger.info("   Jointure des données sur 'type_condition'...")
        df_merged = pd.merge(
            df_cat_prod,
            df_cond_meteo,
            on='type_condition', # Colonne commune pour la jointure
            how='inner'         # 'inner' ne garde que les correspondances exactes
        )
        logger.info(f"      {len(df_merged)} correspondances trouvées.")

        if df_merged.empty:
            logger.info("   Aucune correspondance trouvée entre cat_produits et conditions_meteo sur type_condition.")
            return

        # 4. Préparer le DataFrame pour l'insertion dans la table de jointure
        logger.info("   Préparation du DataFrame final pour l'insertion...")
        # Sélectionner uniquement les colonnes d'ID
        df_join = df_merged[['cat_produit_id_source', 'condition_meteo_id_source']]

        # *** AJUSTER LES NOMS DE COLONNES ICI SI NÉCESSAIRE ***
        # Renommer les colonnes pour correspondre aux noms exacts dans la table ProduitConditionMeteo
        df_join = df_join.rename(columns={
            'cat_produit_id_source': 'cat_produit_id',       # Nom de la colonne FK dans ProduitConditionMeteo
            'condition_meteo_id_source': 'condition_meteo_id'  # Nom de la colonne FK dans ProduitConditionMeteo
        })

        # Supprimer les doublons potentiels (sécurité)
        df_join = df_join.drop_duplicates()
        logger.info(f"      {len(df_join)} paires uniques prêtes pour l'insertion.")

        # 5. Insérer dans la table de jointure
        if not df_join.empty:
             # Utiliser db_loader pour insérer, en passant le modèle de la table de jointure
             db_loader.insert_data(ProduitConditionMeteo, df_join)
        else:
             logger.info("   DataFrame final vide après suppression des doublons.")

    except Exception as e:
        logger.exception(f"❌ Erreur lors du peuplement de {ProduitConditionMeteo.__tablename__}") # logger.exception

    logger.info("--- Fin Peuplement Table Jointure: match_produits_conditions_meteo ---")


def populate_match_data_meteo_conditions(engine, db_loader: DatabaseLoader, df_new_meteo=None):
    """
    Peuple la table de jointure match_data_meteo_conditions_meteo en évaluant
    les données de data_meteo par rapport aux seuils de conditions_meteo.

    PARAMETRE AJOUTÉ : df_new_meteo (DataFrame des nouvelles données météo pour filtrage)
    """
    logger.info("--- Début Peuplement Table Jointure: match_data_meteo_conditions_meteo ---")

    if 'DataMeteo' not in globals() or 'ConditionsMeteo' not in globals() or 'DataMeteoCondition' not in globals():
        logger.error("❌ Modèles DataMeteo, ConditionsMeteo ou DataMeteoCondition non importés/définis.")
        return

    try:
        # ✨ AJOUT : Vidage de la table avant recalcul
        with engine.connect() as conn:
            logger.info(f"   🧹 Nettoyage de la table {DataMeteoCondition.__tablename__}...")
            conn.execute(text(f"DELETE FROM {DataMeteoCondition.__tablename__}"))
            conn.commit()

        # ==============================================================================
        # 🟢 AJOUT : LOGIQUE INCRÉMENTALE (On prépare le filtre SQL)
        # ==============================================================================
        where_clause = ""

        # Si on a reçu des données fraîches (df_new_meteo), on filtre dessus
        if df_new_meteo is not None and not df_new_meteo.empty:
            logger.info(f"🚀 Mode Incrémental activé : Traitement des {len(df_new_meteo)} nouvelles lignes.")

            # On récupère les dates uniques pour construire le filtre SQL
            dates_insert = df_new_meteo['date'].astype(str).unique()

            if len(dates_insert) > 0:
                dates_sql = "', '".join(dates_insert)
                # On ne sélectionnera que les lignes de ces dates
                where_clause = f"WHERE date IN ('{dates_sql}')"
            else:
                logger.warning("⚠️ DataFrame nouveau mais sans dates valides ? On arrête par sécurité.")
                return
        else:
            # 💡 MODIFICATION : Au lieu de return, on passe en mode GLOBAL si pas de nouvelles données
            # Cela permet de rafraîchir la table même si l'insertion météo a été skippée (doublons BDD)
            logger.info("ℹ️ Pas de nouvelles données météo fournies. Passage en mode RECALCUL GLOBAL.")
            where_clause = ""

        # ==============================================================================
        # 1. Lire les données météo (AVEC LE FILTRE AJOUTÉ)
        # ==============================================================================
        logger.info("   Lecture de data_meteo depuis la DB...")

        # Ta liste exacte de colonnes
        meteo_cols_to_read = ['id', 'temp_day', 'humidity', 'pop', 'wind_speed', 'rain', 'snow', 'clouds']

        # 🟢 MODIFICATION ICI : On ajoute {where_clause} à la fin de la requête
        query_data_meteo = f"SELECT {', '.join(meteo_cols_to_read)} FROM {DataMeteo.__tablename__} {where_clause}"

        df_meteo = pd.read_sql(query_data_meteo, engine)
        df_meteo = df_meteo.rename(columns={'id': 'data_meteo_id_source'})
        logger.info(f"      {len(df_meteo)} enregistrements à traiter (filtrés).")

        if df_meteo.empty:
            logger.warning("   Aucune donnée météo trouvée pour ces dates. Arrêt.")
            return

        # ==============================================================================
        # 2. Lire les conditions météo (TON CODE D'ORIGINE INCHANGÉ)
        # ==============================================================================
        logger.info("   Lecture de conditions_meteo depuis la DB...")
        cond_cols_to_read = ['id', 'champ_meteo', 'seuil_min', 'seuil_max']
        query_conditions = f"SELECT {', '.join(cond_cols_to_read)} FROM {ConditionsMeteo.__tablename__}"
        df_cond = pd.read_sql(query_conditions, engine)
        df_cond = df_cond.rename(columns={'id': 'condition_meteo_id_source'})
        logger.info(f"      {len(df_cond)} conditions lues depuis conditions_meteo.")

        if df_cond.empty:
            logger.warning("   La table conditions_meteo est vide. Arrêt.")
            return

        # Préparer les seuils
        df_cond['seuil_min'] = pd.to_numeric(df_cond['seuil_min'], errors='coerce').fillna(float('-inf'))
        df_cond['seuil_max'] = pd.to_numeric(df_cond['seuil_max'], errors='coerce').fillna(float('inf'))

        # ==============================================================================
        # 3. Évaluation des conditions (TON CODE D'ORIGINE INCHANGÉ)
        # ==============================================================================
        logger.info("   Évaluation des conditions...")
        all_matches_list = []

        # Ton mapping exact
        champ_to_col_map = {
            'temperature': 'temp_day',
            'temp_day': 'temp_day',
            'humidity': 'humidity',
            'pluie': 'pop',
            'pop': 'pop',
            'vent': 'wind_speed',
            'wind_speed': 'wind_speed',
            'rain': 'rain',
            'snow': 'snow',
            'clouds': 'clouds',
        }

        # Itérer sur chaque type de champ météo défini dans conditions_meteo
        for champ, col_data_meteo in champ_to_col_map.items():
            logger.debug(f"      Traitement du champ: '{champ}' (colonne data_meteo: '{col_data_meteo}')...")
            df_cond_filtered = df_cond[df_cond['champ_meteo'] == champ]

            # Si aucune condition n'existe pour ce champ, passer au suivant
            if df_cond_filtered.empty:
                logger.debug(f"         Aucune condition définie pour '{champ}'.")
                continue

            # S'assurer que la colonne correspondante existe dans df_meteo
            if col_data_meteo not in df_meteo.columns:
                logger.warning(f"         Colonne '{col_data_meteo}' non trouvée. Impossible d'évaluer.")
                continue

            try:
                # Jointure croisée
                df_cross = pd.merge(df_meteo[['data_meteo_id_source', col_data_meteo]],
                                    df_cond_filtered[['condition_meteo_id_source', 'seuil_min', 'seuil_max']],
                                    how='cross')
            except Exception as e_merge:
                logger.error(f"         Erreur jointure croisée '{champ}': {e_merge}.")
                continue

            # Filtrer les lignes où la condition est remplie
            # Gérer les NaN potentiels dans la colonne de données météo
            val_numeric = pd.to_numeric(df_cross[col_data_meteo], errors='coerce')

            condition_met = (
                    val_numeric.notna() &
                    (df_cross[col_data_meteo] >= df_cross['seuil_min']) &
                    (df_cross[col_data_meteo] <= df_cross['seuil_max'])
            )

            # 🛡️ AJOUT : Filtre pour éviter de matcher le 0.0 (ex: Neige=0 qui matche seuil [0, 10])
            if champ in ['pop', 'pluie', 'rain', 'snow', 'vent', 'wind_speed']:
                condition_met = condition_met & (df_cross[col_data_meteo] > 0)

            df_matches_champ = df_cross[condition_met]

            # Sélectionner uniquement les IDs
            if not df_matches_champ.empty:
                ids_to_add = df_matches_champ[['data_meteo_id_source', 'condition_meteo_id_source']]
                all_matches_list.append(ids_to_add)
                logger.debug(f"         {len(ids_to_add)} correspondances trouvées pour '{champ}'.")

        # ==============================================================================
        # 4. Insertion (TON CODE D'ORIGINE INCHANGÉ)
        # ==============================================================================
        if not all_matches_list:
            logger.info("   Aucune correspondance trouvée.")
            return

        logger.info("   Combinaison des résultats...")
        df_all_matches = pd.concat(all_matches_list, ignore_index=True)

        logger.info("   Préparation du DataFrame final pour l'insertion...")
        df_join = df_all_matches.rename(columns={
            'data_meteo_id_source': 'data_meteo_id',  # Nom FK dans DataMeteoCondition
            'condition_meteo_id_source': 'condition_meteo_id'  # Nom FK dans DataMeteoCondition
        })

        # Supprimer les doublons stricts
        df_join = df_join.drop_duplicates()
        logger.info(f"      {len(df_join)} paires uniques prêtes pour l'insertion.")

        # 6. Insérer dans la table de jointure
        if not df_join.empty:
            # Utiliser db_loader pour insérer, en passant le modèle DataMeteoCondition
            db_loader.insert_data(DataMeteoCondition, df_join)
            logger.info(f"   ✅ Insertion terminée avec succès.")
        else:
            logger.info("   DataFrame final vide.")

    except Exception as e:
        logger.exception(f"❌ Erreur lors du peuplement de {DataMeteoCondition.__tablename__}")

    logger.info("--- Fin Peuplement Table Jointure: match_data_meteo_conditions_meteo ---")

def process_historical_stats(engine, db_loader: DatabaseLoader, file_directory: str):
    """
    Fonction Spéciale :
    Lit le dernier fichier Parquet disponible (meteo_bigdata_*.parquet) et l'intègre.
    """
    logger.info("--- 🌩️ Début Traitement Big Data : Stats Climatiques ---")

    # On cherche tout ce qui ressemble à "meteo_bigdata_*.parquet" dans le dossier grâce à la fonction glob
    pattern = os.path.join(file_directory, "meteo_bigdata_*.parquet")
    files = glob.glob(pattern)

    if not files:
        logger.warning(f"⚠️ Aucun fichier Parquet trouvé avec le motif : {pattern}. Agrégation annulée.")
        return

    # On prend le fichier le plus récent (au cas où il y en a plusieurs)
    parquet_path = max(files, key=os.path.getctime)

    filename = os.path.basename(parquet_path)
    logger.info(f"   📂 Fichier trouvé et sélectionné : {filename}")

    try:
        # Lecture optimisée
        logger.info(f"   Lecture du fichier Parquet...")
        cols_needed = ['AAAAMMJJ', 'CODE_DEPT', 'TM', 'RR', 'TN', 'TX']
        df_parquet = pd.read_parquet(parquet_path, columns=cols_needed)

        # Préparation (Mois)
        logger.info("   Transformation Big Data (Extraction mois, année)...")
        df_parquet['dt'] = pd.to_datetime(df_parquet['AAAAMMJJ'], format='%Y%m%d', errors='coerce')
        df_parquet['mois'] = df_parquet['dt'].dt.month
        df_parquet['annee'] = df_parquet['dt'].dt.year

        # Extraction du Numéro de Semaine
        logger.info("   Transformation (Calcul des semaines)...")
        df_parquet['dt'] = pd.to_datetime(df_parquet['AAAAMMJJ'], format='%Y%m%d', errors='coerce')
        df_parquet['semaine'] = df_parquet['dt'].dt.isocalendar().week.astype(int)

        # 2. RÈGLE D'AGRÉGATION HEBDOMADAIRE
        logger.info("   Agrégation par Dept/Semaine...")
        df_parquet['CODE_DEPT'] = df_parquet['CODE_DEPT'].astype(str).str.zfill(2)

        df_agg = df_parquet.groupby(['CODE_DEPT', 'semaine', 'annee']).agg({
            'TM': 'mean', 'RR': 'mean', 'TN': 'min', 'TX': 'max'
        }).reset_index()

        # Renommer les colonnes pour plus de clarté et correspondance avec la table stats_climat
        df_agg = df_agg.rename(columns={
            'TM': 'temp_moy_hist', 'RR': 'pluie_moy_hist',
            'TN': 'temp_min_record', 'TX': 'temp_max_record'
        })

        # Arrondir les moyennes à 2 décimales pour plus de lisibilité et alléger la taille des données
        df_agg = df_agg.round({
            'temp_moy_hist': 2,
            'pluie_moy_hist': 2
        })

        # 5. MAPPING GEOGRAPHIQUE
        logger.info("   Récupération des Villes pour le mapping...")
        df_villes = pd.read_sql(f"SELECT code_postal FROM {Ville.__tablename__}", engine)

        if df_villes.empty:
            logger.warning("   Aucune ville en base. Impossible de lier les stats.")
            return

        df_villes = df_villes.drop_duplicates(subset=['code_postal'])
        df_villes['CODE_DEPT'] = df_villes['code_postal'].astype(str).str.zfill(5).str[:2]

        logger.info("   Jointure Stats -> Villes...")
        df_final = pd.merge(df_villes, df_agg, on='CODE_DEPT', how='inner')

        # 6. INSERTION
        cols_finales = ['code_postal', 'semaine', 'annee', 'temp_moy_hist', 'pluie_moy_hist', 'temp_min_record',
                        'temp_max_record']
        df_to_insert = df_final[cols_finales].copy()
        df_to_insert = df_to_insert.drop_duplicates(subset=['code_postal', 'semaine', 'annee'])

        # --- STRATÉGIE UPSERT (HISTORISATION SANS DOUBLONS) ---
        from sqlalchemy import text

        # 1. On crée une table temporaire pour charger les nouvelles données du fichier
        # Sur SQL Server, les tables commençant par # sont temporaires et locales à la connexion
        with engine.begin() as connection:
            logger.info("   🏗️ Préparation de la table temporaire...")
            connection.execute(text("""
                        CREATE TABLE #temp_stats (
                            code_postal VARCHAR(10),
                            semaine INT,
                            annee INT,
                            temp_moy_hist FLOAT,
                            pluie_moy_hist FLOAT,
                            temp_min_record FLOAT,
                            temp_max_record FLOAT
                        )
                    """))

            # 2. Insertion massive dans la table temporaire
            # C'est très rapide car il n'y a pas d'index ni de contraintes ici
            df_to_insert.to_sql('#temp_stats', connection, if_exists='append', index=False)

            # 3. La Magie du MERGE (L'Upsert de SQL Server)
            # On compare la table cible avec la table temp sur la clé (code_postal, semaine, annee)
            logger.info("   🔄 Synchronisation (MERGE) des statistiques...")
            upsert_query = text("""
                        MERGE INTO stats_climat AS target
                        USING #temp_stats AS source
                        ON (target.code_postal = source.code_postal 
                            AND target.semaine = source.semaine 
                            AND target.annee = source.annee)

                        -- SI MATCH : On met à jour (au cas où les relevés ont été affinés)
                        WHEN MATCHED THEN
                            UPDATE SET 
                                target.temp_moy_hist = source.temp_moy_hist,
                                target.pluie_moy_hist = source.pluie_moy_hist,
                                target.temp_min_record = source.temp_min_record,
                                target.temp_max_record = source.temp_max_record

                        -- SI PAS DE MATCH : C'est une nouvelle semaine/année, on insère
                        WHEN NOT MATCHED THEN
                            INSERT (code_postal, semaine, annee, temp_moy_hist, pluie_moy_hist, temp_min_record, temp_max_record)
                            VALUES (source.code_postal, source.semaine, source.annee, source.temp_moy_hist, source.pluie_moy_hist, source.temp_min_record, source.temp_max_record);
                    """)

            result = connection.execute(upsert_query)
            logger.info(f"   ✅ Synchronisation terminée (Historique préservé).")

    except Exception as e:
        logger.exception(f"❌ Erreur lors du traitement Big Data : {e}")

    logger.info("--- Fin Traitement Big Data ---")

def main():
    """Fonction principale pour exécuter tout le pipeline d'un coup."""
    logger.info("🏁 Démarrage du Workflow d'insertion complet.")
    engine = get_engine()
    if engine is None: return

    db_loader = DatabaseLoader(engine)
    db_loader.create_tables()

    # Orchestration des briques factorisées
    insert_referentiels() # insertion des référentiels (villes, magasins, catégories), avec deletions préalable des données déjà présentes pour éviter les doublons
    insert_meteo_data() # insertion de la météo du jour, avec deletions préalable des données météo déjà présentes pour éviter les doublons
    insert_stats_climat() # fonction insertion big data des historiques météo

    logger.info("✅ Pipeline terminé avec succès.")

if __name__ == "__main__":
    main()