# schemas.py
# Description: Fichier de définition des modèles de données interprétés par Pydantic
# pour pouvoir les utiliser dans FastAPI

from pydantic import BaseModel
from datetime import datetime

# Définit la structure de la donnée que l'API va renvoyer
class DataMeteoVille(BaseModel):
    ville_commune: str | None # Le nom peut être nullable si besoin
    meteo_temp: float | None

    # Permet à Pydantic de lire les données depuis des objets SQLAlchemy (ou autres objets non-dict)
    class Config:
        from_attributes = True # anciennement orm_mode = True

class DataMeteoMagasins(BaseModel):
    magasin_ville: str | None # Le nom peut être nullable si besoin
    meteo_temp: float | None

    # Permet à Pydantic de lire les données depuis des objets SQLAlchemy (ou autres objets non-dict)
    class Config:
        from_attributes = True # anciennement orm_mode = True

class VilleMeteoCatProduits(BaseModel):
    ville_commune: str | None # Le nom peut être nullable si besoin
    meteo_temp: float | None
    condition_meteo: str | None # Condition météo
    catproduits_cat: str | None # Catégorie de produit
    catproduits_sous_cat: str | None # Sous-catégorie de produit

    class Config:
        from_attributes = True

class MagMeteoCatProduits(BaseModel):
    magasin_ville: str | None  # Le nom peut être nullable si besoin
    meteo_temp: float | None
    condition_meteo: str | None  # Condition météo
    catproduits_cat: str | None  # Catégorie de produit
    catproduits_sous_cat: str | None  # Sous-catégorie de produit

    class Config:
        from_attributes = True

class MagHistoMeteo(BaseModel):
    ville: str | None
    date: datetime | None
    semaine: int | None
    temp_reelle: float | None
    temp_normale: float | None
    ecart: float | None
    status: str | None

    class Config:
        from_attributes = True


class MagMeteoCatProduitsHisto(BaseModel):
    magasin_ville: str | None
    code_postal: int | None
    date: datetime | None  # Tu renvoies une date, il faut la déclarer
    meteo_temp: float | None

    # Ici on met les noms EXACTS qui sortent de ton CRUD
    meteo_condition: str | None
    meteo_analyse: str | None  # Le nouveau champ "Plus chaud", etc.
    ecart_normale: float | None  # Le nouveau calcul

    produit_categorie: str | None
    produit_suggestion: str | None

    class Config:
        from_attributes = True

class VilleMeteoCatProduitsHisto(BaseModel):
    ville: str | None
    code_postal: int | None
    date: datetime | None  # Tu renvoies une date, il faut la déclarer
    meteo_temp: float | None

    # Ici on met les noms EXACTS qui sortent de ton CRUD
    meteo_condition: str | None
    meteo_analyse: str | None  # Le nouveau champ "Plus chaud", etc.
    ecart_normale: float | None  # Le nouveau calcul

    produit_categorie: str | None
    produit_suggestion: str | None

    class Config:
        from_attributes = True