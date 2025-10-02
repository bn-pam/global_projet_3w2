# versions.tf

from fastapi import FastAPI
from routers import router

app = FastAPI(
    title="Mon API CatMétéo Leroy Merlin",
    description="API pour récupérer des informations météo et produits depuis une base Azure SQL.",
    version="1.0.0",
    # Vous pouvez ajouter d'autres métadonnées ici
    # docs_url="/documentation",  # Changer l'URL de Swagger UI
    # redoc_url=None             # Désactiver ReDoc
)

# Inclure les routes définies dans bis_routers.py dans l'application principale
#    Toutes les routes définies avec @api_router seront maintenant accessibles
#    via l'objet 'app'. Par exemple, /azure-ville-meteo/{code_postal}
app.include_router(router)

@app.get("/", tags=["Racine"]) # Le tag permet de regrouper dans la documentation
async def read_root():
    """
    Endpoint racine qui retourne un message de bienvenue.
    Peut être utilisé comme 'health check' basique.
    """
    return {"message": "Bienvenue sur l'API CatMétéo ! Accédez à /docs pour la documentation."}

# --- Rappel ---
# Ce fichier bis_main.py sert principalement à initialiser et assembler.
# - La logique des routes est dans routers.py
# - La logique d'accès aux données est dans crud.py
# - La configuration de la BDD est dans database_app.py / config.py
# - Les modèles/schémas sont dans db_models.py / schemas.py

# Pour lancer l'application (depuis le dossier racine du projet, celui qui contient 'app/'):
# uvicorn app.main:app --reload