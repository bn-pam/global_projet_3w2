Proposition de rendu pour: le DWH LM

Objectif : 
Analyses des données des ventes et des stocks de leroy merlin (données fictives)

Composants:
- datalake gen2 avec mes sources de données du datalake (du bloc4)
- keyvault pour stocker les secrets du datalake
- datawarehouse avec des tables synapse
- architecture et déploiement automatisés avec Terraform
- transformation des données avec des notebooks synapse (pyspark)

Pérequis:
1. Avoir un datalake gen2 avec un container et les données sources (fichiers csv) (voir bloc4)
2. sinon utiliser le script bash "datalake_upload_script.sh" pour uploader les données sources dans le datalake, 
avec au préalable avoir donné le rôle "Stockage Blob Données Lecteur" à votre utilisateur sur le datalake

Procédure d'installation et d'exécution:
1. Créer un datawarehouse synapse (utilisation de Terraform pour automatiser la création de l'infrastructure) où seront hébergées les tables synapse d'analyse de données
2. Créer les tables synapse pour copier et stocker les données sources (script SQL dans le dossier scripts_sql) dans une couche RAW
3. Charger les données sources du datalake vers les tables synapse (script SQL dans le dossier scripts_sql)
4. Utiliser dbt pour transformer les données couche SILVER et créer des tables de faits et de dimensions (couche GOLD)
   (cf modèles dbt dans le dossier models)
5. Créer des vues pour les analyses (script SQL dans le dossier scripts_sql)
6. Analyser les données avec des requêtes SQL (exemples dans le dossier scripts_sql)

Instructions pour exécuter le projet:

# Se connecter à Azure
az login

# Lister tous vos abonnements pour trouver le bon nom ou ID
az account list --output table

# Définir l'abonnement à utiliser
az account set --subscription "Le Nom ou l'ID de votre Abonnement"

# Importer les ressources existantes dans l'état Terraform : le groupe de ressources
pour le faire manuellement exécuter la commande suivante en remplaçant NOM_DE_VOTRE_RG par le nom de votre groupe de ressources
terraform import azurerm_resource_group.rg /subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/NOM_DE_VOTRE_RG
Le projet est prévu pour les importer grâce à un fichier import.tf, il faut juste modifier les variables dans le fichier variables.tf
Vous devez avoir un groupe de ressources avec un datalake et un conteneur avec les données sources à exploiter.

# Initialiser Terraform
terraform init
# Vérifier le plan de déploiement
terraform plan
# Appliquer le plan de déploiement
terraform apply

# Charger les données sources dans le datalake (si pas déjà fait)
Récupérer les informations de connexion au datalake (URL du datalake, nom du conteneur, nom d'utilisateur, mot de passe ou clé d'accès)
héberger le secret du datalake dans le keyvault
exécuter le script bash "datalake_upload.sh" en spécifiant les variables nécessaie dans un .env

# Se connecter à Synapse Studio
une fois que le synapse est créé, aller dans le portail Azure, chercher le workspace synapse et cliquer sur "Lancer Synapse Studio"
# Créer les tables synapse (RAW)
- Ouvrez Synapse Studio : Dans le portail Azure, trouvez votre ressource "Espace de travail Synapse" et cliquez sur "Ouvrir Synapse Studio".
- Allez dans l'onglet "Develop" : C'est le hub de développement, représenté par une icône { }.
- Créez un nouveau Notebook : Cliquez sur le + en haut à gauche et sélectionnez "Notebook".
- Attachez le Notebook à un Pool Spark : En haut du notebook, vous devrez sélectionner un "Pool Apache Spark" pour avoir la puissance de calcul nécessaire. Un pool par défaut est normalement disponible.
- Écrivez votre code : C'est dans les cellules de ce notebook que vous allez écrire le code PySpark pour la transformation Bronze -> Silver.

