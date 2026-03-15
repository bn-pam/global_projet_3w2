## Data Lake - Schémas d'architecture et de gouvernance

### V1 (version actuelle) du catalogue et de la gouvernance (Purview + Azure Monitor) - avec sécurité via Azure Key Vault et AAD

```mermaid
graph LR
    %% Styles
    classDef source fill:#f9f9f9,stroke:#333,stroke-width:2px,color:#333;
    classDef orchestration fill:#fff4dd,stroke:#d4a017,stroke-width:2px,color:#333;
    classDef storage fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#333;
    classDef governance fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#333;
    classDef security fill:#fff1f1,stroke:#e91e63,stroke-width:2px,color:#333;

    %% Sources de données
    subgraph "Sources de Données"
        S1(API OpenWeather):::source
        S2(Scraping Site Leroy Merlin):::source
        S3(CSV Référentiel INSEE):::source
        S4(BDD SQL Produits):::source
        S5(Fichier Parquet Historique):::source
        S6(CSV Référentiel Conditions Météo):::source
    end

    %% Ingestion & Sécurité (C19/C21)
    subgraph "Ingestion & Sécurité"
        B[Scripts Python / Dagster]:::orchestration
        KV[[🔑 Azure Key Vault]]:::security
        D[Azure Active Directory]:::governance
    end

    %% Stockage (Architecture C18)
    subgraph "Azure Data Lake Storage Gen2"
        E1[(Zone Bronze : data/)]:::storage
    end

    %% Gouvernance & Audit (C20/C21)
    subgraph "Surveillance"
        F[Microsoft Purview]:::governance
        G[Azure Monitor / Logs]:::governance
    end

    %% Flux
    S1 & S2 & S3 & S4 & S5 & S6 --> B
    B -- "1. Récupère Secret" --> KV
    B -- "2. Authentification" --> D
    B -- "3. Upload via SAS/Secret" --> E1
    E1 -. "Catalogage" .-> F
    E1 -. "Monitoring" .-> G
```

### V2 à terme pour le catalogage des données et la gouvernance (Purview + Azure Monitor)

```mermaid
graph LR
    %% Styles
    classDef source fill:#f9f9f9,stroke:#333,stroke-width:2px,color:#333;
    classDef orchestration fill:#fff4dd,stroke:#d4a017,stroke-width:2px,color:#333;
    classDef storage fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#333;
    classDef governance fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#333;
    classDef security fill:#fff1f1,stroke:#e91e63,stroke-width:2px,color:#333;

    %% Sources de données
    subgraph "Sources de Données"
        S1(API OpenWeather):::source
        S2(Scraping Site Leroy Merlin):::source
        S3(CSV Référentiel INSEE):::source
        S4(BDD SQL Produits):::source
        S5(Fichier Parquet Historique Météo):::source
        S6(CSV Référentiel Conditions Météo):::source
    end

    %% Ingestion & Sécurité
    subgraph "Ingestion & Sécurité"
        B[Scripts Python / Dagster]:::orchestration
        KV[[🔑 Azure Key Vault]]:::security
        D[Azure Active Directory]:::governance
    end

    %% Stockage (Architecture)
    subgraph "Azure Data Lake Storage Gen2"
        E1[(Zone Bronze : Raw)]:::storage
        E2[(Zone Silver : Cleaned)]:::storage
        E3[(Zone Gold : Ready for BI)]:::storage
    end

    %% Gouvernance
    subgraph "Gouvernance & Audit"
        F[Microsoft Purview]:::governance
        G[Azure Monitor / Logs]:::governance
    end

    %% Flux
    S1 & S2 & S3 & S4 & S5 & S6 --> B
    B -- "1. Récupère Secret" --> KV
    B -- "2. Authentification" --> D
    B -- Ingestion --> E1
    E1 -- Transformation --> E2
    E2 -- Agrégation/Enrichissement --> E3
    E3 -- Catalogage --> F
    E3 -- Monitoring --> G

```

