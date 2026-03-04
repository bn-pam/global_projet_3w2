## **Guide Pratique Dagster : De l'Asset à l'Alerte Automatisée**

## Ce notebook récapitule les concepts clés de Dagster pour construire un pipeline de données robuste, observable et automatisé, basé sur notre parcours de développement.

-----

## 1\. Le Cœur de Dagster : Les Assets (`@asset`)

### Théorie

Un **asset** est l'unité de base de Dagster. Il représente un objet de données persistant (un fichier, une table en base de données, un modèle de machine learning...). Chaque asset est produit par une fonction Python. C'est une approche déclarative : vous décrivez les données que vous voulez produire, et Dagster se charge de voir comment les exécuter.

  * **Analogie :** Un asset est une **recette de cuisine**. La fonction est la liste d'instructions, et l'asset lui-même est le **plat final**.

### Pratique

```python
from dagster import asset

@asset # Ce décorateur transforme la fonction en un asset
def mon_premier_asset(context):
    """
    Cet asset simple crée une liste de nombres.
    Le 'return' de la fonction est le contenu de l'asset.
    """
    context.log.info("Création de mon premier asset...")
    return [1, 2, 3, 4, 5]
```

-----

## 2\. Créer un Pipeline : Les Dépendances

### Théorie

Pour créer un pipeline (un DAG), vous n'avez pas besoin de connecter les tâches manuellement. Il suffit de déclarer les dépendances de données. Si un asset a besoin du résultat d'un autre asset, il le prend simplement comme argument dans sa fonction.

  * **Analogie :** C'est une **chaîne de dominos**. Vous n'avez qu'à bien les aligner ; Dagster se chargera de les faire tomber dans le bon ordre.

### Pratique

```python
@asset
def commandes_brutes(context):
    # Simule la récupération de commandes brutes
    context.log.info("Récupération des commandes brutes.")
    return [{"id": 1, "total": 100}, {"id": 2, "total": 150}]

# Dagster comprend que cet asset dépend de 'commandes_brutes'
# car il est passé en argument.
@asset
def total_des_ventes(context, commandes_brutes):
    """
    Calcule le total des ventes à partir des commandes brutes.
    """
    context.log.info("Calcul du total des ventes.")
    total = sum(c["total"] for c in commandes_brutes)
    return total
```

-----

## 3\. Organisation et Exécution

### Théorie

Pour gérer des projets complexes, Dagster offre plusieurs outils :

  * **Groupes (`group_name`) :** Pour l'organisation **visuelle** de vos assets dans l'interface. C'est comme des dossiers.
  * **Executor (`executor`) :** Le "moteur" qui exécute les tâches. L'executor `multiprocess` permet de lancer en **parallèle** des assets qui n'ont pas de dépendances entre eux.
  * **Jobs (`define_asset_job`) :** Définissent un sous-ensemble d'assets à exécuter ensemble. C'est la "tâche" que l'on va déclencher.

### Pratique

```python
from dagster import asset, Definitions, define_asset_job, AssetSelection, multiprocess_executor

@asset(group_name="collecte")
def scrape_meteo(context):
    # ...
    pass

@asset(group_name="collecte")
def scrape_insee(context):
    # ...
    pass
    
# Ce job cible tous les assets du groupe "collecte"
collecte_job = define_asset_job(name="collecte_job", selection=AssetSelection.groups("collecte"))

# On configure tout dans l'objet Definitions
defs = Definitions(
    assets=[scrape_meteo, scrape_insee],
    jobs=[collecte_job],
    executor=multiprocess_executor.configured({"max_concurrent": 4})
)
```

-----

## 4\. L'Automatisation : Schedules, Sensors & Auto-Materialize

### Théorie

