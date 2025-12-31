# fonctions de mes autres modules de collecte de données
from logging import exception

from script_bdd_cat_lrm.main import main as run_get_cat
from meteo_get.main import main as run_meteo
from scrapmag_todb.scraper.main import main_maglist as run_scraping_maglist
from scrapmag_todb.scraper.main import main_magasins as run_scraping_magasins
from get_insee_contours.main import main as run_insee
from datalake_save import save_to_datalake # fonction de sauvegarde sur le Data Lake
from script_big_data.get_parquet_meteo import main as run_meteo_parquet # fonction pour générer le fichier parquet météo

# imports propres à dagster
from dotenv import load_dotenv  # Importer la fonction pour charger les variables d'environnement depuis le fichier .env
import os
import datetime
from dagster import asset, Definitions, define_asset_job, ScheduleDefinition, AutoMaterializePolicy, multiprocess_executor, AssetSelection

# imports pour envoyer un email en cas d'erreur
import smtplib
from email.mime.text import MIMEText
from functools import wraps
import logging

os.makedirs("data", exist_ok=True) # s'assurer que le répertoire 'data' existe pour stocker les fichiers collectés
today_str = datetime.date.today().strftime('%Y-%m-%d') # format de la date pour les fichiers collectés
load_dotenv()


# fonction spécifique pour envoyer un email d'alerte en cas d'erreur
def send_email_alert(subject, body):
    """
    Envoie un email d'alerte en utilisant les credentials stockés
    dans les variables d'environnement.
    """
    # Charger les variables d'environnement
    load_dotenv()
    sender_email = os.getenv("SENDER_EMAIL")
    receiver_email = os.getenv("RECEIVER_EMAIL")
    password = os.getenv("SMTP_PASSWORD") # Pour Gmail, c'est un "mot de passe d'application"
    smtp_server = os.getenv("SMTP_SERVER") # ex: "smtp.gmail.com"
    smtp_port = int(os.getenv("SMTP_PORT", 465))
    print(f"Sender email: {sender_email}", f"Receiver email: {receiver_email}", f"SMTP server: {smtp_server}", f"SMTP port: {smtp_port}")

    if not all([sender_email, receiver_email, password, smtp_server]):
        print("⚠️ Configuration email manquante, impossible d'envoyer l'alerte.")
        return

    # Création du message
    msg = MIMEText(body) # Corps de l'email
    msg['Subject'] = subject # Sujet de l'email
    msg['From'] = sender_email # Expéditeur
    msg['To'] = receiver_email # Destinataire

    try:
        # Connexion au serveur et envoi de l'email
        print(f"Envoi de l'alerte email à {receiver_email}...")
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, password)
            server.send_message(msg)
            print("✅ Alerte email envoyée avec succès.")
    except Exception as e:
        print(f"❌ Échec de l'envoi de l'alerte email : {e}")
        # exc_info=True ajoute la trace complète de l'erreur dans le fichier, très utile
        logging.error(f"Échec de l'envoi de l'alerte email : {e}", exc_info=True)


# la fonction pour l'envoi de l'alerte par email
def alert_on_failure(asset_function):
    """
    Décorateur qui enveloppe une fonction d'asset dans un bloc try...except
    et envoie une alerte email en cas d'échec.
    """
    load_dotenv()

    @wraps(asset_function)
    def wrapper(context, *args, **kwargs):
        # Le nom de l'asset est disponible dans le contexte
        asset_name = context.asset_key.to_user_string()
        try:
            # On exécute la fonction d'asset originale
            result = asset_function(context, *args, **kwargs)
            return result
        except Exception as e:
            # Si une erreur se produit, on envoie l'alerte
            context.log.error(f"Une erreur est survenue dans l'asset '{asset_name}': {e}")

            error_message = f"L'asset '{asset_name}' a échoué.\n\n"
            error_message += f"Erreur : {type(e).__name__}\n"
            error_message += f"Détails : {str(e)}"

            send_email_alert(
                subject=f"🚨 Échec de l'asset Dagster : {asset_name}",
                body=error_message
            )

            # on relance l'erreur pour que Dagster la voie
            raise e

    return wrapper

