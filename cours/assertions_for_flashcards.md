Le principe est simple : lire l'assertion (le recto de la carte) et essayer de deviner le titre qui lui correspond (le verso). 
C'est un excellent exercice de révision active.

***

### Concepts Fondamentaux (ETL/ELT, Batch/Stream)

#### **Processus ETL (Extract, Transform, Load)**
- Je suis un processus où les données sont transformées sur un serveur intermédiaire avant d'atteindre leur destination finale.

#### **Processus ELT (Extract, Load, Transform)**
- Je suis un processus qui tire parti de la puissance de calcul de l'entrepôt de données pour transformer les données après leur chargement.

#### **Traitement par lots (Batch Processing)**
- Je suis un mode de traitement où les données sont collectées et traitées en groupe, à des intervalles réguliers.
- Je suis idéal pour des tâches non urgentes comme la génération de rapports quotidiens ou la paie mensuelle.

#### **Traitement par flux (Stream Processing)**
- Je suis un mode de traitement qui analyse les données en continu, événement par événement, quasiment en temps réel.
- Je suis indispensable pour la détection de fraude, la surveillance en temps réel ou l'analyse des clics sur un site web.

#### **Pipeline de données (Data Pipeline)**
- Je suis une série d'étapes de traitement de données, de l'extraction à la destination finale.

#### **Idempotence**
- Je suis la propriété d'une opération qui garantit que son exécution répétée produit toujours le même résultat.
- Grâce à moi, on peut relancer une tâche de pipeline en toute sécurité après un échec.

### Entrepôts et Lacs de Données

#### **Entrepôt de données (Data Warehouse)**
- Je suis un système de stockage centralisé contenant des données structurées et historiques, optimisé pour l'analyse décisionnelle (BI).
- J'utilise un "schéma en écriture" (schema-on-write), où la structure des données est définie avant l'insertion.
- Je suis orienté "sujet" (ventes, marketing, etc.) et non-volatile.

#### **Lac de données (Data Lake)**
- Je suis un référentiel de stockage qui conserve de vastes quantités de données brutes dans leur format natif.
- J'utilise un "schéma en lecture" (schema-on-read), offrant une grande flexibilité.
- Je peux stocker des données structurées, semi-structurées et non structurées.

#### **Data Mart**
- Je suis un sous-ensemble d'un entrepôt de données, axé sur un département ou un domaine métier spécifique (ex: les finances).

#### **Data Lakehouse**
- Je suis une architecture moderne qui combine la flexibilité d'un lac de données avec les fonctionnalités de gestion et de transaction d'un entrepôt de données.

#### **OLAP (Online Analytical Processing)**
- Je suis un système conçu pour effectuer des analyses complexes et multidimensionnelles sur de grands volumes de données.

#### **OLTP (Online Transaction Processing)**
- Je suis un système conçu pour gérer un grand nombre de transactions courtes et rapides, comme dans une base de données d'application.

### Modélisation des Données

#### **Table de faits**
- Je suis la table centrale d'un modèle en étoile et je contiens les mesures quantitatives et les clés étrangères vers les dimensions.
- Mon niveau de détail s'appelle la "granularité".

#### **Table de dimension**
- Je contiens le contexte descriptif (qui, quoi, où, quand) pour les mesures de la table de faits.

#### **Schéma en étoile**
- Je suis un modèle de données où une table de faits est directement reliée à des tables de dimension dénormalisées.
- Je suis simple, facile à comprendre et performant pour les requêtes.

#### **Schéma en flocon (Snowflake)**
- Je suis une variante du schéma en étoile où les dimensions sont normalisées en plusieurs tables liées.
- Je réduis la redondance des données mais nécessite plus de jointures.

#### **Dénormalisation**
- Je suis la pratique d'ajouter des données redondantes à une table pour améliorer les performances de lecture en évitant les jointures.

