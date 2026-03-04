# ce module terraform prévoit l'importation du compte purview s'il existe déjà sous ce nom, dans ce groupe de ressource.

# S'il n'existe pas, terraform va le créer lors du apply

# Initialiser et appliquer la configuration Terraform comme suit :

```terraform
terraform init
terraform plan
terraform apply
```

# Récupèrer le nom du compte depuis la sortie Terraform
export PURVIEW_NAME=$(terraform output -raw purview_account_name)

# Exécuter le script Python pour créer une collection nommée "raw"
python3 create_purview_collection.py --account-name $PURVIEW_NAME --collection-name "raw"


-------------------------------------

# prérequis avant de register une data source 

## avoir les droits de Admin sur le compte purview

## enregistrer une data source datalake storage gen2 dans purview
- aller dans le portail azure purview
- aller dans la section "Data Map" -> "Sources"
- cliquer sur "+ Register" -> "Register new data source"
- choisir le type de source de données (dans notre cas: Azure Data Lake Storage Gen2)
- remplir les informations requises (nom, abonnement, compte de stockage, etc.)
- cliquer sur "Register" pour enregistrer la source de données
- il est possible que la source demande une authentification (service principal ou managed identity), qu'il faudra configurer et renseigner
-> lors de l'étape scan : credentiel > new >
- une fois la source de données enregistrée, on peut lancer un scan

## lancer un scan manuellement via la plateforme purview
- aller dans la section "Data Map" -> "Sources" 
- cliquer sur la source de données enregistrée
- cliquer sur "New scan"
- remplir les informations requises (nom du scan, collection, etc.)
- cliquer sur "Save & run" pour lancer le scan

## vérifier le statut du scan
- aller dans la section "Data Map" -> "Scans"
- cliquer sur le scan en cours pour voir les détails et le statut
- une fois le scan terminé, les données seront disponibles dans la collection spécifiée

--------------------

### Méthodo connecter une data source : Datalake Gen2 avec clé d'accès via Key Vault

Cela consiste grossièrement à héberger les clés du datalake dans le Key Vault et les utiliser dans Purview

Le principe est le suivant :

  * Récupérer la clé d'accès au Data Lake.
  * Héberger la clé dans un Azure Key Vault.
  * Autoriser Purview à lire le Secret dans le Key Vault.
  * Créer l'objet "Credential" dans Purview qui pointe vers le Key Vault.
  * Configurer le scan pour utiliser ce Credential.

Voici le processus complet, étape par étape.

-----

### \#\# Étape 1 : Récupérer la clé d'accès au Data Lake
1. Aller dans le portail Azure.
2. Naviguer vers le compte de stockage Azure Data Lake Storage Gen2.
3. Dans le menu de gauche, cliquer sur "Access keys".
4. Copier la clé d'accès (Key1 ou Key2).
5. Conserver cette clé pour l'étape suivante.
6. Note : Il est recommandé d'utiliser des rôles RBAC pour la production, mais pour ce guide, nous utilisons la clé d'accès.

-----
### \#\# Étape 2 : Héberger la clé dans un Azure Key Vault
1. Aller dans le portail Azure.
2. Naviguer vers le Key Vault que vous avez créé pour ce projet.
3. Dans le menu de gauche, cliquer sur "Secrets".
4. Cliquer sur "+ Generate/Import".
5. Nommer le secret (par exemple, "datalake-access-key").
6. Coller la clé d'accès au Data Lake dans le champ "Value".
7. Cliquer sur "Create" pour enregistrer le secret.
8. Conserver le nom du secret pour l'étape suivante.
9. Note :
10. Il est possible de configurer des versions pour les secrets, mais pour ce guide, nous utilisons la version par défaut.

-----
### \#\# Étape 3 : Autoriser Purview à lire le Secret dans le Key Vault
1. Aller dans le portail Azure.
2. Naviguer vers le Key Vault que vous avez utilisé à l'étape précédente.
3. Dans le menu de gauche, cliquer sur "Access policies".
4. Cliquer sur "+ Add Access Policy".
5. Dans la section "Secret permissions", sélectionner "Get" et "List".
6. Dans la section "Select principal", rechercher et sélectionner le compte de service Purview (généralement nommé "Azure Purview <votre_nom_de_purview>").
7. Cliquer sur "Add" pour ajouter la politique d'accès.
8. Cliquer sur "Save" pour enregistrer les modifications.
9. Note : Il peut falloir quelques minutes pour que les modifications prennent effet.
10. Assurez-vous que le compte de service Purview a bien les permissions nécessaires.

