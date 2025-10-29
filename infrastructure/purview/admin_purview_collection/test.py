import requests
import os
import uuid
from azure.identity import ClientSecretCredential
from dotenv import load_dotenv

"""
ce fichier permet de créer et déclencher un scan purview de manière automatisée, grâce à un service principal créé en amont
Les paramètres du scan sont définis dans la fonction main
"""

# fonction d'authentification
def get_auth_headers():
    """
    S'authentifie via un Principal de Service et retourne les en-têtes HTTP nécessaires.
    :return: Un dictionnaire d'en-têtes ou None si l'authentification échoue.
    """
    print("Tentative d'authentification via Principal de Service...")
    try:
        tenant_id = os.environ["AZURE_TENANT_ID"]
        client_id = os.environ["AZURE_CLIENT_ID"]
        client_secret = os.environ["AZURE_CLIENT_SECRET"]

        credential = ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret
        )
        token_info = credential.get_token("https://purview.azure.net/.default")
        print("✅ Authentification réussie.")

        return {
            'Authorization': f'Bearer {token_info.token}',
            'Content-Type': 'application/json'
        }
    except Exception as e:
        print(f"❌ Échec de l'authentification : {e}")
        print(
            "Veuillez vérifier les variables d'environnement AZURE_TENANT_ID, AZURE_CLIENT_ID, et AZURE_CLIENT_SECRET.")
        return None


