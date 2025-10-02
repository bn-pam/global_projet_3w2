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
    """
    api_url = f"https://api-adresse.data.gouv.fr/search/?q={address}"
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data['features']:
            coords = data['features'][0]['geometry']['coordinates']
            longitude, latitude = coords[0], coords[1]
            print(f"  -> Coordonnées trouvées pour l'adresse '{address[:50]}...' : ({latitude}, {longitude})")
            return latitude, longitude
    except requests.exceptions.RequestException as e:
        print(f"  -> Erreur API pour l'adresse '{address[:50]}...': {e}")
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
    nom_fichier_sortie = 'resultats_enrichis_et_complets.csv'

    enseignes_a_garder = ["LEROY MERLIN FRANCE", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA FRANCE", "CASTORAMA FRANCE"]

    try:
        # 1. Lecture du fichier CSV brut de l'INSEE
        print(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str)
        print(f"{len(df)} lignes lues au total.")

        # 2. Filtrage strict pour ne garder que les entreprises souhaitées
        print("Filtrage des enseignes...")
        df_filtre = df[df['denominationUniteLegale'].isin(enseignes_a_garder)].copy()
        print(f"Après filtrage strict, {len(df_filtre)} lignes correspondent.")

        if not df_filtre.empty:
            # 3. Formatage propre des adresses pour éviter les "nan"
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

            # 4. Conversion des coordonnées Lambert existantes
            print("Conversion des coordonnées initiales (Lambert)...")
            coords = df_filtre.apply(convert_lambert93_to_gps, axis=1, result_type='expand')
            df_filtre['latitude'] = coords[0]
            df_filtre['longitude'] = coords[1]

            # 5. Enrichissement : recherche des coordonnées manquantes par géocodage
            lignes_manquantes = df_filtre[df_filtre['latitude'].isnull()]
            print(f"\nDébut du géocodage pour {len(lignes_manquantes)} adresses manquantes...")
            for index, row in lignes_manquantes.iterrows():
                adresse_a_chercher = row['adresse_complete']
                lat, lon = geocode_address(adresse_a_chercher)
                if lat and lon:
                    df_filtre.loc[index, 'latitude'] = lat
                    df_filtre.loc[index, 'longitude'] = lon
                time.sleep(0.21)  # Pause pour respecter l'API (5 requêtes/seconde max)
            print("Géocodage terminé.")

            # 6. Préparation du fichier final
            df_final = df_filtre[
                ['siret', 'denominationUniteLegale', 'adresse_complete', 'latitude', 'longitude']].rename(
                columns={'denominationUniteLegale': 'denomination_sociale'})

            # On supprime les lignes pour lesquelles le géocodage a aussi échoué
            df_final.dropna(subset=['latitude', 'longitude'], inplace=True)
            df_final.sort_values(by='denomination_sociale', inplace=True)

            # 7. Sauvegarde du résultat propre et enrichi
            print(f"\nEnregistrement de {len(df_final)} lignes enrichies dans '{nom_fichier_sortie}'...")
            df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')
            print(f"nombre de lignes par enseigne :\n{df_final['denomination_sociale'].value_counts()}\n")

            print("Opération terminée avec succès !")

    except FileNotFoundError:
        print(f"ERREUR : Le fichier '{nom_fichier_entree}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")