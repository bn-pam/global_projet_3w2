import requests
import os
import uuid
from azure.identity import ClientSecretCredential
from dotenv import load_dotenv

"""
ce fichier permet de créer et déclencher un scan purview de manière automatisée, grâce à un service principal créé en amont
Les paramètres du scan sont définis dans la fonction main
"""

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

def create_scan_personal_data(headers: dict, account_name: str, datasource_name: str, collection_name: str, scan_name: str,
                           credential_name: str) -> bool:
    """
    Crée ou met à jour la définition d'un scan dans Purview.
    :return: True si succès, False si échec.
    """
    print(f"Création/Mise à jour de la définition du scan '{scan_name}'...")
    api_version = '2023-09-01'
    url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}"
    ruleset_name = "sensitive-data"

    body = {
        "kind": "AdlsGen2Credential",
        "scanRulesetType": "Custom",
        "properties": {
            "scanRulesetName": ruleset_name,
            "scanRulesetType": "Custom",
            "collection": {"type": "CollectionReference", "referenceName": collection_name},
            "credential": {"credentialType": "AccountKey", "referenceName": credential_name},
            "description": "to scan if sensitive data appear (personal data)",
            "kind": "Custom",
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
        print("✅ Définition du scan créée avec succès.")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return False

def trigger_scan_run(headers: dict, account_name: str, datasource_name: str, scan_name: str) -> str:
    """
    Lance l'exécution d'un scan et retourne l'ID de l'exécution.
    :return: L'ID de l'exécution (runId) ou None si échec.
    """
    print(f"Lancement du scan '{scan_name}'...")
    run_id = str(uuid.uuid4())
    api_version_run = '2021-10-01-preview'  # API version fonctionnelle, découverte via le portail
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


def main():
    """
    Fonction principale qui orchestre le processus de création et de lancement du scan.
    """
    # paramètres du scan
    account_name = "pbo-purview2" # nom du compte purview on peut le modifier
    datasource_name = "AzureDataLakeStorage-efj" # nom de la source de données on peut le modifier mais il faut d'abord enregistrer la source de données
    collection_name = "raw" # nom de la collection où se trouve la source de données on peut le modifier
    scan_name = "Scan-S5P" # nom du scan à créer on peut le modifier
    credential_name = "connect-to-dl" # nom du credential créé dans Purview Studio
    load_dotenv()

    print(f"--- Début d'orchestration du scan pour la source '{datasource_name}' ---")

    # 1. Obtenir les en-têtes d'authentification
    auth_headers = get_auth_headers()
    if not auth_headers:
        return  # Stoppe le script si l'authentification échoue

    # 2. Créer la définition du scan
    success = create_scan_definition(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        collection_name=collection_name,
        scan_name=scan_name,
        credential_name=credential_name
    )
    if not success:
        return  # Arrête le script si la création échoue

    # 3. Lancer le scan
    trigger_scan_run(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        scan_name=scan_name
    )

    print("--- Fin du processus de scan ---")

def main2():
    """
    Fonction principale qui orchestre le processus de création et de lancement du scan.
    """
    # paramètres du scan
    account_name = "pbo-purview2"
    datasource_name = "AzureDataLakeStorage-efj"
    collection_name = "raw"
    scan_name = "Scan-Z1P"
    credential_name = "connect-to-dl"
    load_dotenv()

    print(f"--- Début d'orchestration du scan pour la source '{datasource_name}' ---")

    # 1. Obtenir les en-têtes d'authentification
    auth_headers = get_auth_headers()
    if not auth_headers:
        return  # Stoppe le script si l'authentification échoue

    # 2. Créer la définition du scan
    success = create_scan_personal_data(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        collection_name=collection_name,
        scan_name=scan_name,
        credential_name=credential_name
    )
    if not success:
        return  # Arrête le script si la création échoue

    # 3. Lancer le scan
    trigger_scan_run(
        headers=auth_headers,
        account_name=account_name,
        datasource_name=datasource_name,
        scan_name=scan_name
    )

    print("--- Fin du processus de scan ---")

if __name__ == "__main__":
    main2()