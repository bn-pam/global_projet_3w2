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

def process_model(model, db_loader: DatabaseLoader, file_directory: str):
    """Fonction pour traiter un modèle : chargement, transformation et insertion.
    RETOURNE : Le DataFrame des données qui ont été réellement insérées (ou None).
    """
    df_final_insert = None  # initialisation de la variable de retour

    try:
        file_name = MODEL_TO_FILE.get(model)
        if file_name is None:
            # Utilise le nom de la table comme fallback pour le nom de fichier
            file_name = f"{model.__tablename__}.csv"
            logger.warning(f"⚠️ Aucun fichier spécifié pour {model.__name__} dans MODEL_TO_FILE. Tentative avec '{file_name}'.")

        file_path = os.path.join(file_directory, file_name)

        if not os.path.exists(file_path):
            logger.error(f"❌ Fichier introuvable pour {model.__name__}: {file_path}")
            return # Arrêter le traitement pour ce modèle

        logger.info(f"Chargement depuis : {file_path}")
        df_loader = DataframeLoader(file_path)
        if df_loader.df is None:
            logger.error(f"❌ Echec du chargement du fichier {file_path} pour {model.__name__}.")
            return # Arrêter si le chargement échoue

        # --- Transformation ---
        logger.info(f"Transformation pour {model.__name__}...")
        # Appel simple, sans arguments supplémentaires (la version modifiée de transform n'en a plus besoin)
        #df_transformed = df_loader.transform(model)
        df_transformed = df_loader.transform(model, db_loader=db_loader)

        if df_transformed is None:
            logger.warning(f"⚠️ La transformation a échoué ou n'a retourné aucune donnée pour {model.__tablename__}.")
            # Pas besoin de continuer si la transformation échoue
            return

        # --- Validation et Préparation Finale ---
        if model == DataMeteo:
            key_columns = ['code_postal', 'date', 'request_date']
            logger.info(f"🔍 Traitement DataMeteo : Déduplication et Filtrage Incrémental...")

            # 1. Déduplication interne (CSV seul) - On garde votre logique
            initial_rows = len(df_transformed)
            df_clean = df_transformed.drop_duplicates(subset=key_columns, keep='first')

            deduplicated_rows = initial_rows - len(df_clean)
            if deduplicated_rows > 0:
                logger.info(f"   🧹 Nettoyage CSV : {deduplicated_rows} doublons internes supprimés.")

            # 2. FILTRAGE CONTRE LA BDD (L'étape manquante !)
            if not df_clean.empty:
                # On récupère les dates du fichier pour limiter la requête SQL
                dates_csv = df_clean['date'].astype(str).unique()

                # S'il y a trop de dates, on évite de faire exploser la requête SQL
                if len(dates_csv) > 0:
                    dates_sql = "', '".join(dates_csv)
                    logger.info(f"   🛡️ Vérification en base pour {len(dates_csv)} date(s)...")

                # On interroge la base pour voir ce qui existe déjà
                try:
                    query = f"SELECT code_postal, date, request_date FROM DataMeteo WHERE date IN ('{dates_sql}')"
                    df_existants = pd.read_sql(query, con=engine)  # Assurez-vous que 'engine' est accessible ici

                    if not df_existants.empty:
                        # Conversion sécurisée pour la comparaison
                        for col in ['date', 'request_date']:
                            df_clean[col] = pd.to_datetime(df_clean[col])
                            df_existants[col] = pd.to_datetime(df_existants[col])

                        # ANTI-JOIN : (Ce qu'on a) MOINS (Ce qui est en base)
                        df_merge = pd.merge(
                            df_clean,
                            df_existants,
                            on=key_columns,
                            how='left',
                            indicator=True
                        )

                        # On ne garde que les 'left_only' (Nouveaux)
                        df_final_insert = df_merge[df_merge['_merge'] == 'left_only'].drop(columns=['_merge'])

                        nb_ignores = len(df_clean) - len(df_final_insert)
                        if nb_ignores > 0:
                            logger.info(f"   ⏭️ {nb_ignores} lignes ignorées car DÉJÀ en base.")
                    else:
                        df_final_insert = df_clean
                except Exception as e:
                    logger.warning(f"⚠️ Erreur vérification SQL ({e}). On tente l'insertion complète.")
                    df_final_insert = df_clean
            else:
                df_final_insert = df_clean

        # **Cas Spécifique pour Magasins : Validation FK post-transformation**
        elif model == Magasins:
            logger.info("Validation FK post-transformation pour Magasins...")
            # Utilisation de la méthode ajoutée à db_loader
            valid_codes_set = db_loader.get_valid_postal_codes()

            if not valid_codes_set:
                logger.warning(
                    "⚠️ Impossible de récupérer les codes postaux valides depuis la DB. Validation FK pour Magasins sautée.")
                # Si on ne peut pas valider, on continue prudemment mais on logge
                # On utilise copy() pour éviter les SettingWithCopyWarning potentiels
                df_validated = df_transformed.copy()
                # Important: S'assurer que code_postal_corrige existe même si la validation est sautée
                # Si elle n'existe pas car la transfo n'a pas eu lieu, la créer depuis code_postal original
                if 'code_postal_corrige' not in df_validated.columns and 'code_postal' in df_validated.columns:
                    logger.info("Création de 'code_postal_corrige' depuis 'code_postal' car validation sautée.")
                    df_validated['code_postal_corrige'] = df_validated['code_postal']
                elif 'code_postal_corrige' not in df_validated.columns:
                    logger.error(
                        "❌ Ni 'code_postal_corrige' ni 'code_postal' trouvés après transformation (validation sautée).")
                    return  # Impossible de continuer sans colonne code postal

            else:
                # Validation sur la colonne corrigée
                # S'assurer que la colonne existe avant de valider
                if 'code_postal_corrige' not in df_transformed.columns:
                    logger.error(
                        "❌ Colonne 'code_postal_corrige' manquante avant validation FK. Vérifiez l'étape de transformation.")
                    return  # Arrêter si la colonne essentielle manque

                mask_invalid = ~df_transformed['code_postal_corrige'].isin(valid_codes_set)
                mask_null = df_transformed['code_postal_corrige'].isnull()
                mask_inconsistent = mask_invalid | mask_null

                inconsistent = df_transformed[mask_inconsistent]
                if not inconsistent.empty:
                    logger.warning(
                        f"‼️ {len(inconsistent)} Magasins avec CP incohérents ou nuls (après mapping) ne seront pas insérés:")
                    # Afficher quelques exemples pour le débogage
                    log_cols = ['adresse', 'ville', 'code_postal_corrige']
                    # Inclure 'code_postal' original s'il existe pour comparaison
                    if 'code_postal' in inconsistent.columns:
                        log_cols.insert(2, 'code_postal')
                    logger.warning(inconsistent[log_cols].head().to_string())

                    # Garder seulement les lignes valides - Utiliser .copy() pour être sûr
                    df_validated = df_transformed[~mask_inconsistent].copy()
                else:
                    logger.info(
                        "✅ Tous les codes postaux Magasins (après mapping) sont cohérents avec la table Villes.")
                    # Utiliser .copy() pour éviter les SettingWithCopyWarning potentiels
                    df_validated = df_transformed.copy()

            # Préparation du DataFrame final pour l'insertion (Magasins)
            if not df_validated.empty:
                # Colonnes exactes attendues par la table DB Magasins
                final_columns_db = ['adresse', 'code_postal', 'ville', 'telephone', 'url']

                # Créer une copie pour travailler dessus et éviter les warnings
                df_to_prepare = df_validated.copy()

                # --- DÉBUT DE LA CORRECTION ---
                # 1. Vérifier si la colonne 'code_postal' originale existe encore
                if 'code_postal' in df_to_prepare.columns:
                    # Si oui, et si 'code_postal_corrige' existe aussi (ce qui devrait être le cas ici)
                    if 'code_postal_corrige' in df_to_prepare.columns:
                        logger.debug(
                            "Suppression de la colonne 'code_postal' originale avant renommage de 'code_postal_corrige'.")
                        # La supprimer pour éviter le conflit lors du renommage
                        df_to_prepare = df_to_prepare.drop(columns=['code_postal'])
                    else:
                        # Cas étrange: code_postal existe mais code_postal_corrige manque après validation?
                        logger.warning(
                            "⚠️ Colonne 'code_postal' originale présente, mais 'code_postal_corrige' manquante après validation. Utilisation de 'code_postal' original.")
                        # Dans ce cas, on ne renomme rien, on utilisera directement 'code_postal'
                        pass  # On garde la colonne 'code_postal' existante

                # 2. Renommer 'code_postal_corrige' en 'code_postal' (si elle existe)
                #    Cette opération est maintenant sûre car l'ancienne 'code_postal' a été supprimée si nécessaire.
                if 'code_postal_corrige' in df_to_prepare.columns:
                    df_final_insert = df_to_prepare.rename(columns={'code_postal_corrige': 'code_postal'})
                else:
                    # Si 'code_postal_corrige' n'existait pas (cf warning précédent), df_to_prepare contient déjà 'code_postal'
                    df_final_insert = df_to_prepare

                # 3. Vérifier si toutes les colonnes finales nécessaires existent maintenant dans df_final_insert
                missing_final_cols = [col for col in final_columns_db if col not in df_final_insert.columns]
                if missing_final_cols:
                    logger.error(
                        f"❌ Erreur Critique: Colonnes finales {missing_final_cols} manquantes APRÈS renommage/préparation pour l'insertion dans {model.__tablename__}.")
                    logger.debug(f"Colonnes disponibles : {df_final_insert.columns.tolist()}")
                    return  # Arrêter si les colonnes manquent

                # 4. Sélectionner UNIQUEMENT les colonnes finales dans le bon ordre
                #    Cette étape garantit aussi qu'on n'a qu'une seule colonne 'code_postal' (celle qu'on veut)
                df_final_insert = df_final_insert[final_columns_db]

                logger.info(f"Préparé {len(df_final_insert)} enregistrements Magasins valides pour l'insertion.")
                logger.debug(
                    f"Colonnes finales pour insertion: {df_final_insert.columns.tolist()}")  # Log pour vérifier
            else:
                logger.info("Aucun enregistrement Magasin valide à insérer après validation.")
                # Créer un DataFrame vide avec les bonnes colonnes pour éviter erreur à l'insertion
                # S'assurer que les colonnes correspondent à final_columns_db
                df_final_insert = pd.DataFrame(columns=['adresse', 'code_postal', 'ville', 'telephone',
                                                        'url'])  # Utiliser final_columns_db serait mieux
                # df_final_insert = pd.DataFrame(columns=final_columns_db) # Alternative plus robuste

            # À ce stade, df_final_insert ne devrait plus avoir de colonnes dupliquées
            # et est prêt pour l'appel à db_inserter.insert_data(df_final_insert, model.__tablename__)

        # **Pour tous les autres modèles**
        else:
            # On suppose que df_transformed a déjà les bonnes colonnes après transform()
            # (Vérifier la méthode transform pour les autres modèles si nécessaire)
            df_final_insert = df_transformed
            if df_final_insert is not None and not df_final_insert.empty:
                 logger.info(f"Préparé {len(df_final_insert)} enregistrements {model.__name__} pour l'insertion.")


        # --- Insertion ---
        # Insérer seulement si df_final_insert n'est pas None et n'est pas vide
        if df_final_insert is not None and not df_final_insert.empty:
            db_loader.insert_data(model, df_final_insert)
            return df_final_insert  # Retourner le DataFrame inséré
        else:
            logger.info(f"Aucune donnée finale à insérer pour {model.__tablename__}.")
            return None

    except Exception as e:
        # Utilisation de logger.exception pour inclure la traceback
        logger.exception(f"❌ Erreur inattendue lors du traitement complet du modèle {model.__name__}: {e}")
        return None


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
            # Si pas de nouvelles données, on arrête tout pour ne pas créer de doublons ou tout recalculer
            logger.info("💤 Pas de nouvelles données météo fournies. Jointure ignorée.")
            return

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
            # Gérer les NaN potentiels dans la colonne de données météo (une comparaison avec NaN est toujours False)
            condition_met = (
                    pd.to_numeric(df_cross[col_data_meteo], errors='coerce').notna() &
                    (df_cross[col_data_meteo] >= df_cross['seuil_min']) &
                    (df_cross[col_data_meteo] <= df_cross['seuil_max'])
            )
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
            'data_meteo_id_source': 'data_meteo_id',       # Nom FK dans DataMeteoCondition
            'condition_meteo_id_source': 'condition_meteo_id'  # Nom FK dans DataMeteoCondition
        })

        # Supprimer les doublons stricts (une même ligne météo peut matcher la même condition via des seuils différents ?)
        df_join = df_join.drop_duplicates()
        logger.info(f"      {len(df_join)} paires uniques prêtes pour l'insertion.")

        # 6. Insérer dans la table de jointure
        if not df_join.empty:
             # Utiliser db_loader pour insérer, en passant le modèle DataMeteoCondition
             db_loader.insert_data(DataMeteoCondition, df_join)
        else:
            logger.info("   DataFrame final vide.")

    except Exception as e:
        logger.exception(f"❌ Erreur lors du peuplement de {DataMeteoCondition.__tablename__}")

    logger.info("--- Fin Peuplement Table Jointure: match_data_meteo_conditions_meteo ---")

