## Utilisation des **datasets Airflow** dans le cadre d'une **architecture médaillon**.

L'arrivée des datasets avec Airflow 2.4 a marqué une évolution majeure, s'alignant parfaitement avec les principes des architectures de données modernes comme l'architecture médaillon.

-----

### Rappel rapide : L'Architecture Médaillon

L'architecture médaillon est un pattern de conception qui organise les données en trois couches logiques, améliorant la qualité, la fiabilité et la gouvernance des données au fil de leur transformation.

  * **Bronze (Brute)** 🥉 : Contient les données brutes, telles qu'elles sont reçues des systèmes sources. C'est une copie fidèle, sans transformation. L'objectif est de capturer l'état initial de la donnée.
  * **Silver (Argent)** 🥈 : Les données de la couche bronze sont nettoyées, standardisées, et enrichies. On y applique des règles de qualité et on commence à modéliser la donnée pour la rendre plus exploitable.
  * **Gold (Or)** 🥇 : La couche finale. Les données sont agrégées, optimisées pour l'analyse et prêtes à être consommées par des applications de BI, de reporting ou de machine learning. Elles sont souvent organisées en modèles en étoile ou en tables dénormalisées.

-----

### Airflow Datasets : De quoi parle-t-on ?

Avant les datasets, les DAGs (Directed Acyclic Graphs) dans Airflow étaient principalement déclenchés par des schedules (ex: tous les jours à 5h du matin) ou des déclenchements externes. La dépendance entre les DAGs était souvent gérée via des `TriggerDagRunOperator`, ce qui pouvait rendre l'architecture complexe et difficile à maintenir.

Un **dataset** dans Airflow est un objet qui représente une **collection de données**. Il peut s'agir d'une table dans une base de données, d'un répertoire sur S3, ou de tout autre ensemble de données que vous souhaitez suivre.

Le grand changement est le suivant :

  * Les tâches peuvent maintenant déclarer en **sortie (outlet)** qu'elles produisent ou mettent à jour un dataset.
  * Les DAGs peuvent se **déclencher automatiquement (schedule)** dès qu'un ou plusieurs datasets spécifiques sont mis à jour.

Cela crée un lignage de données (*data lineage*) et une orchestration réactive, basée sur la donnée elle-même plutôt que sur le temps.

-----

### L'Alliance Parfaite : Datasets et Architecture Médaillon

L'utilisation des datasets Airflow pour implémenter une architecture médaillon est une solution à la fois élégante et robuste. Voici comment cela fonctionne concrètement.

Imaginons que nous ayons trois DAGs, un pour chaque couche de l'architecture.

#### 1\. DAG Bronze : L'ingestion

Ce DAG est responsable de l'ingestion des données brutes.

  * **Déclencheur** : Il peut être déclenché par un schedule classique (ex: toutes les heures) ou un événement externe (ex: un nouveau fichier arrive).
  * **Tâches** : Extraire les données d'une API, copier des fichiers, etc.
  * **Sortie (Outlet)** : À la fin de son exécution, la dernière tâche du DAG déclare qu'elle a mis à jour le dataset "Bronze".

On définit le dataset au début du fichier du DAG :

```python
from airflow.datasets import Dataset

# Dataset représentant la table brute des utilisateurs
bronze_users_dataset = Dataset("s3://my-bucket/bronze/users")
```

La tâche de fin du DAG met à jour ce dataset :

```python
# Dans le DAG d'ingestion "bronze"
task_ingest_users = BashOperator(
    task_id='ingest_users_data',
    bash_command='...',
    outlets=[bronze_users_dataset]
)
```

#### 2\. DAG Silver : Le nettoyage

Ce DAG dépend des données de la couche Bronze. Il ne doit s'exécuter **que si** les données brutes ont été mises à jour.

  * **Déclencheur** : Il est configuré pour se déclencher dès que `bronze_users_dataset` est produit. On utilise le paramètre `schedule` du DAG.
  * **Tâches** : Nettoyer les doublons, standardiser les formats, anonymiser des données, etc.
  * **Sortie (Outlet)** : Une fois les transformations terminées, il déclare en sortie la mise à jour du dataset "Silver".

<!-- end list -->

```python
from airflow.datasets import Dataset

# On réutilise la définition du dataset bronze pour la dépendance
bronze_users_dataset = Dataset("s3://my-bucket/bronze/users")
# Et on définit le nouveau dataset silver
silver_users_dataset = Dataset("s3://my-bucket/silver/users_cleaned")

# Le DAG "silver"
with DAG(
    dag_id='silver_processing',
    start_date=days_ago(1),
    schedule=[bronze_users_dataset],  # Se déclenche quand le dataset bronze est mis à jour
    catchup=False
) as dag:
    task_clean_users = BashOperator(
        task_id='clean_users_data',
        bash_command='...',
        outlets=[silver_users_dataset]
    )
```

