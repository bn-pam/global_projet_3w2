import pandas as pd
from pyproj import Transformer
import requests
import time


# MODIFIÉ : La fonction prend maintenant les valeurs directement, pas la ligne entière
def convert_lambert93_to_gps(x_lambert, y_lambert):
    """Convertit les coordonnées Lambert 93 initiales."""
    if pd.isna(x_lambert) or pd.isna(y_lambert):
        return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert))
        return lat, lon
    except (ValueError, TypeError):
        return None, None


# La fonction de géocodage robuste
def geocode_address(address):
    """Interroge l'API Adresse du gouvernement pour trouver les coordonnées d'une adresse."""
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


# La liste complète des 86 en-têtes
headers = [
    'siren', 'nic', 'siret', 'statutDiffusionEtablissement', 'dateCreationEtablissement',
    'trancheEffectifsEtablissement', 'anneeEffectifsEtablissement', 'activitePrincipaleRegistreMetiersEtablissement',
    'dateDernierTraitementEtablissement', 'etablissementSiege', 'etatAdministratifUniteLegale',
    'statutDiffusionUniteLegale', 'unitePurgeeUniteLegale', 'dateCreationUniteLegale',
    'categorieJuridiqueUniteLegale', 'denominationUniteLegale', 'sigleUniteLegale',
    'denominationUsuelle1UniteLegale', 'denominationUsuelle2UniteLegale', 'denominationUsuelle3UniteLegale',
    'sexeUniteLegale', 'nomUniteLegale', 'nomUsageUniteLegale', 'prenom1UniteLegale',
    'prenom2UniteLegale', 'prenom3UniteLegale', 'prenom4UniteLegale', 'prenomUsuelUniteLegale',
    'pseudonymeUniteLegale', 'activitePrincipaleUniteLegale', 'nomenclatureActivitePrincipaleUniteLegale',
    'identifiantAssociationUniteLegale', 'economieSocialeSolidaireUniteLegale', 'societeMissionUniteLegale',
    'caractereEmployeurUniteLegale', 'trancheEffectifsUniteLegale', 'anneeEffectifsUniteLegale',
    'nicSiegeUniteLegale', 'dateDernierTraitementUniteLegale', 'categorieEntreprise',
    'anneeCategorieEntreprise', 'complementAdresseEtablissement', 'numeroVoieEtablissement',
    'indiceRepetitionEtablissement', 'dernierNumeroVoieEtablissement', 'indiceRepetitionDernierNumeroVoieEtablissement',
    'typeVoieEtablissement', 'libelleVoieEtablissement', 'codePostalEtablissement',
    'libelleCommuneEtablissement', 'libelleCommuneEtrangerEtablissement', 'distributionSpecialeEtablissement',
    'codeCommuneEtablissement', 'codeCedexEtablissement', 'libelleCedexEtablissement',
    'codePaysEtrangerEtablissement', 'libellePaysEtrangerEtablissement', 'identifiantAdresseEtablissement',
    'coordonneeLambertAbscisseEtablissement', 'coordonneeLambertOrdonneeEtablissement',
    'complementAdresse2Etablissement', 'numeroVoie2Etablissement', 'indiceRepetition2Etablissement',
    'typeVoie2Etablissement', 'libelleVoie2Etablissement', 'codePostal2Etablissement',
    'libelleCommune2Etablissement', 'libelleCommuneEtranger2Etablissement', 'distributionSpeciale2Etablissement',
    'codeCommune2Etablissement', 'codeCedex2Etablissement', 'libelleCedex2Etablissement',
    'codePaysEtranger2Etablissement', 'libellePaysEtranger2Etablissement', 'etatAdministratifEtablissement',
    'enseigne1Etablissement', 'enseigne2Etablissement', 'enseigne3Etablissement',
    'denominationUsuelleEtablissement', 'activitePrincipaleEtablissement',
    'nomenclatureActivitePrincipaleEtablissement', 'caractereEmployeurEtablissement'
]

if __name__ == "__main__":
    nom_fichier_entree = 'siret_insee.csv'
    nom_fichier_sortie = 'resultats_finaux_corriges.csv'

    mots_cles_enseignes = ["LEROY MERLIN", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA", "CASTORAMA"]

    try:
        print(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str)

        print("Filtrage intelligent des enseignes...")
        search_pattern = '|'.join(mots_cles_enseignes)
        for col in ['denominationUsuelleEtablissement', 'denominationUniteLegale', 'denominationUsuelle1UniteLegale']:
            df[col] = df[col].fillna('')
        df_filtre = df[
            df['denominationUsuelleEtablissement'].str.contains(search_pattern, case=False) |
            df['denominationUniteLegale'].str.contains(search_pattern, case=False) |
            df['denominationUsuelle1UniteLegale'].str.contains(search_pattern, case=False)
            ].copy()
        print(f"Après filtrage, {len(df_filtre)} lignes correspondent.")

        if not df_filtre.empty:
            print("Formatage des adresses...")
            address_cols = ['complementAdresseEtablissement', 'numeroVoieEtablissement', 'typeVoieEtablissement',
                            'libelleVoieEtablissement']
            for col in address_cols:
                df_filtre[col] = df_filtre[col].fillna('')
            df_filtre['adresse_part_1'] = df_filtre[address_cols].astype(str).agg(' '.join, axis=1)
            df_filtre['adresse_complete'] = df_filtre['adresse_part_1'] + ', ' + df_filtre[
                'codePostalEtablissement'] + ' ' + df_filtre['libelleCommuneEtablissement']
            df_filtre['adresse_complete'] = df_filtre['adresse_complete'].str.replace(r'\s+', ' ',
                                                                                      regex=True).str.strip(
                ', ').str.strip()

            # La nouvelle logique robuste avec une boucle for simple
            df_filtre['latitude'] = pd.NA
            df_filtre['longitude'] = pd.NA

            print("\nDébut du traitement des coordonnées pour chaque établissement...")
            for index, row in df_filtre.iterrows():
                lat, lon = None, None

                # 1. On essaie d'abord la conversion Lambert
                lat, lon = convert_lambert93_to_gps(row['coordonneeLambertAbscisseEtablissement'],
                                                    row['coordonneeLambertOrdonneeEtablissement'])

                # 2. Si la conversion Lambert a échoué, on tente le géocodage par adresse
                if lat is None:
                    adresse_a_chercher = row['adresse_complete']
                    lat, lon = geocode_address(adresse_a_chercher)
                    time.sleep(0.21)

                # 3. On met à jour le DataFrame
                if lat is not None and lon is not None:
                    df_filtre.loc[index, 'latitude'] = lat
                    df_filtre.loc[index, 'longitude'] = lon

            print("Traitement des coordonnées terminé.")

            df_final = df_filtre[
                ['siret', 'denominationUniteLegale', 'adresse_complete', 'latitude', 'longitude']].rename(
                columns={'denominationUniteLegale': 'denomination_sociale'})
            df_final.dropna(subset=['latitude', 'longitude'], inplace=True)
            df_final.sort_values(by='denomination_sociale', inplace=True)
            df_final['latitude'] = pd.to_numeric(df_final['latitude']).round(6)
            df_final['longitude'] = pd.to_numeric(df_final['longitude']).round(6)

            print(f"\nEnregistrement de {len(df_final)} lignes propres dans '{nom_fichier_sortie}'...")
            df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')

            print("Opération terminée avec succès !")

    except FileNotFoundError:
        print(f"ERREUR : Le fichier '{nom_fichier_entree}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")