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
terraform import azurerm_resource_group.rg /subscriptions/029b3537-0f24-400b-b624-6058a145efe1/resourceGroups/RG_PBONNEAU