#### **Normalisation**
- Je suis le processus d'organisation des colonnes et des tables pour minimiser la redondance des données.

#### **Clé primaire (Primary Key)**
- Je suis une colonne (ou un ensemble de colonnes) qui identifie de manière unique chaque ligne d'une table.

#### **Clé étrangère (Foreign Key)**
- Je suis une colonne dans une table qui est la clé primaire d'une autre table, créant ainsi une relation entre elles.

#### **Clé de substitution (Surrogate Key)**
- Je suis une clé unique générée artificiellement (souvent un entier) pour servir de clé primaire, sans signification métier.

#### **Clé métier (Business/Natural Key)**
- Je suis un identifiant unique qui provient des données métier elles-mêmes (ex: un numéro de sécurité sociale, un code produit).

#### **SCD (Slowly Changing Dimension)**
- Je suis une technique de gestion des changements dans les données de dimension au fil du temps.

#### **SCD Type 1**
- Je suis une SCD qui écrase l'ancienne valeur par la nouvelle, sans conserver d'historique.

#### **SCD Type 2**
- Je suis une SCD qui préserve l'historique complet en ajoutant une nouvelle ligne pour chaque changement, souvent avec des dates de validité.

#### **Granularité**
- Je représente le niveau de détail des données dans une table de faits.

### Technologies et Outils Big Data

#### **Apache Spark**
- Je suis un moteur de calcul distribué et rapide pour le traitement de données à grande échelle, connu pour mon traitement en mémoire.

#### **Traitement en mémoire (In-Memory Processing)**
- Je suis la principale caractéristique de Spark qui lui permet d'être beaucoup plus rapide que MapReduce en évitant les lectures/écritures sur disque.

#### **Évaluation paresseuse (Lazy Evaluation)**
- Je suis une stratégie d'optimisation de Spark où les transformations ne sont exécutées que lorsqu'une action est appelée.

#### **DataFrame (Spark)**
- Je suis une structure de données distribuée dans Spark, organisée en colonnes nommées, similaire à une table de base de données.

#### **RDD (Resilient Distributed Dataset)**
- Je suis la structure de données fondamentale de Spark, une collection immuable et distribuée d'objets.

#### **Hadoop MapReduce**
- Je suis un ancien framework de traitement distribué basé sur des opérations de lecture/écriture sur disque.

#### **Apache Airflow**
- Je suis une plateforme open-source pour orchestrer, planifier et surveiller des workflows complexes.

#### **DAG (Directed Acyclic Graph)**
- Je suis la structure qui définit les workflows dans Airflow, représentant les tâches et leurs dépendances.

#### **Orchestrateur**
- Mon rôle est d'automatiser l'exécution de pipelines de données complexes en gérant les dépendances et les erreurs.

#### **Apache Kafka**
- Je suis une plateforme de streaming d'événements distribuée, utilisée comme un "bus de messagerie" pour les données en temps réel.

#### **Topic (Kafka)**
- Dans Kafka, je suis une catégorie ou un nom de flux auquel les messages sont publiés.

#### **Broker (Kafka)**
- Dans Kafka, je suis un serveur qui stocke les données des topics. Un cluster Kafka est composé de plusieurs d'entre eux.

#### **Producer (Kafka)**
- Dans Kafka, mon rôle est de publier des messages dans un topic.

#### **Consumer (Kafka)**
- Dans Kafka, mon rôle est de m'abonner à un topic pour lire et traiter les messages.

#### **dbt (Data Build Tool)**
- Je suis un outil qui permet aux analystes et ingénieurs de transformer les données dans leur entrepôt en utilisant de simples instructions SQL.

### Formats de Stockage et Optimisation

#### **Format Ligne (Row-based)**
- Je suis un format de stockage (comme CSV, JSON, AVRO) où les données sont écrites ligne par ligne. Idéal pour les écritures et les lectures de lignes entières.