# asset de test email
@asset
def asset_de_test_email(context):
    """
    Cet asset est conçu pour échouer et tester l'envoi d'email.
    """
    try:
        # On met ici l'erreur pour forcer le déclenchement
        context.log.info("Lancement du test d'échec pour l'alerte email...")
        raise Exception("Ceci est un test volontaire pour l'alerte email.")

    except Exception as e:
        # 1. On construit le message d'erreur
        error_message = (
            f"L'asset '{context.asset_key.to_user_string()}' a échoué.\n\n"
            f"Erreur: {e}"
        )

        # 2. On appelle la fonction d'envoi d'email qui fonctionne
        send_email_alert(
            subject="🚨 Échec du pipeline Dagster",
            body=error_message
        )

        # 3. On relance l'erreur pour que Dagster marque le run comme "Failed"
        raise e

# pour dagster, chaque collecte de données est définie comme un asset Dagster

@asset(group_name="local_files")
@alert_on_failure
def insee_raw_file(context):
    """
    Fichier brut des contours géographiques INSEE, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_insee = run_insee()
    return dict_filepaths_insee

# chaque transfert vers le Data Lake est aussi un asset Dagster
@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()# dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def insee_to_datalake(context, insee_raw_file):
    """
    Transférer le fichier INSEE des contours géographiques vers le Data Lake.
    """
    local_path_insee = insee_raw_file['local_file_path_insee']  # Chemin local du fichier INSEE
    distant_path_insee = insee_raw_file['distant_file_path_insee']  # Chemin distant du fichier INSEE sur le Data Lake
    save_to_datalake(local_path_insee, distant_path_insee)


@asset(group_name="local_files")
@alert_on_failure
def maglist_raw_files(context):
    """
    Fichier brut des listes de magasins, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_maglist = run_scraping_maglist()
    return dict_filepaths_maglist


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def maglist_to_datalake(context, maglist_raw_files):
    """
    Transférer le fichier des listes de magasins vers le Data Lake.
    """
    local_path_maglist = maglist_raw_files['local_file_path_maglist']  # Chemin local du fichier des magasins
    distant_path_maglist = maglist_raw_files['distant_file_path_maglist']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_maglist, distant_path_maglist)


@asset(group_name="local_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def magasins_raw_files(context, maglist_raw_files): # dire à Dagster que cette tâche dépend de la tâche précédente maglist
    """
    Fichier brut des magasins, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_magasins= run_scraping_magasins()
    return dict_filepaths_magasins


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def magasins_to_datalake(context, magasins_raw_files):
    """
    Transférer le fichier des magasins vers le Data Lake.
    """
    local_path_magasins = magasins_raw_files['local_file_path_magasins']  # Chemin local du fichier des magasins
    distant_path_magasins = magasins_raw_files['distant_file_path_magasins']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_magasins, distant_path_magasins)


@asset(group_name="local_files")
@alert_on_failure
def meteo_raw_file(context):
    """
    Fichier brut des données météo, généré localement.
    """

    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_meteo = run_meteo()
    return dict_filepaths_meteo


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()
)
@alert_on_failure
def meteo_to_datalake(context, meteo_raw_file):
    """
    Transférer le fichier de la météo vers le Data Lake.
    """
    local_path_meteo = meteo_raw_file['local_file_path_meteo']  # Chemin local du fichier de la météo
    distant_path_meteo = meteo_raw_file['distant_file_path_meteo']  # Chemin distant du fichier de la météo sur le Data Lake
    save_to_datalake(local_path_meteo, distant_path_meteo)


@asset(group_name="local_files")
@alert_on_failure
def category_raw_file(context):
    """
    Fichier brut des données météo, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_cat = run_get_cat()
    return dict_filepaths_cat


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def category_to_datalake(context, category_raw_file):
    """
    Transférer le fichier des magasins vers le Data Lake.
    """
    local_path_category = category_raw_file['local_file_path_category']  # Chemin local du fichier des magasins
    distant_path_category = category_raw_file['distant_file_path_category']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_category, distant_path_category)


