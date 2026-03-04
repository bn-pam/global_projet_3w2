### Introduction à Snowflake et dbt : Le Duo de Choc de la Data

Imagine que tu construis une maison avec des LEGOs. LEGOs bruts et désorganisés.

* **Snowflake, c'est ta grande boîte de rangement LEGOs (l'entrepôt de données)**. C'est un endroit incroyablement bien organisé, puissant et flexible où tu peux stocker une quantité quasi illimitée de briques de LEGOs (tes données brutes). Snowflake est un "entrepôt de données cloud". Il est conçu pour stocker et permettre des analyses très rapides sur d'énormes volumes de données. Sa grande force est de séparer le stockage des données de la puissance de calcul. Tu peux donc avoir beaucoup de données et ajuster la puissance de calcul nécessaire à la volée, en ne payant que ce que tu utilises.

* **dbt (Data Build Tool), ce sont tes plans de construction et tes outils d'assemblage (l'outil de transformation)**. dbt ne stocke aucune donnée lui-même. Son rôle est de prendre les données brutes que tu as dans Snowflake et de les transformer en modèles de LEGOs finis, utiles et fiables (des "modèles de données"). C'est un outil qui permet aux analystes et ingénieurs de transformer les données en utilisant de simples requêtes SQL. Il apporte les bonnes pratiques du développement logiciel (comme les tests, la documentation et le versioning) au monde de la data.

En résumé, tu charges tes données brutes dans **Snowflake**, puis tu utilises **dbt** pour les nettoyer, les combiner, les agréger et les transformer en ensembles de données propres et prêts à être analysés.

---

### Pourquoi les utiliser ensemble ?

La combinaison Snowflake + dbt est si populaire parce qu'elle est extrêmement efficace.

