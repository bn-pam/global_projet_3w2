## créer le ressources nécessaires pour le projet DWH_LM_factory grâce au dossier creation_dwh_2

Ce dossier contient les scripts et instructions pour créer les ressources nécessaires à la mise en place du projet DWH_LM_factory. Suivez les étapes ci-dessous pour configurer votre environnement de travail.
### Étapes pour créer les ressources
1. installer terraform si ce n'est pas déjà fait.
2. Configurer vos identifiants cloud (AWS, Azure, GCP) selon le fournisseur que vous utilisez.
3. Cloner le dépôt Git contenant le dossier `creation_dwh_2`.
4. Naviguer vers le dossier `creation_dwh_2` dans votre terminal.
5. Exécuter la commande `terraform init` pour initialiser le projet Terraform.
6. Exécuter la commande `terraform plan` pour prévisualiser les ressources qui seront créées.
7. Exécuter la commande `terraform apply` pour créer les ressources. Confirmez l'opération lorsque vous y êtes invité.
8. Une fois les ressources créées, vérifiez dans votre navigateur que toutes les ressources sont bien présentes sur le portail azure

### configuration de databricks pour accéder aux secrets stockés dans keyvault
1. Accéder à l'environnement de travail configuré par Terraform (databricks workspace)
2. Configurer le secret scope pour donner à databricks l'accès au keyvault (et y voir les secrets):
- Créer un secret scope nommé `exemple_databricks_scope`, en accédant à l'url suivante dans votre navigateur : `https://<votre-databricks-workspace>#secrets/createScope`
- Ajouter les informations suivantes dans le secret scope :
  - `DNS Name`: adresse du coffre keyvault où est stocké le secret pour databricks. (ex : https://monkv.vault.azure.net/)
  - `Resource ID`: resource id du coffre keyvault où sont stockés les secrets (ex : /subscriptions/xxxx/resourceGroups/rg-xxxx/providers/Microsoft.KeyVault/vaults/monkv)
  - `Manage Principal`: Creator, donne accès au créateur du scope.

### utilité du secret scope
- crée une stratégie d'accès entre databricks et keyvault "AzureDatabricks"
- donne les permissions "Get" et "List" sur les secrets du keyvault à databricks via cette stratégie d'accès.

### tester l'accès aux secrets depuis un notebook databricks 

```python
# Lister les scopes disponibles
print(dbutils.secrets.listScopes())

# Lister les secrets à l'intérieur du scope "exemple_databricks_scope"
print(dbutils.secrets.list("exemple_databricks_scope"))
```

### compte databricks community, dans le cas de limitations de ressources azure : 
- créer un compte databricks communautaire (community edition) sur https://databricks.com/try-databricks
- l'uitlisation de keyvault n'est pas possible dans cette version gratuite, il faudra donc :
- utiliser le secret scope databricks pour stocker les tokens SAS d'accès au data lake source et cible (créer les secrets "datalake-source" et "datalake-cible" dans le secret scope databricks)
- les notebook fournis sont déjà configurés pour lire les tokens dans un secret scope databricks nommé "exemple_databricks_scope", si vous utilisez un autre nom de scope, il faudra adapter les notebooks en conséquence.

### configurer le médaillon dans databricks
- créer un dossier notebooks ETL medaillon dans le workspace databricks (Workspace/Users/votre_email/notebooks_dwh_lm_factory)
- importer les notebooks situés dans le dossier `notebooks_dwh_lm_factory` dans votre workspace databricks à l'emplacement créé précédemment.
- adapter la configuration du cluster databricks avec les informations de votre environnement (cluster_conf.json)
- créer un cluster databricks avec les configurations données dans cluster_conf.json
- adapter la configuration du yaml `orchestration_pipeline_dbs.yaml` avec les informations de votre environnement (notebook_path remplacer tous les débuts de chemin par Workspace/Users/votre_email/)
- créer un job databricks pour automatiser l'exécution des notebooks avec la config orchestration_pipeline_dbs.yaml
