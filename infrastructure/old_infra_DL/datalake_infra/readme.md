## Fonctionnement du terraform infrastructure
Ce projet Terraform permet de créer une infrastructure Azure pour un datalake, 
en utilisant des ressources telles que Azure Data Lake Storage Gen2, Azure Key Vault, Azure Databricks et Azure Purview. 
Il est divisé en plusieurs étapes pour en faciliter la gestion et le déploiement.
Le temps de déploiement de l'infrastructure depuis le bootstrap jusque la fin de l'étape 2 est d'environ 20 minutes.

### Prérequis 
1. Terraform installé (version >= 0.14.9)
2. Azure CLI installé et configuré
3. Compte Azure avec abonnement actif
4. installer jq pour parser les fichiers JSON

### Initialisation du projet

1. loguez-vous sur votre compte Azure via l'interface de commande : 
```bash
  az login 
  #ou bien : "az login --tenant <tenant_id>" en cas de souscription multi-tenants
```

2. Créez un fichier `terraform.tfvars` à la racine de chaque sous-dossier pour définir les variables requises.
   - Vous pouvez vous inspirer du modèle ci-dessous.
   - Ce fichier permet de spécifier les noms de vos ressources, les emplacements, etc., sans les coder en dur dans les fichiers .tf.
   - Important : Ajoutez *.tfvars à votre fichier .gitignore pour ne pas commiter ce fichier, car il contient des informations de configuration spécifiques à votre environnement.
   - Attention - Connexion entre les étapes : Pour que l'étape 2 puisse lire les informations de l'étape 1, la configuration du bloc data "terraform_remote_state" "step1" dans main2.tf doit pointer exactement vers le fichier d'état (.tfstate) créé par l'étape 1.
      Cela signifie que les variables utilisées dans step2/terraform.tfvars pour définir cet accès distant (par exemple, les variables correspondant à resource_group_name, storage_account_name, container_name et key dans le bloc config du data "terraform_remote_state") doivent recevoir les valeurs exactes du groupe de ressources, du compte de stockage et du conteneur Azure où l'étape 1 a stocké son état, ainsi que le nom de la clé ("terraform.tfstate" par défaut pour l'étape 1).
      Ces valeurs spécifiques doivent correspondre entre la configuration du backend de l'étape 1 et la configuration du data "terraform_remote_state" de l'étape 2.


3. Remplissez-le avec les valeurs appropriées (voir exemples ci-dessous).
 - vous devez également spécifier "en dur" dans le fichier main.tf de /dl_infra_part1/ les valeurs de "resource_group_name" pour le groupe de ressources que vous avez créé à l'étape de création du backend (voir ci-dessous).

4. Exemples de fichiers de variables pour chaque étape :

- terraform.tfvars pour l'étape de création du backend (pour stocker le fichier tfstate sur le cloud entre l'étape 1 et 2) :
```hcl
# Variables pour le backend
location = "FranceCentral"
backend_resource_group_name = "RG_XXX_TFBE"
backend_storage_account_name = "tfbackendxxx"
backend_container_name = "tfbackendcontainerxxx"
tags = {
  environment = "prd" 
}
```

- terraform.tfvars pour l'étape 1 :

```hcl
# Variables pour l'étape 1
resource_group = "mon-groupe-de-ressources"
tenant_id = "XXXXX-XXXX-XXXX-XXXX-XXXXX"
location = "FranceCentral"
resource_group_name = "mon-groupe-de-ressources"
key_vault_name = "kv-datalake-projet"
purview_account_name = "purview-projet-datalake"
databricks_workspace_name = "dbw-projet-datalake"
storage_account_name = "adlsprojetstoragexxx"
container_name = "adlsprojetcontainerxxx"
base_directories = ["silver/source1", "silver/reference/source2", "silver/reference/source3"]
user_object_id = "XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
```

 - Exemple terraform.tfvars pour l'étape 2 :
