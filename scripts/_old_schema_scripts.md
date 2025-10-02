theme: default
    title: Orchestration des Scripts Python pour la Récupération de Données
    description: Diagramme de flux pour l'orchestration des scripts Python de récupération de données météorologiques, INSEE, scraping de magasins et BDD Azure.

```mermaid
    
graph TD
    A[Script d'Orchestration Principal] --> B{Lancement des Tâches en Parallèle};

    B --> C1[Thread 1: Exécuter Script Météo];
    B --> C2[Thread 2: Exécuter Script INSEE];
    B --> C3[Thread 3: Exécuter Script Scraping Magasins];
    B --> C4[Thread 4: Exécuter Script BDD Azure Future];

    C1 --> D1[Récupération Données Météo];
    C2 --> D2[Récupération Fichier INSEE];
    C3 --> D3[Scraping Adresses Magasins];
    C4 --> D4[Récupération Données BDD Azure];

    D1 --> E[Traitement / Sauvegarde Données Météo];
    D2 --> F[Traitement / Sauvegarde Données INSEE];
    D3 --> G[Traitement / Sauvegarde Données Magasins];
    D4 --> H[Traitement / Sauvegarde Données BDD Azure];

    E & F & G & H --> I[Toutes les Tâches Terminées];
    I --> J[Fin du Script d'Orchestration];

    subgraph "Gestion des Threads Python"
        B; C1; C2; C3; C4
    end

    subgraph "Logique des Scripts Individuels"
        D1; D2; D3; D4; E; F; G; H
    end
    
```
```mermaid
graph TD
    A[Démarrer Orchestration] --> B(Récupération Météo);
    A --> C(Récupération INSEE);
    A --> D(Récupération Scraping Magasins);
    A --> E(Récupération BDD Azure);

    B --> F{Toutes les Récupérations Terminées?};
    C --> F;
    D --> F;
    E --> F;

    F --> G[Ingestion Toutes Sources en BDD Relationnelle];
    G --> H[Fin du Workflow];

```

orchestration cible avec astro Airflow
```mermaid

graph TD
    subgraph "Collecte Parallèle (Airflow Tasks)"
        A[Script Météo] --> A_DL(Écrire sur Data Lake: meteo.json);
        B[Script INSEE] --> B_DL(Écrire sur Data Lake: insee.csv);
        C[Script Scraping] --> C_DL(Écrire sur Data Lake: magasins.json);
        D[Script BDD Azure] --> D_DL(Écrire sur Data Lake: bdd_azure.parquet);
    end

    A_DL & B_DL & C_DL & D_DL --> E{Toutes les écritures terminées?};

    subgraph "Ingestion Finale (Airflow Task)"
        E --> F[Script d'Ingestion - Lire Data Lake];
        F --> G[Transformer & Nettoyer];
        G --> H[Charger dans BDD Relationnelle];
    end

    H --> I[Fin du Workflow];
```
```mermaid
graph TD
    subgraph "Orchestrateur (_old_scripts_all.py)"
        A[Lancement du script] --> B[Script Météo];
        B --> C[Écrire sur Data Lake: meteo.json];
        C --> D[Script INSEE];
        D --> E[Écrire sur Data Lake: insee.csv];
        E --> F[Script Scraping];
        F --> G[Écrire sur Data Lake: magasins.json];
        G --> H[Script BDD Azure];
        H --> I[Écrire sur Data Lake: bdd_azure.parquet];
    end

    I --> J[Fin du script];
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
      T1(Schedule: 12:30 Daily):::trigger -.-> A1
      T1 -.-> C1
      T1 -.-> D1
      T1 -.-> A2
    end

    %% Styling
    classDef local fill:#FFF8E1,stroke:#F57F17,stroke-width:2px;
    classDef datalake fill:#E0F2F1,stroke:#00695C,stroke-width:2px;
    classDef trigger fill:#FCE4EC,stroke:#880E4F,stroke-width:2px;
```