#### **Format Colonnaire (Column-based)**
- Je suis un format de stockage (comme Parquet, ORC) où les données sont stockées colonne par colonne.
- Je suis très performant pour les requêtes analytiques qui ne lisent qu'un sous-ensemble de colonnes.
- J'offre d'excellents taux de compression car les données d'une même colonne sont de même type et souvent similaires.

#### **Apache Parquet**
- Je suis un format de fichier colonnaire très populaire dans l'écosystème Hadoop et Spark.

#### **Partitionnement (Partitioning)**
- Je suis la technique de division d'une table en segments plus petits basés sur les valeurs d'une colonne (ex: par date).
- Mon principal avantage est d'accélérer les requêtes en ne scannant que les segments de données pertinents ("partition pruning").

#### **Indexation (Indexing)**
- Je suis une structure de données qui améliore la vitesse des opérations de recherche dans une base de données, au détriment d'un espace de stockage supplémentaire.

### Qualité et Gouvernance des Données

#### **Qualité des données (Data Quality)**
- Je représente la mesure dans laquelle les données sont exactes, complètes, cohérentes, opportunes et valides.

#### **Gouvernance des données (Data Governance)**
- Je suis l'ensemble des processus, rôles, politiques et normes pour assurer une gestion efficace et sécurisée des données.

#### **Lignage des données (Data Lineage)**
- Je suis la documentation du parcours des données, de leur origine à leur destination, incluant toutes les transformations subies.

#### **Catalogue de données (Data Catalog)**
- Je suis un inventaire organisé des actifs de données d'une organisation, contenant des métadonnées pour aider à la découverte et à la compréhension.

#### **Observabilité des données (Data Observability)**
- Je suis une approche pour comprendre la santé des données dans un système, en surveillant des métriques sur leur fraîcheur, leur volume, leur distribution et leur schéma.

#### **ACID**
- Je suis un acronyme (Atomicité, Cohérence, Isolation, Durabilité) qui garantit la fiabilité des transactions dans une base de données.
Le principe est simple : lire l'assertion (le recto de la carte) et essayer de deviner le titre qui lui correspond (le verso). 
C'est un excellent exercice de révision active.

***

### Concepts Fondamentaux (ETL/ELT, Batch/Stream)

#### **Processus ETL (Extract, Transform, Load)**
- Je suis un processus où les données sont transformées sur un serveur intermédiaire avant d'atteindre leur destination finale.

#### **Processus ELT (Extract, Load, Transform)**
- Je suis un processus qui tire parti de la puissance de calcul de l'entrepôt de données pour transformer les données après leur chargement.

#### **Traitement par lots (Batch Processing)**
- Je suis un mode de traitement où les données sont collectées et traitées en groupe, à des intervalles réguliers.
- Je suis idéal pour des tâches non urgentes comme la génération de rapports quotidiens ou la paie mensuelle.

#### **Traitement par flux (Stream Processing)**
- Je suis un mode de traitement qui analyse les données en continu, événement par événement, quasiment en temps réel.
- Je suis indispensable pour la détection de fraude, la surveillance en temps réel ou l'analyse des clics sur un site web.

#### **Pipeline de données (Data Pipeline)**
- Je suis une série d'étapes de traitement de données, de l'extraction à la destination finale.

#### **Idempotence**
- Je suis la propriété d'une opération qui garantit que son exécution répétée produit toujours le même résultat.
- Grâce à moi, on peut relancer une tâche de pipeline en toute sécurité après un échec.

### Entrepôts et Lacs de Données

#### **Entrepôt de données (Data Warehouse)**
- Je suis un système de stockage centralisé contenant des données structurées et historiques, optimisé pour l'analyse décisionnelle (BI).
- J'utilise un "schéma en écriture" (schema-on-write), où la structure des données est définie avant l'insertion.
- Je suis orienté "sujet" (ventes, marketing, etc.) et non-volatile.

