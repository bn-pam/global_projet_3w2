# Description: Fichier de définition des modèles de données interprétés par Pydantic
# pour pouvoir les utiliser dans FastAPI
#### a revoir en suivant le modèle ci-dessous

from pydantic import BaseModel

# Définit la structure de la donnée que l'API va renvoyer
class DataMeteoMagasins(BaseModel):
    code_postal: str | None # Le nom peut être nullable si besoin
    magasin: str | None

    # Permet à Pydantic de lire les données depuis des objets SQLAlchemy (ou autres objets non-dict)
    class Config:
        from_attributes = True # anciennement orm_mode = True