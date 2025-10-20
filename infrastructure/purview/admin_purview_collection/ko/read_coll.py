import requests
import argparse
import json
from azure.identity import DefaultAzureCredential


def export_purview_glossary(account_name: str, glossary_name: str = "Glossary"):
    """
    Exporte les termes d'un glossaire spécifique depuis un compte Microsoft Purview.
    """
    print(f"Tentative d'exportation du glossaire '{glossary_name}' depuis le compte '{account_name}'...")

    # --- 1. Authentification ---
    try:
        credential = DefaultAzureCredential()
        token_info = credential.get_token("https://purview.azure.net/.default")
        access_token = token_info.token
        print("Authentification auprès d'Azure réussie.")
    except Exception as e:
        print(f"❌ Échec de l'authentification : {e}")
        return

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    # --- 2. Étape 1 : Trouver le GUID du glossaire ---
    glossary_guid = None
    try:
        print(f"Recherche de l'identifiant pour le glossaire '{glossary_name}'...")
        # Endpoint pour lister tous les glossaires
        glossaries_url = f"https://{account_name}.purview.azure.com/catalog/api/atlas/v2/glossary"
        response = requests.get(url=glossaries_url, headers=headers)
        response.raise_for_status()

        # === CORRECTION ICI ===
        # L'API retourne directement une liste, pas un dictionnaire contenant une clé 'list'.
        glossaries = response.json()

        for g in glossaries:
            if g.get('name') == glossary_name:
                glossary_guid = g.get('guid')
                break

        if not glossary_guid:
            print(f"❌ Impossible de trouver un glossaire nommé '{glossary_name}'.")
            return

        print(f"Identifiant (GUID) trouvé : {glossary_guid}")

    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la récupération de la liste des glossaires. Erreur: {e.response.text}")
        return

    # --- 3. Étape 2 : Exporter les termes du glossaire en utilisant son GUID ---
    try:
        print(f"Exportation des termes pour le glossaire GUID {glossary_guid}...")
        # Endpoint pour lister les termes d'un glossaire spécifique
        terms_url = f"https://{account_name}.purview.azure.com/catalog/api/atlas/v2/glossary/{glossary_guid}/terms"
        response = requests.get(url=terms_url, headers=headers)
        response.raise_for_status()

        # Sauvegarder les termes dans un fichier JSON
        backup_filename = f"{account_name}_glossary_backup.json"
        with open(backup_filename, 'w', encoding='utf-8') as f:
            json.dump(response.json(), f, ensure_ascii=False, indent=4)

        print(f"✅ Glossaire exporté avec succès dans le fichier '{backup_filename}'")

    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de l'exportation des termes. Erreur: {e.response.text}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Exporte un glossaire depuis Microsoft Purview.")
    parser.add_argument("--account-name", required=True, help="Le nom du compte Purview.")
    parser.add_argument("--glossary-name", default="Glossary", help="Le nom du glossaire à exporter.")
    args = parser.parse_args()

    export_purview_glossary(args.account_name, args.glossary_name)