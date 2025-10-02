import csv
import requests
from .config import API_KEY, API_BASE_URI, API_FORECAST_URI, IRIS_CONTOURS_FILE, API_BASE_PARAMETERS, API_PERIOD_LENGTH
import time
import logging # (pour les logs airflow + tard)


##### my program aims to collect data every day, and for 7 days predictions (7 days * 50k cities = 350k lines, 50k requests per day)

API_KEY = API_KEY
API_BASE_URI = API_BASE_URI
API_FORECAST_URI = API_FORECAST_URI
#API_START_DATE = config.API_START_DATE
#API_END_DATE = config.API_END_DATE
IRIS_CONTOURS_FILE = IRIS_CONTOURS_FILE
API_BASE_PARAMETERS = API_BASE_PARAMETERS
cnt = API_PERIOD_LENGTH
MAX_RETRIES = 3
INITIAL_RETRY_DELAY_SECONDS = 5
REQUEST_TIMEOUT_SECONDS = 15
# *** Délai minimum entre les requêtes pour respecter la limite de 50/sec ***
# (1 / 50 = 0.02s. On prend une marge: 0.03s)
INTER_REQUEST_DELAY_SECONDS = 0.03

# *** Configuration des logs ***
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# this function to read the coordinates of the cities from the CSV file, and return as a result a list of API request parameters
def load_coordinates_from_csv():
    api_requests = [] # create an empty list to store the parameters of the API requests
    with open(IRIS_CONTOURS_FILE, mode='r') as file : # open the file in read mode
        reader = csv.DictReader(file) # create a CSV reader
        for row in reader : # iterate over the rows of the CSV file
            lat = row['latitude'] # extract the latitude
            lon = row['longitude'] # extract the longitude
            code_postal = row['code_postal'] # extract the postal code of the city
            commune = row['nom_commune_postal'] # extract the name of the city
            ## ** to unroll my dictionary
            req_params = {**API_BASE_PARAMETERS, "lat": lat, "lon": lon, "cnt": cnt, "code_postal":code_postal, "commune":commune} # create a dictionary with the API parameters
            ## to fill in my list with my parameters, line by line, for every latitude and longitude of iris contours
            api_requests.append(req_params) # add the parameters to the list
        print(api_requests)
        return api_requests

### this function to create an empty list to store the results of each API request

def call_api_old(api_requests):
    results = [] # create an empty list to store the results of the API requests
    # call the function load_coordinates_from_csv, and request the corresponding API responses
    # every response is added to the list results
    for req_params in api_requests: # iterate over the list of API requests
        code_postal = req_params.pop('code_postal', None)  # Get code_postal and *remove* it from req_params
        commune = req_params.pop('commune', None)  # Get commune and *remove* it from req_params
        response = requests.get(f"{API_BASE_URI}/{API_FORECAST_URI}", params=req_params) # send a GET request to the API
        if response.status_code == 200: # if the response is successful
            data = response.json() # extract the JSON data from the response
            # Add to 'city' information (if present)
            if 'city' in data:
                data['city']['code_postal'] = code_postal
                if commune:
                    data['city']['commune'] = commune
            results.append(data)  # Append the modified data to the results list
        else:
            logging.info(f"Error {response.status_code} for {req_params}") # log the error if the response is not successful
    return results

def call_api(api_requests):
    """
    Appelle l'API météo, avec gestion des erreurs, nouvelles tentatives (429),
    ET limitation de débit pour respecter la limite de X appels/minute.
    """
    results = []
    request_count = 0 # Compteur pour info
    total_requests = len(api_requests) # Nombre total de requêtes

    for req_params in api_requests: # Boucle sur les requêtes
        request_count += 1 # Incrémenter le compteur
        original_params_for_log = req_params.copy() # Copie pour les logs
        code_postal = req_params.pop('code_postal', None) # Récupérer et *retirer* code_postal de req_params
        commune = req_params.pop('commune', None) # Récupérer et *retirer* commune de req_params
        if code_postal: original_params_for_log['code_postal'] = code_postal # Ajouter à la copie pour les logs

        response_data = None # Initialisation du résultat

        # Boucle pour les tentatives
        for attempt in range(MAX_RETRIES):
            try:
                # Log info moins fréquent pour ne pas saturer les logs
                if attempt == 0:
                     logger.info(f"Appel {request_count}/{total_requests} pour CP: {code_postal} (Tentative {attempt + 1}/{MAX_RETRIES})...")
                else:
                     logger.info(f"Nouvelle tentative {attempt + 1}/{MAX_RETRIES} pour CP: {code_postal}...")

                response = requests.get(
                    f"{API_BASE_URI}/{API_FORECAST_URI}",
                    params=req_params,
                    timeout=REQUEST_TIMEOUT_SECONDS
                )

                if response.status_code == 429:
                    logger.warning(f"Code 429 (Quota/Trop de requêtes) pour CP: {code_postal}. Tentative {attempt + 1}/{MAX_RETRIES}.")
                    if attempt < MAX_RETRIES - 1:
                        delay = INITIAL_RETRY_DELAY_SECONDS # Ou exponentiel
                        logger.info(f"Attente de {delay} secondes...")
                        time.sleep(delay)
                        continue
                    else:
                        logger.error(f"Max tentatives ({MAX_RETRIES}) atteint pour CP: {code_postal} après erreur 429.")

                response.raise_for_status() # Autres erreurs HTTP

                response_data = response.json()
                logger.debug(f"Succès de l'appel API pour CP: {code_postal}.") # Mis en debug
                break # Succès, sortir de la boucle de tentatives

            except requests.exceptions.HTTPError as http_err: # Gestion des erreurs
                logger.error(f"Erreur HTTP {http_err.response.status_code} pour CP: {code_postal} (Tentative {attempt + 1}/{MAX_RETRIES}): {http_err}")
                break # Pas de retry pour autres erreurs HTTP (simplification)

            except requests.exceptions.RequestException as req_err: # Gestion des erreurs
                logger.error(f"Erreur de Requête pour CP: {code_postal} (Tentative {attempt + 1}/{MAX_RETRIES}): {req_err}")
                if attempt < MAX_RETRIES - 1:
                    delay = INITIAL_RETRY_DELAY_SECONDS
                    logger.info(f"Attente de {delay} secondes...")
                    time.sleep(delay)
                else:
                    logger.error(f"Max tentatives ({MAX_RETRIES}) atteint pour CP: {code_postal} après erreur de requête.")

        # --- Fin de la boucle de tentatives ---

        # Traiter le résultat si succès (inchangé)
        if response_data:
            if 'city' in response_data:
                response_data['city']['code_postal'] = code_postal
                if commune:
                    response_data['city']['commune'] = commune
            results.append(response_data)
        else:
             logger.error(f"Echec final de l'appel API pour CP: {code_postal}, Params: {original_params_for_log}")

        # *** PAUSE DE LIMITATION DE DÉBIT ***
        # Attendre un court instant avant de passer à la requête suivante dans la boucle principale
        time.sleep(INTER_REQUEST_DELAY_SECONDS)
        # *** FIN DU BLOC PAUSE ***

    logger.info(f"Traitement API terminé. {len(results)} résultats collectés sur {total_requests} requêtes initiales.")
    return results