#### **Lac de données (Data Lake)**
- Je suis un référentiel de stockage qui conserve de vastes quantités de données brutes dans leur format natif.
- J'utilise un "schéma en lecture" (schema-on-read), offrant une grande flexibilité.
- Je peux stocker des données structurées, semi-structurées et non structurées.

#### **Data Mart**
- Je suis un sous-ensemble d'un entrepôt de données, axé sur un département ou un domaine métier spécifique (ex: les finances).

#### **Data Lakehouse**
- Je suis une architecture moderne qui combine la flexibilité d'un lac de données avec les fonctionnalités de gestion et de transaction d'un entrepôt de données.

#### **OLAP (Online Analytical Processing)**
- Je suis un système conçu pour effectuer des analyses complexes et multidimensionnelles sur de grands volumes de données.

#### **OLTP (Online Transaction Processing)**
- Je suis un système conçu pour gérer un grand nombre de transactions courtes et rapides, comme dans une base de données d'application.

### Modélisation des Données

#### **Table de faits**
- Je suis la table centrale d'un modèle en étoile et je contiens les mesures quantitatives et les clés étrangères vers les dimensions.
- Mon niveau de détail s'appelle la "granularité".

#### **Table de dimension**
- Je contiens le contexte descriptif (qui, quoi, où, quand) pour les mesures de la table de faits.

#### **Schéma en étoile**
- Je suis un modèle de données où une table de faits est directement reliée à des tables de dimension dénormalisées.
- Je suis simple, facile à comprendre et performant pour les requêtes.

#### **Schéma en flocon (Snowflake)**
- Je suis une variante du schéma en étoile où les dimensions sont normalisées en plusieurs tables liées.
- Je réduis la redondance des données mais nécessite plus de jointures.

#### **Dénormalisation**
- Je suis la pratique d'ajouter des données redondantes à une table pour améliorer les performances de lecture en évitant les jointures.

#### **Normalisation**
- Je suis le processus d'organisation des colonnes et des tables pour minimiser la redondance des données.

#### **Clé primaire (Primary Key)**
- Je suis une colonne (ou un ensemble de colonnes) qui identifie de manière unique chaque ligne d'une table.

#### **Clé étrangère (Foreign Key)**
- Je suis une colonne dans une table qui est la clé primaire d'une autre table, créant ainsi une relation entre elles.

#### **Clé de substitution (Surrogate Key)**
- Je suis une clé unique générée artificiellement (souvent un entier) pour servir de clé primaire, sans signification métier.

#### **Clé métier (Business/Natural Key)**
- Je suis un identifiant unique qui provient des données métier elles-mêmes (ex: un numéro de sécurité sociale, un code produit).

#### **SCD (Slowly Changing Dimension)**
- Je suis une technique de gestion des changements dans les données de dimension au fil du temps.

#### **SCD Type 1**
- Je suis une SCD qui écrase l'ancienne valeur par la nouvelle, sans conserver d'historique.

#### **SCD Type 2**
- Je suis une SCD qui préserve l'historique complet en ajoutant une nouvelle ligne pour chaque changement, souvent avec des dates de validité.

#### **Granularité**
- Je représente le niveau de détail des données dans une table de faits.

### Technologies et Outils Big Data

#### **Apache Spark**
- Je suis un moteur de calcul distribué et rapide pour le traitement de données à grande échelle, connu pour mon traitement en mémoire.

#### **Traitement en mémoire (In-Memory Processing)**
- Je suis la principale caractéristique de Spark qui lui permet d'être beaucoup plus rapide que MapReduce en évitant les lectures/écritures sur disque.

#### **Évaluation paresseuse (Lazy Evaluation)**
- Je suis une stratégie d'optimisation de Spark où les transformations ne sont exécutées que lorsqu'une action est appelée.

#### **DataFrame (Spark)**
- Je suis une structure de données distribuée dans Spark, organisée en colonnes nommées, similaire à une table de base de données.

