import pandas as pd
from pyproj import Transformer


def convert_lambert93_to_gps(row):
    """Fonction à appliquer sur chaque ligne du DataFrame pour convertir les coordonnées."""
    x_lambert = row['coordonneeLambertAbscisseEtablissement']
    y_lambert = row['coordonneeLambertOrdonneeEtablissement']

    if pd.isna(x_lambert) or pd.isna(y_lambert):
        return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False)
        latitude, longitude = transformer.transform(float(x_lambert), float(y_lambert))
        return latitude, longitude
    except (ValueError, TypeError):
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

# --- PROGRAMME PRINCIPAL ---
if __name__ == "__main__":
    nom_fichier_entree = 'siret_insee.csv'
    nom_fichier_sortie = 'resultats_filtre_strict.csv'  # Nouveau nom de fichier de sortie

    # Liste des noms légaux d'entreprises à conserver
    noms_legaux_a_garder = [
        "LEROY MERLIN FRANCE",  # Note: le nom exact doit correspondre
        "BRICOT DEPOT",
        "BRICOMAN",
        "BRICORAMA FRANCE",
        "CASTORAMA FRANCE"
    ]

    try:
        print(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(
            nom_fichier_entree,
            header=0,
            names=headers,
            sep=',',
            on_bad_lines='warn'
        )
        print(f"{len(df)} lignes lues au total.")

        print(f"Filtrage strict sur la liste de noms légaux...")
        # .isin() vérifie une correspondance exacte dans la liste
        df_filtre = df[df['denominationUniteLegale'].isin(noms_legaux_a_garder)].copy() # vérification stricte sz la dénorminationUniteLegale selon ma liste
        print(f"Après filtrage strict, {len(df_filtre)} lignes correspondent.")

        if not df_filtre.empty: # Vérification si le DataFrame filtré n'est pas vide
            print("Formatage des adresses (nettoyage des 'nan')...") # annonce de l'étape de formatage des adresses
            address_cols = ['complementAdresseEtablissement', 'numeroVoieEtablissement', # colonnes d'adresse à nettoyer
                            'indiceRepetitionEtablissement', 'typeVoieEtablissement', 'libelleVoieEtablissement']
            for col in address_cols: # pour chaque colonne d'adresse
                df_filtre[col] = df_filtre[col].fillna('') # remplacement des 'nan' par des chaînes vides
            df_filtre['adresse_part_1'] = df_filtre[address_cols].astype(str).agg(' '.join, axis=1) # concaténation des colonnes d'adresse en une seule colonne
            df_filtre['adresse_complete'] = df_filtre['adresse_part_1'] + ', ' + df_filtre[ # ajout du code postal et de la commune
                'codePostalEtablissement'].astype(str) + ' ' + df_filtre['libelleCommuneEtablissement'].astype(str)
            df_filtre['adresse_complete'] = df_filtre['adresse_complete'].str.replace(r'\s+', ' ',regex=True).str.strip(
            ', ').str.strip() # nettoyage des espaces superflus et des virgules

            print("Conversion des coordonnées Lambert en GPS...") # annonce de la conversion des coordonnées
            coords = df_filtre.apply(convert_lambert93_to_gps, axis=1, result_type='expand') # application de la fonction de conversion sur chaque ligne
            df_filtre['latitude'] = coords[0] # ajout de la latitude au DataFrame (position 0 des coordonnées)
            df_filtre['longitude'] = coords[1] # ajout de la longitude au DataFrame (position 1 des coordonnées)

            df_final = df_filtre[
                ['siret', 'denominationUniteLegale', 'adresse_complete', 'latitude', 'longitude']].rename(
                columns={'denominationUniteLegale': 'denomination_sociale'})

            print("Suppression des lignes sans coordonnées GPS valides...")
            lignes_avant_nettoyage = len(df_final)
            #df_final.dropna(subset=['latitude', 'longitude'], inplace=True)
            lignes_apres_nettoyage = len(df_final)
            print(f"{lignes_avant_nettoyage - lignes_apres_nettoyage} lignes ont été supprimées.")

            print("Tri des résultats par nom d'enseigne...")
            df_final.sort_values(by='denomination_sociale', inplace=True)

            print(f"Enregistrement de {len(df_final)} lignes propres dans '{nom_fichier_sortie}'...")
            df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')

            print(f"compte des résultats par enseigne :\n{df_final['denomination_sociale'].value_counts()}")

            print("\nOpération terminée avec succès !")
            print(f"Le fichier '{nom_fichier_sortie}' a été créé.")
        else:
            print("Aucun établissement ne correspond aux noms légaux spécifiés.")

    except FileNotFoundError:
        print(f"ERREUR : Le fichier '{nom_fichier_entree}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")