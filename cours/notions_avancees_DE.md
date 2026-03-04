Absolument ! Voici le guide d'étude directement au format texte pour que vous puissiez le copier facilement avec toute sa mise en forme.

***

# Guide d'étude avancé en Ingénierie des Données

**Sujet :** Ingénierie des Données

**Topics :**
* Technologies des Lacs de Données (Delta Lake, ACID)
* Modélisation Dimensionnelle Avancée (SCD, Dimensions Dégénérées)
* Théorie des Systèmes Distribués (Théorème CAP)
* Optimisation des Performances Spark (Shuffle)
* Concepts du Traitement de Flux (Fenêtres de calcul)
* Orchestration de Pipelines (Bonnes pratiques Airflow)

**Summary:**
Ce guide se concentre sur les concepts avancés de l'ingénierie des données qui vont au-delà du simple stockage et déplacement de données. Il aborde les mécanismes qui garantissent la fiabilité (transactions ACID), la gestion de l'historique (SCD), les compromis fondamentaux dans les architectures distribuées (théorème CAP), l'optimisation des performances dans les moteurs de calcul comme Spark, et la manipulation précise des données temporelles dans les flux en temps réel. La maîtrise de ces sujets est essentielle pour construire des systèmes de données robustes, performants et fiables.

**Key Concepts:**

* **Delta Lake et les Transactions ACID :** Apache Parquet est un format de fichier optimisé pour le stockage colonnaire, mais il ne gère pas les transactions. Delta Lake est une couche de stockage transactionnelle open-source qui se superpose à vos fichiers de données (souvent Parquet) pour apporter les garanties ACID (Atomicité, Cohérence, Isolation, Durabilité). Cela permet des opérations de lecture et d'écriture fiables sur votre lac de données, comme s'il s'agissait d'une base de données traditionnelle.

* **SCD Type 2 pour l'Historisation Complète :** Pour conserver un historique complet des changements (par exemple, les adresses successives d'un client), le Type 2 est la méthode standard. Au lieu d'écraser l'ancienne donnée (Type 1) ou de n'ajouter qu'une colonne pour la valeur précédente (Type 3, qui ne garde qu'un seul niveau d'historique), le Type 2 ajoute une **nouvelle ligne** pour chaque changement. On utilise souvent des colonnes supplémentaires (comme `date_debut`, `date_fin`, `est_actuel`) pour savoir quelle ligne est valide à quel moment.

* **Le Compromis du Théorème CAP (Systèmes AP) :** Le théorème CAP stipule qu'un système distribué, en cas de panne réseau (Partitionnement), doit choisir entre la Cohérence et la Disponibilité. Un système de type **AP (Availability, Partition tolerance)** choisit de rester **disponible**. Cela signifie qu'il continuera de répondre aux requêtes, même s'il y a un risque que les données renvoyées ne soient pas les plus récentes ou soient incohérentes entre les nœuds. C'est le contraire d'un système CP, qui cesserait de répondre pour garantir la cohérence.

* **L'Opération de Shuffle dans Spark :** Un 'shuffle' (ou brassage) est l'opération de redistribution des données entre les différentes partitions sur les nœuds d'un cluster Spark. Cette opération est déclenchée par des transformations qui nécessitent de regrouper des données ayant la même clé mais qui se trouvent sur des machines différentes (ex: `groupByKey`, `reduceByKey`, `join`). Elle est très coûteuse car elle implique un important trafic sur le **réseau** et des opérations d'écriture et de lecture sur les **disques** des nœuds. C'est le principal goulot d'étranglement à optimiser dans les jobs Spark.