```hcl
# Variables pour l'étape 2
step1_backend_rg_name              = "mon-groupe-de-ressources" # Nom du RG contenant le compte de stockage du backend
step1_backend_storage_account_name = "adlsprojetstoragexxx" # Ou le nom réel du compte de stockage
step1_backend_container_name       = "adlsprojetcontainerxxx" # Ou le nom réel du conteneur
step1_backend_key                  = "step1_infra.tfstate" # Ou le nom réel du fichier d'état de l'étape 1
```

Certaines commandes permettent de récupérer des variables via la cli par exemple : 
- l'id objet de l'utilisateur ou du groupe dans Azure AD : 
> az ad signed-in-user show --query id --output tsv
- l'id de l'abonnement Azure (tenant id) :
> az account show --query id --output tsv
     

 ### Déploiement de l'infrastructure

#### déploiement automatique :
1. se rendre dans le dossier infrastructure :
2. activer et exécuter le script d'orchestration de l'infrastructure : 
```bash
    chmod +x deploy.sh
```
2. activer le script d'orchestration de l'infrastructure : 
```bash
  chmod +x ./deploy.sh
```
3. créer les ressources créées par le script d'orchestration : 
```bash
  ./deploy.sh
```
   - le script va créer les ressources pour le backend, puis les ressources de l'étape 1 et enfin celles de l'étape 2.
   - il va également créer les ACLs sur le datalake et les permissions sur le key vault, purview et databricks.
   - il va également créer les répertoires de base sur le datalake (bronze, silver, gold).

#### déploiement manuel : 
1. **Créez les ressources pour le backend** :
 se rendre dans le dossier `datalake_infra/backend` et exécuter les commandes de déploiement terraform
2. **Créez les ressources de l'étape 1** :
 se rendre dans le dossier `datalake_infra/step1` et exécuter les commandes de déploiement terraform
3. **Créez les ressources de l'étape 2** :
 se rendre dans le dossier `datalake_infra/step2` et exécuter les commandes de déploiement terraform
4. **Vérifiez les ressources créées** :
   ```bash
5. **Vérifiez les permissions sur le datalake** :
   ```bash
    az storage fs access list --account-name <nom_du_compte_de_stockage> --path <nom_du_conteneur> --query "acl" --output table
    ``` 
**Vérifiez les permissions sur le key vault** :
 ```bash
    az keyvault show --name <nom_du_key_vault> --query "properties.accessPolicies" --output table
 ```
 **Vérifiez les permissions sur le purview** :
 ```bash
 az purview account show --name <nom_du_purview> --query "properties.accessPolicies" --output table
 ```
 **Vérifiez les permissions sur le databricks** :
 ```bash
 az databricks workspace show --name <nom_du_databricks> --query "properties.accessPolicies" --output table
 ```
    

#### Commandes de déploiement avec Terraform
 1.  **Initialisez le projet Terraform** (utilise la configuration du backend que vous avez renseignée) :
     ```bash
     terraform init
     ```
 
 2.  **Vérifiez le plan de déploiement** :
     ```bash
     terraform plan
     ```
 
 3.  **Appliquez le plan de déploiement** :
     ```bash
     terraform apply
     ```

 ## Nettoyage
 
Pour supprimer toutes les ressources créées par ce projet, exécutez :
 ```bash
     terraform destroy
 ``` 


### Destruction de l'infrastructure

#### destruction automatique :
1. activer le script de destruction de l'infrastructure : 
```bash
  chmod +x ./destroy.sh
```

2. détruire les ressources créées par le script d'orchestration : 
```bash
  ./destroy.sh destroy
```


 ## Remarques
 
 * Assurez-vous de respecter les bonnes pratiques de sécurité lors de la gestion des mots de passe et des informations sensibles.
 * Pour plus d'informations sur les ressources Azure SQL, consultez la [documentation officielle](https://docs.microsoft.com/fr-fr/azure/azure-sql/).