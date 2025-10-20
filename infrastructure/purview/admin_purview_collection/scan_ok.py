import requests
import os
from azure.identity import ClientSecretCredential
import uuid

def run_final_purview_scan():
    # === TOUTES LES VALEURS SONT CODÉES EN DUR ICI ===
    account_name = "pbo-purview2"
    datasource_name = "AzureDataLakeStorage-efj" # ou AzureDataLakeStorage-efj
    collection_name = "raw"
    scan_name = "Scan-S6P"
    credential_name = "connect-to-dl"
    api_version = '2023-09-01'
    # ===============================================

    print(f"Préparation du scan '{scan_name}' pour la source '{datasource_name}'...")

    # --- Authentification via Principal de Service ---
    try:
        # On lit les variables d'environnement
        tenant_id = os.environ["AZURE_TENANT_ID"]
        client_id = os.environ["AZURE_CLIENT_ID"]
        client_secret = os.environ["AZURE_CLIENT_SECRET"]

        # On utilise ClientSecretCredential au lieu de DefaultAzureCredential
        credential = ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret
        )

        token_info = credential.get_token("https://purview.azure.net/.default")
        access_token = token_info.token
        print("✅ Authentification via Principal de Service réussie.")
    except Exception as e:
        print(f"Échec de l'authentification : {e}")
        print("Veuillez vérifier que les variables d'environnement AZURE_TENANT_ID, AZURE_CLIENT_ID, et AZURE_CLIENT_SECRET sont bien définies.")
        return

    # ... Le reste du script (headers, body, appels API) ne change pas ...
    headers = {'Authorization': f'Bearer {access_token}', 'Content-Type': 'application/json'}

    try:
        scan_definition_url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}"
        scan_body = {
            "kind": "AdlsGen2Credential",
            "properties": {
                "scanRulesetName": "AdlsGen2",
                "scanRulesetType": "System",
                "collection": {"type": "CollectionReference", "referenceName": collection_name},
                "credential": {"credentialType": "AccountKey", "referenceName": credential_name}
            }
        }

        response = requests.put(url=scan_definition_url, headers=headers, json=scan_body,
                                params={'api-version': api_version})
        response.raise_for_status()
        print("✅ Définition du scan créée avec succès.")

    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec de la création. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")
        return

        # --- Étape 2: Lancer le scan ---
    try:
        print(f"Lancement du scan '{scan_name}'...")
        run_id = str(uuid.uuid4())  # On doit générer un ID unique pour le run
        run_scan_url = f"https://{account_name}.purview.azure.com/scan/datasources/{datasource_name}/scans/{scan_name}/runs/{run_id}"
        api_version_run = '2021-10-01-preview'
        response = requests.put(url=run_scan_url, headers=headers, json={"scanLevel": "Full"},
                                params={'api-version': api_version_run})
        response.raise_for_status()
        print(f"✅ Scan lancé avec succès. RunId : {run_id}")

    except requests.exceptions.HTTPError as e:
        print(f"❌ Échec du lancement. Erreur HTTP : {e.response.status_code}, Réponse : {e.response.text}")

if __name__ == "__main__":
    run_final_purview_scan()