# routers.py pour définir les routes de l'API
from schemas import DataMeteoMagasins, VilleMeteoCatProduits, DataMeteoVille, MagMeteoCatProduits, MagHistoMeteo, MagMeteoCatProduitsHisto, VilleMeteoCatProduitsHisto
# Importe les schémas Pydantic pour la validation des données

from database_app import get_db # Importe la dépendance de session BDD
from crud import get_ville_produit_and_stats_from_db, get_ville_meteo_from_db_orm, get_mag_meteo_from_db_orm, get_ville_catproduit_from_db_orm, get_mag_catproduit_from_db_orm, get_mag_produit_and_stats_from_db, get_meteo_stats_comparison# Importe la fonction CRUD pour récupérer les données
from auth import check_api_key # Importe la fonction de vérification du secret API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List # Pour typer la réponse comme une liste

router = APIRouter() # Crée un routeur FastAPI pour organiser les routes


# Route pour récupérer les données météo par ville
@router.get(
    "/ville-meteo/{code_postal}", # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[DataMeteoVille], # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"] # Pour la documentation Swagger UI
)
async def read_azure_meteo_ville(code_postal: int, db: Session = Depends(get_db)):
    """
    Endpoint pour récupérer la météo d'une ville grâce à son code postal, depuis la BDD Azure SQL.
    Par exemple La ville d'Annecy avec le code postal: 74000.

    L'Endpoint injecte une session DB via Depends(get_db) et appelle la fonction CRUD.
    """
    print(f"Router: Requête reçue pour code_postal: {code_postal}")
    try:
        data_meteo = get_ville_meteo_from_db_orm(db=db, code_postal_param=code_postal)
        if not data_meteo:
            # Si la fonction crud retourne une liste vide, on peut le gérer ici
            print(f"Router: Aucune donnée météo trouvée pour le code_postal: {code_postal}")
            # On pourrait retourner 404 ou juste la liste vide selon le besoin
            raise HTTPException(status_code=404, detail="données météos non trouvées pour ce code postal")
        return data_meteo # FastAPI utilisera response_model pour valider/formater

    except Exception as e:
        # Gérer les erreurs potentielles venant du CRUD ou d'ailleurs
        print(f"Router: Erreur lors de la récupération des données météo pour le code_postal {code_postal}: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur lors de l'accès aux données.")


# Route pour récupérer les données météo par magasin
@router.get(
    "/magasin-meteo/{code_postal}", # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[DataMeteoMagasins], # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"] # Pour la documentation Swagger UI
)
async def read_azure_meteo_mag(code_postal: int, db: Session = Depends(get_db)):
    """
    Endpoint pour récupérer la météo d'un magasin situé dans une ville (grâce au code postal du magasin), depuis la BDD Azure SQL.
    Par exemple pour le magasin de Lesquin le code_postal est 59810.
    Injecte une session DB via Depends(get_db) et appelle la fonction CRUD.
    """
    print(f"Router: Requête reçue pour le code_postal: {code_postal}")
    try:
        data_meteo = get_mag_meteo_from_db_orm(db=db, code_postal_param=code_postal)
        if not data_meteo:
            # Si la fonction crud retourne une liste vide, on peut le gérer ici
            print(f"Router: Aucune donnée météo trouvée pour le code_postal: {code_postal}")
            # On pourrait retourner 404 ou juste la liste vide selon le besoin
            raise HTTPException(status_code=404, detail="données météos non trouvées pour ce code postal")
        return data_meteo # FastAPI utilisera response_model pour valider/formater

    except Exception as e:
        # Gérer les erreurs potentielles venant du CRUD ou d'ailleurs
        print(f"Router: Erreur lors de la récupération des donnée météo pour le code_postal {code_postal}: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur lors de l'accès aux données.")


# Route pour récupérer les catégories de produit suggérées par ville en fonction de la météo
@router.get(
    "/ville-catproduit/{code_postal}", # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[VilleMeteoCatProduits], # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"] # Pour la documentation Swagger UI
)
async def read_azure_catproduit_ville(code_postal: int, db: Session = Depends(get_db)):
    """
    Endpoint pour récupérer la catégorie et la sous-catégorie de produit suggérée pour la météo d'une ville donnée, grâce à son code postal, depuis la BDD Azure SQL.
    Par exemple La ville d'Annecy avec le code postal est 74000.
    Par exemple pour la ville de Cahmonix le code_postal est 74400.
    Injecte une session DB via Depends(get_db) et appelle la fonction CRUD.
    """
    print(f"Router: Requête reçue pour code_postal: {code_postal}")
    try:
        data_catpdtville = get_ville_catproduit_from_db_orm(db=db, code_postal_param=code_postal)
        if not data_catpdtville:
            # Si la fonction crud retourne une liste vide, on peut le gérer ici
            print(f"Router: Aucune donnée météo trouvée pour le code_postal: {code_postal}")
            # On pourrait retourner 404 ou juste la liste vide selon le besoin
            raise HTTPException(status_code=404, detail="données météos non trouvées pour ce code postal")
        return data_catpdtville # FastAPI utilisera response_model pour valider/formater

    except Exception as e:
        # Gérer les erreurs potentielles venant du CRUD ou d'ailleurs
        print(f"Router: Erreur lors de la récupération des données météo pour le code_postal {code_postal}: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur lors de l'accès aux données.")