1.  **Puissance et Simplicité** : Snowflake fournit la puissance de calcul brute pour exécuter les transformations. dbt orchestre ces transformations de manière simple et logique avec du SQL, un langage que beaucoup de gens connaissent déjà.
2.  **Transformation "ELT"** : Au lieu de l'approche traditionnelle ETL (Extraire, Transformer, Charger), où les données sont transformées *avant* d'entrer dans l'entrepôt, ce duo popularise l'approche **ELT** (Extraire, Charger, Transformer). On charge d'abord les données brutes dans Snowflake (**E**xtract, **L**oad), puis on utilise la puissance de Snowflake, pilotée par dbt, pour les transformer sur place (**T**ransform). C'est beaucoup plus flexible.
3.  **Fiabilité et Collaboration** : dbt apporte des fonctionnalités essentielles :
    * **Tests** : Tu peux écrire des tests pour vérifier que tes données sont correctes (ex: une colonne ID doit toujours être unique et non nulle).
    * **Documentation** : Tu peux documenter ton code et générer un site web complet qui explique la lignée de tes données (d'où vient une donnée et comment elle a été transformée).
    * **Gestion de versions** : Tout ton code de transformation est dans des fichiers texte, tu peux donc utiliser des outils comme Git pour collaborer en équipe et suivre les changements.

---

Ah, merci \! C'est parfait. Tu as raison, c'est un code très simple, mais il est **extrêmement révélateur** de la philosophie de dbt.

Ton prof commence par la base de la base. Analysons ça.

### Ce que le code fait (littéralement)

```sql
-- Ces deux lignes sont pour Snowflake, pas pour dbt.
USE WAREHOUSE COMPUTE_WH_PBO; -- "Utilise cet entrepôt pour la puissance de calcul"
USE DATABASE AIRBNB;          -- "Travaille à l'intérieur de cette base de données"

-- Ceci est la requête (le modèle dbt)
select
    host_id,
    host_name,
    host_since,
    -- ... et toutes les autres colonnes
from airbnb.raw_data.hosts; -- "depuis la table 'hosts' dans le schema 'raw_data' de la BDD 'airbnb'"
```

En gros, ce code sélectionne 9 colonnes spécifiques de la table source `airbnb.raw_data.hosts` et c'est tout. Il ne renomme rien, ne nettoie rien, ne transforme rien.

Alors, pourquoi ton prof te fait-il faire ça ? Ça peut paraître inutile, mais c'est la première étape fondamentale de la construction d'un entrepôt de données propre.

### L'Aspect Théorique Caché (Le "Pourquoi")

Construire la première couche de ton entrepôt de données : la couche **"staging"** ou de "préparation".

Imagine tes données comme de l'eau qui coule dans des tuyaux :

1.  **Source Brute (`raw_data.hosts`)** : C'est l'eau qui arrive directement du lac. Elle est pleine d'impuretés, de feuilles, de terre. On ne veut **jamais** boire cette eau directement, ni construire quoi que ce soit qui en dépende. On la stocke, c'est tout.
2.  **Modèle de Staging (`curation_hosts.sql`)** : C'est le premier filtre. Ton code, même s'il est simple, fait déjà deux choses très importantes :
      * **Il sélectionne les colonnes utiles** : Peut-être que la table brute `hosts` a 50 colonnes, mais pour tes analyses, tu sais que tu n'en as besoin que de 9. Ce modèle agit comme un premier filtre en ne laissant passer que ce qui est nécessaire.
      * **Il crée un point de référence stable** : C'est le point le plus important. À partir de maintenant, tous les autres modèles plus complexes ne dépendront plus jamais de la table brute du "lac", mais de ce premier modèle "filtré". Si demain, quelqu'un ajoute 10 colonnes inutiles à la table brute, ça n'impactera aucun de tes modèles en aval, car ils dépendent de `curation_hosts` qui, lui, ne sélectionne toujours que 9 colonnes.

Ce modèle simple crée une **couche d'abstraction**. Il dit : "Je définis ce qu'est un 'host' propre pour le reste de mon projet".

### Amélioration et "La Vraie Méthode dbt"

Maintenant, parlons des deux premières lignes et de la dernière. La façon dont c'est écrit fonctionne, mais ce n'est **pas la bonne pratique dbt**. C'est probablement une simplification du prof pour ne pas vous embrouiller au début.

Voici comment ce fichier devrait être écrit pour tirer pleinement parti de dbt :

```sql
-- PAS DE 'USE WAREHOUSE' ou 'USE DATABASE' ici !
-- dbt gère ça automatiquement via un fichier de configuration (profiles.yml).
-- La logique (SQL) doit être séparée de la configuration (connexion).

select
    host_id,
    host_name,
    host_since,
    host_location,
    host_response_time,
    host_response_rate,
    host_is_superhost,
    host_neighbourhood,
    host_identity_verified

-- Au lieu d'écrire le nom complet de la table en dur...
-- from airbnb.raw_data.hosts

-- On utilise la macro 'source' de dbt !
from {{ source('raw_data', 'hosts') }}
```

**Pourquoi est-ce MIEUX comme ça ?**

1.  **Séparation de la configuration et du code** : Les `USE WAREHOUSE/DATABASE` sont des instructions de configuration. dbt est conçu pour que cette configuration soit dans un seul fichier (`profiles.yml`). Cela permet de changer d'entrepôt ou de base de données pour tout le projet en modifiant une seule ligne, sans avoir à toucher à tes 100 modèles SQL.
2.  **Lignée de Données (Data Lineage)** : La syntaxe `{{ source('raw_data', 'hosts') }}` est spéciale. Quand dbt la voit, il comprend que ton modèle `curation_hosts` **dépend** de la source `hosts`. Grâce à ça, dbt peut automatiquement :
      * Dessiner un graphique de toutes les dépendances de ton projet (un DAG).
      * Exécuter les modèles dans le bon ordre.
      * Te montrer d'où vient chaque donnée.

En écrivant `from airbnb.raw_data.hosts` en dur, tu perds ce super-pouvoir de dbt.

### En Résumé

Simple mais de fondamental :

  * **Isoler tes données brutes** en créant une première couche de "curation" (même si pour l'instant, cette curation consiste juste à sélectionner des colonnes).
  * **Créer le premier maillon** de ta chaîne de transformations de données.


---

### L'objectif : Structurer le chaos

Le but de ce code est de résoudre deux problèmes très courants avec les données brutes :

1.  **Données non atomiques** : Le champ `HOST_LOCATION` contient deux informations (la ville et le pays) dans une seule colonne. Pour faire des analyses (par exemple, "compter le nombre d'hôtes par pays"), il faut absolument les séparer.
2.  **Données au mauvais format** : Le champ `HOST_RESPONSE_RATE` est un texte (ex: "95%") à cause du symbole "%". On ne peut pas faire de calculs mathématiques (comme une moyenne) sur du texte. Il faut le convertir en un vrai nombre.

-----

### L'explication du code, ligne par ligne

Analysons les transformations clés que tu effectues.

#### 1\. Extraire la Ville (`CITY`)

```sql
CASE
    WHEN "HOST_LOCATION" ILIKE '%,%'
        THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 1))
    ELSE NULL
END AS CITY,
```

  * **`CASE WHEN "HOST_LOCATION" ILIKE '%,%'`** : C'est une condition. En français, ça veut dire : "Si la valeur dans la colonne `HOST_LOCATION` contient un caractère virgule (`,`)". `ILIKE` est une version de `LIKE` qui n'est pas sensible à la casse (majuscules/minuscules).
  * **`THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 1))`** : Si la condition est vraie (il y a une virgule), alors on fait deux choses :
      * `SPLIT_PART(..., ',', 1)` : On coupe la chaîne de caractères au niveau de la virgule et on prend le **premier morceau**. Pour "Paris, France", ça retourne "Paris".
      * `TRIM(...)` : On enlève les espaces inutiles au début ou à la fin. Pour " Paris ", ça retourne "Paris".
  * **`ELSE NULL`** : Si la condition est fausse (pas de virgule), on met la valeur `NULL` (vide). C'est un choix : on considère que si le format n'est pas "Ville, Pays", on ne sait pas ce qu'est la ville.
  * **`AS CITY`** : On nomme cette nouvelle colonne "CITY".

#### 2\. Extraire le Pays (`COUNTRY`)

```sql
CASE
    WHEN "HOST_LOCATION" ILIKE '%,%'
        THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 2))
    ELSE TRIM("HOST_LOCATION")
END AS COUNTRY,
```

La logique est similaire, mais avec une différence cruciale :

  * **`THEN TRIM(SPLIT_PART(..., ',', 2))`** : S'il y a une virgule, on prend le **deuxième morceau**. Pour "Paris, France", ça retourne "France".
  * **`ELSE TRIM("HOST_LOCATION")`** : C'est la différence \! S'il n'y a pas de virgule, on considère que la chaîne entière est le pays. Par exemple, si la valeur est juste "Spain", cette logique la mettra correctement dans la colonne `COUNTRY`.

#### 3\. Nettoyer le Taux de Réponse (`HOST_RESPONSE_RATE`)

```sql
TRY_TO_NUMBER(REPLACE("HOST_RESPONSE_RATE", '%', '')) AS "HOST_RESPONSE_RATE",
```

Ici, on enchaîne deux fonctions, de l'intérieur vers l'extérieur :

  * **`REPLACE("HOST_RESPONSE_RATE", '%', '')`** : On prend la valeur (ex: "98%") et on remplace le symbole `%` par rien (`''`). Le résultat est la chaîne de caractères "98".
  * **`TRY_TO_NUMBER(...)`** : C'est une fonction très utile de Snowflake. Elle essaie de convertir une chaîne de caractères en un nombre. L'avantage de `TRY_TO_` est que si la conversion échoue (par exemple, si la valeur était "N/A"), **elle ne produit pas d'erreur** mais retourne `NULL`. C'est une manière très robuste de nettoyer des données.

-----

### La "dbt Way" (encore une fois 😉)

Comme pour le code précédent, la seule chose qui n'est pas une "bonne pratique" dbt est la dernière ligne :

```sql
FROM AIRBNB.RAW.HOSTS
```

Pour que dbt comprenne les dépendances et construise la lignée de tes données, tu devrais la remplacer par la macro `source` :

```sql
FROM {{ source('raw', 'hosts') }}
```

**Ce que tu as accompli avec ce code est fondamental** : tu as créé un modèle de données propre et fiable à partir d'une source brute. Ce nouveau modèle est maintenant une brique de base solide 🧱 sur laquelle d'autres analystes (ou toi-même) peuvent construire des analyses complexes sans avoir à refaire tout ce nettoyage à chaque fois.

----
Quelles transformations ferais-tu sur la table `listings` pour la rendre propre, fiable et prête pour l'analyse ? 

Mon objectif se diviserait en trois axes : **Nettoyer** (corriger les problèmes), **Structurer** (améliorer le format) et **Enrichir** (créer de nouvelles informations).

Voici les transformations que je ferais, présentées sous forme de "recette" pour un modèle dbt.

-----

### Les Transformations en Détail

| Colonne d'Origine | Transformation Proposée | Objectif |
| :--- | :--- | :--- |
| **`BATHROOMS`, `BEDROOMS`, `BEDS`** | Remplacer les valeurs `NULL` par une valeur par défaut, probablement `1` ou `0`. On utilisera la fonction `COALESCE(BEDS, 1)`. | **Fiabilité** - Les `NULL`s cassent les calculs (comme les moyennes). En partant de l'hypothèse qu'un logement a au moins un lit, on rend la donnée plus robuste. |
| **`NEIGHBORHOOD_OVERVIEW`** | Supprimer les balises HTML comme `<br />`. On peut utiliser une expression régulière : `REGEXP_REPLACE(NEIGHBORHOOD_OVERVIEW, '<[^>]+>', '')`. | **Nettoyage** - Les balises HTML sont du "bruit" pour l'analyse. On veut juste le texte pur. |
| **`NAME`, `DESCRIPTION`** | Appliquer `TRIM()` pour enlever les espaces superflus au début et à la fin. | **Standardisation** - Assure que les chaînes de caractères sont propres et uniformes. |
| **`ROOM_TYPE`, `PROPERTY_TYPE`** | Standardiser le texte, par exemple tout mettre en minuscules avec `LOWER()` et appliquer `TRIM()`. | **Standardisation** - Évite d'avoir des catégories en double à cause de la casse (ex: "Private room" et "private room"). |
| **`LATITUDE`, `LONGITUDE`** | Créer une seule colonne de type `GEOGRAPHY` qui combine les deux. Avec Snowflake, c'est facile : `ST_MAKEPOINT(LONGITUDE, LATITUDE)`. | **Enrichissement** - Une colonne géographique permet de faire des calculs spatiaux très puissants (ex: "trouver tous les logements à moins de 2km d'un point"). |
| (Colonne `PRICE` si elle existait) | Créer une colonne `PRICE_PER_PERSON` en divisant le prix par le nombre de `ACCOMMODATES`. | **Enrichissement** - Crée une nouvelle métrique très utile pour comparer les logements de différentes tailles. |
| **`ACCOMMODATES`** | S'assurer que le type de donnée est bien un entier (`INTEGER`) avec `CAST(ACCOMMODATES AS INTEGER)`. | **Typage Correct** - Garantit que l'on peut faire des opérations mathématiques dessus sans erreur. |

-----

### Le Modèle dbt (`stg_listings.sql`)

Voici à quoi ressemblerait le code SQL dans dbt pour appliquer ces transformations. Ce serait un modèle de "staging" parfait.

```sql
-- On définit notre source de données brutes
WITH raw_listings AS (
    SELECT * FROM {{ source('raw_data', 'listings') }}
)

-- On applique les transformations
SELECT
    -- Identifiants
    id AS listing_id,
    listing_url,
    host_id,

    -- Nettoyage et standardisation des champs texte
    TRIM(name) AS listing_name,
    TRIM(REGEXP_REPLACE(neighborhood_overview, '<[^>]+>', ' ')) AS neighborhood_overview_cleaned, -- On remplace le HTML par un espace
    TRIM(LOWER(property_type)) AS property_type,
    TRIM(LOWER(room_type)) AS room_type,

    -- Fiabilisation des champs numériques en remplaçant les NULLs
    -- Hypothèse métier : un logement listé a au moins 1 lit/chambre
    COALESCE(bathrooms, 1) AS bathrooms,
    COALESCE(bedrooms, 1) AS bedrooms,
    COALESCE(beds, 1) AS beds,
    accommodates,

    -- Enrichissement en créant un point géographique
    ST_MAKEPOINT(longitude, latitude) AS location_geo,

    -- (Exemple d'enrichissement si la colonne 'price' existait)
    -- price / NULLIF(accommodates, 0) AS price_per_person
    
    -- On pourrait aussi ajouter la date de chargement pour le suivi
    CURRENT_TIMESTAMP() as loaded_at

FROM
    raw_listings
```

En appliquant ces transformations, tu passes d'une table brute avec des problèmes potentiels à un modèle de données **propre, fiable et prêt pour l'analyse**. C'est le cœur de la valeur ajoutée de dbt \! 🧱

----



## Récapitulatif : Snowflake x dbt

### La Philosophie : Le paradigme ELT

* **Snowflake : L'Entrepôt de Données**
    * **Rôle** : Stocker toutes les données (brutes et transformées) et fournir la puissance de calcul nécessaire pour les transformations.
    * **Force** : Séparation du stockage et du calcul, ce qui offre une flexibilité et une performance quasi-infinies.

* **dbt : L'Outil de Transformation**
    * **Rôle** : Orchestrer, tester et documenter les transformations de données directement à l'intérieur de Snowflake. dbt n'exécute rien lui-même, il génère du SQL et l'envoie à Snowflake.
    * **Approche** : **ELT (Extract, Load, Transform)**. On charge les données brutes dans Snowflake d'abord (`EL`), puis on utilise la puissance de Snowflake, pilotée par dbt, pour les transformer (`T`).

### L'Anatomie d'un Projet dbt

* **Modèles (`.sql`) : Le Cœur de la Transformation**
    * Principe de base : **Un fichier `.sql` = Un modèle = Une seule requête `SELECT`**.
    * Chaque modèle matérialise son résultat en une **vue** ou une **table** dans Snowflake.
    * **Couches de modélisation** : On organise les modèles pour passer du brut au propre.
        * `staging` (ex: `stg_hosts.sql`) : Nettoyage de base, renommage, typage. C'est la première couche d'abstraction par rapport au brut.
        * `intermediate` (optionnel) : Logique métier complexe.
        * `marts` (ex: `fct_orders.sql`, `dim_customers.sql`) : Modèles finaux, agrégés, propres, prêts pour l'analyse et la Business Intelligence.

* **Jinja (`{{ ... }}`) : Le Cerveau du Projet**
    * `{{ source('schema', 'table') }}` : Déclare une dépendance à une table de données brutes.
    * `{{ ref('nom_du_modele') }}` : Déclare une dépendance à un autre modèle dbt. **C'est la fonction la plus importante**, car elle permet à dbt de construire automatiquement la lignée des données.

* **Configuration (`.yml`) : Les Plans et Règles**
    * Déclare les `sources`, ajoute des `descriptions` aux modèles/colonnes et définit les `tests` à appliquer.
    * Fichier `dbt_project.yml` : Définit les configurations globales du projet (ex: matérialisation par défaut).
    * Fichier `profiles.yml` : Contient les identifiants de connexion à Snowflake (n'est pas partagé).

### Le Processus de Transformation : Techniques Clés

Le but est de transformer les données brutes en suivant trois axes :
1.  **Nettoyer** :
    * `TRIM()` : Supprimer les espaces.
    * `UPPER()` / `LOWER()` : Standardiser la casse.
    * `REGEXP_REPLACE()` : Supprimer des caractères ou motifs indésirables (ex: balises HTML).
2.  **Structurer et Fiabiliser** :
    * `SPLIT_PART()` : Séparer une chaîne de caractères en plusieurs parties.
    * `CAST()` ou `::` : Assurer le bon type de données (ex: `::INTEGER`).
    * `TRY_TO_NUMBER()` : Convertir un texte en nombre de manière robuste (renvoie `NULL` si échec).
    * `COALESCE(colonne, valeur_par_defaut)` : Remplacer les `NULL`s par une valeur définie pour fiabiliser les calculs.
3.  **Enrichir** :
    * Créer de nouvelles colonnes à partir d'informations existantes.
    * Exemple : `ST_MAKEPOINT(longitude, latitude) AS location_geo` pour créer un point géographique analysable.
    * Exemple : `prix / COALESCE(nb_personnes, 1)` pour créer un ratio métier.

### Les Super-pouvoirs de dbt

* **DAG (Directed Acyclic Graph)**
    * Généré automatiquement grâce aux fonctions `ref` et `source`, il représente la carte de toutes les dépendances de votre projet.
    * Permet à `dbt run` d'exécuter les modèles dans le bon ordre, sans aucune intervention manuelle.

* **Tests**
    * **Génériques (Schema Tests)** : Définis dans un `.yml` (`unique`, `not_null`, `relationships`, `accepted_values`).
    * **Spécifiques (Data Tests)** : Une requête SQL qui doit retourner 0 ligne pour que le test passe.
    * Commande : `dbt test` pour garantir la qualité et la fiabilité des données.

* **Matérialisations**
    * Définit comment un modèle est créé dans Snowflake via `{{ config(materialized='...') }}`.
    * `view` (défaut) : Rapide à créer, mais peut être lent à interroger.
    * `table` : Lent à créer, mais rapide à interroger. Idéal pour les modèles complexes et/ou finaux.
    * `incremental` : Le plus efficace pour les très grosses tables, ne met à jour que les nouvelles données.

* **Documentation**
    * En ajoutant des `descriptions` dans les fichiers `.yml`, dbt peut générer un **site web complet** pour le projet.
    * Ce site contient le code, la documentation de chaque colonne, les tests et le DAG interactif.
    * Commandes : `dbt docs generate` & `dbt docs serve`.

---

## Guide pratique et condensé / "cheat sheet" pour construire un projet dbt avec Snowflake.

### \#\# 1. La Stratégie : Penser en Couches (ELT)

Ton objectif est de transformer les données brutes en données propres et prêtes à l'analyse. Pour cela, tu suis la méthode **ELT** (Extraire, Charger, Transformer) en créant des couches successives de modèles.

  * **Couche `staging`** : La première étape. Tu crées un modèle pour chaque source de données brutes.

      * **Objectif** : Nettoyage de base (renommage, `TRIM`, `CAST`), sans aucune jointure ni agrégation.
      * **Dépendance** : Toujours sur une `source` (`{{ source(...) }}`).

  * **Couche `marts`** : La couche finale, prête pour les analystes.

      * **Objectif** : Joindre les modèles `staging`, appliquer la logique métier (calculs, agrégations) pour créer des tables d'analyse larges et utiles.
      * **Dépendance** : Toujours sur d'autres modèles (`{{ ref(...) }}`).

-----

### \#\# 2. Le Workflow : Modéliser, Tester, Documenter

Pour chaque transformation, suis ce cycle.

#### **Étape 1 : Créer le Modèle (`.sql`)**

1.  **Crée un nouveau fichier `.sql`** dans ton dossier `models/`.
2.  **Déclare tes dépendances** en premier dans une clause `WITH` :
      * Pour les données brutes : `WITH source AS (SELECT * FROM {{ source('schema_brut', 'table_brute') }})`
      * Pour un autre modèle : `WITH stg_model AS (SELECT * FROM {{ ref('nom_du_modele_staging') }})`
3.  **Écris ta requête `SELECT`** en appliquant les transformations nécessaires :
      * **Nettoyage** : `TRIM()`, `LOWER()`, `REGEXP_REPLACE()`.
      * **Fiabilisation** : `COALESCE(colonne, valeur_par_defaut)` pour gérer les nuls.
      * **Structuration** : `CAST(colonne AS TYPE)`, `SPLIT_PART()`.
      * **Enrichissement** : `ST_MAKEPOINT(lon, lat)`, calculs métier.

#### **Étape 2 : Configurer et Tester le Modèle (`.yml`)**

1.  **Ouvre (ou crée) le fichier `.yml`** correspondant dans ton dossier `models/`.

2.  **Documente et teste ton modèle** et ses colonnes :

    ```yaml
    models:
      - name: stg_hosts # Nom exact du fichier .sql
        description: "Ce modèle nettoie les informations sur les hôtes."
        columns:
          - name: host_id
            description: "Clé primaire unique de l'hôte."
            tests:
              - unique
              - not_null
          - name: host_name
            description: "Nom de l'hôte, nettoyé et sans espaces superflus."
          - name: est_superhost
            tests:
              - accepted_values:
                  values: [true, false]
    ```

#### **Étape 3 : Exécuter et Valider**

1.  **Lance ton modèle** pour le créer dans Snowflake :

      * `dbt run --select nom_du_modele`

2.  **Lance les tests** que tu as définis :

      * `dbt test --select nom_du_modele`

-----

### \#\# 3. Commandes et Concepts Clés à Retenir

| Concept | Description | Exemple de Code / Commande |
| :--- | :--- | :--- |
| **Le Cerveau du DAG** | La fonction `ref` est ce qui connecte tes modèles entre eux et permet à dbt de tout exécuter dans le bon ordre. | `FROM {{ ref('stg_hosts') }}` |
| **Matérialisation** | Contrôle si ton modèle devient une `view` (rapide à créer) ou une `table` (rapide à interroger). À définir dans le `.sql`. | `{{ config(materialized='table') }}` |
| **Exécution** | Lance la création de tes modèles. Le `--select` permet de cibler. | `dbt run` |
| **Test** | Lance les tests définis dans tes fichiers `.yml`. | `dbt test` |
| **Documentation** | Génère et lance un site web local avec toute la documentation et le DAG de ton projet. | `dbt docs generate` puis `dbt docs serve` |
### Introduction à Snowflake et dbt : Le Duo de Choc de la Data

Imagine que tu construis une maison avec des LEGOs. LEGOs bruts et désorganisés.

* **Snowflake, c'est ta grande boîte de rangement LEGOs (l'entrepôt de données)**. C'est un endroit incroyablement bien organisé, puissant et flexible où tu peux stocker une quantité quasi illimitée de briques de LEGOs (tes données brutes). Snowflake est un "entrepôt de données cloud". Il est conçu pour stocker et permettre des analyses très rapides sur d'énormes volumes de données. Sa grande force est de séparer le stockage des données de la puissance de calcul. Tu peux donc avoir beaucoup de données et ajuster la puissance de calcul nécessaire à la volée, en ne payant que ce que tu utilises.

* **dbt (Data Build Tool), ce sont tes plans de construction et tes outils d'assemblage (l'outil de transformation)**. dbt ne stocke aucune donnée lui-même. Son rôle est de prendre les données brutes que tu as dans Snowflake et de les transformer en modèles de LEGOs finis, utiles et fiables (des "modèles de données"). C'est un outil qui permet aux analystes et ingénieurs de transformer les données en utilisant de simples requêtes SQL. Il apporte les bonnes pratiques du développement logiciel (comme les tests, la documentation et le versioning) au monde de la data.

En résumé, tu charges tes données brutes dans **Snowflake**, puis tu utilises **dbt** pour les nettoyer, les combiner, les agréger et les transformer en ensembles de données propres et prêts à être analysés.

---

### Pourquoi les utiliser ensemble ?

La combinaison Snowflake + dbt est si populaire parce qu'elle est extrêmement efficace.

1.  **Puissance et Simplicité** : Snowflake fournit la puissance de calcul brute pour exécuter les transformations. dbt orchestre ces transformations de manière simple et logique avec du SQL, un langage que beaucoup de gens connaissent déjà.
2.  **Transformation "ELT"** : Au lieu de l'approche traditionnelle ETL (Extraire, Transformer, Charger), où les données sont transformées *avant* d'entrer dans l'entrepôt, ce duo popularise l'approche **ELT** (Extraire, Charger, Transformer). On charge d'abord les données brutes dans Snowflake (**E**xtract, **L**oad), puis on utilise la puissance de Snowflake, pilotée par dbt, pour les transformer sur place (**T**ransform). C'est beaucoup plus flexible.
3.  **Fiabilité et Collaboration** : dbt apporte des fonctionnalités essentielles :
    * **Tests** : Tu peux écrire des tests pour vérifier que tes données sont correctes (ex: une colonne ID doit toujours être unique et non nulle).
    * **Documentation** : Tu peux documenter ton code et générer un site web complet qui explique la lignée de tes données (d'où vient une donnée et comment elle a été transformée).
    * **Gestion de versions** : Tout ton code de transformation est dans des fichiers texte, tu peux donc utiliser des outils comme Git pour collaborer en équipe et suivre les changements.

---

Ah, merci \! C'est parfait. Tu as raison, c'est un code très simple, mais il est **extrêmement révélateur** de la philosophie de dbt.

Ton prof commence par la base de la base. Analysons ça.

### Ce que le code fait (littéralement)

```sql
-- Ces deux lignes sont pour Snowflake, pas pour dbt.
USE WAREHOUSE COMPUTE_WH_PBO; -- "Utilise cet entrepôt pour la puissance de calcul"
USE DATABASE AIRBNB;          -- "Travaille à l'intérieur de cette base de données"

-- Ceci est la requête (le modèle dbt)
select
    host_id,
    host_name,
    host_since,
    -- ... et toutes les autres colonnes
from airbnb.raw_data.hosts; -- "depuis la table 'hosts' dans le schema 'raw_data' de la BDD 'airbnb'"
```

En gros, ce code sélectionne 9 colonnes spécifiques de la table source `airbnb.raw_data.hosts` et c'est tout. Il ne renomme rien, ne nettoie rien, ne transforme rien.

Alors, pourquoi ton prof te fait-il faire ça ? Ça peut paraître inutile, mais c'est la première étape fondamentale de la construction d'un entrepôt de données propre.

### L'Aspect Théorique Caché (Le "Pourquoi")

Construire la première couche de ton entrepôt de données : la couche **"staging"** ou de "préparation".

Imagine tes données comme de l'eau qui coule dans des tuyaux :

1.  **Source Brute (`raw_data.hosts`)** : C'est l'eau qui arrive directement du lac. Elle est pleine d'impuretés, de feuilles, de terre. On ne veut **jamais** boire cette eau directement, ni construire quoi que ce soit qui en dépende. On la stocke, c'est tout.
2.  **Modèle de Staging (`curation_hosts.sql`)** : C'est le premier filtre. Ton code, même s'il est simple, fait déjà deux choses très importantes :
      * **Il sélectionne les colonnes utiles** : Peut-être que la table brute `hosts` a 50 colonnes, mais pour tes analyses, tu sais que tu n'en as besoin que de 9. Ce modèle agit comme un premier filtre en ne laissant passer que ce qui est nécessaire.
      * **Il crée un point de référence stable** : C'est le point le plus important. À partir de maintenant, tous les autres modèles plus complexes ne dépendront plus jamais de la table brute du "lac", mais de ce premier modèle "filtré". Si demain, quelqu'un ajoute 10 colonnes inutiles à la table brute, ça n'impactera aucun de tes modèles en aval, car ils dépendent de `curation_hosts` qui, lui, ne sélectionne toujours que 9 colonnes.

Ce modèle simple crée une **couche d'abstraction**. Il dit : "Je définis ce qu'est un 'host' propre pour le reste de mon projet".

### Amélioration et "La Vraie Méthode dbt"

Maintenant, parlons des deux premières lignes et de la dernière. La façon dont c'est écrit fonctionne, mais ce n'est **pas la bonne pratique dbt**. C'est probablement une simplification du prof pour ne pas vous embrouiller au début.

Voici comment ce fichier devrait être écrit pour tirer pleinement parti de dbt :

```sql
-- PAS DE 'USE WAREHOUSE' ou 'USE DATABASE' ici !
-- dbt gère ça automatiquement via un fichier de configuration (profiles.yml).
-- La logique (SQL) doit être séparée de la configuration (connexion).

select
    host_id,
    host_name,
    host_since,
    host_location,
    host_response_time,
    host_response_rate,
    host_is_superhost,
    host_neighbourhood,
    host_identity_verified

-- Au lieu d'écrire le nom complet de la table en dur...
-- from airbnb.raw_data.hosts

-- On utilise la macro 'source' de dbt !
from {{ source('raw_data', 'hosts') }}
```

**Pourquoi est-ce MIEUX comme ça ?**

1.  **Séparation de la configuration et du code** : Les `USE WAREHOUSE/DATABASE` sont des instructions de configuration. dbt est conçu pour que cette configuration soit dans un seul fichier (`profiles.yml`). Cela permet de changer d'entrepôt ou de base de données pour tout le projet en modifiant une seule ligne, sans avoir à toucher à tes 100 modèles SQL.
2.  **Lignée de Données (Data Lineage)** : La syntaxe `{{ source('raw_data', 'hosts') }}` est spéciale. Quand dbt la voit, il comprend que ton modèle `curation_hosts` **dépend** de la source `hosts`. Grâce à ça, dbt peut automatiquement :
      * Dessiner un graphique de toutes les dépendances de ton projet (un DAG).
      * Exécuter les modèles dans le bon ordre.
      * Te montrer d'où vient chaque donnée.

En écrivant `from airbnb.raw_data.hosts` en dur, tu perds ce super-pouvoir de dbt.

### En Résumé

Simple mais de fondamental :

  * **Isoler tes données brutes** en créant une première couche de "curation" (même si pour l'instant, cette curation consiste juste à sélectionner des colonnes).
  * **Créer le premier maillon** de ta chaîne de transformations de données.


---

### L'objectif : Structurer le chaos

Le but de ce code est de résoudre deux problèmes très courants avec les données brutes :

1.  **Données non atomiques** : Le champ `HOST_LOCATION` contient deux informations (la ville et le pays) dans une seule colonne. Pour faire des analyses (par exemple, "compter le nombre d'hôtes par pays"), il faut absolument les séparer.
2.  **Données au mauvais format** : Le champ `HOST_RESPONSE_RATE` est un texte (ex: "95%") à cause du symbole "%". On ne peut pas faire de calculs mathématiques (comme une moyenne) sur du texte. Il faut le convertir en un vrai nombre.

-----

### L'explication du code, ligne par ligne

Analysons les transformations clés que tu effectues.

#### 1\. Extraire la Ville (`CITY`)

```sql
CASE
    WHEN "HOST_LOCATION" ILIKE '%,%'
        THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 1))
    ELSE NULL
END AS CITY,
```

  * **`CASE WHEN "HOST_LOCATION" ILIKE '%,%'`** : C'est une condition. En français, ça veut dire : "Si la valeur dans la colonne `HOST_LOCATION` contient un caractère virgule (`,`)". `ILIKE` est une version de `LIKE` qui n'est pas sensible à la casse (majuscules/minuscules).
  * **`THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 1))`** : Si la condition est vraie (il y a une virgule), alors on fait deux choses :
      * `SPLIT_PART(..., ',', 1)` : On coupe la chaîne de caractères au niveau de la virgule et on prend le **premier morceau**. Pour "Paris, France", ça retourne "Paris".
      * `TRIM(...)` : On enlève les espaces inutiles au début ou à la fin. Pour " Paris ", ça retourne "Paris".
  * **`ELSE NULL`** : Si la condition est fausse (pas de virgule), on met la valeur `NULL` (vide). C'est un choix : on considère que si le format n'est pas "Ville, Pays", on ne sait pas ce qu'est la ville.
  * **`AS CITY`** : On nomme cette nouvelle colonne "CITY".

#### 2\. Extraire le Pays (`COUNTRY`)

```sql
CASE
    WHEN "HOST_LOCATION" ILIKE '%,%'
        THEN TRIM(SPLIT_PART("HOST_LOCATION", ',', 2))
    ELSE TRIM("HOST_LOCATION")
END AS COUNTRY,
```

La logique est similaire, mais avec une différence cruciale :

  * **`THEN TRIM(SPLIT_PART(..., ',', 2))`** : S'il y a une virgule, on prend le **deuxième morceau**. Pour "Paris, France", ça retourne "France".
  * **`ELSE TRIM("HOST_LOCATION")`** : C'est la différence \! S'il n'y a pas de virgule, on considère que la chaîne entière est le pays. Par exemple, si la valeur est juste "Spain", cette logique la mettra correctement dans la colonne `COUNTRY`.

#### 3\. Nettoyer le Taux de Réponse (`HOST_RESPONSE_RATE`)

```sql
TRY_TO_NUMBER(REPLACE("HOST_RESPONSE_RATE", '%', '')) AS "HOST_RESPONSE_RATE",
```

Ici, on enchaîne deux fonctions, de l'intérieur vers l'extérieur :

  * **`REPLACE("HOST_RESPONSE_RATE", '%', '')`** : On prend la valeur (ex: "98%") et on remplace le symbole `%` par rien (`''`). Le résultat est la chaîne de caractères "98".
  * **`TRY_TO_NUMBER(...)`** : C'est une fonction très utile de Snowflake. Elle essaie de convertir une chaîne de caractères en un nombre. L'avantage de `TRY_TO_` est que si la conversion échoue (par exemple, si la valeur était "N/A"), **elle ne produit pas d'erreur** mais retourne `NULL`. C'est une manière très robuste de nettoyer des données.

-----

### La "dbt Way" (encore une fois 😉)

Comme pour le code précédent, la seule chose qui n'est pas une "bonne pratique" dbt est la dernière ligne :

```sql
FROM AIRBNB.RAW.HOSTS
```

Pour que dbt comprenne les dépendances et construise la lignée de tes données, tu devrais la remplacer par la macro `source` :

```sql
FROM {{ source('raw', 'hosts') }}
```

**Ce que tu as accompli avec ce code est fondamental** : tu as créé un modèle de données propre et fiable à partir d'une source brute. Ce nouveau modèle est maintenant une brique de base solide 🧱 sur laquelle d'autres analystes (ou toi-même) peuvent construire des analyses complexes sans avoir à refaire tout ce nettoyage à chaque fois.

----
Quelles transformations ferais-tu sur la table `listings` pour la rendre propre, fiable et prête pour l'analyse ? 

Mon objectif se diviserait en trois axes : **Nettoyer** (corriger les problèmes), **Structurer** (améliorer le format) et **Enrichir** (créer de nouvelles informations).

Voici les transformations que je ferais, présentées sous forme de "recette" pour un modèle dbt.

-----

### Les Transformations en Détail

| Colonne d'Origine | Transformation Proposée | Objectif |
| :--- | :--- | :--- |
| **`BATHROOMS`, `BEDROOMS`, `BEDS`** | Remplacer les valeurs `NULL` par une valeur par défaut, probablement `1` ou `0`. On utilisera la fonction `COALESCE(BEDS, 1)`. | **Fiabilité** - Les `NULL`s cassent les calculs (comme les moyennes). En partant de l'hypothèse qu'un logement a au moins un lit, on rend la donnée plus robuste. |
| **`NEIGHBORHOOD_OVERVIEW`** | Supprimer les balises HTML comme `<br />`. On peut utiliser une expression régulière : `REGEXP_REPLACE(NEIGHBORHOOD_OVERVIEW, '<[^>]+>', '')`. | **Nettoyage** - Les balises HTML sont du "bruit" pour l'analyse. On veut juste le texte pur. |
| **`NAME`, `DESCRIPTION`** | Appliquer `TRIM()` pour enlever les espaces superflus au début et à la fin. | **Standardisation** - Assure que les chaînes de caractères sont propres et uniformes. |
| **`ROOM_TYPE`, `PROPERTY_TYPE`** | Standardiser le texte, par exemple tout mettre en minuscules avec `LOWER()` et appliquer `TRIM()`. | **Standardisation** - Évite d'avoir des catégories en double à cause de la casse (ex: "Private room" et "private room"). |
| **`LATITUDE`, `LONGITUDE`** | Créer une seule colonne de type `GEOGRAPHY` qui combine les deux. Avec Snowflake, c'est facile : `ST_MAKEPOINT(LONGITUDE, LATITUDE)`. | **Enrichissement** - Une colonne géographique permet de faire des calculs spatiaux très puissants (ex: "trouver tous les logements à moins de 2km d'un point"). |
| (Colonne `PRICE` si elle existait) | Créer une colonne `PRICE_PER_PERSON` en divisant le prix par le nombre de `ACCOMMODATES`. | **Enrichissement** - Crée une nouvelle métrique très utile pour comparer les logements de différentes tailles. |
| **`ACCOMMODATES`** | S'assurer que le type de donnée est bien un entier (`INTEGER`) avec `CAST(ACCOMMODATES AS INTEGER)`. | **Typage Correct** - Garantit que l'on peut faire des opérations mathématiques dessus sans erreur. |

-----

### Le Modèle dbt (`stg_listings.sql`)

Voici à quoi ressemblerait le code SQL dans dbt pour appliquer ces transformations. Ce serait un modèle de "staging" parfait.

```sql
-- On définit notre source de données brutes
WITH raw_listings AS (
    SELECT * FROM {{ source('raw_data', 'listings') }}
)

-- On applique les transformations
SELECT
    -- Identifiants
    id AS listing_id,
    listing_url,
    host_id,

    -- Nettoyage et standardisation des champs texte
    TRIM(name) AS listing_name,
    TRIM(REGEXP_REPLACE(neighborhood_overview, '<[^>]+>', ' ')) AS neighborhood_overview_cleaned, -- On remplace le HTML par un espace
    TRIM(LOWER(property_type)) AS property_type,
    TRIM(LOWER(room_type)) AS room_type,

    -- Fiabilisation des champs numériques en remplaçant les NULLs
    -- Hypothèse métier : un logement listé a au moins 1 lit/chambre
    COALESCE(bathrooms, 1) AS bathrooms,
    COALESCE(bedrooms, 1) AS bedrooms,
    COALESCE(beds, 1) AS beds,
    accommodates,

    -- Enrichissement en créant un point géographique
    ST_MAKEPOINT(longitude, latitude) AS location_geo,

    -- (Exemple d'enrichissement si la colonne 'price' existait)
    -- price / NULLIF(accommodates, 0) AS price_per_person
    
    -- On pourrait aussi ajouter la date de chargement pour le suivi
    CURRENT_TIMESTAMP() as loaded_at

FROM
    raw_listings
```

En appliquant ces transformations, tu passes d'une table brute avec des problèmes potentiels à un modèle de données **propre, fiable et prêt pour l'analyse**. C'est le cœur de la valeur ajoutée de dbt \! 🧱

----



## Récapitulatif : Snowflake x dbt

### La Philosophie : Le paradigme ELT

* **Snowflake : L'Entrepôt de Données**
    * **Rôle** : Stocker toutes les données (brutes et transformées) et fournir la puissance de calcul nécessaire pour les transformations.
    * **Force** : Séparation du stockage et du calcul, ce qui offre une flexibilité et une performance quasi-infinies.

* **dbt : L'Outil de Transformation**
    * **Rôle** : Orchestrer, tester et documenter les transformations de données directement à l'intérieur de Snowflake. dbt n'exécute rien lui-même, il génère du SQL et l'envoie à Snowflake.
    * **Approche** : **ELT (Extract, Load, Transform)**. On charge les données brutes dans Snowflake d'abord (`EL`), puis on utilise la puissance de Snowflake, pilotée par dbt, pour les transformer (`T`).

### L'Anatomie d'un Projet dbt

* **Modèles (`.sql`) : Le Cœur de la Transformation**
    * Principe de base : **Un fichier `.sql` = Un modèle = Une seule requête `SELECT`**.
    * Chaque modèle matérialise son résultat en une **vue** ou une **table** dans Snowflake.
    * **Couches de modélisation** : On organise les modèles pour passer du brut au propre.
        * `staging` (ex: `stg_hosts.sql`) : Nettoyage de base, renommage, typage. C'est la première couche d'abstraction par rapport au brut.
        * `intermediate` (optionnel) : Logique métier complexe.
        * `marts` (ex: `fct_orders.sql`, `dim_customers.sql`) : Modèles finaux, agrégés, propres, prêts pour l'analyse et la Business Intelligence.

* **Jinja (`{{ ... }}`) : Le Cerveau du Projet**
    * `{{ source('schema', 'table') }}` : Déclare une dépendance à une table de données brutes.
    * `{{ ref('nom_du_modele') }}` : Déclare une dépendance à un autre modèle dbt. **C'est la fonction la plus importante**, car elle permet à dbt de construire automatiquement la lignée des données.

* **Configuration (`.yml`) : Les Plans et Règles**
    * Déclare les `sources`, ajoute des `descriptions` aux modèles/colonnes et définit les `tests` à appliquer.
    * Fichier `dbt_project.yml` : Définit les configurations globales du projet (ex: matérialisation par défaut).
    * Fichier `profiles.yml` : Contient les identifiants de connexion à Snowflake (n'est pas partagé).

### Le Processus de Transformation : Techniques Clés

Le but est de transformer les données brutes en suivant trois axes :
1.  **Nettoyer** :
    * `TRIM()` : Supprimer les espaces.
    * `UPPER()` / `LOWER()` : Standardiser la casse.
    * `REGEXP_REPLACE()` : Supprimer des caractères ou motifs indésirables (ex: balises HTML).
2.  **Structurer et Fiabiliser** :
    * `SPLIT_PART()` : Séparer une chaîne de caractères en plusieurs parties.
    * `CAST()` ou `::` : Assurer le bon type de données (ex: `::INTEGER`).
    * `TRY_TO_NUMBER()` : Convertir un texte en nombre de manière robuste (renvoie `NULL` si échec).
    * `COALESCE(colonne, valeur_par_defaut)` : Remplacer les `NULL`s par une valeur définie pour fiabiliser les calculs.
3.  **Enrichir** :
    * Créer de nouvelles colonnes à partir d'informations existantes.
    * Exemple : `ST_MAKEPOINT(longitude, latitude) AS location_geo` pour créer un point géographique analysable.
    * Exemple : `prix / COALESCE(nb_personnes, 1)` pour créer un ratio métier.

### Les Super-pouvoirs de dbt

* **DAG (Directed Acyclic Graph)**
    * Généré automatiquement grâce aux fonctions `ref` et `source`, il représente la carte de toutes les dépendances de votre projet.
    * Permet à `dbt run` d'exécuter les modèles dans le bon ordre, sans aucune intervention manuelle.

* **Tests**
    * **Génériques (Schema Tests)** : Définis dans un `.yml` (`unique`, `not_null`, `relationships`, `accepted_values`).
    * **Spécifiques (Data Tests)** : Une requête SQL qui doit retourner 0 ligne pour que le test passe.
    * Commande : `dbt test` pour garantir la qualité et la fiabilité des données.

* **Matérialisations**
    * Définit comment un modèle est créé dans Snowflake via `{{ config(materialized='...') }}`.
    * `view` (défaut) : Rapide à créer, mais peut être lent à interroger.
    * `table` : Lent à créer, mais rapide à interroger. Idéal pour les modèles complexes et/ou finaux.
    * `incremental` : Le plus efficace pour les très grosses tables, ne met à jour que les nouvelles données.

* **Documentation**
    * En ajoutant des `descriptions` dans les fichiers `.yml`, dbt peut générer un **site web complet** pour le projet.
    * Ce site contient le code, la documentation de chaque colonne, les tests et le DAG interactif.
    * Commandes : `dbt docs generate` & `dbt docs serve`.

---

## Guide pratique et condensé / "cheat sheet" pour construire un projet dbt avec Snowflake.

### \#\# 1. La Stratégie : Penser en Couches (ELT)

Ton objectif est de transformer les données brutes en données propres et prêtes à l'analyse. Pour cela, tu suis la méthode **ELT** (Extraire, Charger, Transformer) en créant des couches successives de modèles.

  * **Couche `staging`** : La première étape. Tu crées un modèle pour chaque source de données brutes.

      * **Objectif** : Nettoyage de base (renommage, `TRIM`, `CAST`), sans aucune jointure ni agrégation.
      * **Dépendance** : Toujours sur une `source` (`{{ source(...) }}`).

  * **Couche `marts`** : La couche finale, prête pour les analystes.

      * **Objectif** : Joindre les modèles `staging`, appliquer la logique métier (calculs, agrégations) pour créer des tables d'analyse larges et utiles.
      * **Dépendance** : Toujours sur d'autres modèles (`{{ ref(...) }}`).

-----

### \#\# 2. Le Workflow : Modéliser, Tester, Documenter

Pour chaque transformation, suis ce cycle.

#### **Étape 1 : Créer le Modèle (`.sql`)**

1.  **Crée un nouveau fichier `.sql`** dans ton dossier `models/`.
2.  **Déclare tes dépendances** en premier dans une clause `WITH` :
      * Pour les données brutes : `WITH source AS (SELECT * FROM {{ source('schema_brut', 'table_brute') }})`
      * Pour un autre modèle : `WITH stg_model AS (SELECT * FROM {{ ref('nom_du_modele_staging') }})`
3.  **Écris ta requête `SELECT`** en appliquant les transformations nécessaires :
      * **Nettoyage** : `TRIM()`, `LOWER()`, `REGEXP_REPLACE()`.
      * **Fiabilisation** : `COALESCE(colonne, valeur_par_defaut)` pour gérer les nuls.
      * **Structuration** : `CAST(colonne AS TYPE)`, `SPLIT_PART()`.
      * **Enrichissement** : `ST_MAKEPOINT(lon, lat)`, calculs métier.

#### **Étape 2 : Configurer et Tester le Modèle (`.yml`)**

1.  **Ouvre (ou crée) le fichier `.yml`** correspondant dans ton dossier `models/`.

2.  **Documente et teste ton modèle** et ses colonnes :

    ```yaml
    models:
      - name: stg_hosts # Nom exact du fichier .sql
        description: "Ce modèle nettoie les informations sur les hôtes."
        columns:
          - name: host_id
            description: "Clé primaire unique de l'hôte."
            tests:
              - unique
              - not_null
          - name: host_name
            description: "Nom de l'hôte, nettoyé et sans espaces superflus."
          - name: est_superhost
            tests:
              - accepted_values:
                  values: [true, false]
    ```

#### **Étape 3 : Exécuter et Valider**

1.  **Lance ton modèle** pour le créer dans Snowflake :

      * `dbt run --select nom_du_modele`

2.  **Lance les tests** que tu as définis :

      * `dbt test --select nom_du_modele`

-----

### \#\# 3. Commandes et Concepts Clés à Retenir

| Concept | Description | Exemple de Code / Commande |
| :--- | :--- | :--- |
| **Le Cerveau du DAG** | La fonction `ref` est ce qui connecte tes modèles entre eux et permet à dbt de tout exécuter dans le bon ordre. | `FROM {{ ref('stg_hosts') }}` |
| **Matérialisation** | Contrôle si ton modèle devient une `view` (rapide à créer) ou une `table` (rapide à interroger). À définir dans le `.sql`. | `{{ config(materialized='table') }}` |
| **Exécution** | Lance la création de tes modèles. Le `--select` permet de cibler. | `dbt run` |
| **Test** | Lance les tests définis dans tes fichiers `.yml`. | `dbt test` |
| **Documentation** | Génère et lance un site web local avec toute la documentation et le DAG de ton projet. | `dbt docs generate` puis `dbt docs serve` |