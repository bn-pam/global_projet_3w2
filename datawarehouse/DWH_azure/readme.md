> Détails du projet :
* créer un pipeline datawarehouse dans microsoft azure data factory
* ce pipeline va copier les données d'une source en ligne (repo github) vers un data lake azure
* les données sont des données de qualité de l'air pour la ville de NYC
* les données sont au format csv, elles sont collectées dans ce format
* une fois copiées dans le data lake, un notebook azure databricks est déclenché pour transformer les données en format parquet
* les données sont ensuite chargées dans une table bronze et visualisables depuis un notebook azure databricks
* les données sont ensuite transformées en table silver et gold grâce à un notebook azure databricks

> Prérequis :
- Avoir un compte Microsoft Azure
- Avoir un compte Azure Databricks
- Avoir un data lake Azure (Azure Data Lake Storage Gen2)  (ici pbostoragemedaillon)
- Avoir un conteneur dans le data lake pour stocker les données brutes (raw) (ici conteneur container-medaillon)
- Avoir un cluster Azure Databricks (ici DBS-PBO-Medaillon)
- Avoir un Azure Data Factory (ici df-pbo-medaillon)
- Avoir un notebook Azure Databricks pour la transformation des données
- Avoir une table bronze, silver et gold dans Azure Databricks
- Avoir un pipeline Azure Data Factory pour copier les données et déclencher le notebook
- Avoir les droits nécessaires pour créer des ressources dans Azure (ADLS, ADF, Databricks)
- notamment un token d'accès personnel (PAT) pour Azure Databricks (pour configurer l'accès depuis le pipeline d' ADF)
- notamment un token pour accéder au datalake le temps de configurer les liens entre les notebook et le datalake (uniquement le temps de la configuration)
-->>>datalake > signature d'accès partagé (SAS) > pour le notebook (developpement)

> Initialisation du pipeline :
Pour initialiser le pipeline, suivre les étapes suivantes :
1. Créer un compte Azure Data Lake Storage Gen2
2. Créer un conteneur dans le compte ADLS pour stocker les données brutes (raw)
3. Créer un compte Azure Data Factory
4. Créer un pipeline dans Azure Data Factory
5. copier le fichier des données de qualité de l'air depuis le repo github vers le conteneur raw du data lake (le fichier initial)
6. Créer un notebook Azure Databricks pour transformer les données initiales en format parquet et les charger dans une table bronze grâce au notebook fourni


