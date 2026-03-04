import csv
import requests
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from .config import API_KEY, API_BASE_URI, API_FORECAST_URI, IRIS_CONTOURS_FILE, API_BASE_PARAMETERS, API_PERIOD_LENGTH
from urllib.parse import urljoin
import time
# This script is designed to call a weather API for multiple cities and collect the forecast data.
# It uses multithreading to speed up the process and handles errors gracefully.
# it aims to collect weather data every day, and for 7 days predictions (8 days * 50k cities = 400k lines, 50k requests per day)

cnt = API_PERIOD_LENGTH
# Logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(threadName)s - %(message)s')


# --- loading geographic metadata ---
def load_geo_metadata():
    csv_file_path = IRIS_CONTOURS_FILE
    metadata = []
    try:
        with open(csv_file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                metadata.append({
                    "lat": row.get("latitude"),
                    "lon": row.get("longitude"),
                    "code_postal": row.get("code_postal"),
                    "commune": row.get("nom_commune_complet")
                })
        logging.info(f"Chargé {len(metadata)} entrées de métadonnées depuis {csv_file_path}.")
    except FileNotFoundError:
        logging.error(f"Erreur: Le fichier CSV '{csv_file_path}' n'a pas été trouvé.")
        return []
    except Exception as e:
        logging.error(f"Erreur lors du chargement du fichier CSV '{csv_file_path}': {e}")
        return []
    return metadata


# --- API call using multithreading ---
def call_api_multithreaded(metadata_list, max_workers=10):
    results = []
    total_locations = len(metadata_list)
    if total_locations == 0:
        logging.info("Aucune métadonnée à traiter.")
        return results

    completed_count = 0
    actual_max_workers = min(max_workers, total_locations)
    logging.info(f"Début des appels API pour {total_locations} localisations avec {actual_max_workers} workers...")

    # --- internal function to call the API for one metadata line (one coordinates) ---
    def _fetch_one_item(row_data):
        time.sleep(0.1)  # Une pause de 100ms permet de stabiliser la connexion
        # extracting latitude and longitude from the row_data, and code_postal and commune
        try:
            lat = row_data.get("lat")
            lon = row_data.get("lon")
            code_postal = row_data.get("code_postal")
            commune = row_data.get("commune")
            #print(f"Processing: {commune} ({code_postal}) at lat: {lat}, lon: {lon}")  # Debug print
            # using .get() for INSEE_COM and CODE_IRIS to avoid KeyError if they are not present
            #insee_com = row_data.get("INSEE_COM")
            #iris_code = row_data.get("CODE_IRIS")

            if lat is None or lon is None:
                logging.warning(
                    f"Données lat/lon manquantes pour Code Postal: {code_postal or 'N/A'}, Commune: {commune or 'N/A'}. Ignoré."
                )
                return None

        except KeyError as e:
            logging.warning(f"Clé manquante {e} dans les données de la ligne : {row_data}. Ignoré.")
            return None # Skip this row if any key is missing

        # Building the API parameters
        api_params = {
            **API_BASE_PARAMETERS,  # Base parameters from config
            "lat": lat,
            "lon": lon,
            "cnt": cnt,  # Number of days to forecast
            "appid": API_KEY  # API key from config
        }
        # Building the full API URL
        #full_api_url = urljoin(API_BASE_URI, API_FORECAST_URI)
        #"""
        if API_BASE_URI.endswith('/') and API_FORECAST_URI.startswith('/'):
            # If base URI ends with '/' and forecast URI starts with '/' example: "https://api.openweathermap.org/" and "/data/2.5/forecast"
            full_api_url = f"{API_BASE_URI.rstrip('/')}{API_FORECAST_URI}" # remove slash from base URI
        elif not API_BASE_URI.endswith('/') and not API_FORECAST_URI.startswith('/'): # example: "https://api.openweathermap.org/data/2.5/forecast"
            full_api_url = f"{API_BASE_URI}/{API_FORECAST_URI}" # add a slash between base URI and forecast URI
        else:
            full_api_url = f"{API_BASE_URI}{API_FORECAST_URI}" # no trailing slash and no leading slash, example: "https://api.openweathermap.org/data/2.5/forecast"
        #"""
        # API request and error handling
        try:
            response = requests.get(full_api_url, params=api_params, timeout=15)
            response.raise_for_status()  # Lève une exception pour les erreurs HTTP (4xx ou 5xx)
            # Dans _fetch_one_item

            try:
                json_data = response.json()
                # Dans _fetch_one_item
                json_data["city"]["commune"] = commune  # Ajoute la valeur de commune du CSV
                json_data["city"]["code_postal"] = code_postal  # Ajoute la valeur de code_postal du CSV
                # Enhance JSON data with INSEE IRIS codes if available
                return json_data  # Success
            except ValueError as e:  # Fail decoding JSON (JSONDecodeError is a subclass of ValueError)
                logging.error(
                    f"Erreur de décodage JSON: {e}. URL: {response.url}, Params: {api_params}, Réponse (début): {response.text[:200]}...")
                return None  # Fail

        except requests.exceptions.Timeout:
            logging.error(f"Timeout pour la requête. URL: {full_api_url}, Paramètres: {api_params}")
            return None
        except requests.exceptions.HTTPError as e:  # HTTP fails already handled by raise_for_status
            logging.error(
                f"Erreur HTTP: {e.response.status_code}. URL: {full_api_url}, Paramètres: {api_params}. Réponse: {e.response.text[:200]}...")
            return None
        except requests.exceptions.RequestException as e:  # Other fails (DNS, connection...)
            logging.error(f"Exception de requête: {e}. URL: {full_api_url}, Paramètres: {api_params}")
            return None
        except Exception as e:  # Catch every other unexpected fail in the thread
            logging.error(f"Erreur inattendue dans _fetch_one_item pour {api_params} ({full_api_url}): {e}")
            return None

    # --- end of the internal function _fetch_one_item ---

    # Using ThreadPoolExecutor in order to execute _fetch_one_item in parallel for each row in metadata_list
    with ThreadPoolExecutor(max_workers=actual_max_workers, thread_name_prefix='APIWorker') as executor:
        # submiting every task (one line of metadata_list)
        future_to_row = {executor.submit(_fetch_one_item, row): row for row in metadata_list}

        for future in as_completed(future_to_row):
            # row_submitted = future_to_row[future] # to obtain the original line if needed for the error log
            completed_count += 1

            # Logging progress
            if completed_count % 100 == 0 or completed_count == 1 or completed_count == total_locations:
                logging.info(f"Traité {completed_count}/{total_locations} requêtes.")

            try:
                result = future.result()  # Catch the result of the task, or exception if task fails
                if result is not None:
                    results.append(result)
                # If the result is None, the error was logged when using _fetch_one_item
            except Exception as exc:
                # This block catches exceptions that were not handled in _fetch_one_item
                # or if the Future itself fails (e.g., thread interruption, etc.)
                logging.error(f"Erreur lors de la récupération du résultat d'une tâche: {exc}")


    logging.info(f"Appels API terminés. {len(results)} résultats collectés sur {total_locations} tentatives.")
    return results