import os
from dateutil.utils import today
from dotenv import load_dotenv
import glob

load_dotenv() ### loads my environment variables from my .env file

API_KEY = os.getenv("API_KEY_PERSO_L")
API_BASE_URI = "https://pro.openweathermap.org/data/2.5"
API_FORECAST_URI = "forecast/daily"
API_TYPE = "day"
API_PERIOD_LENGTH = 1 # number of days including the current day
REQUEST_DATE = today().strftime('%Y-%m-%d') # date of the request
# chercher tous les fichiers finissant par "cp_lat_lon.csv"
fichiers = glob.glob(os.path.join("meteo_get", "contours", "*cp_lat_lon.csv"))
# 'sorted' les trie par nom (YYYY-MM-DD) et le plus récent sera le dernier de la liste [-1].
IRIS_CONTOURS_FILE = sorted(fichiers)[-1]
  # file with the coordinates of the cities
#IRIS_CONTOURS_FILE = "contours/IRIS_CONTOURS.csv"  # file with the coordinates of the cities
API_BASE_PARAMETERS = {
    "appid": API_KEY,
    "units": "metric",  # Pour avoir les résultats en Celsius
}

local_directory = "data"  # Nom du répertoire local
subrepertoire = "meteo"  # Sous-répertoire pour stocker les fichiers récupérés, par défaut "meteo"