# Route pour récupérer les catégories de produit suggérées par magasin en fonction de la météo
@router.get(
    "/mag-catproduit/{code_postal}",  # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[MagMeteoCatProduits],  # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"]  # Pour la documentation Swagger UI
)
async def read_azure_catproduit_mag(code_postal: int, db: Session = Depends(get_db)):
    """
    Endpoint pour récupérer la catégorie et la sous-catégorie de produit suggérée pour la météo d'un magasin situé
    dans une ville donnée, grâce à son code postal, depuis la BDD Azure SQL.
    --> Par exemple La ville d'Annecy avec le code postal est 74000.
    --> Par exemple pour la ville de Chamonix le code_postal est 74400.
    Injecte une session DB via Depends(get_db) et appelle la fonction CRUD.
    """
    print(f"Router: Requête reçue pour code_postal: {code_postal}")
    try:
        data_catpdtmag = get_mag_catproduit_from_db_orm(db=db, code_postal_param=code_postal)
        if not data_catpdtmag:
            # Si la fonction crud retourne une liste vide, on peut le gérer ici
            print(f"Router: Aucune donnée météo trouvée pour le code_postal: {code_postal}")
            # On pourrait retourner 404 ou juste la liste vide selon le besoin
            raise HTTPException(status_code=404, detail="données météos non trouvées pour ce code postal")
        return data_catpdtmag  # FastAPI utilisera response_model pour valider/formater

    except Exception as e:
        # Gérer les erreurs potentielles venant du CRUD ou d'ailleurs
        print(f"Router: Erreur lors de la récupération des données météo pour le code_postal {code_postal}: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur lors de l'accès aux données.")


@router.get("/mag-histometeo/{code_postal}",  # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[MagHistoMeteo],  # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"]  # Pour la documentation Swagger UI
)
async def read_meteo_analyse(code_postal: int, db: Session = Depends(get_db)):
    """
    Route 'Analyse Météo' :
    Renvoie uniquement la comparaison de température (Réelle vs Normale hebdo)
    avec le calcul de l'écart et le statut (ex: "Beaucoup plus chaud").
    Renseignez le code postal d'un magasin existant, exemple 59810 pour le magasin de Lesquin
    """
    try:
        # Appel de la fonction CRUD simple (sans les produits)
        stats = get_meteo_stats_comparison(db, code_postal)

        if not stats:
            raise HTTPException(status_code=404, detail="Données météo introuvables pour ce code postal")

        return stats

    except Exception as e:
        print(f"Erreur : {e}")
        raise HTTPException(status_code=500, detail="Erreur interne serveur")


@router.get("/ville-catproduit-histometeo/{code_postal}",  # URL de l'endpoint
            dependencies=[Depends(check_api_key)],  # Vérifie le secret API avant d'accéder à l'endpoint
            response_model=List[VilleMeteoCatProduitsHisto],  # Définit le format de la réponse attendue
            tags=["BDD SQL CatMagMeteo"]  # Pour la documentation Swagger UI
            )
async def read_marketing_context(code_postal: int, db: Session = Depends(get_db)):
    """
    Retourne la météo de la ville du magasin, sa comparaison à la normale hebdo de l'histo (plus chaud/ plus froid)
    et les produits à mettre en avant pour ce magasin.
    Renseignez le code postal d'un magasin existant, exemple 59810 pour le magasin de Lesquin
    """
    try:
        # 1. On appelle la fonction "Totale" du CRUD
        results = get_ville_produit_and_stats_from_db(db, code_postal)

        # 2. Gestion du cas "Pas de données"
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"Magasin inconnu ou pas de données météo pour le CP {code_postal}"
            )

        return results

    except Exception as e:
        # En cas de crash imprévu, on loggue l'erreur pour comprendre
        print(f"Erreur API : {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")

@router.get("/mag-catproduit-histometeo/{code_postal}",  # URL de l'endpoint
    dependencies=[Depends(check_api_key)], # Vérifie le secret API avant d'accéder à l'endpoint
    response_model=List[MagMeteoCatProduitsHisto],  # Définit le format de la réponse attendue
    tags=["BDD SQL CatMagMeteo"]  # Pour la documentation Swagger UI
)
async def read_marketing_context(code_postal: int, db: Session = Depends(get_db)):
    """
    Retourne la météo de la ville du magasin, sa comparaison à la normale hebdo de l'histo (plus chaud/ plus froid)
    et les produits à mettre en avant pour ce magasin.
    Renseignez le code postal d'un magasin existant, exemple 59810 pour le magasin de Lesquin
    """
    try:
        # 1. On appelle la fonction "Totale" du CRUD
        results = get_mag_produit_and_stats_from_db(db, code_postal)

        # 2. Gestion du cas "Pas de données"
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"Magasin inconnu ou pas de données météo pour le CP {code_postal}"
            )

        return results

    except Exception as e:
        # En cas de crash imprévu, on loggue l'erreur pour comprendre
        print(f"Erreur API : {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")