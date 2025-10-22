proposition de rendu pour: le DWH LM

Objectif : 
Analyses des données des ventes et des stocks de leroy merlin

Composants:
- datalake gen2 avec mes sources de données (du bloc4)
- datawarehouse avec tables synapse
- archi gérée par Terraform
- tables synapse
- dbt pour les transformations

Procédure:
1. Créer un datalake gen2 et y déposer les données sources (fichiers csv) (voir bloc4)
2. Créer un datawarehouse synapse (utilisation de Terraform pour automatiser la création de l'infrastructure)
3. Créer les tables synapse pour stocker les données sources (script SQL dans le dossier scripts_sql) dans une couche RAW
4. Charger les données sources du datalake vers les tables synapse (script SQL dans le dossier scripts_sql)
5. Utiliser dbt pour transformer les données couche SILVER et créer des tables de faits et de dimensions (couche GOLD)
   (cf modèles dbt dans le dossier models)
6. Créer des vues pour les analyses (script SQL dans le dossier scripts_sql)
7. Analyser les données avec des requêtes SQL (exemples dans le dossier scripts_sql)
8. Documenter le projet (ce fichier readme.md)
9. Versionner le code avec git (dépôt GitHub)
10. Automatiser le déploiement avec Terraform (fichiers .tf dans le dossier terraform)

Instructions pour exécuter le projet:
# Lister tous vos abonnements pour trouver le bon nom ou ID
az account list --output table

# Définir l'abonnement à utiliser
az account set --subscription "Le Nom ou l'ID de votre Abonnement"
# Importer les ressources existantes dans l'état Terraform : le groupe de ressources
terraform import azurerm_resource_group.rg /subscriptions/00000000-0000-0000-0000-000000000000(id abonnement)/resourceGroups/NOM_DU_GROUPE_DE_RESSOURCES


# Initialiser Terraform
terraform init
# Vérifier le plan de déploiement
terraform plan
# Appliquer le plan de déploiement
terraform apply
# Pour détruire les ressources créées
terraform destroy

## configurer synapse
1. se connecter à synapse avec azure synapse studio 
2. créer un token d'accès au datalake gen2 pour synapse 
(plateforme azure -> storage account (adls) -> conteneur -> Jetons d'accès partagé -> créer un jeton "Clé de délégation d'utilisateur" avec les permissions de lecture et d'écriture)
3. héberger le token dans un secret vault 
4. donner les permissions d'accès au secret vault à synapse (via le nom de service principal de synapse)
   (Coffre Keyvault -> Configuration de l’accès -> stratégie d'accès -> ajouter une stratégie d’accès -> sélectionner le principal de service de synapse -> donner les permissions de lecture des secrets)
5. configurer synapse pour accéder au datalake gen2 avec le token (via le secret vault)
   (synapse studio -> Manage -> Linked Services -> New -> Azure Data Lake Storage Gen2 -> configurer l'accès via le secret vault en tant que service lié)
6. renseigner les credentials (nom du secret) dans les notebook 
7. télécharger les notebook dans le dossier notebooks 
8. exécuter les cellules des notebooks pour créer les tables et charger les données

ne pas oublier de publier le synapse après les modifications (bouton "Publish All" en haut à droite dans synapse studio), 
sinon les modifications ne seront pas prises en compte (ex: pour la connexion au keyvault).





