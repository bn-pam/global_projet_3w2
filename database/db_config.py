from db_models import DataMeteo, Magasins, Deces, ConditionsMeteo, CatProduits, Ville
import os

# Chemin absolu vers le répertoire 'output' contenant les fichiers CSV
# os.path.dirname(__file__) : Répertoire du fichier db_config.py (normalement /chemin/vers/database)
# os.path.join(..., '..', ...) : Remonte d'un niveau (..), puis entre dans scripts/scrapmag_todb/output
FILE_DIRECTORY = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts', 'scrapmag_todb', 'output'))

# Dictionnaire associant chaque modèle SQLAlchemy à son fichier CSV correspondant
MODEL_TO_FILE = {
    Ville: 'cp_lat_lon.csv',          # Correspond à la table 'villes'
    Magasins: 'data_magasins.csv',      # Correspond à la table 'magasins'
    DataMeteo: 'data_meteo.csv',    # Correspond à la table 'data_meteo'
    CatProduits: 'cat_produits.csv',  # Correspond à la table 'cat_produits'
    ConditionsMeteo: 'conditions_meteo.csv',# Correspond à la table 'conditions_meteo'
    Deces: 'deces.csv'           # Correspond à la table 'deces'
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


