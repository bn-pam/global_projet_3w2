# Autoloader et Ingestion de Fichiers Multiples avec DLT

================================
### 📚 Contexte
> - Dans le cadre de notre projet de Data Engineering avec Databricks, 
> - Nous avons mis en place un pipeline d'ingestion de données utilisant 
> **Delta Live Tables (DLT)** et **Auto Loader**. 
> - Objectif :  d'ingérer des fichiers CSV stockés dans un conteneur Azure Data Lake Storage Gen2, 
> où les fichiers sont organisés dans des sous-dossiers par année. 
> - Il s'agit ici de traiter la couche Bronze de notre architecture médaillon, en ingérant les fichiers csv des sous dossiers (année) de la landingzone dans une table bronze de manière incrémentale.

-----

1.  **Le chemin d'entrée (`csv_input_path`) :** Il pointe vers la racine du conteneur (`landingzone/`).
2.  **L'outil utilisé (`spark.readStream.format("cloudFiles")`) :** C'est **Auto Loader**, un outil de Databricks conçu spécifiquement pour ce scénario.

-----

## 🧭 Comment le Pipeline Gère les Multiples Fichiers et les Sous-Dossiers

### 1\. Le Chemin Racine et la Récursivité

Lorsque vous définissez le chemin d'entrée comme suit :

```python
csv_input_path = f"abfss://{CONTAINER_NAME}@{STORAGE_ACCOUNT_NAME}.dfs.core.windows.net/"
```

... et que votre structure ressemble à ceci :

```
landingzone/
├── 2025/
│   ├── analyse_a_2025.csv
│   └── analyse_b_2025.csv
├── 2024/
│   └── analyse_c_2024.csv
└── ...
```

Spark (et Auto Loader) va traiter le dossier racine de manière **récursive** par défaut, ce qui signifie qu'il parcourt automatiquement les sous-dossiers (`2025`, `2024`, etc.) pour trouver tous les fichiers qui correspondent au format spécifié (ici, le format `csv`, qui est correct puisque nous renommons nos `.txt` en `.csv`).

### 2\. Auto Loader (`cloudFiles`) : Le Secret

L'option la plus importante est l'utilisation de **Auto Loader** (`cloudFiles`).

| Fonctionnalité | Rôle dans ce scénario |
| :--- | :--- |
| **`readStream`** | Indique que le pipeline est prêt à traiter les données en continu ou par déclenchement. |
| **`cloudFiles`** | C'est l'implémentation de Auto Loader. Il gère l'**état** des fichiers déjà traités. |
| **`cloudFiles.schemaLocation`** | C'est le catalogue d'Auto Loader. Il stocke les métadonnées (nom du fichier, taille, date) de **chaque fichier traité**. |

**Mécanisme de fonctionnement :**

1.  Au premier lancement, Auto Loader scanne la racine (`landingzone/`) et trouve tous les fichiers (ceux de 2021 à 2025).
2.  Il enregistre la liste de ces fichiers dans le `schemaLocation`.
3.  Il ingère tous ces fichiers dans la table **Bronze**.
4.  Lors des exécutions suivantes (chaque jour, par exemple), il ne re-scanne la `landingzone/` et n'ingère **QUE** les fichiers qui n'existent pas dans son catalogue (les nouveaux fichiers du mois ou de l'année en cours).

> C'est le `schemaLocation` qui permet à Auto Loader de "se souvenir" qu'il a déjà traité `landingzone/2025/analyse_a_2025.csv`. Il n'a pas besoin de connaître les noms à l'avance, mais il les découvre et les catalogue.

-----

## ☁️ Le Fonctionnement d'Auto Loader en détails

**Auto Loader** est une fonctionnalité spécifique développée par Databricks pour gérer l'ingestion de données non structurées ou semi-structurées stockées dans un lac de données (comme ADLS Gen2).

Il offre trois caractéristiques principales :

  * **Incrémentalité :** Il ne traite que les **nouveaux fichiers** depuis la dernière exécution, même si le pipeline est lancé en mode "Déclenché" (Triggered). Cela évite de re-traiter des téraoctets de données à chaque fois.
  * **Découverte de Fichiers (Récursivité) :** L'outil peut lire tous les fichiers à partir du chemin racine que vous lui fournissez, y compris ceux situés dans une arborescence de sous-dossiers (comme vos dossiers `2025/`, `2024/`, etc.).
  * **Suivi de l'État (`schemaLocation`) :** C'est le cœur du système. Auto Loader utilise un emplacement de stockage de métadonnées (`cloudFiles.schemaLocation`) pour enregistrer l'état de chaque fichier déjà traité. Cela lui permet de savoir quoi ignorer lors de l'exécution suivante.

Dans votre script DLT, l'invocation de cette fonctionnalité se fait par :

```python
.format("cloudFiles") 
```

C'est cet outil qui vous permet d'utiliser simplement le chemin racine (`landingzone/`) sans avoir à coder une boucle explicite pour trouver les fichiers dans chaque sous-dossier annuel.