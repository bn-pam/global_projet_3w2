import requests
import argparse
from azure.identity import DefaultAzureCredential


def create_purview_collection(account_name: str, collection_name: str, parent_collection: str):
    """
    Crée une collection dans un compte Microsoft Purview en utilisant l'API REST.
    """
    print(f"Tentative de création de la collection '{collection_name}' dans le compte '{account_name}'...")

    # 1. Authentification
    try:
        credential = DefaultAzureCredential()
        token_info = credential.get_token("https://purview.azure.net/.default")
        access_token = token_info.token
        print("✅ Authentification auprès d'Azure réussie.")
    except Exception as e:
        print(f"❌ Échec de l'authentification : {e}")
        return

    # 2. Préparation de la requête API
    api_endpoint = f"https://{account_name}.purview.azure.com/collections/{collection_name}"

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    body = {
        "parentCollection": {
            "type": "CollectionReference",
            "referenceName": parent_collection
        },
        "description": f"Collection créée via un script Python."
    }

    # 3. Exécution de l'appel API
    try:
        # CORRECTION: Utilisation d'une version d'API compatible avec l'API des collections.
        api_version = '2019-11-01-preview'
        response = requests.put(url=api_endpoint, headers=headers, json=body, params={'api-version': api_version})
        response.raise_for_status()
        print(f"✅ Succès ! La collection '{collection_name}' a été créée ou mise à jour.")
        print(response.json())
    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création de la collection. Erreur HTTP : {e.response.status_code}")
        print(f"Réponse de l'API : {e.response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Crée une collection dans Microsoft Purview.")
    parser.add_argument("--account-name", required=True, help="Le nom du compte Purview.")
    parser.add_argument("--collection-name", required=True, help="Le nom de la nouvelle collection à créer.")
    parser.add_argument("--parent-collection", help="La collection parente. Par défaut, la collection racine.",
                        default=None)
    args = parser.parse_args()

    parent = args.parent_collection if args.parent_collection else args.account_name

    create_purview_collection(args.account_name, args.collection_name, parent)

# Exemple d'exécution :
# python create_coll.py --account-name moncomptepurview --collection-name maNouvelleCollection --parent-collection collectionParente
# python3 create_coll_ok.py --account-name "pbo-purview2" --collection-name "silver" --parent-collection "pbo-purview2"