#### 3\. DAG Gold : L'agrégation

Ce DAG final prépare les données pour les utilisateurs finaux. Il dépend de la couche Silver.

  * **Déclencheur** : Il se déclenche dès que `silver_users_dataset` est mis à jour.
  * **Tâches** : Agréger les données, calculer des KPIs, joindre différentes tables nettoyées pour créer une table d'analyse.
  * **Sortie (Outlet)** : Il produit le dataset final "Gold".

<!-- end list -->

```python
from airflow.datasets import Dataset

# Dépendance sur le dataset silver
silver_users_dataset = Dataset("s3://my-bucket/silver/users_cleaned")
# Dataset final pour la BI
gold_analytics_dataset = Dataset("s3://my-bucket/gold/users_analytics")

# Le DAG "gold"
with DAG(
    dag_id='gold_aggregation',
    start_date=days_ago(1),
    schedule=[silver_users_dataset], # Se déclenche sur mise à jour du silver
    catchup=False
) as dag:
    task_aggregate_data = BashOperator(
        task_id='aggregate_for_bi',
        bash_command='...',
        outlets=[gold_analytics_dataset]
    )
```

-----

### Avantages de cette approche

1.  **Découplage des DAGs** : Les DAGs ne se connaissent pas entre eux. Le DAG "Silver" ne sait pas quel DAG a produit les données "Bronze", il sait juste qu'il doit attendre que ces données soient prêtes. Cela rend l'architecture beaucoup plus modulaire et facile à maintenir.
2.  **Orchestration réactive et efficace** : Les pipelines s'exécutent dès que les données sont disponibles, sans latence inutile due à des schedules fixes. Si l'ingestion prend du retard, les DAGs suivants attendront patiemment.
3.  **Visibilité et Lignage des données** : L'interface utilisateur d'Airflow offre une vue graphique des dépendances entre les DAGs et les datasets. C'est un énorme avantage pour comprendre les flux de données, déboguer et analyser l'impact des changements.
4.  **Fiabilité** : On s'assure que les transformations ne tournent pas sur des données obsolètes ou incomplètes.

En résumé, l'utilisation des datasets Airflow transforme une simple succession de tâches programmées en un véritable **pipeline de données réactif et conscient de l'état des données**, ce qui est l'essence même d'une architecture médaillon bien implémentée.
## Utilisation des **datasets Airflow** dans le cadre d'une **architecture médaillon**.

L'arrivée des datasets avec Airflow 2.4 a marqué une évolution majeure, s'alignant parfaitement avec les principes des architectures de données modernes comme l'architecture médaillon.

-----

### Rappel rapide : L'Architecture Médaillon

L'architecture médaillon est un pattern de conception qui organise les données en trois couches logiques, améliorant la qualité, la fiabilité et la gouvernance des données au fil de leur transformation.

  * **Bronze (Brute)** 🥉 : Contient les données brutes, telles qu'elles sont reçues des systèmes sources. C'est une copie fidèle, sans transformation. L'objectif est de capturer l'état initial de la donnée.
  * **Silver (Argent)** 🥈 : Les données de la couche bronze sont nettoyées, standardisées, et enrichies. On y applique des règles de qualité et on commence à modéliser la donnée pour la rendre plus exploitable.
  * **Gold (Or)** 🥇 : La couche finale. Les données sont agrégées, optimisées pour l'analyse et prêtes à être consommées par des applications de BI, de reporting ou de machine learning. Elles sont souvent organisées en modèles en étoile ou en tables dénormalisées.

-----

### Airflow Datasets : De quoi parle-t-on ?

Avant les datasets, les DAGs (Directed Acyclic Graphs) dans Airflow étaient principalement déclenchés par des schedules (ex: tous les jours à 5h du matin) ou des déclenchements externes. La dépendance entre les DAGs était souvent gérée via des `TriggerDagRunOperator`, ce qui pouvait rendre l'architecture complexe et difficile à maintenir.

Un **dataset** dans Airflow est un objet qui représente une **collection de données**. Il peut s'agir d'une table dans une base de données, d'un répertoire sur S3, ou de tout autre ensemble de données que vous souhaitez suivre.

Le grand changement est le suivant :

  * Les tâches peuvent maintenant déclarer en **sortie (outlet)** qu'elles produisent ou mettent à jour un dataset.
  * Les DAGs peuvent se **déclencher automatiquement (schedule)** dès qu'un ou plusieurs datasets spécifiques sont mis à jour.

Cela crée un lignage de données (*data lineage*) et une orchestration réactive, basée sur la donnée elle-même plutôt que sur le temps.

-----

### L'Alliance Parfaite : Datasets et Architecture Médaillon