-----
### \#\# Étape 4 : Créer l'objet "Credential" dans Purview qui pointe vers le Key Vault
1. Aller dans le portail Azure Purview.
2. Naviguer vers la section "Data Map" -> "Credentials".
3. Cliquer sur "+ New Credential".
4. Nommer le Credential (par exemple, "datalake-keyvault-credential").
5. Sélectionner "Azure Key Vault" comme type de Credential.
6. Renseigner les informations requises :
   - Subscription : Sélectionner l'abonnement Azure.
   - Key Vault : Sélectionner le Key Vault où le secret est hébergé.
   - Secret Name : Renseigner le nom du secret (par exemple, "datalake-access-key").
   - Secret Version : Laisser vide pour utiliser la version par défaut.
   - Description : Optionnel, ajouter une description pour le Credential.

7. Cliquer sur "Create" pour enregistrer le Credential.
8. Conserver le nom du Credential pour l'étape suivante.
9. Note :
10. Assurez-vous que le Credential est correctement configuré et qu'il pointe vers le bon Key Vault
11. et secret.
12. Il est possible de tester le Credential en cliquant sur "Test Connection".
13. Si le test échoue, vérifier les permissions et la configuration du Key Vault.
14. Il est recommandé de documenter les Credentials pour une gestion future.
15. Assurez-vous que le Credential est bien visible dans la liste des Credentials.
16. Notez que les Credentials sont spécifiques à chaque compte Purview.
17. Si vous avez plusieurs comptes Purview, vous devrez créer des Credentials pour chacun d'eux.
18. Il est possible de créer des Credentials pour d'autres types de sources de données, mais pour ce guide, nous utilisons Azure Key Vault.

-----
### \#\# Étape 5 : Configurer le scan pour utiliser ce Credential
1. Aller dans le portail Azure Purview.
2. Naviguer vers la section "Data Map" -> "Sources".
3. Cliquer sur la source de données Azure Data Lake Storage Gen2 que vous avez enregistrée précédemment.
4. Cliquer sur "New Scan".
5. Nommer le scan (par exemple, "datalake-scan").
6. Sélectionner la collection où les données scannées seront stockées (par exemple, "raw").
7. Dans la section "Credential", sélectionner le Credential que vous avez créé à l'étape précédente (par exemple, "datalake-keyvault-credential").
8. Configurer les autres paramètres du scan selon vos besoins (par exemple, planification, options de scan, etc.).
9. Cliquer sur "Save & run" pour enregistrer et lancer le scan.
10. Note :
11. Il est possible de configurer des scans récurrents en utilisant la planification.
12. Assurez-vous que le scan est correctement configuré pour utiliser le Credential.
13. Une fois le scan terminé, vérifier les résultats dans la collection spécifiée.


## créer un scan de manière automatisée

0. se loguer via azure cli
> az login

1. créer un principal de service : 
> az ad sp create-for-rbac --name "Purview-Automation-SPN"

2. conserver le bloc json retourné par la console 
>{
  "appId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",  // C'est le CLIENT_ID
  "displayName": "Purview-Automation-SPN", // C'est le nom donné au service principal
  "password": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",   // C'est le CLIENT_SECRET
  "tenant": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"    // C'est le TENANT_ID
}


3. donner dans le datalake les permissions nécessaires à ce principal de service
> Lecteur des données blob storage (rôle)

4. donner dans purview les permissions nécessaires au principal de service, sur la collection souhaitée
> data source Admin (rôle)
(dans Data Map > Collection > nom de la collection souhaitée > Role assignments > Edit role assignments)

5. exécuter dans l'invite de commande les commandes suivantes : 
> export AZURE_TENANT_ID="collez_votre_tenant_id_ici"\
> export AZURE_CLIENT_ID="collez_votre_appId_ici" \
> export AZURE_CLIENT_SECRET="collez_votre_password_ici"

6. configurer les paramètres de `run_scan_ok.py`

7. exécuter `run_scan_ok.py`

