import pandas as pd
from pyproj import Transformer
import requests
import time
import re


# --- Les fonctions convert_lambert93_to_gps et geocode_address restent les mêmes ---
def convert_lambert93_to_gps(x_lambert, y_lambert):
    if pd.isna(x_lambert) or pd.isna(y_lambert) or x_lambert == '' or y_lambert == '': return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert))
        return lat, lon
    except (ValueError, TypeError):
        return None, None


def geocode_address(address):
    api_url = f"https://api-adresse.data.gouv.fr/search/?q={address}"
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
                    return latitude, longitude
    except requests.exceptions.RequestException as e:
        print(f"  -> Erreur API pour l'adresse '{address[:50]}...': {e}")
    print(f"  -> Coordonnées non trouvées pour '{address[:50]}...'")
    return None, None


# --- La liste des 86 en-têtes ---
headers = [
    'siren', 'nic', 'siret', 'statutDiffusionEtablissement', 'dateCreationEtablissement',
    'trancheEffectifsEtablissement', 'anneeEffectifsEtablissement', 'activitePrincipaleRegistreMetiersEtablissement',
    'dateDernierTraitementEtablissement', 'etablissementSiege', 'etatAdministratifUniteLegale',
    'statutDiffusionUniteLegale', 'unitePurgeeUniteLegale', 'dateCreationUniteLegale', 'categorieJuridiqueUniteLegale',
    'denominationUniteLegale', 'sigleUniteLegale', 'denominationUsuelle1UniteLegale', 'denominationUsuelle2UniteLegale',
    'denominationUsuelle3UniteLegale', 'sexeUniteLegale', 'nomUniteLegale', 'nomUsageUniteLegale', 'prenom1UniteLegale',
    'prenom2UniteLegale', 'prenom3UniteLegale', 'prenom4UniteLegale', 'prenomUsuelUniteLegale', 'pseudonymeUniteLegale',
    'activitePrincipaleUniteLegale', 'nomenclatureActivitePrincipaleUniteLegale', 'identifiantAssociationUniteLegale',
    'economieSocialeSolidaireUniteLegale', 'societeMissionUniteLegale', 'caractereEmployeurUniteLegale',
    'trancheEffectifsUniteLegale', 'anneeEffectifsUniteLegale', 'nicSiegeUniteLegale',
    'dateDernierTraitementUniteLegale', 'categorieEntreprise', 'anneeCategorieEntreprise',
    'complementAdresseEtablissement', 'numeroVoieEtablissement', 'indiceRepetitionEtablissement',
    'dernierNumeroVoieEtablissement', 'indiceRepetitionDernierNumeroVoieEtablissement', 'typeVoieEtablissement',
    'libelleVoieEtablissement', 'codePostalEtablissement', 'libelleCommuneEtablissement',
    'libelleCommuneEtrangerEtablissement', 'distributionSpecialeEtablissement', 'codeCommuneEtablissement',
    'codeCedexEtablissement', 'libelleCedexEtablissement', 'codePaysEtrangerEtablissement',
    'libellePaysEtrangerEtablissement', 'identifiantAdresseEtablissement', 'coordonneeLambertAbscisseEtablissement',
    'coordonneeLambertOrdonneeEtablissement', 'complementAdresse2Etablissement', 'numeroVoie2Etablissement',
    'indiceRepetition2Etablissement', 'typeVoie2Etablissement', 'libelleVoie2Etablissement', 'codePostal2Etablissement',
    'libelleCommune2Etablissement', 'libelleCommuneEtranger2Etablissement', 'distributionSpeciale2Etablissement',
    'codeCommune2Etablissement', 'codeCedex2Etablissement', 'libelleCedex2Etablissement',
    'codePaysEtranger2Etablissement', 'libellePaysEtranger2Etablissement', 'etatAdministratifEtablissement',
    'enseigne1Etablissement', 'enseigne2Etablissement', 'enseigne3Etablissement', 'denominationUsuelleEtablissement',
    'activitePrincipaleEtablissement', 'nomenclatureActivitePrincipaleEtablissement', 'caractereEmployeurEtablissement'
]
if __name__ == "__main__":
    nom_fichier_entree = 'siret_insee.csv'
    nom_fichier_sortie = 'resultats_finaux_corriges.csv'
    mots_cles_enseignes = ["LEROY MERLIN", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA", "CASTORAMA"]

    try:
        print(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str).fillna(
            '')

        print("Filtrage des enseignes...")
        search_pattern = '|'.join(mots_cles_enseignes)
        df_filtre = df[
            df['denominationUsuelleEtablissement'].str.contains(search_pattern, case=False) |
            df['denominationUniteLegale'].str.contains(search_pattern, case=False) |
            df['denominationUsuelle1UniteLegale'].str.contains(search_pattern, case=False)
            ].copy()
        print(f"Après filtrage, {len(df_filtre)} lignes correspondent.")

        if not df_filtre.empty:
            # ====================================================================================
            # CORRECTION DÉFINITIVE : On construit une liste de résultats ligne par ligne
            # ====================================================================================
            print("\nDébut du traitement des données ligne par ligne...")

            final_results_list = []

            for index, row in df_filtre.iterrows():
                # 1. Formatage de l'adresse pour la ligne actuelle
                address_cols = ['complementAdresseEtablissement', 'numeroVoieEtablissement', 'typeVoieEtablissement',
                                'libelleVoieEtablissement']
                adresse_part_1 = ' '.join([str(row[col]) for col in address_cols if str(row[col])])
                adresse_complete = (adresse_part_1.strip() + ', ' + row['codePostalEtablissement'] + ' ' + row[
                    'libelleCommuneEtablissement'])
                adresse_complete = re.sub(r'\s+', ' ', adresse_complete).strip(', ').strip()

                # 2. On essaie la conversion Lambert
                lat, lon = convert_lambert93_to_gps(
                    row['coordonneeLambertAbscisseEtablissement'],
                    row['coordonneeLambertOrdonneeEtablissement']
                )

                # 3. Si la conversion a échoué, on passe au géocodage par adresse
                if lat is None:
                    lat, lon = geocode_address(adresse_complete)
                    time.sleep(0.21)

                # 4. On ajoute la ligne à notre liste de résultats uniquement si les coordonnées existent
                if lat is not None and lon is not None:
                    final_results_list.append({
                        'siret': row['siret'],
                        'denomination_sociale': row['denominationUniteLegale'],
                        'adresse_complete': adresse_complete,
                        'latitude': round(float(lat), 6),
                        'longitude': round(float(lon), 6)
                    })

            print("\nTraitement terminé.")

            # 5. On crée le DataFrame final à partir de la liste de résultats propres
            if not final_results_list:
                print("Aucun établissement avec des coordonnées valides n'a été trouvé.")
            else:
                df_final = pd.DataFrame(final_results_list)
                df_final.sort_values(by='denomination_sociale', inplace=True)

                print(f"Enregistrement de {len(df_final)} lignes propres dans '{nom_fichier_sortie}'...")
                df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')
                print("Opération terminée avec succès !")

    except Exception as e:
        import traceback

        print(f"Une erreur inattendue et critique est survenue : {e}")
        traceback.print_exc()