L'utilisation des datasets Airflow pour implémenter une architecture médaillon est une solution à la fois élégante et robuste. Voici comment cela fonctionne concrètement.

Imaginons que nous ayons trois DAGs, un pour chaque couche de l'architecture.

#### 1\. DAG Bronze : L'ingestion

Ce DAG est responsable de l'ingestion des données brutes.

  * **Déclencheur** : Il peut être déclenché par un schedule classique (ex: toutes les heures) ou un événement externe (ex: un nouveau fichier arrive).
  * **Tâches** : Extraire les données d'une API, copier des fichiers, etc.
  * **Sortie (Outlet)** : À la fin de son exécution, la dernière tâche du DAG déclare qu'elle a mis à jour le dataset "Bronze".

On définit le dataset au début du fichier du DAG :

```python
from airflow.datasets import Dataset

# Dataset représentant la table brute des utilisateurs
bronze_users_dataset = Dataset("s3://my-bucket/bronze/users")
```

La tâche de fin du DAG met à jour ce dataset :

```python
# Dans le DAG d'ingestion "bronze"
task_ingest_users = BashOperator(
    task_id='ingest_users_data',
    bash_command='...',
    outlets=[bronze_users_dataset]
)
```

#### 2\. DAG Silver : Le nettoyage

Ce DAG dépend des données de la couche Bronze. Il ne doit s'exécuter **que si** les données brutes ont été mises à jour.

  * **Déclencheur** : Il est configuré pour se déclencher dès que `bronze_users_dataset` est produit. On utilise le paramètre `schedule` du DAG.
  * **Tâches** : Nettoyer les doublons, standardiser les formats, anonymiser des données, etc.
  * **Sortie (Outlet)** : Une fois les transformations terminées, il déclare en sortie la mise à jour du dataset "Silver".

<!-- end list -->

```python
from airflow.datasets import Dataset

# On réutilise la définition du dataset bronze pour la dépendance
bronze_users_dataset = Dataset("s3://my-bucket/bronze/users")
# Et on définit le nouveau dataset silver
silver_users_dataset = Dataset("s3://my-bucket/silver/users_cleaned")

# Le DAG "silver"
with DAG(
    dag_id='silver_processing',
    start_date=days_ago(1),
    schedule=[bronze_users_dataset],  # Se déclenche quand le dataset bronze est mis à jour
    catchup=False
) as dag:
    task_clean_users = BashOperator(
        task_id='clean_users_data',
        bash_command='...',
        outlets=[silver_users_dataset]
    )
```

#### 3\. DAG Gold : L'agrégation

Ce DAG final prépare les données pour les utilisateurs finaux. Il dépend de la couche Silver.

  * **Déclencheur** : Il se déclenche dès que `silver_users_dataset` est mis à jour.
  * **Tâches** : Agréger les données, calculer des KPIs, joindre différentes tables nettoyées pour créer une table d'analyse.
  * **Sortie (Outlet)** : Il produit le dataset final "Gold".

<!-- end list -->

```python
from airflow.datasets import Dataset

# Dépendance sur le dataset silver
silver_users_dataset = Dataset("s3://my-bucket/silver/users_cleaned")
# Dataset final pour la BI
gold_analytics_dataset = Dataset("s3://my-bucket/gold/users_analytics")

# Le DAG "gold"
with DAG(
    dag_id='gold_aggregation',
    start_date=days_ago(1),
    schedule=[silver_users_dataset], # Se déclenche sur mise à jour du silver
    catchup=False
) as dag:
    task_aggregate_data = BashOperator(
        task_id='aggregate_for_bi',
        bash_command='...',
        outlets=[gold_analytics_dataset]
    )
```

-----

### Avantages de cette approche

1.  **Découplage des DAGs** : Les DAGs ne se connaissent pas entre eux. Le DAG "Silver" ne sait pas quel DAG a produit les données "Bronze", il sait juste qu'il doit attendre que ces données soient prêtes. Cela rend l'architecture beaucoup plus modulaire et facile à maintenir.
2.  **Orchestration réactive et efficace** : Les pipelines s'exécutent dès que les données sont disponibles, sans latence inutile due à des schedules fixes. Si l'ingestion prend du retard, les DAGs suivants attendront patiemment.
3.  **Visibilité et Lignage des données** : L'interface utilisateur d'Airflow offre une vue graphique des dépendances entre les DAGs et les datasets. C'est un énorme avantage pour comprendre les flux de données, déboguer et analyser l'impact des changements.
4.  **Fiabilité** : On s'assure que les transformations ne tournent pas sur des données obsolètes ou incomplètes.

En résumé, l'utilisation des datasets Airflow transforme une simple succession de tâches programmées en un véritable **pipeline de données réactif et conscient de l'état des données**, ce qui est l'essence même d'une architecture médaillon bien implémentée.