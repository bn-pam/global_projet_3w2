import requests
import json
from pyproj import Transformer
import time

# --- 1. Configuration ---
# La seule clé dont vous avez besoin, celle de votre commande curl.
API_KEY_INTEGRATION = "170afee8-06dc-437d-8afe-e806dcd37dbc"  # Mettez votre clé ici


# --- Fonctions utilitaires (inchangées) ---
def convert_lambert93_to_gps(x_lambert, y_lambert):
    if not x_lambert or not y_lambert: return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert))
        return lat, lon
    except Exception:
        return None, None


# --- 3. Exécution principale ---
if __name__ == "__main__":
    if not API_KEY_INTEGRATION:
        print("Veuillez renseigner votre clé d'intégration dans la variable API_KEY_INTEGRATION.")
    else:
        # ==================================================================
        # L'URL CORRECTE BASÉE SUR VOTRE EXEMPLE
        search_url = "https://api.insee.fr/entreprises/sirene/V3.11/siret"
        # ==================================================================

        DENOMINATION_A_CHERCHER = "LEROY MERLIN FRANCE"

        # ==================================================================
        # LA SYNTAXE DE RECHERCHE CORRECTE
        query = f'denominationUniteLegale:"{DENOMINATION_A_CHERCHER}" AND etatAdministratifEtablissement:A'
        # ==================================================================

        all_etablissements = []
        curseur = "*"
        has_more = True

        print(f"Recherche de tous les établissements pour '{DENOMINATION_A_CHERCHER}'...")
        print(f"URL de l'API : {search_url}")
        print(f"Requête (q) : {query}")

        while has_more:
            headers = {
                "X-INSEE-Api-Key-Integration": API_KEY_INTEGRATION,
                "Accept": "application/json"
            }
            params = {"q": query, "nombre": 1000, "curseur": curseur}

            try:
                response = requests.get(search_url, headers=headers, params=params)
                response.raise_for_status()  # Lève une exception si erreur (4xx ou 5xx)
                data = response.json()

                if "etablissements" in data and data["etablissements"]:
                    all_etablissements.extend(data["etablissements"])
                    print(f"{len(all_etablissements)} établissements trouvés jusqu'à présent...")

                # Gestion de la pagination avec le curseur
                if data["header"]["statut"] == 200 and data["header"]["curseurSuivant"]:
                    curseur = data["header"]["curseurSuivant"]
                    time.sleep(0.1)  # Petite pause pour être respectueux de l'API
                else:
                    has_more = False

            except requests.exceptions.RequestException as e:
                print(f"Erreur lors de la recherche : {e}")
                print(f"Détails de la réponse : {response.text}")
                has_more = False

        # --- Affichage des résultats finaux ---
        print(f"\n--- Recherche terminée. {len(all_etablissements)} établissements trouvés au total. ---")
        # Le reste du code pour afficher les résultats est inchangé et devrait maintenant fonctionner
        for etab in all_etablissements:
            adresse = etab.get("adresseEtablissement", {})
            full_address = (f"{adresse.get('numeroVoieEtablissement', '') or ''} "
                            f"{adresse.get('typeVoieEtablissement', '') or ''} "
                            f"{adresse.get('libelleVoieEtablissement', '') or ''}, "
                            f"{adresse.get('codePostalEtablissement', '') or ''} "
                            f"{adresse.get('libelleCommuneEtablissement', '') or ''}").strip()
            # Les coordonnées Lambert sont directement dans l'objet établissement
            lat, lon = convert_lambert93_to_gps(
                etab.get('coordonneeLambertAbscisseEtablissement'),
                etab.get('coordonneeLambertOrdonneeEtablissement')
            )
            print("-" * 40)
            print(f"SIRET: {etab.get('siret')}")
            print(f"Adresse: {full_address}")
            if lat:
                print(f"Coordonnées GPS: (Latitude: {lat:.6f}, Longitude: {lon:.6f})")
            else:
                print("Coordonnées GPS: Non disponibles")