Une fois le pipeline défini, on peut l'automatiser de trois manières :

  * **`ScheduleDefinition` (L'horloge ⏰) :** Déclenche un job à une heure fixe (ex: tous les jours à 8h).
  * **`sensor` (La sonnette 🔔) :** Surveille un état externe (un fichier, une API...) et déclenche un job si une condition est remplie.
  * **`AutoMaterializePolicy` (Les dominos automatiques  domino️) :** Règle attachée à un asset qui dit "mets-toi à jour automatiquement dès que mes parents changent".

### Pratique

```python
from dagster import ScheduleDefinition, sensor, RunRequest, AutoMaterializePolicy

# a) Un Schedule qui lance notre job de collecte tous les jours
daily_collecte_schedule = ScheduleDefinition(
    job=collecte_job,
    cron_schedule="0 8 * * *", # Tous les jours à 8h00
)

# b) Un Sensor qui surveille un fichier
@sensor(job=collecte_job)
def mon_fichier_sensor(context):
    PATH_DU_FICHIER = "trigger.txt"
    if os.path.exists(PATH_DU_FICHIER):
        # Logique pour vérifier si le fichier a été modifié...
        # Si oui, on déclenche un run.
        yield RunRequest(run_key="...")

# c) Un asset qui se met à jour automatiquement
@asset(auto_materialize_policy=AutoMaterializePolicy.eager())
def rapport_journalier(total_des_ventes):
    # Cet asset se relancera automatiquement dès que 'total_des_ventes' sera mis à jour.
    # ...
    pass
```

-----

## 5\. Surveillance et Alertes sur Erreur

### Théorie

Pour assurer la fiabilité, il est crucial d'être notifié en cas d'échec. La méthode la plus simple et la plus directe est d'utiliser un bloc `try...except` dans les assets critiques. Cela permet d'exécuter une action (envoyer un email, une notification) avant de laisser l'erreur remonter à Dagster.

### Pratique

C'est la solution que nous avons validée ensemble.

```python
# a) La fonction d'envoi d'email (utilisant les variables d'environnement)
def send_email_alert(subject, body):
    # ... (le code smtplib que nous avons écrit)
    pass

# b) L'asset "protégé"
@asset(group_name="collecte")
def insee_raw_file(context):
    try:
        context.log.info("Démarrage de la collecte INSEE...")
        # Ligne qui pourrait échouer
        dict_filepaths_insee = run_insee()
        return dict_filepaths_insee
    except Exception as e:
        # Si une erreur se produit...
        context.log.error(f"L'asset insee_raw_file a échoué : {e}")
        
        # 1. On envoie l'alerte
        send_email_alert(
            subject=f"🚨 Échec de l'asset {context.asset_key.to_user_string()}",
            body=f"Erreur : {e}"
        )
        
        # 2. On relance l'erreur pour que Dagster marque l'asset comme "Failed"
        raise e
```

-----

## 6\. L'Assemblage Final et le Lancement

### Théorie

Tous ces éléments (assets, jobs, schedules, etc.) sont rassemblés dans un unique objet `Definitions`. C'est le point d'entrée de votre projet. Pour lancer Dagster localement, on utilise la commande `dagster dev` en pointant vers le fichier qui contient cet objet.

### Pratique

**Fichier `definitions.py` (ou `dag.py`) final :**

```python
from dagster import Definitions, load_assets_from_modules
from . import assets # En supposant que vos assets sont dans assets.py

all_assets = load_assets_from_modules([assets])

defs = Definitions(
    assets=all_assets,
    schedules=[daily_collecte_schedule],
    # sensors=[mon_fichier_sensor], # On peut ajouter les sensors ici
    # jobs=[collecte_job] # Pas toujours nécessaire si on utilise les schedules/sensors
)
```

**Commande de lancement dans le terminal :**

```bash
# S'assurer que les variables d'environnement sont disponibles
export DAGSTER_HOME=~/dagster_home

# Lancer le service de développement
dagster dev -f definitions.py
```
## **Guide Pratique Dagster : De l'Asset à l'Alerte Automatisée**

## Ce notebook récapitule les concepts clés de Dagster pour construire un pipeline de données robuste, observable et automatisé, basé sur notre parcours de développement.

-----

## 1\. Le Cœur de Dagster : Les Assets (`@asset`)

### Théorie

Un **asset** est l'unité de base de Dagster. Il représente un objet de données persistant (un fichier, une table en base de données, un modèle de machine learning...). Chaque asset est produit par une fonction Python. C'est une approche déclarative : vous décrivez les données que vous voulez produire, et Dagster se charge de voir comment les exécuter.

  * **Analogie :** Un asset est une **recette de cuisine**. La fonction est la liste d'instructions, et l'asset lui-même est le **plat final**.

### Pratique

```python
from dagster import asset

@asset # Ce décorateur transforme la fonction en un asset
def mon_premier_asset(context):
    """
    Cet asset simple crée une liste de nombres.
    Le 'return' de la fonction est le contenu de l'asset.
    """
    context.log.info("Création de mon premier asset...")
    return [1, 2, 3, 4, 5]
```

-----

## 2\. Créer un Pipeline : Les Dépendances

### Théorie

Pour créer un pipeline (un DAG), vous n'avez pas besoin de connecter les tâches manuellement. Il suffit de déclarer les dépendances de données. Si un asset a besoin du résultat d'un autre asset, il le prend simplement comme argument dans sa fonction.

  * **Analogie :** C'est une **chaîne de dominos**. Vous n'avez qu'à bien les aligner ; Dagster se chargera de les faire tomber dans le bon ordre.

### Pratique

```python
@asset
def commandes_brutes(context):
    # Simule la récupération de commandes brutes
    context.log.info("Récupération des commandes brutes.")
    return [{"id": 1, "total": 100}, {"id": 2, "total": 150}]

# Dagster comprend que cet asset dépend de 'commandes_brutes'
# car il est passé en argument.
@asset
def total_des_ventes(context, commandes_brutes):
    """
    Calcule le total des ventes à partir des commandes brutes.
    """
    context.log.info("Calcul du total des ventes.")
    total = sum(c["total"] for c in commandes_brutes)
    return total
```

-----

## 3\. Organisation et Exécution

### Théorie

Pour gérer des projets complexes, Dagster offre plusieurs outils :

  * **Groupes (`group_name`) :** Pour l'organisation **visuelle** de vos assets dans l'interface. C'est comme des dossiers.
  * **Executor (`executor`) :** Le "moteur" qui exécute les tâches. L'executor `multiprocess` permet de lancer en **parallèle** des assets qui n'ont pas de dépendances entre eux.
  * **Jobs (`define_asset_job`) :** Définissent un sous-ensemble d'assets à exécuter ensemble. C'est la "tâche" que l'on va déclencher.

### Pratique

```python
from dagster import asset, Definitions, define_asset_job, AssetSelection, multiprocess_executor

@asset(group_name="collecte")
def scrape_meteo(context):
    # ...
    pass

@asset(group_name="collecte")
def scrape_insee(context):
    # ...
    pass
    
# Ce job cible tous les assets du groupe "collecte"
collecte_job = define_asset_job(name="collecte_job", selection=AssetSelection.groups("collecte"))

# On configure tout dans l'objet Definitions
defs = Definitions(
    assets=[scrape_meteo, scrape_insee],
    jobs=[collecte_job],
    executor=multiprocess_executor.configured({"max_concurrent": 4})
)
```

-----

## 4\. L'Automatisation : Schedules, Sensors & Auto-Materialize

### Théorie

Une fois le pipeline défini, on peut l'automatiser de trois manières :

  * **`ScheduleDefinition` (L'horloge ⏰) :** Déclenche un job à une heure fixe (ex: tous les jours à 8h).
  * **`sensor` (La sonnette 🔔) :** Surveille un état externe (un fichier, une API...) et déclenche un job si une condition est remplie.
  * **`AutoMaterializePolicy` (Les dominos automatiques  domino️) :** Règle attachée à un asset qui dit "mets-toi à jour automatiquement dès que mes parents changent".

### Pratique

```python
from dagster import ScheduleDefinition, sensor, RunRequest, AutoMaterializePolicy

# a) Un Schedule qui lance notre job de collecte tous les jours
daily_collecte_schedule = ScheduleDefinition(
    job=collecte_job,
    cron_schedule="0 8 * * *", # Tous les jours à 8h00
)

# b) Un Sensor qui surveille un fichier
@sensor(job=collecte_job)
def mon_fichier_sensor(context):
    PATH_DU_FICHIER = "trigger.txt"
    if os.path.exists(PATH_DU_FICHIER):
        # Logique pour vérifier si le fichier a été modifié...
        # Si oui, on déclenche un run.
        yield RunRequest(run_key="...")

# c) Un asset qui se met à jour automatiquement
@asset(auto_materialize_policy=AutoMaterializePolicy.eager())
def rapport_journalier(total_des_ventes):
    # Cet asset se relancera automatiquement dès que 'total_des_ventes' sera mis à jour.
    # ...
    pass
```

-----

## 5\. Surveillance et Alertes sur Erreur

### Théorie

Pour assurer la fiabilité, il est crucial d'être notifié en cas d'échec. La méthode la plus simple et la plus directe est d'utiliser un bloc `try...except` dans les assets critiques. Cela permet d'exécuter une action (envoyer un email, une notification) avant de laisser l'erreur remonter à Dagster.

### Pratique

C'est la solution que nous avons validée ensemble.

```python
# a) La fonction d'envoi d'email (utilisant les variables d'environnement)
def send_email_alert(subject, body):
    # ... (le code smtplib que nous avons écrit)
    pass

# b) L'asset "protégé"
@asset(group_name="collecte")
def insee_raw_file(context):
    try:
        context.log.info("Démarrage de la collecte INSEE...")
        # Ligne qui pourrait échouer
        dict_filepaths_insee = run_insee()
        return dict_filepaths_insee
    except Exception as e:
        # Si une erreur se produit...
        context.log.error(f"L'asset insee_raw_file a échoué : {e}")
        
        # 1. On envoie l'alerte
        send_email_alert(
            subject=f"🚨 Échec de l'asset {context.asset_key.to_user_string()}",
            body=f"Erreur : {e}"
        )
        
        # 2. On relance l'erreur pour que Dagster marque l'asset comme "Failed"
        raise e
```

-----

## 6\. L'Assemblage Final et le Lancement

### Théorie

Tous ces éléments (assets, jobs, schedules, etc.) sont rassemblés dans un unique objet `Definitions`. C'est le point d'entrée de votre projet. Pour lancer Dagster localement, on utilise la commande `dagster dev` en pointant vers le fichier qui contient cet objet.

### Pratique

**Fichier `definitions.py` (ou `dag.py`) final :**

```python
from dagster import Definitions, load_assets_from_modules
from . import assets # En supposant que vos assets sont dans assets.py

all_assets = load_assets_from_modules([assets])

defs = Definitions(
    assets=all_assets,
    schedules=[daily_collecte_schedule],
    # sensors=[mon_fichier_sensor], # On peut ajouter les sensors ici
    # jobs=[collecte_job] # Pas toujours nécessaire si on utilise les schedules/sensors
)
```

**Commande de lancement dans le terminal :**

```bash
# S'assurer que les variables d'environnement sont disponibles
export DAGSTER_HOME=~/dagster_home

# Lancer le service de développement
dagster dev -f definitions.py
```