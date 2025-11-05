import requests
import os
import uuid
import argparse  # On importe le module pour les arguments
from azure.identity import ClientSecretCredential
from dotenv import load_dotenv
import time
import re

"""
Boîte à outils pour Microsoft Purview.
Permet de gérer les classifcations, les jeux de règles et les scans
via des commandes en ligne.
"""

# ici on s'authentifie et retourne les en-têtes HTTP
def get_auth_headers():
    """S'authentifie et retourne les en-têtes HTTP."""
    print("Tentative d'authentification...")
    try:
        tenant_id = os.environ["AZURE_TENANT_ID"]
        client_id = os.environ["AZURE_CLIENT_ID"]
        client_secret = os.environ["AZURE_CLIENT_SECRET"]
        credential = ClientSecretCredential(tenant_id, client_id, client_secret)
        token_info = credential.get_token("https://purview.azure.net/.default")
        print("✅ Authentification réussie.")
        return {
            'Authorization': f'Bearer {token_info.token}',
            'Content-Type': 'application/json'
        }
    except Exception as e:
        print(f"❌ Échec de l'authentification : {e}")
        return None

# ici on charge une liste de termes depuis un fichier texte
def load_list_from_file(file_path: str) -> list:
    """Charge une liste de termes depuis un fichier .txt."""
    print(f"Lecture du fichier local : {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            items = [line.strip() for line in f if line.strip()]
        if not items:
            print(f"⚠️  Le fichier '{file_path}' est vide.")
            return []
        print(f"✅ Fichier lu. {len(items)} termes trouvés.")
        return items
    except FileNotFoundError:
        print(f"❌ ERREUR : Fichier non trouvé : {file_path}")
        return None
    except Exception as e:
        print(f"❌ Erreur inattendue lors de la lecture du fichier : {e}")
        return None

# ici on crée une règle de classification custom (RegEx) à partir d'une liste de termes
def create_classification_definition(headers: dict, account_name: str, classification_name: str) -> bool:
    """
    BRIQUE 0 (maintenant interne) : Crée la DÉFINITION de Classification (l'étiquette).
    """
    print(f"[Étape 0] Vérification/Création de l'ÉTIQUETTE '{classification_name}'...")
    url = f"https://{account_name}.purview.azure.com/catalog/api/atlas/v2/types/typedefs"

    body = {
        "classificationDefs": [
            {
                "name": classification_name,
                "description": f"Étiquette personnalisée {classification_name} (générée par script)",
                "superTypeNames": ["MICROSOFT.BASE.CLASSIFICATION"]
            }
        ]
    }

    try:
        response = requests.post(url=url, headers=headers, json=body)
        if response.status_code == 409:  # 409 Conflict
            print(f"ℹ️  [Étape 0] L'étiquette '{classification_name}' existe déjà. C'est OK.")
            return True
        response.raise_for_status()
        print(f"✅ [Étape 0] Étiquette '{classification_name}' créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(
            f"❌ [Étape 0] Échec création étiquette. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


# MODIFIÉE : Elle ne prend plus qu'un seul nom
def create_classification_rule(headers: dict, account_name: str, rule_name: str, items_list: list, classification_name:str) -> bool:
    """
    FONCTION TRANSFORMÉE : Crée l'étiquette (Brique 0) PUIS la règle (Brique 1)
    en utilisant le MÊME NOM pour les deux.
    """

    # --- BRIQUE 0 ---
    # On crée l'étiquette (la Classification) avec le nom fourni
    #success_brique_0 = create_classification_definition(headers, account_name, name)

    #if not success_brique_0:
    #    print("❌ Échec de l'étape 0, la règle (Brique 1) ne sera pas créée.")
    #    return False

    # On garde la pause, c'est une bonne pratique
    #print("... Attente de 5 secondes pour la propagation de l'étiquette ...")
    #time.sleep(5)

    # --- BRIQUE 1 ---
    # L'étiquette existe, on crée la règle (l'Inspecteur)
    print(
       f"[Étape 1] Création/Mise à jour de la RÈGLE '{rule_name}' pour appliquer l'étiquette '{classification_name}'...")
    api_version = '2023-09-01'

    # On utilise le nom dans L'URL
    url = f"https://{account_name}.purview.azure.com/scan/classificationrules/{rule_name}"

    # On "échappe" (escape) chaque terme pour que les caractères spéciaux (comme . + * () etc.) soient traités comme du texte normal.
    # sinon, les regex peuvent mal fonctionner car les caractères spéciaux ont des significations particulières en regex.
    #escaped_items = [re.escape(item) for item in items_list]

    # 2. On joint les termes avec un pipe.
    #joined_items = '|'.join(escaped_items)
    joined_items = '|'.join(items_list)


    # 3. On entoure le tout de \b (word boundaries) pour un match de mot entier,
    #    et de (?i) (case-insensitive)
    #regex_pattern = f"(?i)({joined_items})"
    #regex_pattern = f"(?i)\\b({joined_items})\\b"
    regex_pattern = joined_items

    body = {
        "kind": "Custom",
        "properties": {
            "classificationName": classification_name,  # <-- LE LIEN
            "description": f"Règle et classification custom {rule_name}",
            "dataPatterns": [{"kind": "Regex", "pattern": regex_pattern}],
            "minimumPercentageMatch": 1
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ [Étape 1] Règle '{rule_name}' créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ [Étape 1] Échec création règle. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False



# ici on crée un lot (jeu) de règles custom à partir d'une liste de règles
def create_scan_rule_set(headers: dict, account_name: str, ruleset_name: str, classification_rules_list: list) -> bool:
    """BRIQUE 2 : Crée un Jeu de Règles 'Custom' en utilisant la liste de classifications fournie."""
    print(f"Création/Mise à jour du JEU DE RÈGLES '{ruleset_name}'...")
    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/scanRuleSets/{ruleset_name}"

    body = {
        "kind": "AdlsGen2",  # Pourrait aussi être un paramètre !
        "properties": {
            "description": f"Jeu de règles custom '{ruleset_name}' (généré par script)",

            "scanningRule": {
                "fileExtensions":[
                    "JSON", "PSV", "SSV", "TSV", "TXT", "XML", "PARQUET", "AVRO", "ORC",
                    "DOC", "DOCM", "DOCX", "DOT", "ODP", "ODS", "ODT", "PDF", "POT",
                    "PPS", "PPSX", "PPT", "PPTM", "PPTX", "XLC", "XLS", "XLSB",
                    "XLSM", "XLSX", "XLT", "CSV"
                ],
                "customFileExtensions": []
            },
            "includedCustomClassificationRuleNames": classification_rules_list,
            },
        }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ Jeu de règles '{ruleset_name}' créé avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec création jeu de règles. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


def create_scan_definition(headers: dict, account_name: str, datasource_name: str, collection_name: str,
                           scan_name: str, credential_name: str, ruleset_name: str, ruleset_type: str) -> bool:
    """
    BRIQUE 3 : Crée une définition de scan. Peut être 'System' ou 'Custom'.
    (Ceci remplace 'create_scan_definition' et 'create_scan_personal_data')
    """
    print(f"Création/Mise à jour de la DÉFINITION DU SCAN '{scan_name}'...")
    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}"

    body = {
        "kind": "AdlsGen2Credential",
        "properties": {
            "scanRulesetName": ruleset_name,
            "scanRulesetType": ruleset_type,  # "System" ou "Custom"
            "collection": {"type": "CollectionReference", "referenceName": collection_name},
            "credential": {"credentialType": "AccountKey", "referenceName": credential_name}
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ Définition du scan '{scan_name}' créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création du scan. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


def trigger_scan_run(headers: dict, account_name: str, datasource_name: str, scan_name: str) -> bool:
    """BRIQUE 4 : Lance un scan existant."""
    print(f"Lancement du scan '{scan_name}'...")
    run_id = str(uuid.uuid4())
    api_version_run = '2021-10-01-preview'
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}/runs/{run_id}"
    body = {"scanLevel": "Full"}

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version_run})
        response.raise_for_status()
        print(f"✅ Scan '{scan_name}' lancé avec succès. RunId : {run_id}")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec du lancement. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


def main():
    # --- 1. Définir les commandes ---
    parser = argparse.ArgumentParser(description="Outil de gestion pour Microsoft Purview.")
    parser.add_argument("-a", "--account", required=True, help="Nom du compte Purview (ex: pbo-purview2)")

    # On crée des "sous-commandes" (comme 'git push', 'git pull')
    subparsers = parser.add_subparsers(dest="command", required=True, help="Action à exécuter")

    # Commande : create-label (Brique 0)
    p_create_label = subparsers.add_parser("create-label", help="Crée uniquement la DÉFINITION de Classification (l'étiquette).")
    p_create_label.add_argument("-n", "--name", required=True, help="Nom de l'étiquette (Classification) à créer.")

    # Commande : create-rule (CORRIGÉE : utilise les deux noms distincts)
    p_create_rule = subparsers.add_parser("create-rule", help="Crée une règle de classification RegEx.")
    p_create_rule.add_argument("-r", "--rule_name", required=True, help="Nom UNIQUE de la RÈGLE (ex: RegleCatpdt).")
    p_create_rule.add_argument("-cn", "--classification_name", required=True, help="Nom de la CLASSIFICATION (Étiquette) à lier (ex: CategorieProduit).")
    p_create_rule.add_argument("-f", "--file", required=True, help="Chemin vers le fichier .txt des termes.")

    # Commande : create-ruleset
    p_create_ruleset = subparsers.add_parser("create-ruleset", help="Créer un jeu de règles custom.")
    p_create_ruleset.add_argument("-n", "--name", required=True, help="Nom du jeu de règles (ex: JeuDeRegles_Categories)")
    p_create_ruleset.add_argument("-r", "--rules", required=True, nargs='+', help="Liste des règles à inclure (ex: CUSTOM.MaRegle MICROSOFT.PERSONAL.EMAIL_ADDRESS)")

    # Commande : create-scan
    p_create_scan = subparsers.add_parser("create-scan", help="Créer une définition de scan.")
    p_create_scan.add_argument("-n", "--name", required=True, help="Nom du scan (ex: Scan_Categories)")
    p_create_scan.add_argument("-d", "--datasource", required=True, help="Nom de la source de données (ex: AzureDataLakeStorage-efj)")
    p_create_scan.add_argument("-c", "--collection", required=True, help="Nom de la collection (ex: raw)")
    p_create_scan.add_argument("-cred", "--credential", required=True, help="Nom du credential (ex: connect-to-dl)")
    p_create_scan.add_argument("-rn", "--ruleset-name", required=True, help="Nom du jeu de règles à utiliser (ex: AdlsGen2 ou JeuDeRegles_Categories)")
    p_create_scan.add_argument("-rt", "--ruleset-type", required=True, choices=['System', 'Custom'], help="Type du jeu de règles (System ou Custom)")

    # Commande : trigger-scan
    p_trigger_scan = subparsers.add_parser("trigger-scan", help="Lancer un scan existant.")
    p_trigger_scan.add_argument("-n", "--name", required=True, help="Nom du scan à lancer")
    p_trigger_scan.add_argument("-d", "--datasource", required=True, help="Source de données du scan")

    # --- 2. Analyser les arguments ---
    args = parser.parse_args()

    # --- 3. S'authentifier (commun à toutes les commandes) ---
    load_dotenv()
    auth_headers = get_auth_headers()
    if not auth_headers:
        return

    # --- 4. Exécuter la bonne "brique" ---

    if args.command == "create-rule":
        items_list = load_list_from_file(args.file)
        if items_list:
            create_classification_rule(
                auth_headers,
                args.account,
                args.rule_name,
                items_list,
                args.classification_name
            )

    elif args.command == "create-label":
        create_classification_definition(
            auth_headers,
            args.account,
            args.name
        )

    elif args.command == "create-ruleset":
        create_scan_rule_set(auth_headers, args.account, args.name, args.rules)

    elif args.command == "create-scan":
        create_scan_definition(
            auth_headers, args.account, args.datasource, args.collection,
            args.name, args.credential, args.ruleset_name, args.ruleset_type
        )

    elif args.command == "trigger-scan":
        trigger_scan_run(auth_headers, args.account, args.datasource, args.name)

    print("\n--- Opération terminée. ---")


if __name__ == "__main__":
    main()

# scenario d'utilisation :

# > créer un scan system :
# python3 test2_ok.py --account pbo-purview2 create-scan --name Scan_SystemSimple --datasource AzureDataLakeStorage-efj --collection raw --credential connect-to-dl --ruleset-name AdlsGen2 --ruleset-type System
# > lancer ce scan system :
# python3 test2_ok.py --account pbo-purview2 trigger-scan --name Scan_SystemSimple --datasource AzureDataLakeStorage-efj
# > lancer un scan préexistant (par exemple créé via l'interface web) :
# python3 test2.py --account pbo-purview2 trigger-scan --name Scan-S5P --datasource AzureDataLakeStorage-efj

# > créer et lancer un scan custom (ici nommé catpdt) en 4 étapes :
# > prérequis : créer un fichier texte 'cat_produits.txt' avec une liste de catégories de produits (une par ligne)



#0 > séparer la création de l'étiquette (classification) de la création de la règle (inspecteur) :
# python3 test2_ok.py --account pbo-purview2 create-label --name CatpdtTest
# python3 test2_ok.py --account pbo-purview2 create-rule --rule_name RegleCatpdtTest --classification_name CatpdtTest --file cat_produits.txt
# 1 - créer une étiquette + une règle de classification custom à partir d'un fichier texte :
# python3 test2_ok.py --account pbo-purview2 create-rule --name catpdt --file cat_produits.txt
# 2 - créer un nouveau jeu de règles (à partir de la règle custom classificationpdt créée précédemment) (rubrique Scan rule sets dans Purview) :
# python3 test2_ok.py --account pbo-purview2 create-ruleset --name Lot_rules_catpdttest --rules RegleCatpdtTest
# 3 - créer une définition de scan utilisant le jeu de règles custom :
# python3 test2_ok.py --account pbo-purview2 create-scan --name Scan_CatpdtTest --datasource AzureDataLakeStorage-efj --collection raw --credential connect-to-dl --ruleset-name Lot_rules_catpdttest --ruleset-type Custom
# 4 - déclencher un scan custom (catpdt) :
# python3 test2_ok.py --account pbo-purview2 trigger-scan --name Scan_CatpdtTest --datasource AzureDataLakeStorage-efj