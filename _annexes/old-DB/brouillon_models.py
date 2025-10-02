from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Date, VARCHAR, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class Ville(Base):  # Correction:  PAS de backref='deces'!
    __tablename__ = 'villes'
    code_iris = Column(String(30), primary_key=True)  # code_iris comme clé primaire
    code_insee = Column(String(30), nullable=False)  # code_insee est NOT NULL
    nom_ville = Column(String, nullable=False)
    iris = Column(Integer, nullable=True)
    nom_iris = Column(String, nullable=True)
    typ_iris = Column(String, nullable=True)
    center_lon = Column(Float, nullable=True)
    center_lat = Column(Float, nullable=True)
    # Relation
    deces = relationship("Deces", back_populates="ville")
    magasin_ville_data_meteos = relationship("MagasinVilleDataMeteo", back_populates="ville")
    # Contrainte d'unicité sur (code_insee, code_iris)
    __table_args__ = (
        UniqueConstraint('code_insee', 'code_iris', name='villes_code_insee_code_iris_unique'),
    )

class Magasins(Base):
    __tablename__ = 'magasins'
    id = Column(Integer, primary_key=True, autoincrement=True)
    adresse = Column(String(255))
    code_postal = Column(Integer)
    ville = Column(String(100))
    telephone = Column(String(30))
    url = Column(String(255), unique=True)  # unique=True SI chaque magasin a une URL unique.

    magasin_villes_data_meteo = relationship("MagasinVilleDataMeteo", back_populates="magasin")

class DataMeteo(Base):
    __tablename__ = 'data_meteo'
    __table_args__ = (
        UniqueConstraint('code_insee', 'date', 'request_date','temp_day', name='datameteo_city_id_date_requestdate_unique'), # Ajout request_date
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    #city_id = Column(String(100))  # À terme, ForeignKey vers Ville
    code_insee = Column(String(100)) # Code INSEE de la ville
    city_name = Column(String(100))
    coord_lat = Column(Float)
    coord_lon = Column(Float)
    country = Column(String(10))
    population = Column(Integer, nullable=True)
    request_date = Column(DateTime, nullable=False)  # DateTime, nullable
    date = Column(DateTime, nullable=False)  # DateTime, nullable
    sunset = Column(DateTime, nullable=True)  # DateTime, nullable
    sunrise = Column(DateTime, nullable=True) # DateTime, nullable
    temp_day = Column(Float)
    temp_min = Column(Float)
    temp_max = Column(Float)
    temp_night = Column(Float)
    temp_eve = Column(Float)
    temp_morn = Column(Float)
    feels_like_day = Column(Float)
    feels_like_night = Column(Float)
    feels_like_eve = Column(Float)
    feels_like_morn = Column(Float)
    pressure = Column(Integer)
    humidity = Column(Integer)
    weather_main = Column(String(50))
    weather_description = Column(String(100))
    weather_id = Column(Integer)
    wind_speed = Column(Float)
    wind_gust = Column(Float, nullable=True)
    wind_deg = Column(Integer)
    rain = Column(Float, nullable=True)
    snow = Column(Float, nullable=True)
    clouds = Column(Integer)
    pop = Column(Float)
    timezone = Column(Integer)  # Décalage en secondes par rapport à UTC

    magasins = relationship("MagasinVilleDataMeteo", back_populates="data_meteo")
    conditions = relationship("DataMeteoCondition", back_populates="data_meteo")


class CatProduits(Base):
    __tablename__ = 'cat_produits'
    __table_args__ = (
        UniqueConstraint('univers_produit','cat','url_sous_cat', name='cat_produits_univ_produit_cat_url_sous_cat_unique'),
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    sous_cat = Column(String)
    url_sous_cat = Column(String(200))  # unique=False
    cat = Column(String(200))
    univers_produit = Column(String(200))
    type_condition = Column(String, nullable=True)
    # Clé étrangère
    conditions_meteo = relationship("ProduitConditionMeteo", back_populates="cat_produit")

class ConditionsMeteo(Base):
    __tablename__ = 'conditions_meteo'
    id = Column(Integer, primary_key=True, autoincrement=True)
    type_condition = Column((String(30)), unique=True)
    champ_meteo = Column(String(30))
    seuil_min = Column(Integer)
    seuil_max = Column(Integer)
    unite = Column(String)

    produits = relationship("ProduitConditionMeteo", back_populates="condition_meteo")
    data_meteos = relationship("DataMeteoCondition", back_populates="condition_meteo")

class Deces(Base):
    __tablename__ = 'deces'
    __table_args__ = (
        UniqueConstraint('noms', 'prenoms', 'date_naissance', 'acte_deces', name='deces_unique'),
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    noms = Column(String(250))
    prenoms = Column(String(250))
    sexe = Column(Integer)
    date_naissance = Column(Date, nullable=True)
    CP_naissance = Column(String)
    commune_naissance = Column(String(250), nullable=True)
    pays_naissance = Column(String(250), nullable=True)
    date_deces = Column(DateTime, nullable=True)
    CP_deces = Column(String)  # On garde CP_deces (mais comme String, pour la jointure)
    acte_deces = Column(Integer, nullable=True)
    #ville_deces = Column(String(250))  SUPPRIMER : Pas de colonne ville_deces

    # Clé étrangère vers Ville (sur code_iris).  C'est le LIEN avec la ville.
    code_iris = Column(String(30), ForeignKey('villes.code_iris')) #On a la FK vers code_iris
    ville = relationship("Ville", back_populates="deces")

# Tables de jointure

class ProduitConditionMeteo(Base):  # Renommé
    __tablename__ = 'produit_condition_meteo'  # Renommé
    id = Column(Integer, primary_key=True, autoincrement=True)
    produit_id = Column(Integer, ForeignKey('cat_produits.id'), nullable=False)
    condition_meteo_id = Column(Integer, ForeignKey('conditions_meteo.id'), nullable=False)

    cat_produit = relationship("CatProduits", back_populates="conditions_meteo")
    conditions_meteo = relationship("ConditionsMeteo", back_populates="produits")


class DataMeteoCondition(Base):
    __tablename__ = 'data_meteo_condition'
    id = Column(Integer, primary_key=True, autoincrement=True)
    data_meteo_id = Column(Integer, ForeignKey('data_meteo.id'), nullable=False)
    condition_meteo_id = Column(Integer, ForeignKey('conditions_meteo.id'), nullable=False)

    data_meteo = relationship("DataMeteo", back_populates="conditions")
    condition_meteo = relationship("ConditionsMeteo", back_populates="data_meteos")


class MagasinVilleDataMeteo(Base):
    __tablename__ = 'magasin_ville_data_meteo'
    id = Column(Integer, primary_key=True, autoincrement=True)
    magasin_id = Column(Integer, ForeignKey('magasins.id'))
    code_iris = Column(String(30), ForeignKey('villes.code_iris'))
    data_meteo_id = Column(Integer, ForeignKey('data_meteo.id'))

    # Relations
    magasin = relationship("Magasins", back_populates="magasin_ville_data_meteos")
    ville = relationship("Ville", back_populates="magasin_ville_data_meteos")  # Pas de back_populates
    data_meteo = relationship("DataMeteo", back_populates="magasin_ville_data_meteos")