from script5 import geocode_address, convert_lambert93_to_gps
import pandas as pd
import re
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Liste des 86 en-têtes du fichier CSV de l'INSEE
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

# Si ce script est exécuté directement, il lit le fichier CSV d'entrée, filtre les enseignes, et effectue les transformations nécessaires
if __name__ == "__main__":
    nom_fichier_entree = 'siret_insee.csv'
    nom_fichier_sortie = 'siret-insee-clean.csv'
    mots_cles_enseignes = ["LEROY MERLIN", "BRICOT DEPOT", "BRICOMAN", "BRICORAMA", "CASTORAMA"]

    try:
        logging.info(f"Lecture du fichier '{nom_fichier_entree}'...")
        df = pd.read_csv(nom_fichier_entree, header=0, names=headers, sep=',', on_bad_lines='warn', dtype=str).fillna(
            '')

        logging.info("Filtrage des enseignes...")
        search_pattern = '|'.join(mots_cles_enseignes) # On crée un motif de recherche pour les mots clés des enseignes
        df_filtre = df[
            df['denominationUsuelleEtablissement'].str.contains(search_pattern, case=False) |
            df['denominationUniteLegale'].str.contains(search_pattern, case=False) |
            df['denominationUsuelle1UniteLegale'].str.contains(search_pattern, case=False)
            ].copy() # On filtre le DataFrame pour ne garder que les lignes contenant les mots clés des enseignes
        logging.info(f"Après filtrage, {len(df_filtre)} lignes correspondent.")

        if not df_filtre.empty:
            logging.info("\nDébut du traitement des données ligne par ligne...")

            final_results_list = [] # Liste pour stocker les résultats finaux

            for index, row in df_filtre.iterrows(): # On itère sur chaque ligne du DataFrame filtré
                address_cols = ['complementAdresseEtablissement', 'numeroVoieEtablissement', 'typeVoieEtablissement',
                                'libelleVoieEtablissement'] # On définit les colonnes d'adresse à utiliser
                adresse_part_1 = ' '.join([str(row[col]) for col in address_cols if str(row[col])]) # On crée la première partie de l'adresse en joignant les valeurs des colonnes d'adresse
                adresse_complete = (adresse_part_1.strip() + ', ' + row['codePostalEtablissement'] + ' ' + row[
                    'libelleCommuneEtablissement']) # On crée l'adresse complète en ajoutant le code postal et la commune
                adresse_complete = re.sub(r'\s+', ' ', adresse_complete).strip(', ').strip() # On nettoie l'adresse complète en supprimant les espaces multiples et les virgules superflues

                # 2. On essaie la conversion Lambert
                lat, lon = convert_lambert93_to_gps(
                    row['coordonneeLambertAbscisseEtablissement'],
                    row['coordonneeLambertOrdonneeEtablissement']
                )

                if lat is None: # Si la latitude n'est pas renseignée, on essaie de géocoder l'adresse avec notre fonction
                    lat, lon = geocode_address(adresse_complete) # On appelle la fonction de géocodage pour obtenir les coordonnées GPS à partir de l'adresse complète
                    time.sleep(0.21) # On ajoute un délai pour éviter de surcharger l'API de géocodage

                if lat is not None and lon is not None: # Si les coordonnées GPS sont valides, on les ajoute à la liste des résultats finaux
                    final_results_list.append({ # en créant un dictionnaire avec les informations de l'établissement et les coordonnées GPS
                        'siret': row['siret'],
                        'denomination_sociale': row['denominationUniteLegale'],
                        'adresse_complete': adresse_complete,
                        'latitude': round(float(lat), 6),
                        'longitude': round(float(lon), 6)
                    })

            logging.info("\nTraitement terminé.")

            if not final_results_list: # Si la liste des résultats finaux est vide, on affiche un message d'erreur
                logging.info("Aucun établissement avec des coordonnées valides n'a été trouvé.")
            else:
                df_final = pd.DataFrame(final_results_list) # On crée un DataFrame à partir de la liste des résultats finaux
                df_final.sort_values(by='denomination_sociale', inplace=True) # On trie le DataFrame par la colonne 'denomination_sociale'

                logging.info(f"Enregistrement de {len(df_final)} lignes propres dans '{nom_fichier_sortie}'...")
                df_final.to_csv(nom_fichier_sortie, index=False, encoding='utf-8-sig')
                logging.info("Opération terminée avec succès !")

    except Exception as e:
        logging.info(f"Une erreur inattendue et critique est survenue : {e}")