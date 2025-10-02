import pandas as pd
import requests
import time

print("--- JE SUIS EN TRAIN D'EXÉCUTER LA VERSION CORRIGÉE DU 12 JUIN ---")
def geocode_address(address):
    """Interroge l'API Adresse du gouvernement pour trouver les coordonnées d'une adresse."""
    api_url = f"https://api-adresse.data.gouv.fr/search/?q={address}"
    latitude, longitude = None, None  # Initialisation
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get('features'):
            feature = data['features'][0]
            if feature.get('geometry') and feature['geometry'].get('coordinates'):
                coords = feature['geometry']['coordinates']
                if isinstance(coords, list) and len(coords) == 2:
                    longitude, latitude = coords[0], coords[1]
                    print(f"  -> Coordonnées trouvées pour '{address[:50]}...'")
    except requests.exceptions.RequestException as e:
        print(f"  -> Erreur API pour l'adresse '{address[:50]}...': {e}")

    # --- LIGNE DE DIAGNOSTIC ---
    # On affiche les types de ce que la fonction s'apprête à retourner
    print(
        f"  -> DEBUG: La fonction geocode_address retourne : lat (type={type(latitude)}), lon (type={type(longitude)})")
    # --- FIN DIAGNOSTIC ---
    return latitude, longitude


if __name__ == "__main__":
    nom_du_fichier_a_enrichir = 'ma_liste_de_travail.csv'

    try:
        print(f"Lecture du fichier de travail '{nom_du_fichier_a_enrichir}'...")
        df = pd.read_csv(nom_du_fichier_a_enrichir)

        lignes_a_completer = df[df['latitude'].isnull()]

        if lignes_a_completer.empty:
            print("Aucune coordonnée manquante trouvée.")
        else:
            print(f"\n{len(lignes_a_completer)} adresses à géocoder. Début du processus...")

            for index, row in lignes_a_completer.iterrows():
                adresse_a_chercher = row['adresse_complete']
                lat, lon = geocode_address(adresse_a_chercher)

                if lat is not None and lon is not None:
                    # On s'assure que les valeurs sont bien des nombres avant de les insérer
                    df.loc[index, 'latitude'] = float(lat)
                    df.loc[index, 'longitude'] = float(lon)

                time.sleep(0.21)

            print("\nGéocodage terminé.")

            # --- DIAGNOSTIC FINAL AVANT SAUVEGARDE ---
            print("\n--- DIAGNOSTIC DU TABLEAU FINAL ---")
            print("Types de données des colonnes avant sauvegarde :")
            print(df.info())
            print("--- FIN DU DIAGNOSTIC ---\n")
            # --- FIN DIAGNOSTIC ---

            print(f"Sauvegarde du fichier mis à jour '{nom_du_fichier_a_enrichir}'...")
            # On arrondit au moment de la sauvegarde pour plus de propreté
            df.to_csv(
                nom_du_fichier_a_enrichir,
                index=False,
                encoding='utf-8-sig'
                #float_format='%.6f'  # Arrondit tous les nombres à 6 décimales
            )

            print("Le fichier a été mis à jour avec succès !")

    except FileNotFoundError:
        print(f"ERREUR : Le fichier '{nom_du_fichier_a_enrichir}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")