#### **RDD (Resilient Distributed Dataset)**
- Je suis la structure de données fondamentale de Spark, une collection immuable et distribuée d'objets.

#### **Hadoop MapReduce**
- Je suis un ancien framework de traitement distribué basé sur des opérations de lecture/écriture sur disque.

#### **Apache Airflow**
- Je suis une plateforme open-source pour orchestrer, planifier et surveiller des workflows complexes.

#### **DAG (Directed Acyclic Graph)**
- Je suis la structure qui définit les workflows dans Airflow, représentant les tâches et leurs dépendances.

#### **Orchestrateur**
- Mon rôle est d'automatiser l'exécution de pipelines de données complexes en gérant les dépendances et les erreurs.

#### **Apache Kafka**
- Je suis une plateforme de streaming d'événements distribuée, utilisée comme un "bus de messagerie" pour les données en temps réel.

#### **Topic (Kafka)**
- Dans Kafka, je suis une catégorie ou un nom de flux auquel les messages sont publiés.

#### **Broker (Kafka)**
- Dans Kafka, je suis un serveur qui stocke les données des topics. Un cluster Kafka est composé de plusieurs d'entre eux.

#### **Producer (Kafka)**
- Dans Kafka, mon rôle est de publier des messages dans un topic.

#### **Consumer (Kafka)**
- Dans Kafka, mon rôle est de m'abonner à un topic pour lire et traiter les messages.

#### **dbt (Data Build Tool)**
- Je suis un outil qui permet aux analystes et ingénieurs de transformer les données dans leur entrepôt en utilisant de simples instructions SQL.

### Formats de Stockage et Optimisation

#### **Format Ligne (Row-based)**
- Je suis un format de stockage (comme CSV, JSON, AVRO) où les données sont écrites ligne par ligne. Idéal pour les écritures et les lectures de lignes entières.

#### **Format Colonnaire (Column-based)**
- Je suis un format de stockage (comme Parquet, ORC) où les données sont stockées colonne par colonne.
- Je suis très performant pour les requêtes analytiques qui ne lisent qu'un sous-ensemble de colonnes.
- J'offre d'excellents taux de compression car les données d'une même colonne sont de même type et souvent similaires.

#### **Apache Parquet**
- Je suis un format de fichier colonnaire très populaire dans l'écosystème Hadoop et Spark.

#### **Partitionnement (Partitioning)**
- Je suis la technique de division d'une table en segments plus petits basés sur les valeurs d'une colonne (ex: par date).
- Mon principal avantage est d'accélérer les requêtes en ne scannant que les segments de données pertinents ("partition pruning").

#### **Indexation (Indexing)**
- Je suis une structure de données qui améliore la vitesse des opérations de recherche dans une base de données, au détriment d'un espace de stockage supplémentaire.

### Qualité et Gouvernance des Données

#### **Qualité des données (Data Quality)**
- Je représente la mesure dans laquelle les données sont exactes, complètes, cohérentes, opportunes et valides.

#### **Gouvernance des données (Data Governance)**
- Je suis l'ensemble des processus, rôles, politiques et normes pour assurer une gestion efficace et sécurisée des données.

#### **Lignage des données (Data Lineage)**
- Je suis la documentation du parcours des données, de leur origine à leur destination, incluant toutes les transformations subies.

#### **Catalogue de données (Data Catalog)**
- Je suis un inventaire organisé des actifs de données d'une organisation, contenant des métadonnées pour aider à la découverte et à la compréhension.

#### **Observabilité des données (Data Observability)**
- Je suis une approche pour comprendre la santé des données dans un système, en surveillant des métriques sur leur fraîcheur, leur volume, leur distribution et leur schéma.

#### **ACID**
- Je suis un acronyme (Atomicité, Cohérence, Isolation, Durabilité) qui garantit la fiabilité des transactions dans une base de données.