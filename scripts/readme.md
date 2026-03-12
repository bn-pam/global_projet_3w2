Projet de Collecte et d'Intégration de Données

0. prérequis spécifiques au datalake Azure :
- un compte Azure avec les permissions nécessaires pour créer un compte de stockage et un conteneur.
- Azure CLI et être connecté avec `az login`
- Avoir installé Python 3.8+ et pip
- Avoir installé dagster
- Avoir installé Slack et créé un webhook pour les alertes email (disposer du lien du webhook)

+ prérequis pour tout le projet :
- Avoir un IDE (Visual Studio Code, PyCharm, etc.) pour éditer le code
- Avoir un navigateur web pour accéder à l'interface dagster (http://localhost:3000)
- Avoir un compte GitHub pour cloner le dépôt
- Avoir installé git
- Avoir installé un environnement virtuel (recommandé)
- Avoir installé les dépendances du projet via `pip install -r requirements.txt`
- Avoir configuré les variables d'environnement dans un fichier .env



1. Description du projet
Ce projet automatise la collecte de données provenant de diverses sources (INSEE, Météo, etc.), les traite et les centralise dans un Data Lake sur Azure pour des analyses futures.

2. Schéma de l'architecture

Voici comment les données circulent dans le projet :

```mermaid
graph TD
    Start["▶️ Lancement du processus"]
    
    subgraph "Collecte et Stockage (Data Lake)"
        Meteo["Script data météo"] --> Out_Meteo["meteo.csv"]
        INSEE["Script INSEE"] --> Out_INSEE["insee.csv"]
        BDD_cat["Script BDD Azure"] --> Out_BDD_cat["cat_produits.csv"]
        Hist_Meteo["Script Historique Météo"] --> Out_Hist_Meteo["historique_meteo.parquet"]
        Scrap_List["Scraping Liste"] --> Out_List["liste_magasins.csv"]--> Scrap_Details["Scraping Détails"] --> Out_Details["data_magasins.csv"]
        Conditions_Meteo["Script conditions météo"] --> Out_Conditions_Meteo["conditions_meteo.csv"]
    end

    Start --> Meteo & INSEE & BDD_cat & Scrap_List & Hist_Meteo & Conditions_Meteo

    %% Section Insertion BDD
    subgraph "Insertion Base de Données"
        direction TB
        Step1["1. Insertion Référentiels <br/> (Villes, Magasins, CatProduits, Conditions_meteo <br/> & liaison catproduits/conditions_meteo)"]
        Step2["2.a Insertion data_meteo (quotidienne) <br/> + liaison avec référentiel conditions météo"]
        Step3["2.b Insertion Historique Météo"]
        
        Step1 --> Step2 
        Step1 --> Step3
    end

    Out_INSEE & Out_List & Out_Details & Out_BDD_cat & Out_Conditions_Meteo --> Step1
    Out_Meteo --> Step2
    Out_Hist_Meteo --> Step3

    %% Section Vérification
    subgraph "Qualité & Intégrité"
        Check_BDD["✅ Vérification BDD <br/> (Data Quality)"]
    end

    Step3 --> Check_BDD

    %% Section API
    subgraph "Déploiement API"
        Build_API["📦 Création Image <br/> Docker API"]
        Refresh_API["🔄 Refresh / <br/> Redéploiement Service"]
        Check_API["✅ Healthcheck <br/> API OK?"]
        
        Build_API --> Refresh_API --> Check_API
    end

    Check_BDD -- "Succès" --> Build_API
    Check_API -- "OUI" --> Fin["🏁 Fin du processus (Prêt)"]
    Check_API -- "NON" --> Alert["⚠️ Alerte Échec"]
    
    %% Style pour compacter
    style Build_API px:3
    style Refresh_API px:3
    style Check_API px:3
```    

Flux de données :

* Orchestration : les données sont collectées et intégrées via un dagster qui orchestre l'exécution de plusieurs modules, et l'intégration vers le datalake.
Possibilité d'utilisr le script principal scripts_all.py en le lancant manuellement.
* Collecte : Le script exécute séquentiellement plusieurs modules de collecte qui récupèrent les données brutes (INSEE, Météo, Catégories, Magasins).
* Stockage Local : Chaque module sauvegarde un fichier de données (.csv, .json, etc.) dans le répertoire local /data.
* Intégration dans le Data Lake : Le script principal transfère chaque fichier vers Azure Data Lake Storage Gen2 en utilisant une authentification via DefaultAzureCredential.
* Organisation : Les fichiers sont stockés dans le Data Lake en suivant la structure : NOM_SOURCE/AAAA-MM-JJ/nom_fichier.

3. Prérequis
Liste des logiciels et outils nécessaires pour faire tourner le projet.