### Schéma de déploiement de l'infrastructure Data Lake simplifié 
```mermaid
%% Diagramme d'architecture Data Lake Simplifié (Collecte Locale + ADLS Raw + Purview)
graph LR
    %% Styles (Police Noire)
    classDef localpc fill:#EBF5FB,stroke:#3498DB,stroke-width:2px,color:black;
    classDef storage fill:#D5F5E3,stroke:#27AE60,stroke-width:2px,color:black;
    classDef governance fill:#EBDEF0,stroke:#8E44AD,stroke-width:2px,color:black;

    %% --- Section 1: Collecte Locale & Stockage Brut ---
    subgraph "1. Collecte Locale & Ingestion Brut"
        PC[("fa:fa-laptop<br/>Mon PC Local")]:::localpc;
        SCRIPTS[("fa:fa-file-code<br/>Scripts Python Locaux<br/>(Météo, INSEE, Cat., Mag.)")]:::localpc;
        ADLS[("fa:fa-database<br/>Azure Data Lake Storage Gen2<br/>(Répertoire: /data/{source_nom}/)")]:::storage;

        PC --> SCRIPTS;
        %% Les scripts s'authentifient via des identifiants (clé de compte/Service Principal)
        %% Ou potentiellement via Azure CLI login si vous exécutez localement
        SCRIPTS -- Upload via<br/>SDK Python<br/>(Accès contrôlé par RBAC) --> ADLS;
    end

    %% --- Section 2: Gouvernance & Catalogue ---
    subgraph "2. Gouvernance & Catalogue"
        PURVIEW[("fa:fa-search-location<br/>Microsoft Purview<br/>(Catalogue & Classification)")]:::governance;

        %% Purview scanne directement la zone brute d'ADLS
        ADLS -. Scanné par .-> PURVIEW;
    end

    %% --- Section 3: Futurs Traitements & Consommation (Hors scope Actuel) ---
    subgraph "3. Traitement & Consommation Futures"
        FUTURE_DB["fa:fa-database<br/>Base de Données Relationnelle<br/>(Future ingestion)"]:::storage;
        FUTURE_ANALYTICS["fa:fa-chart-line<br/>Outils d'Analyse / BI<br/>(Futur)"]:::analysis;

        ADLS -- (Les données sont brutes,<br/>prêtes pour traitement) --> FUTURE_DB;
        ADLS -- (Les données sont brutes,<br/>prêtes pour analyse) --> FUTURE_ANALYTICS;
    end
```

### Schéma de déploiement simplifié des scripts de collecte & gouvernance (Purview) - avec sécurité via Azure Active Directory et RBAC
```mermaid

graph LR
    %% Styles plus simples
    classDef localpc fill:#EBF5FB,stroke:#3498DB,stroke-width:2px,color:black;;
    classDef script fill:#FDEBD0,stroke:#E67E22,stroke-width:2px,color:black;;
    classDef storage fill:#D5F5E3,stroke:#27AE60,stroke-width:2px,color:black;;
    classDef auth fill:#EBDEF0,stroke:#8E44AD,stroke-width:2px,color:black;;
    classDef governance fill:#D6EAF8,stroke:#2980B9,stroke-width:2px,color:black;;

    %% Nœuds du diagramme
    A[Mon PC Local]:::localpc;
    B[Scripts Python Locaux]:::script;
    C[Fichiers Temporaires Locaux format csv]:::localpc;
    D[Azure Active Directory]:::auth;
    E[Azure Data Lake Storage Gen2]:::storage;
    F[Microsoft Purview]:::governance;

    %% Flux de données
    A --> B;
    B --> C;
    C --> B; 
    
    %% Les scripts lisent et écrivent les fichiers temporaires

    %% Flux d'upload vers le cloud
    B -- Authentification via --> D;
    B -- Upload vers --> E;

    %% Gouvernance
    E -- Scanné par --> F;

    %% Relations générales (sans flèches)
    subgraph "Processus Principal"
        A -- Utilise --> B;
        B -- Stocke temporairement --> C;
    end

    subgraph "Sécurité"
        D -- Gère Accès à --> E;
    end
```