@asset(group_name="local_files")
@alert_on_failure
def meteo_parquet_file(context):
    """
    Génération du fichier Parquet pour la météo (Big Data).
    """
    # Note : Si ce script a besoin du résultat de 'meteo_raw_file' (le JSON),
    # il faudrait ajouter meteo_raw_file en argument de cette fonction.
    # Pour l'instant, je l'exécute comme un script indépendant.

    dict_filepaths_parquet = run_meteo_parquet()

    # IMPORTANT: Assure-toi que ton script 'get_parquet_meteo.py' retourne bien
    # un dictionnaire avec des clés explicites, par exemple :
    # {'local_file_path_parquet': '...', 'distant_file_path_parquet': '...'}
    return dict_filepaths_parquet


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()
       )
@alert_on_failure
def meteo_parquet_to_datalake(context, meteo_parquet_file):
    """
    Transférer le fichier Parquet Météo vers le Data Lake.
    """
    # J'utilise des noms de clés génériques, adapte-les si ton script renvoie autre chose
    local_path_parquet = meteo_parquet_file.get('local_file_path_parquet')
    distant_path_parquet = meteo_parquet_file.get('distant_file_path_parquet')

    if local_path_parquet and distant_path_parquet:
        save_to_datalake(local_path_parquet, distant_path_parquet)
    else:
        context.log.error("Les chemins de fichiers Parquet n'ont pas été trouvés dans le retour du script.")
        raise ValueError("Chemins de fichiers Parquet manquants.")

# Définition d'un job Dagster pour exécuter les assets
all_local_files_job = define_asset_job(
    name = "all_local_files_job",
    selection = AssetSelection.groups("local_files"),
    description = "Collecte des fichiers locaux pour les données INSEE, magasins, météo et catégories."
)

# Définition d'un job Dagster pour transférer les fichiers vers le Data Lake
all_datalake_files_job = define_asset_job(
    name = "all_datalake_files_job",
    selection = AssetSelection.groups("datalake_files"),
    description = "Transfert des fichiers collectés vers le Data Lake."
)

# Définition d'un schedule pour exécuter le job pour local files de manière récurrente (11h30 chaque jour)
cron_local_files = ScheduleDefinition(
    job=all_local_files_job,
    cron_schedule="30 11 * * *",  # Exécuter tous les jours à 13h
    execution_timezone="Europe/Paris"  # Fuseau horaire pour l'exécution
)

"""
# Définition d'un schedule pour transférer les fichiers vers le Data Lake, seulement si des fichiers ont été collectés
cron_datalake_files = ScheduleDefinition(
    job=all_datalake_files_job,
    cron_schedule="0 14 * * *",  # Exécuter tous les jours à 14h
    execution_timezone="Europe/Paris"  # Fuseau horaire pour l'exécution
)
"""

"""
# Définition d'un capteur pour déclencher le job de collecte des fichiers locaux
@sensor(job=all_datalake_files_job, minimum_interval_seconds=60*60*24)  # Vérifier toutes les 24 heures

"""

# ici on déclare les assets Dagster qu'on souhaite utiliser dans le projet
defs = Definitions(
    assets=[
        insee_raw_file,
        insee_to_datalake,
        maglist_raw_files,
        maglist_to_datalake,
        magasins_raw_files,
        magasins_to_datalake,
        meteo_raw_file,
        meteo_to_datalake,
        category_raw_file,
        category_to_datalake,
        meteo_parquet_file,
        meteo_parquet_to_datalake
    ],
    jobs = [all_local_files_job],  # Ajouter les jobs définis
    schedules = [cron_local_files],  # Ajouter les schedules définis
    executor = multiprocess_executor.configured(
    {
        # 'max_concurrent' nb max de processus que Dagster peut lancer en même temps, bon ratio = nb de cœurs de mon CPU.
        "max_concurrent": 4,
    }
    )
)


if __name__ == "__main__": # Exécuter les fonctions de collecte pour tester le script
    insee_raw_file=insee_raw_file()  # Collecte des données
    insee_to_datalake(insee_raw_file)  # Transfert vers le Data Lake
    print("✅ Collecte et transfert des données INSEE terminés avec succès.")