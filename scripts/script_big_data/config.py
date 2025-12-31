import os
from dotenv import load_dotenv # Standard : from dotenv. Si tu as un module local load_dotenv, garde ton import.
import datetime

load_dotenv()

# --- 1. Variables d'environnement et Dossiers ---
repertoire = os.getenv("LOCAL_DATA_DIRECTORY", "data")  # ex: "data"
# On récupère le sous-dossier distant depuis le .env ou on met une valeur par défaut
subrepertoire = os.getenv("HISTO_METEO_DIST_DATA_DIRECTORY", "histo_meteo")

# Date du jour pour les noms de fichiers
datedoc = datetime.date.today().strftime('%Y-%m-%d')

# --- 2. Configuration Météo France ---
DATE_DEBUT = "2024-01-01"
URL_TEMPLATE = "https://object.files.data.gouv.fr/meteofrance/data/synchro_ftp/BASE/QUOT/Q_{code}_latest-2024-2025_RR-T-Vent.csv.gz"

# Liste des départements (01-95 + Corse)
DEPARTEMENTS = [f"{i:02d}" for i in range(1, 96) if i != 20] + ['2A', '2B']

# Documentation (Métadonnées)
DOC_METEO = {
    "COLONNES": {
        "NUM_POSTE": "Numéro Météo-France du poste sur 8 chiffres",
        "NOM_USUEL": "Nom usuel du poste",
        "LAT": "Latitude (degrés)",
        "LON": "Longitude (degrés)",
        "ALTI": "Altitude (mètres)",
        "AAAAMMJJ": "Date de la mesure",
        "RR": "Précipitations 24h (mm) - de 06h J à 06h J+1",
        "TN": "Température minimale sous abri (°C)",
        "HTN": "Heure de TN (hhmm)",
        "TX": "Température maximale sous abri (°C)",
        "HTX": "Heure de TX (hhmm)",
        "TM": "Température moyenne quotidienne (°C)",
        "TNTXM": "Moyenne (TN+TX)/2 (°C)",
        "TAMPLI": "Amplitude thermique (TX-TN) (°C)",
        "TNSOL": "Température min au sol 10cm (°C)",
        "TN50": "Température min au sol 50cm (°C)",
        "DG": "Durée de gel (minutes)",
        "FFM": "Vent moyen 10min à 10m (m/s)",
        "FF2M": "Vent moyen 10min à 2m (m/s)",
        "FXY": "Rafale max quotidienne (m/s)",
        "DXY": "Direction de la rafale max",
        "HXY": "Heure de la rafale max",
        "FXI": "Vent instantané max (m/s)",
        "DXI": "Direction vent instantané",
        "HXI": "Heure vent instantané",
        "FXI2": "Vent instantané max à 2m (m/s)",
        "DXI2": "Direction vent instantané à 2m",
        "HXI2": "Heure vent instantané à 2m",
        "FXI3S": "Vent max moyenné 3s à 10m (m/s)",
        "DXI3S": "Direction FXI3S",
        "HXI3S": "Heure FXI3S",
        "DRR": "Durée des précipitations (mn)"
    },
    "CODES_QUALITE": {
        "0": "Donnée protégée (validée définitivement)",
        "1": "Donnée validée (contrôle auto ou humain)",
        "2": "Donnée douteuse",
        "9": "Donnée filtrée (contrôles niveau 1)"
    },
    "NOTE": "Les colonnes commençant par Q_ indiquent la qualité de la mesure associée."
}