* **Fenêtres Glissantes (Sliding Windows) :** Dans le traitement de flux, une fenêtre glissante est utilisée pour agréger des événements sur des intervalles de temps qui **se chevauchent**. Elle est définie par deux paramètres : une taille (ex: "les 5 dernières minutes") et une période de glissement (ex: "toutes les 30 secondes"). Cela permet de calculer des métriques en continu, comme une moyenne mobile. Elle se distingue de la fenêtre tombante (intervalles fixes et disjoints) et de la fenêtre de session (basée sur l'inactivité).

* **Dimensions Dégénérées :** En modélisation, une dimension dégénérée est un attribut dimensionnel (comme un numéro de commande, un numéro de facture, un numéro de ticket) qui est stocké directement dans la table de faits au lieu d'avoir sa propre table de dimension. On fait ce choix car cet attribut est utile pour l'analyse (regrouper, filtrer) mais il n'a pas d'autres attributs descriptifs qui justifieraient la création d'une table de dimension dédiée.

**Vocabulary List:**

* **Delta Lake :** Couche de stockage transactionnelle pour les lacs de données qui apporte les garanties ACID.
* **SCD (Slowly Changing Dimension) Type 2 :** Méthode de gestion de l'historique des dimensions qui consiste à ajouter une nouvelle ligne pour chaque changement afin de conserver une traçabilité complète.
* **Théorème CAP :** Principe fondamental des systèmes distribués énonçant le compromis obligatoire entre la Cohérence (Consistency), la Disponibilité (Availability) et la Tolérance au Partitionnement (Partition tolerance).
* **Shuffle (Brassage de données) :** Opération coûteuse de redistribution des données sur le réseau dans un système de calcul distribué comme Spark.
* **Fenêtre Glissante (Sliding Window) :** Technique de traitement de flux pour agréger des données sur des intervalles de temps qui se chevauchent.
* **Dimension Dégénérée :** Clé ou identifiant transactionnel stocké directement dans la table de faits, agissant comme une dimension sans avoir sa propre table.
* **Backfill (Rattrapage) :** Processus consistant à exécuter un pipeline de données pour une période passée afin de traiter ou de retraiter des données historiques.

**Key Questions:**

* Quelle est la différence fondamentale entre un format de fichier comme Parquet et une couche de table transactionnelle comme Delta Lake ?
* Comment le SCD de Type 2 permet-il de conserver un historique complet des changements d'un client, contrairement au Type 3 ?
* Lors d'une panne réseau, quel sacrifice un système de type AP (Availability, Partition Tolerance) fait-il, et pourquoi ?
* Pourquoi une opération comme `groupByKey` déclenche-t-elle un 'shuffle' coûteux dans Spark ?
* Donnez un exemple concret où une fenêtre glissante serait plus utile qu'une fenêtre tombante (tumbling window).
* Pourquoi un numéro de commande est-il un bon candidat pour être une dimension dégénérée ?
* Quelle est la commande CLI standard dans Airflow pour exécuter un DAG pour une période passée, et pourquoi est-ce la meilleure pratique ?
Absolument ! Voici le guide d'étude directement au format texte pour que vous puissiez le copier facilement avec toute sa mise en forme.

***

# Guide d'étude avancé en Ingénierie des Données

**Sujet :** Ingénierie des Données

**Topics :**
* Technologies des Lacs de Données (Delta Lake, ACID)
* Modélisation Dimensionnelle Avancée (SCD, Dimensions Dégénérées)
* Théorie des Systèmes Distribués (Théorème CAP)
* Optimisation des Performances Spark (Shuffle)
* Concepts du Traitement de Flux (Fenêtres de calcul)
* Orchestration de Pipelines (Bonnes pratiques Airflow)

**Summary:**
Ce guide se concentre sur les concepts avancés de l'ingénierie des données qui vont au-delà du simple stockage et déplacement de données. Il aborde les mécanismes qui garantissent la fiabilité (transactions ACID), la gestion de l'historique (SCD), les compromis fondamentaux dans les architectures distribuées (théorème CAP), l'optimisation des performances dans les moteurs de calcul comme Spark, et la manipulation précise des données temporelles dans les flux en temps réel. La maîtrise de ces sujets est essentielle pour construire des systèmes de données robustes, performants et fiables.

**Key Concepts:**

* **Delta Lake et les Transactions ACID :** Apache Parquet est un format de fichier optimisé pour le stockage colonnaire, mais il ne gère pas les transactions. Delta Lake est une couche de stockage transactionnelle open-source qui se superpose à vos fichiers de données (souvent Parquet) pour apporter les garanties ACID (Atomicité, Cohérence, Isolation, Durabilité). Cela permet des opérations de lecture et d'écriture fiables sur votre lac de données, comme s'il s'agissait d'une base de données traditionnelle.

* **SCD Type 2 pour l'Historisation Complète :** Pour conserver un historique complet des changements (par exemple, les adresses successives d'un client), le Type 2 est la méthode standard. Au lieu d'écraser l'ancienne donnée (Type 1) ou de n'ajouter qu'une colonne pour la valeur précédente (Type 3, qui ne garde qu'un seul niveau d'historique), le Type 2 ajoute une **nouvelle ligne** pour chaque changement. On utilise souvent des colonnes supplémentaires (comme `date_debut`, `date_fin`, `est_actuel`) pour savoir quelle ligne est valide à quel moment.

