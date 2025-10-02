### Documentation Globale du projet
Ce document est la documentation du projet. Il contient les informations nécessaires pour comprendre le projet et pour le reproduire.

### Objectif 
Permettre à chaque magasin de mieux orienter son offre en fonction des conditions météorologiques. (têtes de gondole)
exemple : je suis le magasin de Lille, je veux savoir quels produits vendre en fonction de la météo affectant mon magasin (produit x meteo x magasin)
Permettre à un category manager web de savoir quelle catégorie mettre en avant. (produits x meteo)
Mettre à disposition la météo par magasin, pour permettre aux magasins de mieux gérer leur stock et leur personnel en fonction des conditions météorologiques.

- **meteo x magasin** (savoir quelle météo affecte mon magasin, influence le trafic magasin) (demande annexe)
- **deces x magasin** (savoir quels décès affectent mon magasin, influence la communication magasin) (demande annexe)
- **produit suggérés x meteo** (savoir quel produit vendre en fonction de la météo)
- **produit suggérés x meteo x magasin** (savoir quel produit vendre en fonction de la météo affectant mon magasin)

### Données
Exemples de données disponibles

## Table `conditions_meteo`
| id  | type_condition | champ_meteo  | seuil_min | seuil_max | unite |
|---- |-------------- |------------ |---------- |---------- |------ |
| 1   | humidité      | humidity    | 80       | 100       | %     |
| 2   | pluie        | pop         | 10       | 100       | mm    |
| 3   | vent         | wind        | 50       | 150       | km/h  |
| 4   | chaud        | temperature | 25       | 50        | °C    |
| 5   | froid        | temperature | -10      | 10        | °C    |

## Relation `many-to-many` entre `conditions_meteo` et `data_meteo`
- Une ligne de `data_meteo` correspond à 1 ou X lignes de `conditions_meteo`  
  **Exemple** : Paris est chaud et humide  
- Une ligne de `conditions_meteo` correspond à 1 ou X lignes de `data_meteo`  
  **Exemple** : L'état "humide" peut être présent à Paris et à Brest  

## Table `data_meteo_condition_meteo`
| data_meteo_id (FK) | condition_meteo_id (FK) |
|-------------------- |---------------------- |
| 1                  | 4 (Paris chaud)        |
| 1                  | 1 (Paris humide)       |
| 1                  | 2 (Paris pluvieux)     |

## Table `cat_produits`
| id  | Cat  | Sous_cat | type_condition |
|---- |----- |-------- |--------------- |

## Relation `many-to-many` entre `conditions_meteo` et `cat_produits`
- Une ligne de `conditions_meteo` correspond à 1 ou X lignes de `cat_produits`  
  **Exemple** : L'état "humide" correspond à un **déshumidificateur** et à du **bois**  
- Une ligne de `cat_produits` correspond à 1 ou X lignes de `conditions_meteo`  
  **Exemple** : Le **bois** est concerné par les conditions **froid** et **humide**  

## Table `condition_meteo_cat_produits`
| condition_meteo_id (FK) | cat_produit_id (FK) |
|------------------------ |------------------- |
| 5 (froid)              | 4 (radiateur)      |
| 5 (froid)              | 1 (bois)           |
| 5 (froid)              | 2 (plaid)          |
| 2 (pluie)              | 3 (déshumidificateur) |
| 1 (humidité)           | 3 (déshumidificateur) |


## Installation

### Prérequis 

Pour installer le projet, vous devez posséder un compte azure et avoir installé les logiciels suivants :
- éditeur de code (VSCode, Pycharm, ...)
- Azure cli
- Python
- Git
- Docker
- ...

### Architecture
- le projet a plusieurs composantes architecturales : 
  - une base de données postgresql, hébergée sur un serveur AzureSQL, avec plusieurs tables (voir le schéma de la base de données)
  - une API REST, hébergée sur un serveur Azure App Service, dans laquelle les données sont stockées et récupérables
  - ...

### Diagramme des flux de données
La matrice des flux est la suivante :

```mermaid

graph TD
A(API Data_Meteo) --> Z[Collecte, Traitement local python]
    C(Scrapping Site web Magasin) --> Z
    D(Fichier plat Villes) --> Z
    E[(BDD SQL Cat_Produits)] --> Z
    F(csv Conditions_Météo) --> Z 

    Z --> B[Chargement en Base de données] 
    B --> Y[(BDD Cat_Meteo_LRM)]

    Y --> G("⚙️API REST") 

    G --> X["/endpoint/meteo_mag"]
    G --> L["/endpoint/meteo_ville"]
    G --> M["/endpoint/cat_meteo_mag"]

```

### Schéma de la base de données
Le schéma de la base de données est le suivant :
```schema_sgbd_nzd.md```

### Versioning (changelog) ENGLISH

````
Version 1.X (future)

- change tables schema so to avoid conflicts in cities and postal codes, following schema v2

````



```
Version 1.3 (current) :
```

feat/app_fast_api_v2:
- 2 additionnal routes to get meteo data by mag or city (code_postal)
- new schema (v2) to normalize DBB in a future release to avoid conflicts in cities and postal codes
- deleted deces table


```
Version 1.3 (last) :
```
feat/app_fast_api_v1:

- functionnal API with crud, config, database, models, routers and schemas
- documentation in readme.md
- 2 endpoints to get meteo data by mag or city (code_postal)

SQL

- additional SQL queries to query the DB

feat/infrastructure:

- 1 repo to create required infrastructure : datalake, SQL server and DB
- doc_globale.md : schema flux de données modified


```
Version 1.2 :
```
feat/schema_sgbd_nzd : 
- SGBD schema with relational tables
- relationship and integrity rules
- populating the tables with data
- foreign keys and primary keys are set
- weather API call to adapt to INSEE open data file format (base des codes postaux)
- adding SQL queries to test the database
- weather data is now stored in the database on one day on 6102 cities (sample)

```
Version 1.1 :
```
SGBD schema with functional iris code key (to be reviewed)
tables are populated but relational tables are not populated (to be reviewed)