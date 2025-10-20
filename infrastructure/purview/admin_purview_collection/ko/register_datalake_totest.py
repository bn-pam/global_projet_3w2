import requests
import argparse
from azure.identity import DefaultAzureCredential


def register_datalake(account_name: str, collection_name: str, datalake_name: str, resource_id: str):
    data_source_name = f"DataSource-{datalake_name}"
    print(f"Tentative d'enregistrement de '{datalake_name}' avec l'ID '{resource_id}'...")

    # --- 1. Authentification ---
    try:
        credential = DefaultAzureCredential()
        token_info = credential.get_token("https://purview.azure.net/.default")
        access_token = token_info.token
        print("Authentification auprès d'Azure réussie.")
    except Exception as e:
        print(f"❌ Échec de l'authentification : {e}")
        return

    # --- 2. Préparation de la requête API ---
    api_endpoint = f"https://{account_name}.purview.azure.com/datasources/{data_source_name}"

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    body = {
        "kind": "AdlsGen2",
        "properties": {
            "resourceId": resource_id,
            "collection": {
                "type": "CollectionReference",
                "referenceName": collection_name
            }
        }
    }

    # --- 3. Exécution de l'appel API ---
    try:
        response = requests.put(url=api_endpoint, headers=headers, json=body, params={'api-version': '2023-09-01'})
        response.raise_for_status()
        print(f"✅ Succès ! La source de données '{data_source_name}' a été créée ou mise à jour.")
        print(response.json())
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de l'enregistrement. Erreur HTTP : {e.response.status_code}")
        print(f"Réponse de l'API : {e.response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enregistre un Data Lake dans Microsoft Purview.")
    parser.add_argument("--account-name", required=True, help="Le nom du compte Purview.")
    parser.add_argument("--collection-name", required=True, help="Le nom de la collection.")
    parser.add_argument("--datalake-name", required=True, help="Le nom du compte de stockage du Data Lake.")
    parser.add_argument("--resource-id", required=True, help="L'ID de ressource Azure complet du compte de stockage.")
    args = parser.parse_args()

    register_datalake(args.account_name, args.collection_name, args.datalake_name, args.resource_id)