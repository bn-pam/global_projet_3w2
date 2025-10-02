# copie du schéma de la BDD
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Date, VARCHAR, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class Ville(Base):
    __tablename__ = 'villes'
    code_postal = Column(Integer, primary_key=True, autoincrement=False)
    commune = Column(String, nullable=False)
    longitude = Column(Float, nullable=True)
    latitude = Column(Float, nullable=True)

    # Relations
    magasins = relationship("Magasins", back_populates="ville_associee")
    data_meteo = relationship("DataMeteo", back_populates="data_meteo_ville")


class Magasins(Base):
    __tablename__ = 'magasins'
    id = Column(Integer, primary_key=True, autoincrement=True)
    adresse = Column(String(255))
    code_postal = Column(Integer, ForeignKey('villes.code_postal')) # Clé étrangère depuis Villes
    ville = Column(String(100))
    telephone = Column(String(30))
    url = Column(String(255), unique=True)  # unique=True SI chaque magasin a une URL unique.
    # Relation
    ville_associee = relationship("Ville", back_populates="magasins")
    #magasin_villes_data_meteo = relationship("MagasinVilleDataMeteo", back_populates="magasin")

class DataMeteo(Base):
    __tablename__ = 'data_meteo'
    __table_args__ = (
        UniqueConstraint('code_postal', 'date', 'request_date', 'temp_day', name='datameteo_cp_date_requestdate_temp_unique'), # Ajout request_date
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    code_postal = Column(Integer, ForeignKey('villes.code_postal')) # Clé étrangère depuis Villes
    coord_lat = Column(Float)
    coord_lon = Column(Float)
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

    data_meteo_ville = relationship("Ville", back_populates="data_meteo")
    #magasins = relationship("MagasinVilleDataMeteo", back_populates="data_meteo")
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

    produits = relationship("ProduitConditionMeteo", back_populates="conditions_meteo")
    data_meteos = relationship("DataMeteoCondition", back_populates="condition_meteo")

class Deces(Base):
    __tablename__ = 'deces'
    __table_args__ = (
        UniqueConstraint('nom', 'prenoms', 'date_naissance', 'acte_deces', name='deces_unique'),
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(250))
    prenoms = Column(String(250))
    sexe = Column(Integer)
    date_naissance = Column(Date, nullable=True)
    CP_naissance = Column(String)
    commune_naissance = Column(String(250), nullable=True)
    pays_naissance = Column(String(250), nullable=True)
    date_deces = Column(DateTime, nullable=True)
    CP_deces = Column(String)  # On garde CP_deces (mais comme String, pour la jointure)
    acte_deces = Column(Integer, nullable=True)

    # Clé étrangère vers Ville (sur code_iris).  C'est le LIEN avec la ville.
    #code_iris = Column(String(30), ForeignKey('villes.code_iris')) #On a la FK vers code_iris
    #ville = relationship("Ville", back_populates="deces")

# Tables de jointure

class ProduitConditionMeteo(Base):  # Renommé
    __tablename__ = 'produit_condition_meteo'  # Renommé
    __table_args__ = (
        UniqueConstraint('cat_produit_id', 'condition_meteo_id', name='cat_produit_condition_meteo_unique'),
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    cat_produit_id = Column(Integer, ForeignKey('cat_produits.id'), nullable=False)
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