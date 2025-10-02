import requests
import base64
from pyproj import Transformer

# --- 1. Configuration ---
# REMPLACEZ AVEC VOS PROPRES CLÉS OBTENUES SUR API.INSEE.FR
CONSUMER_KEY = "f0c132d8-9c35-41c2-ac08-e0879f892d17"
CONSUMER_SECRET = "aTz9EaUB45hPRxtxrCM78YhweKR2mwOL"
API_KEY = "170afee8-06dc-437d-8afe-e806dcd37dbc"

# La dénomination sociale que vous souhaitez rechercher
# Les guillemets sont importants pour une recherche exacte de la phrase
DENOMINATION_A_CHERCHER = '"LEROY MERLIN FRANCE"'


# --- 2. Fonction pour obtenir le jeton d'accès (Access Token) ---
def get_access_token(key, secret):
    """Échange la clé et le secret contre un jeton d'accès."""

    # L'URL du point de terminaison pour les jetons
    token_url = "https://api.insee.fr/token"

    # Les identifiants doivent être encodés en Base64 pour l'en-tête d'autorisation
    keys_encoded = base64.b64encode(f"{key}:{secret}".encode()).decode()
    print(keys_encoded)

    headers = {
        "Authorization": f"Basic {keys_encoded}"
    }
    data = {
        "grant_type": "client_credentials"
    }

    try:
        response = requests.post(token_url, headers=headers, data=data)
        response.raise_for_status()  # Lève une exception si la requête échoue
        return response.json()["access_token"]
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de l'obtention du jeton d'accès : {e}")
        print(f"Détails de la réponse : {response.text}")
        return None


# --- 3. Fonction pour convertir les coordonnées ---
def convert_lambert93_to_gps(x_lambert, y_lambert):
    """Convertit des coordonnées Lambert 93 en coordonnées GPS (WGS84)."""
    if not x_lambert or not y_lambert:
        return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        latitude, longitude = transformer.transform(float(x_lambert), float(y_lambert))
        return latitude, longitude
    except Exception:
        return None, None


# --- 4. Exécution principale ---
if __name__ == "__main__":
    if CONSUMER_KEY == "VOTRE_CLE_CONSOMMATEUR" or CONSUMER_SECRET == "VOTRE_SECRET_CONSOMMATEUR":
        print("Veuillez remplacer les placeholders par vos clés d'API dans le script.")
    else:
        # Étape 1 : Obtenir le jeton
        print("Obtention du jeton d'accès...")
        access_token = get_access_token(CONSUMER_KEY, CONSUMER_SECRET)

        if access_token:
            print("Jeton obtenu avec succès.")

            # Étape 2 : Interroger l'API pour rechercher les établissements
            search_url = "https://api.insee.fr/api-sirene/3.11/siret"

            # Construction de la requête de recherche (syntaxe Lucene)
            # On cherche dans le champ 'denominationUniteLegale'
            # On demande aussi que ce soit des établissements actifs
            query = f'denominationUniteLegale:{DENOMINATION_A_CHERCHER} AND etatAdministratifEtablissement:A'

            # Choix des champs à retourner pour alléger la réponse
            fields = [
                "siret", "denominationUniteLegale", "numeroVoieEtablissement",
                "typeVoieEtablissement", "libelleVoieEtablissement", "codePostalEtablissement",
                "libelleCommuneEtablissement", "coordonneeLambertAbscisseEtablissement",
                "coordonneeLambertOrdonneeEtablissement"
            ]

            headers = {
                "Authorization": f"Bearer {access_token}"
            }
            params = {
                "q": query,
                "champs": ",".join(fields),
                "nombre": 100  # Nombre de résultats par page (max 1000)
            }

            print(f"Recherche des établissements pour {DENOMINATION_A_CHERCHER}...")
            try:
                response = requests.get(search_url, headers=headers, params=params)
                response.raise_for_status()
                data = response.json()

                # Étape 3 : Traiter et afficher les résultats
                if data and "etablissements" in data and data["etablissements"]:
                    print(f"\n--- {len(data['etablissements'])} établissements trouvés ---")
                    for etab in data["etablissements"]:
                        # L'API retourne les champs même s'ils sont vides (None)
                        adresse = etab.get("adresseEtablissement", {})

                        full_address = (f"{adresse.get('numeroVoieEtablissement', '') or ''} "
                                        f"{adresse.get('typeVoieEtablissement', '') or ''} "
                                        f"{adresse.get('libelleVoieEtablissement', '') or ''}, "
                                        f"{adresse.get('codePostalEtablissement', '') or ''} "
                                        f"{adresse.get('libelleCommuneEtablissement', '') or ''}").strip()

                        lat, lon = convert_lambert93_to_gps(
                            adresse.get('coordonneeLambertAbscisseEtablissement'),
                            adresse.get('coordonneeLambertOrdonneeEtablissement')
                        )

                        print("-" * 40)
                        print(f"SIRET: {etab.get('siret')}")
                        # La dénomination est au niveau de l'unité légale, pas de l'établissement dans la réponse
                        print(f"Dénomination Sociale: {etab.get('uniteLegale', {}).get('denominationUniteLegale')}")
                        print(f"Adresse: {full_address}")

                        if lat is not None:
                            print(f"Coordonnées GPS: (Latitude: {lat:.6f}, Longitude: {lon:.6f})")
                        else:
                            print("Coordonnées GPS: Non disponibles")
                else:
                    print("Aucun établissement trouvé pour cette dénomination.")

            except requests.exceptions.RequestException as e:
                print(f"Erreur lors de la recherche : {e}")
                print(f"Détails de la réponse : {response.text}")