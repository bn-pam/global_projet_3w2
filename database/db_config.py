from .db_models import DataMeteo, Magasins, ConditionsMeteo, CatProduits, Ville
import os
from pathlib import Path
import logging
from datetime import datetime
import glob

# obtenir le path du script actuel
current_script = Path(__file__).resolve()

# remonter à la racine du projet
project_root = current_script.parent.parent

# cible du dossier souhaité
FILE_DIRECTORY = project_root / "scripts" / "data"

logging.info(f"📂 Répertoire source défini sur : {FILE_DIRECTORY}")


# Chemin absolu vers le répertoire 'output' contenant les fichiers CSV
# os.path.dirname(__file__) : Répertoire du fichier db_config.py (normalement /chemin/vers/database)
# os.path.join(..., '..', ...) : Remonte d'un niveau (..), puis entre dans scripts/data
#FILE_DIRECTORY = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts', 'data'))

# modèle de nom de fichier CSV incluant la date actuelle
DATE_FORMAT = datetime.now().strftime("%Y-%m-%d")

# Dictionnaire associant chaque modèle SQLAlchemy à son fichier CSV correspondant
MODEL_TO_FILE = {
    Ville: f"*_cp_lat_lon.csv",          # Correspond à la table 'villes'
    Magasins: f"{DATE_FORMAT}_data_magasins.csv",      # Correspond à la table 'magasins'
    DataMeteo: f"{DATE_FORMAT}_data_meteo.csv",    # Correspond à la table 'data_meteo'
    CatProduits: f"{DATE_FORMAT}_cat_produits.csv",  # Correspond à la table 'cat_produits'
    ConditionsMeteo: f"conditions_meteo.csv" # Correspond à la table 'conditions_meteo'
}

CODE_POSTAL_MAPPING = {
    64004: 64000,
    33693: 33700,
    44406: 44400,
    80085: 80090,
    13464: 13016,
    30942: 30900,
    93216: 93210,
    13396: 13016,
    37174: 37170,
    94408: 94400,
    40211: 95500,

    # ... autres ...
}