# ici on crée le jeu de règles "Custom"
def create_scan_rule_set(headers: dict, account_name: str, ruleset_name: str) -> bool:
    """
    Crée ou met à jour le Jeu de Règles d'Analyse (Scan Rule Set) "Custom".
    C'est ici que l'on définit les classifications et les types de fichiers.
    """
    print(f"Création/Mise à jour du jeu de règles '{ruleset_name}'...")
    api_version = '2023-09-01'  # API pour les scanRuleSets
    url = f"https://{account_name}.purview.azure.com/scan/scanRuleSets/{ruleset_name}"

    body = {
        "kind": "AdlsGen2",  # Doit correspondre au type de votre source
        "properties": {
            "description": "to scan if sensitive data appear (personnal data)",
            "fileExtensions": [
                "JSON", "PSV", "SSV", "TSV", "TXT", "XML", "PARQUET", "AVRO", "ORC",
                "DOC", "DOCM", "DOCX", "DOT", "ODP", "ODS", "ODT", "PDF", "POT",
                "PPS", "PPSX", "PPT", "PPTM", "PPTX", "XLC", "XLS", "XLSB",
                "XLSM", "XLSX", "XLT", "GZIP", "CSV"
            ],
            "classificationRules": [
                "MICROSOFT.PERSONAL.PERSON_NAME",
                "MICROSOFT.PERSONAL.ADDRESS",
                "MICROSOFT.PERSONAL.DATE_OF_BIRTH",
                "MICROSOFT.PERSONAL.EMAIL_ADDRESS",
                "MICROSOFT.PERSONAL.ETHNIC_GROUP",
                "MICROSOFT.PERSONAL.EU_GPS_COORDINATES",
                "MICROSOFT.PERSONAL.EU_MOBILE_PHONE_NUMBER",
                "MICROSOFT.PERSONAL.EU_PHONE_NUMBER",
                "MICROSOFT.PERSONAL.LATITUDE_LONGITUDE",
                "MICROSOFT.PERSONAL.JAPAN.MY_NUMBER_CORPORATE",
                "MICROSOFT.PERSONAL.JAPAN.MY_NUMBER_PERSONAL",
                "MICROSOFT.PERSONAL.AGE",
                "MICROSOFT.PERSONAL.GENDER",
                "MICROSOFT.PERSONAL.IP_ADDRESS",
                "MICROSOFT.PERSONAL.US_PHONE_NUMBER"
            ]
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ Jeu de règles '{ruleset_name}' créé avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec création jeu de règles. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


# ici on crée la définition du scan en utilisant le jeu de règles "Custom"
def create_scan_personal_data(headers: dict, account_name: str, datasource_name: str, collection_name: str,
                              scan_name: str,
                              credential_name: str, ruleset_name: str) -> bool:  # Ajout de ruleset_name en paramètre
    """
    Crée ou met à jour la définition d'un scan dans Purview qui *utilise* un jeu de règles "Custom".
    :return: True si succès, False si échec.
    """
    print(f"Création/Mise à jour de la définition du scan '{scan_name}'...")
    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}"
    # ruleset_name = "sensitive-data" # On le reçoit en paramètre maintenant

    # Le body est simplifié. Il ne fait que *référencer* le jeu de règles.
    body = {
        "kind": "AdlsGen2Credential",
        "properties": {
            "scanRulesetName": ruleset_name,  # Utilise le nom du jeu de règles
            "scanRulesetType": "Custom",  # Doit être "Custom"
            "collection": {"type": "CollectionReference", "referenceName": collection_name},
            "credential": {"credentialType": "AccountKey", "referenceName": credential_name},
            "description": "to scan if sensitive data appear (personal data)"
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print("✅ Définition du scan créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création du scan. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False

# ici on crée la définition du scan standard (sans jeu de règles "Custom")
def create_scan_definition(headers: dict, account_name: str, datasource_name: str, collection_name: str, scan_name: str,
                           credential_name: str) -> bool:
    """
    Crée ou met à jour la définition d'un scan dans Purview.
    :return: True si succès, False si échec.
    """
    print(f"Création/Mise à jour de la définition du scan '{scan_name}'...")
    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}"

    body = {
        "kind": "AdlsGen2Credential",
        "properties": {
            "scanRulesetName": "AdlsGen2",
            "scanRulesetType": "System",
            "collection": {"type": "CollectionReference", "referenceName": collection_name},
            "credential": {"credentialType": "AccountKey", "referenceName": credential_name}
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print("✅ Définition du scan créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False

# ici on lance un scan existant (optionnel)
def trigger_scan_run(headers: dict, account_name: str, datasource_name: str, scan_name: str) -> str:
    """
    Lance l'exécution d'un scan et retourne l'ID de l'exécution.
    :return: L'ID de l'exécution (runId) ou None si échec.
    """
    print(f"Lancement du scan '{scan_name}'...")
    run_id = str(uuid.uuid4())
    api_version_run = '2021-10-01-preview'  # API version découverte via le portail
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}/runs/{run_id}"
    body = {"scanLevel": "Full"}

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version_run})
        response.raise_for_status()
        print(f"✅ Scan lancé avec succès. RunId : {run_id}")
        return run_id
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec du lancement. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return None


def load_list_from_file(file_path: str) -> list:
    """Charge une liste de termes depuis un fichier .txt."""
    print(f"Lecture du fichier local : {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Lit chaque ligne, enlève les espaces et les sauts de ligne et filtre les lignes vides
            items = [line.strip() for line in f if line.strip()]

        if not items:
            print(f"⚠️  Le fichier '{file_path}' est vide.")
            return []

        print(f"✅ Fichier lu. {len(items)} termes trouvés.")
        return items

    except FileNotFoundError:
        print(f"❌ ERREUR : Fichier non trouvé : {file_path}")
        return None  # Retourne None pour indiquer une erreur
    except Exception as e:
        print(f"❌ Erreur inattendue lors de la lecture du fichier : {e}")
        return None


def create_classification_rule(headers: dict, account_name: str, rule_name: str, items_list: list) -> bool:
    """
    Crée une règle de classification 'Custom' (type RegEx) à partir d'une liste de mots.
    """
    print(f"Création/Mise à jour de la RÈGLE DE CLASSIFICATION '{rule_name}'...")

    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/classificationrules/{rule_name}"

    # Construire le pattern RegEx à partir de la liste, car l'API de Microsoft Purview attend une seule expression régulière plutôt qu'une liste
    regex_pattern = f"({'|'.join(items_list)})"

    body = {
        "kind": "Custom",
        "properties": {
            "classificationName": rule_name,
            "description": f"Règle custom pour {rule_name} (générée par script)",

            # On définit un pattern de données (pour les fichiers)
            "dataPatterns": [
                {
                    "kind": "Regex",
                    "pattern": regex_pattern
                }
            ],
            "minimumPercentageMatch": 60
        }
    }

    try:
        response = requests.put(url=url, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ Règle de classification '{rule_name}' créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec création règle. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False


def main():
    """
    Fonction principale qui orchestre le processus de création et de lancement du scan.
    """
    # paramètres du scan
    account_name = "pbo-purview2"
    datasource_name = "AzureDataLakeStorage-efj"
    collection_name = "raw"
    scan_name = "Scan-Z1P"
    credential_name = "connect-to-dl"
    ruleset_name = "sensitive-data" # nom du lot de règles "Custom"

    load_dotenv()

    print(f"--- Début d'orchestration du scan pour la source '{datasource_name}' ---")

    auth_headers = get_auth_headers()
    if not auth_headers:
        return  # Stoppe le script si l'authentification échoue

    # 1. Créer le jeu de règles "Custom"
    success_ruleset = create_scan_rule_set(
        headers=auth_headers,
        account_name=account_name,
        ruleset_name=ruleset_name
    )

    if not success_ruleset:
        print("Échec de la création du jeu de règles. Arrêt.")
        return

    # 2. Créer la définition du scan en utilisant le jeu de règles "Custom"
    success_scan = create_scan_personal_data(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        collection_name=collection_name,
        scan_name=scan_name,
        credential_name=credential_name,
        ruleset_name=ruleset_name  # On passe le nom en paramètre
    )

    if not success_scan:
        print("Échec de la création du scan. Arrêt.")
        return  # Arrête le script si la création échoue

    # 3. Lancer le scan (optionnel)
    """""""""
    trigger_scan_run(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        scan_name=scan_name
    )
    """""""""
    print("--- Fin du processus de scan ---")

def main2():
    account_name = "pbo-purview2"
    datasource_name = "AzureDataLakeStorage-efj"
    collection_name = "raw"
    scan_name = "Scan-Z1P"
    credential_name = "connect-to-dl"
    ruleset_name = "sensitive-data"  # nom du lot de règles "Custom"
    categories_rule_name = "ClassificationCategorieProduit"
    categories_file = "cat_produits.txt"
    items_list = load_list_from_file(categories_file)
    load_dotenv()

    print(f"--- Début d'orchestration du scan pour la source '{datasource_name}' ---")

    auth_headers = get_auth_headers()
    if not auth_headers:
        return  # Stoppe le script si l'authentification échoue

    # 1. Créer le jeu de règles "Custom"
    success_ruleset = create_classification_rule(
        headers=auth_headers,
        account_name=account_name,
        items_list=items_list,
        rule_name=categories_rule_name
    )

    if not success_ruleset:
        print("Échec de la création du jeu de règles. Arrêt.")
        return

    # 2. Créer la définition du scan en utilisant le jeu de règles "Custom"
    success_scan = create_scan_personal_data(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        collection_name=collection_name,
        scan_name=scan_name,
        credential_name=credential_name,
        ruleset_name=ruleset_name  # On passe le nom en paramètre
    )

    if not success_scan:
        print("Échec de la création du scan. Arrêt.")
        return  # Arrête le script si la création échoue

    # 3. Lancer le scan (optionnel)
    """""""""
        trigger_scan_run(
            headers=auth_headers,
            account_name=account_name,
            datasource_name=datasource_name,
            scan_name=scan_name
        )
        """""""""
    print("--- Fin du processus de scan ---")


if __name__ == "__main__":
    main()