import pandas as pd
from pyproj import Transformer


def convert_lambert93_to_gps(x_lambert, y_lambert):
    """Convertit les coordonnées Lambert 93 initiales."""
    if pd.isna(x_lambert) or pd.isna(y_lambert) or x_lambert == '' or y_lambert == '':
        return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert))
        return lat, lon
    except (ValueError, TypeError):
        return None, None


# La liste des 86 en-têtes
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
    nom_fichier_sortie = 'ma_liste_de_travail.csv'

    mots_cles_enseignes = ["LEROY MERLIN", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA", "CASTORAMA"]

    try:
        print(f"Lecture du fichier initial '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str)

        print("Filtrage des enseignes...")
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
            df_filtre[address_cols] = df_filtre[address_cols].fillna('')
            df_filtre['adresse_part_1'] = df_filtre[address_cols].astype(str).agg(' '.join, axis=1)
            df_filtre['adresse_complete'] = (
                        df_filtre['adresse_part_1'].str.strip() + ', ' + df_filtre['codePostalEtablissement'] + ' ' +
                        df_filtre['libelleCommuneEtablissement'])
            df_filtre['adresse_complete'] = df_filtre['adresse_complete'].str.replace(r'\s+', ' ',
                                                                                      regex=True).str.strip(
                ', ').str.strip()

            # ==================================================================
            # CORRECTION : Remplacement de .apply par une boucle for robuste
            print("Conversion des coordonnées Lambert existantes (méthode robuste)...")

            # On prépare les futures colonnes
            latitudes = []
            longitudes = []

            # On traite chaque ligne individuellement
            for index, row in df_filtre.iterrows():
                lat, lon = convert_lambert93_to_gps(
                    row['coordonneeLambertAbscisseEtablissement'],
                    row['coordonneeLambertOrdonneeEtablissement']
                )
                latitudes.append(lat)
                longitudes.append(lon)

            # On assigne les listes de résultats au DataFrame
            df_filtre['latitude'] = latitudes
            df_filtre['longitude'] = longitudes
            # ==================================================================

            df_final = df_filtre[
                ['siret', 'denominationUniteLegale', 'adresse_complete', 'latitude', 'longitude']].rename(
                columns={'denominationUniteLegale': 'denomination_sociale'})

            # Arrondir les coordonnées existantes
            df_final['latitude'] = pd.to_numeric(df_final['latitude']).round(6)
            df_final['longitude'] = pd.to_numeric(df_final['longitude']).round(6)

            df_final.sort_values(by='denomination_sociale', inplace=True)

            # Séparation des données
            df_complets = df_final.dropna(subset=['latitude', 'longitude'])
            df_manquants = df_final[df_final['latitude'].isnull()]

            # Sauvegarde des deux fichiers
            df_complets.to_csv('resultats_complets.csv', index=False, encoding='utf-8-sig')
            print(f"\n{len(df_complets)} établissements avec coordonnées sauvegardés dans 'resultats_complets.csv'")

            df_manquants.to_csv('coordonnees_manquantes.csv', index=False, encoding='utf-8-sig')
            print(f"{len(df_manquants)} établissements sans coordonnées sauvegardés dans 'coordonnees_manquantes.csv'")

            print("\nOpération terminée. L'erreur ne devrait plus se produire.")

    except Exception as e:
        print(f"Une erreur est survenue : {e}")