* Python 3.8+
* Pip
* Azure CLI
* Un compte Azure avec les permissions nécessaires pour créer un compte de stockage et un conteneur.
* dagster 

4. Installation et Configuration
Voici les instructions étape par étape pour mettre en place l'environnement de développement.

Cloner le dépôt via github et votre IDE :

```Bash

git clone [URL_DE_VOTRE_DEPOT]
cd [NOM_DU_DOSSIER]
```

Créer un environnement virtuel (recommandé) :

```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
````

Configurer les variables d'environnement :
Créez un fichier .env à la racine du projet et ajoutez les variables suivantes :

```Plaintext

# .env
STORAGE_ACCOUNT="[NOM_DE_VOTRE_COMPTE_DE_STOCKAGE]"
CONTAINER_NAME="[NOM_DE_VOTRE_CONTENEUR]"
(N'oubliez pas d'ajouter .env à votre fichier .gitignore pour ne pas exposer ces informations).
```

Authentification Azure :
Connectez-vous à votre compte Azure via le terminal. Le script utilisera ces identifiants grâce à DefaultAzureCredential.

```bash
az login
```

5. Utilisation 

> Avec dagster : 
>
> Avant d'utiliser dagster, voici ce qu'il va permettre de faire de façon schématisée grâce au diagramme de flux pour l'orchestration des scripts Python de récupération de données 
météorologiques, INSEE, scraping de magasins et BDD Azure :

```mermaid
%%{
  init: {
    'theme': 'base',
    'themeVariables': {
      'primaryColor': '#F2EFEA',
      'primaryTextColor': '#333',
      'lineColor': '#546E7A',
      'secondaryColor': '#E0F2F1',
      'tertiaryColor': '#FFF8E1'
    }
  }
}%%
graph LR
    subgraph Étape 1 : Création des Fichiers Locaux
        direction LR
        A1[insee_raw_file]:::local
        C1[meteo_raw_file]:::local
        D1[category_raw_file]:::local
        
        %% Dépendance séquentielle à l'intérieur de l'étape 1
        A2(maglist_raw_files):::local --> B1(magasins_raw_files):::local
    end

    subgraph Étape 2 : Transfert vers le Data Lake
        direction LR
        A1 --> A3[insee_to_datalake]:::datalake
        C1 --> C2[meteo_to_datalake]:::datalake
        D1 --> D2[category_to_datalake]:::datalake
        A2 --> D3[maglist_to_datalake]:::datalake
        B1 --> B2[magasins_to_datalake]:::datalake
    end

    subgraph Déclencheur
      T1(Schedule: 06:30 AM Daily):::trigger -.-> A1
      T1 -.-> C1
      T1 -.-> D1
      T1 -.-> A2
    end
    
    %% Styling
    classDef local fill:#FFF8E1,stroke:#F57F17,stroke-width:2px;
    classDef datalake fill:#E0F2F1,stroke:#00695C,stroke-width:2px;
    classDef trigger fill:#FCE4EC,stroke:#880E4F,stroke-width:2px;
```
```mermaid
%%{
  init: {
    'theme': 'base',
    'themeVariables': {
      'primaryColor': '#F2EFEA',
      'primaryTextColor': '#333',
      'lineColor': '#546E7A',
      'secondaryColor': '#E0F2F1',
      'tertiaryColor': '#FFF8E1'
    }
  }
}%%

graph LR 
    subgraph Légende
        L1["Asset Fichier Local"]:::local
        L2["Asset Data Lake"]:::datalake
        L3["Déclencheur (Schedule/Sensor)"]:::trigger
        L4("Trait Plein (-->) : Dépendance de données (déclenche l'asset suivant)")
        L5("Trait Pointillé (-.->) : Lancement par un déclencheur")
        end
    %% Styling
    classDef local fill:#FFF8E1,stroke:#F57F17,stroke-width:2px;
    classDef datalake fill:#E0F2F1,stroke:#00695C,stroke-width:2px;
    classDef trigger fill:#FCE4EC,stroke:#880E4F,stroke-width:2px;