def process_historical_stats(engine, db_loader: DatabaseLoader, file_directory: str):
    """
    Fonction Spéciale Examen :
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

        # Adapte ces colonnes SI elles sont différentes dans ton fichier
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

        # La fonction magique qui donne le numéro de semaine (1 à 53)
        df_parquet['semaine'] = df_parquet['dt'].dt.isocalendar().week.astype(int)

        # 2. RÈGLE D'AGRÉGATION HEBDOMADAIRE
        # On fait la moyenne de la semaine pour chaque département
        logger.info("   Agrégation par Dept/Semaine...")

        df_agg = df_parquet.groupby(['CODE_DEPT', 'semaine', 'annee']).agg({
            'TM': 'mean',
            'RR': 'mean',
            'TN': 'min',
            'TX': 'max'
        }).reset_index()

        df_agg = df_agg.rename(columns={
            'TM': 'temp_moy_hist', 'RR': 'pluie_moy_hist',
            'TN': 'temp_min_record', 'TX': 'temp_max_record'
        })

        # 5. MAPPING GEOGRAPHIQUE
        logger.info("   Récupération des Villes pour le mapping...")
        df_villes = pd.read_sql(f"SELECT code_postal FROM {Ville.__tablename__}", engine)

        if df_villes.empty:
            logger.warning("   Aucune ville en base. Impossible de lier les stats.")
            return

        # Calcul du département depuis le code postal (2 premiers caractères)
        df_villes['CODE_DEPT'] = df_villes['code_postal'].astype(str).str.zfill(5).str[:2]

        logger.info("   Jointure Stats -> Villes...")
        df_final = pd.merge(df_villes, df_agg, on='CODE_DEPT', how='inner')

        # 6. INSERTION
        cols_finales = ['code_postal', 'semaine', 'annee', 'temp_moy_hist', 'pluie_moy_hist', 'temp_min_record',
                        'temp_max_record']
        df_to_insert = df_final[cols_finales].copy()

        # On évite les doublons code_postal/mois
        df_to_insert = df_to_insert.drop_duplicates(subset=['code_postal', 'semaine', 'annee'])

        logger.info(f"   Insertion de {len(df_to_insert)} lignes de stats dans StatsClimat...")
        db_loader.insert_data(StatsClimat, df_to_insert)

    except Exception as e:
        logger.exception(f"❌ Erreur lors du traitement Big Data : {e}")

    logger.info("--- Fin Traitement Big Data ---")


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


def main():
    """Fonction principale."""
    logger.info("🚀 Démarrage du script d'insertion.")

    # 1. Connexion DB
    engine = get_engine()
    if engine is None:
        logger.critical("❌ Impossible d'obtenir le moteur SQLAlchemy. Arrêt.")
        return

    db_loader = DatabaseLoader(engine)

    # 2. CRÉATION DES TABLES (Toujours en premier !)
    logger.info("🛠️ Vérification/Création des tables...")
    db_loader.create_tables()

    print(f"📂 Répertoire source : {FILE_DIRECTORY}")

    # 3. LISTE ORDONNÉE (Crucial pour les Foreign Keys)
    # On ne boucle pas directement sur le dictionnaire car l'ordre n'est pas garanti.
    # On définit l'ordre manuellement ici :

    PROCESSING_ORDER = [
        Ville,  # D'abord les villes (car référencées par Magasins et DataMeteo)
        Magasins,  # Ensuite les magasins
        ConditionsMeteo,  # Les référentiels conditions
        CatProduits,  # Les référentiels produits
        DataMeteo  # Enfin la météo (la plus grosse table)
    ]
    # CRÉATION DU DICTIONNAIRE DE STOCKAGE pour stocker les données fraîches (utile pour les jointures)
    donnees_fraiches = {}

    # 4. BOUCLE DE TRAITEMENT
    for model in PROCESSING_ORDER:

        # On récupère le suffixe associé au modèle depuis le config
        file_suffix = MODEL_TO_FILE.get(model)

        if not file_suffix:
            logger.warning(f"⚠️ Pas de fichier configuré pour {model.__name__}. On passe.")
            continue

        # A. On cherche le fichier LE PLUS RÉCENT
        file_path = get_latest_file_by_suffix(FILE_DIRECTORY, file_suffix)

        if file_path:
            filename = os.path.basename(file_path)
            logger.info(f"🚀 Traitement de : {filename} (pour la table {model.__tablename__})")

            # B. Chargement
            loader = DataframeLoader(file_path)

            # C. Transformation (nettoyage du DataFrame provenant du CSV)
            df_transformed = loader.transform(model, db_loader=db_loader)
            if df_transformed is None:
                continue  # On passe au suivant si échec

            # =========================================================
            # 🛡️ LOGIQUE SPÉCIALE : FILTRAGE BDD (Incrémental)
            # On le fait ICI, juste avant l'insertion
            # =========================================================
            df_final_insert = df_transformed  # Par défaut, on insère tout

            if model == DataMeteo:
                logger.info("   🛡️ Vérification des doublons en base (Mode Incrémental)...")
                # On ne garde que ce qui n'est PAS encore en base
                if not df_transformed.empty:
                    key_cols = ['code_postal', 'date', 'request_date']
                    dates_csv = df_transformed['date'].astype(str).unique()

                    if len(dates_csv) > 0:
                        dates_sql = "', '".join(dates_csv)
                        try:
                            # On demande à la base ce qu'elle a déjà pour ces dates
                            q = f"SELECT code_postal, date, request_date FROM DataMeteo WHERE date IN ('{dates_sql}')"
                            df_bdd = pd.read_sql(q, engine)

                            if not df_bdd.empty:
                                # Conversion date pour comparaison sûre
                                for c in ['date', 'request_date']:
                                    df_transformed[c] = pd.to_datetime(df_transformed[c])
                                    df_bdd[c] = pd.to_datetime(df_bdd[c])

                                # Soustraction : (CSV) - (BDD)
                                df_merge = pd.merge(df_transformed, df_bdd, on=key_cols, how='left', indicator=True)
                                df_final_insert = df_merge[df_merge['_merge'] == 'left_only'].drop(columns=['_merge'])

                                nb_skip = len(df_transformed) - len(df_final_insert)
                                if nb_skip > 0: logger.info(f"   ⏭️ {nb_skip} doublons BDD ignorés.")
                        except Exception as e:
                            logger.warning(f"⚠️ Erreur filtre BDD ({e}). On insère tout par précaution.")


#            # D. Insertion
#            if df_transformed is not None:
#                # Optionnel : Si tu veux vider Magasins avant (Attention aux FK !)
#                # if model == Magasins: db_loader.truncate_table(model)
#
#                db_loader.insert_data(model, df_transformed)
#        else:
#            logger.warning(f"⚠️  Aucun fichier trouvé finissant par '{file_suffix}' pour {model.__name__}")

            # insertion new
            if df_final_insert is not None and not df_final_insert.empty:
                # Optionnel : Vider la table avant (seulement pour Magasins/Villes si besoin)
                # if model == Magasins: db_loader.truncate_table(model)

                db_loader.insert_data(model, df_final_insert)

                # ✅ STOCKAGE : On garde les données insérées pour la jointure
                donnees_fraiches[model.__name__] = df_final_insert
            else:
                logger.info(f"   🏁 Rien de nouveau à insérer pour {model.__tablename__}.")

        else:
            logger.warning(f"⚠️  Aucun fichier trouvé pour {model.__name__}")

    # --- 5. PEUPLEMENT DES TABLES DE JOINTURE ---
    logger.info("--- 🔗 Début Peuplement des Tables de Jointure ---")

    # Table de liaison Produits <-> Conditions
    populate_match_produits_conditions(engine, db_loader)

    # Table de liaison Météo <-> Conditions (Le taggage météo)
    #populate_match_data_meteo_conditions(engine, db_loader)
    df_new_meteo = donnees_fraiches.get('DataMeteo')
    populate_match_data_meteo_conditions(engine, db_loader, df_new_meteo=df_new_meteo)


    logger.info("--- Fin Peuplement des Tables de Jointure ---")

    # --- 6. STATISTIQUES HISTORIQUES (BIG DATA) ---
    # Traitement du fichier Parquet séparé
    process_historical_stats(engine, db_loader, FILE_DIRECTORY)

    logger.info("✅ Fin du script d'insertion avec succès.")

if __name__ == "__main__":
    main()