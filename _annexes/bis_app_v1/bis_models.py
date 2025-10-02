# Description: Fichier de définition des modèles de données
# pour pouvoir appeler les tables existantes avec SQLAlchemy dans FastAPI
import sqlalchemy

metadata = sqlalchemy.MetaData()

villes_table = sqlalchemy.Table(
    "villes",
    metadata,
    sqlalchemy.Column("code_postal", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("commune", sqlalchemy.String),
    sqlalchemy.Column("longitude", sqlalchemy.Float, nullable=True),
    sqlalchemy.Column("latitude", sqlalchemy.Float, nullable=True),
)

magasins_table = sqlalchemy.Table(
    "magasins",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("adresse", sqlalchemy.String(255)),
    sqlalchemy.Column("code_postal", sqlalchemy.Integer, sqlalchemy.ForeignKey("villes.code_postal")),
    sqlalchemy.Column("ville", sqlalchemy.String(100)),
    sqlalchemy.Column("telephone", sqlalchemy.String(30)),
    sqlalchemy.Column("url", sqlalchemy.String(255), unique=True),
    # Ajoutez d'autres colonnes si elles existent dans votre BDD
)

data_meteo_table = sqlalchemy.Table(
    "data_meteo",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("code_postal", sqlalchemy.Integer, sqlalchemy.ForeignKey("villes.code_postal")),
    sqlalchemy.Column("coord_lat", sqlalchemy.Float),
    sqlalchemy.Column("coord_lon", sqlalchemy.Float),
    sqlalchemy.Column("population", sqlalchemy.Integer, nullable=True),
    sqlalchemy.Column("request_date", sqlalchemy.DateTime, nullable=False),
    sqlalchemy.Column("date", sqlalchemy.DateTime, nullable=False),
    sqlalchemy.Column("sunset", sqlalchemy.DateTime, nullable=True),
    sqlalchemy.Column("sunrise", sqlalchemy.DateTime, nullable=True),
    sqlalchemy.Column("temp_day", sqlalchemy.Float),
    sqlalchemy.Column("temp_min", sqlalchemy.Float),
    sqlalchemy.Column("temp_max", sqlalchemy.Float),
    sqlalchemy.Column("temp_night", sqlalchemy.Float),
    sqlalchemy.Column("temp_eve", sqlalchemy.Float),
    sqlalchemy.Column("temp_morn", sqlalchemy.Float),
    sqlalchemy.Column("feels_like_day", sqlalchemy.Float),
    sqlalchemy.Column("feels_like_night", sqlalchemy.Float),
    sqlalchemy.Column("feels_like_eve", sqlalchemy.Float),
    sqlalchemy.Column("feels_like_morn", sqlalchemy.Float),
    sqlalchemy.Column("pressure", sqlalchemy.Integer),
    sqlalchemy.Column("humidity", sqlalchemy.Integer),
    sqlalchemy.Column("weather_main", sqlalchemy.String(50)),
    sqlalchemy.Column("weather_description", sqlalchemy.String(100)),
    sqlalchemy.Column("weather_id", sqlalchemy.Integer),
    sqlalchemy.Column("wind_speed", sqlalchemy.Float),
    sqlalchemy.Column("wind_gust", sqlalchemy.Float, nullable=True),
    sqlalchemy.Column("wind_deg", sqlalchemy.Integer),
    )

cat_produits_table = sqlalchemy.Table(
    "cat_produits",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("sous_cat", sqlalchemy.String),
    sqlalchemy.Column("url_sous_cat", sqlalchemy.String(200)),
    sqlalchemy.Column("cat", sqlalchemy.String(200)),
    sqlalchemy.Column("univers_produit", sqlalchemy.String(200)),
    sqlalchemy.Column("type_condition", sqlalchemy.String, nullable=True),
)

conditions_meteo_table = sqlalchemy.Table(
    "conditions_meteo",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("type_condition", sqlalchemy.String(30), unique=True),
    sqlalchemy.Column("champ_meteo", sqlalchemy.String(30)),
    sqlalchemy.Column("seuil_min", sqlalchemy.Integer),
    sqlalchemy.Column("seuil_max", sqlalchemy.Integer),
    sqlalchemy.Column("unite", sqlalchemy.String),
)

produit_condition_meteo_table = sqlalchemy.Table(
    "produit_condition_meteo",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("id_produit", sqlalchemy.Integer, sqlalchemy.ForeignKey("cat_produits.id")),
    sqlalchemy.Column("id_condition", sqlalchemy.Integer, sqlalchemy.ForeignKey("conditions_meteo.id")),
)