```

Pour exécuter le projet avec dagster, vous devez d'abord installer dagster et ses dépendances :

```bash
pip install dagster dagit
```

Ensuite, créez un dossier home pour dagster si ce n'est pas déjà fait.
Il est recommandé de le créer dans votre répertoire personnel pour éviter les problèmes de permissions, par exemple dans le répertoire ~/Documents :

```bash
mkdir -p ~/Documents/dagster_home
```

Retrouvez le chemin de votre shell actuel pour configurer correctement l'environnement dagster :
```bash
echo $SHELL
```

Si la réponse est /bin/zsh, vous utilisez Zsh.
Si la réponse est /bin/bash, vous utilisez Bash.

Puis renseignez la variable d'environnement DAGSTER_HOME pour pointer vers le dossier contenant votre dossier dagster home :

```bash
echo 'export DAGSTER_HOME=~/Documents/dagster_home' >> ~/.zshrc # Pour Zsh, ou bien >> ~/.bash_profile pour Bash
```

Ensuite, exécutez le serveur dagit pour visualiser et gérer les pipelines (ici le fichier dag.py est le fichier principal du pipeline) :

```bash 
caffeinate -i dagster dev -f dag.py # Pour lancer le serveur dagit avec caffeinate (pour éviter la mise en veille de l'ordinateur)
```

Ensuite, ouvrez votre navigateur à l'adresse http://localhost:3000 pour accéder à l'interface de dagster. 
Vous pouvez choisir d'exécuter des parties spécifiques du pipeline à exécuter (cmd + clic sur les assets souhaités) 
ou sur l'ensemble du pipeline.

Si vous rencontrez des problèmes d'instabilité de navigateur, ouvrez Dagster dans un autre navigateur que Chrome, comme Firefox ou Safari, pour éviter les plantages liés à Chrome.

Pour exécuter le pipeline complet, vous pouvez utiliser la commande suivante dans le terminal :

```bash
dagster pipeline execute -f dag.py # pour exécuter le pipeline complet, sans l'interface graphique
```

Les dags de collecte sont programmés (scheduled pour s'éxécuter tous les jours à 12:00) et peuvent être lancés manuellement depuis l'interface de dagster.
Les dags de dépôt sur le datalake sont également programmés pour s'exécuter avec un sensor qui détecte les nouveaux fichiers dans le dossier data/ et l'exécution des dags parents (collecte).

Debug pour dagster : 
 si le navigateur chrome a été fermé par erreur ou a planté pendant le scraping, vous pouvez le tuer pour relancer le scraping ensuite :
```bash
pkill -f "chromedriver"
```
Ensuite, vous pourrez exécuter de nouveau le pipeline avec dagster. 

Pour pouvoir utiliser les alertes par email en cas d'erreur, vous devez configurer un webhook slack.

> Sans dagster :

Pour exécuter l'ancien pipeline de collecte et de sauvegarde, lancez le script suivant depuis la racine du projet :

```Bash
python _old_scripts_all.py
```

Les logs de l'exécution s'afficheront directement dans la console grâce à logging.

Les modules de collecte seront exécutés en parallèle, et les données seront sauvegardées dans le dossier `data/` localement avant d'être transférées vers Azure Data Lake Storage Gen2.

6. Structure du projet

Voici la structure du projet :

```
.
├── .env                   # Fichier de configuration des variables d'environnement 
├── config_datalake.py     # Fichier de configuration pour la connexion au Data Lake
├── data/                  # Dossier pour les données brutes générées localement (temporaire)
├── dag.py                 # Fichier principal de l'orchestrateur Dagster
├── get_insee_contours/    # Module pour la collecte des données INSEE
├── meteo_get/             # Module pour la collecte des données météo
├── scrapmag/              # Module pour le scraping des magasins
├── script_bdd_cat_lrm/    # Module pour la collecte des catégories de produits LRM
├── datalake_save.py       # Module de connexion et de sauvegarde vers Azure Data Lake
├── old_scripts_all.py     # Ancien script d'orchestration manuelle
├── requirements.txt       # Liste des dépendances Python nécessaires au projet
└── readme.md              # Ce fichier

```

## Exemple de problèmes rencontrés et solutions :

### 1 - La collecte de données catégories plante
- les logs indiquent une erreur liée à la connexion à la base de données Azure
- Solution : ajouter l'ip de la machine dans les règles de pare-feu du serveur Azure SQL pour autoriser la connexion

### 2 : Le scraping de magasins plante à cause de Chrome qui se ferme
- les logs indiquent une erreur liée à chromedriver
- Solution : tuer le processus chromedriver pour relancer le scraping ensuite

```bash
pkill -f "chromedriver"
```

### 3 : Les données ne sont pas transférées vers le Data Lake
- les logs indiquent une erreur d'authentification Azure
- Solution : vérifier que vous êtes bien connecté à Azure via `az login` et que les variables d'environnement sont correctement configurées dans le fichier .env

### 4 : L'interface de dagster plante ou ne répond plus
- Solution : ouvrir dagster dans un autre navigateur que Chrome, comme Firefox ou Safari, pour éviter les plantages liés à Chrome. Vous pouvez également vérifier les logs de dagster pour identifier la cause du problème.

### 5 : Les scripts de collecte ne s'exécutent pas à l'heure prévue
- Solution : vérifier que le scheduler de dagster est bien activé et que les horaires sont correctement configurés dans le fichier dag.py. Vous pouvez également vérifier les logs du scheduler pour identifier d'éventuelles erreurs.