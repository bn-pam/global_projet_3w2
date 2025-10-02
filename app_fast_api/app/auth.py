# auth.py pour gérer l'authentification de l'API
import os
import logging
from fastapi import Depends, HTTPException, status, Request
from dotenv import load_dotenv
from fastapi.security import APIKeyHeader

load_dotenv()  # Charge les variables d'environnement depuis le fichier .env

# Configuration de l'API Key
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key" # Nom de l'en-tête pour la clé d'API
api_key_header_scheme = APIKeyHeader(name=API_KEY_NAME, auto_error=False) # Crée un schéma de sécurité pour l'API Key

if not API_KEY: # Vérifie si la clé d'API est définie
    logging.error("Erreur critique: La variable d'environnement API_KEY n'est pas définie.") # Log l'erreur
    raise ValueError("Erreur critique: La variable d'environnement API_KEY n'est pas définie.")
    # Si la clé d'API n'est pas définie, on lève une exception pour éviter de démarrer l'application


def check_api_key(request:Request, # Requête HTTP
                  api_key_from_header: str = Depends(api_key_header_scheme)): # Clé d'API extraite de l'en-tête
    """
    Fonction pour vérifier la présence de la clé d'API
    """
    if api_key_from_header is None or api_key_from_header != API_KEY: # Vérifie si la clé d'API est présente et valide
        if api_key_from_header is None: # Si la clé n'est pas présente
            logging.warning(f"Clé d'API manquante dans l'en-tête '{API_KEY_NAME}'.")
            logging.info(f"IP de la requête: {request.client.host}")  # log l'IP de la requête

        else: # Si la clé est présente mais incorrecte
            logging.warning("Clé d'API fournie invalide.")  # Clé présente mais incorrecte
            logging.info(f"IP de la requête: {request.client.host}")  # log l'IP de la requête

        raise HTTPException( # Si la clé est absente ou invalide
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing API Key",
        )

    else: # Si la clé est valide, on peut continuer
        logging.info("API Key validée avec succès.")
        logging.info(f"IP de la requête: {request.client.host}")  # log l'IP de la requête
        return True # retourne True pour indiquer que la clé est valide