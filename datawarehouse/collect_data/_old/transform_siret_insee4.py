import pandas as pd
from pyproj import Transformer
import requests
import time


def convert_lambert93_to_gps(row):
    """Convertit les coordonnées Lambert 93 initiales."""
    x_lambert = row['coordonneeLambertAbscisseEtablissement']
    y_lambert = row['coordonneeLambertOrdonneeEtablissement']
    if pd.isna(x_lambert) or pd.isna(y_lambert):
        return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert))
        return lat, lon
    except (ValueError, TypeError):
        return None, None


def geocode_address(address):
    """
    Interroge l'API Adresse du gouvernement pour trouver les coordonnées d'une adresse.
    Version corrigée et plus robuste.
    """
    api_url = f"https://api-adresse.data.gouv.fr/search/?q={address}"
    try:
        response = requests.get(api_url, timeout=20)
        response.raise_for_status()
        data = response.json()

        # On vérifie que la réponse contient bien des 'features'
        if data.get('features'):
            feature = data['features'][0]
            # On vérifie que la feature a une géométrie et que cette géométrie a des coordonnées
            if feature.get('geometry') and feature['geometry'].get('coordinates'):
                coords = feature['geometry']['coordinates']
                # On vérifie que les coordonnées sont bien une liste de 2 éléments (lon, lat)
                if isinstance(coords, list) and len(coords) == 2:
                    longitude, latitude = coords[0], coords[1]
                    print(f"  -> Coordonnées trouvées pour l'adresse '{address[:50]}...' : ({latitude}, {longitude})")
                    return latitude, longitude

    except requests.exceptions.RequestException as e:
        print(f"  -> Erreur API pour l'adresse '{address[:50]}...': {e}")

    # Si l'une des conditions ci-dessus n'est pas remplie, on retourne None
    print(f"  -> Coordonnées non trouvées ou format de réponse invalide pour '{address[:50]}...'")
    return None, None

# La liste des 86 en-têtes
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
    nom_fichier_sortie = 'resultats_filtre_intelligent.csv'

    mots_cles_enseignes = [
        "LEROY MERLIN", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA", "CASTORAMA"
    ]

    try:
        print(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str)
        print(f"{len(df)} lignes lues au total.")

        # ==================================================================
        # MODIFICATION : Filtre sur 3 colonnes pour une recherche maximale
        print("Filtrage intelligent sur 3 colonnes de nom...")

        search_pattern = '|'.join(mots_cles_enseignes)

        # On remplace les NaN par des chaînes vides pour éviter les erreurs
        df['denominationUsuelleEtablissement'] = df['denominationUsuelleEtablissement'].fillna('')
        df['denominationUniteLegale'] = df['denominationUniteLegale'].fillna('')
        df['denominationUsuelle1UniteLegale'] = df['denominationUsuelle1UniteLegale'].fillna(
            '')  # On ajoute la nouvelle colonne

        # Le filtre cherche le pattern dans l'une OU l'autre des 3 colonnes
        # case=False rend la recherche insensible à la casse
        df_filtre = df[
            df['denominationUsuelleEtablissement'].str.contains(search_pattern, case=False) |
            df['denominationUniteLegale'].str.contains(search_pattern, case=False) |
            df['denominationUsuelle1UniteLegale'].str.contains(search_pattern, case=False)
            ].copy()

        print(f"Après filtrage, {len(df_filtre)} lignes correspondent aux enseignes recherchées.")
        # ==================================================================

        if not df_filtre.empty:
            # Le reste du script est inchangé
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

            print("Conversion des coordonnées initiales (Lambert)...")
            coords = df_filtre.apply(convert_lambert93_to_gps, axis=1, result_type='expand')
            df_filtre['latitude'] = coords[0]
            df_filtre['longitude'] = coords[1]

            lignes_manquantes = df_filtre[df_filtre['latitude'].isnull()]
            print(f"\nDébut du géocodage pour {len(lignes_manquantes)} adresses manquantes...")
            for index, row in lignes_manquantes.iterrows():
                adresse_a_chercher = row['adresse_complete']
                lat, lon = geocode_address(adresse_a_chercher)
                if lat and lon:
                    df_filtre.loc[index, 'latitude'] = lat
                    df_filtre.loc[index, 'longitude'] = lon
                time.sleep(0.21)
            print("Géocodage terminé.")

            df_final = df_filtre[
                ['siret', 'denominationUniteLegale', 'adresse_complete', 'latitude', 'longitude']].rename(
                columns={'denominationUniteLegale': 'denomination_sociale'})
            df_final.dropna(subset=['latitude', 'longitude'], inplace=True)
            df_final.sort_values(by='denomination_sociale', inplace=True)

            print(f"\nEnregistrement de {len(df_final)} lignes propres dans '{nom_fichier_sortie}'...")
            df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')
            print("Opération terminée avec succès !")

    except FileNotFoundError:
        print(f"ERREUR : Le fichier '{nom_fichier_entree}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")