* **Le Compromis du Théorème CAP (Systèmes AP) :** Le théorème CAP stipule qu'un système distribué, en cas de panne réseau (Partitionnement), doit choisir entre la Cohérence et la Disponibilité. Un système de type **AP (Availability, Partition tolerance)** choisit de rester **disponible**. Cela signifie qu'il continuera de répondre aux requêtes, même s'il y a un risque que les données renvoyées ne soient pas les plus récentes ou soient incohérentes entre les nœuds. C'est le contraire d'un système CP, qui cesserait de répondre pour garantir la cohérence.

* **L'Opération de Shuffle dans Spark :** Un 'shuffle' (ou brassage) est l'opération de redistribution des données entre les différentes partitions sur les nœuds d'un cluster Spark. Cette opération est déclenchée par des transformations qui nécessitent de regrouper des données ayant la même clé mais qui se trouvent sur des machines différentes (ex: `groupByKey`, `reduceByKey`, `join`). Elle est très coûteuse car elle implique un important trafic sur le **réseau** et des opérations d'écriture et de lecture sur les **disques** des nœuds. C'est le principal goulot d'étranglement à optimiser dans les jobs Spark.

* **Fenêtres Glissantes (Sliding Windows) :** Dans le traitement de flux, une fenêtre glissante est utilisée pour agréger des événements sur des intervalles de temps qui **se chevauchent**. Elle est définie par deux paramètres : une taille (ex: "les 5 dernières minutes") et une période de glissement (ex: "toutes les 30 secondes"). Cela permet de calculer des métriques en continu, comme une moyenne mobile. Elle se distingue de la fenêtre tombante (intervalles fixes et disjoints) et de la fenêtre de session (basée sur l'inactivité).

* **Dimensions Dégénérées :** En modélisation, une dimension dégénérée est un attribut dimensionnel (comme un numéro de commande, un numéro de facture, un numéro de ticket) qui est stocké directement dans la table de faits au lieu d'avoir sa propre table de dimension. On fait ce choix car cet attribut est utile pour l'analyse (regrouper, filtrer) mais il n'a pas d'autres attributs descriptifs qui justifieraient la création d'une table de dimension dédiée.

**Vocabulary List:**

* **Delta Lake :** Couche de stockage transactionnelle pour les lacs de données qui apporte les garanties ACID.
* **SCD (Slowly Changing Dimension) Type 2 :** Méthode de gestion de l'historique des dimensions qui consiste à ajouter une nouvelle ligne pour chaque changement afin de conserver une traçabilité complète.
* **Théorème CAP :** Principe fondamental des systèmes distribués énonçant le compromis obligatoire entre la Cohérence (Consistency), la Disponibilité (Availability) et la Tolérance au Partitionnement (Partition tolerance).
* **Shuffle (Brassage de données) :** Opération coûteuse de redistribution des données sur le réseau dans un système de calcul distribué comme Spark.
* **Fenêtre Glissante (Sliding Window) :** Technique de traitement de flux pour agréger des données sur des intervalles de temps qui se chevauchent.
* **Dimension Dégénérée :** Clé ou identifiant transactionnel stocké directement dans la table de faits, agissant comme une dimension sans avoir sa propre table.
* **Backfill (Rattrapage) :** Processus consistant à exécuter un pipeline de données pour une période passée afin de traiter ou de retraiter des données historiques.

**Key Questions:**

* Quelle est la différence fondamentale entre un format de fichier comme Parquet et une couche de table transactionnelle comme Delta Lake ?
* Comment le SCD de Type 2 permet-il de conserver un historique complet des changements d'un client, contrairement au Type 3 ?
* Lors d'une panne réseau, quel sacrifice un système de type AP (Availability, Partition Tolerance) fait-il, et pourquoi ?
* Pourquoi une opération comme `groupByKey` déclenche-t-elle un 'shuffle' coûteux dans Spark ?
* Donnez un exemple concret où une fenêtre glissante serait plus utile qu'une fenêtre tombante (tumbling window).
* Pourquoi un numéro de commande est-il un bon candidat pour être une dimension dégénérée ?
* Quelle est la commande CLI standard dans Airflow pour exécuter un DAG pour une période passée, et pourquoi est-ce la meilleure pratique ?