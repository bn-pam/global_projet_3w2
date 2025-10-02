# schemas.py
# Description: Fichier de définition des modèles de données interprétés par Pydantic
# pour pouvoir les utiliser dans FastAPI

from pydantic import BaseModel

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
