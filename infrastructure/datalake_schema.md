### Diagramme d'architecture Data Lake Météo (Databricks Standard + Purview + UC)
```mermaid
%% Diagramme d'architecture Data Lake Médaillon Simplifié (Databricks Standard + Purview SEUL)
graph LR
    %% Styles (Police Noire)
    classDef sources fill:#D6EAF8,stroke:#2980B9,stroke-width:2px,color:black;
    classDef databricks fill:#FDEBD0,stroke:#E67E22,stroke-width:2px,color:black;
    classDef storage fill:#D5F5E3,stroke:#27AE60,stroke-width:2px,color:black;
    classDef governance fill:#EBDEF0,stroke:#8E44AD,stroke-width:2px,color:black;
    classDef analysis fill:#EBF5FB,stroke:#3498DB,stroke-width:2px,color:black;

    %% --- Section 1: Sources & Préparation ---
    subgraph "1. Sources & Préparation"
        SOURCES[("fa:fa-cloud-download-alt<br/>Sources<br/>(API Météo,<br/>Fichiers INSEE/Mag.)")]:::sources;
        %% Un seul bloc pour tous les traitements Databricks (Ingestion B, Traitement S/G)
        DBX_NOTEBOOKS[("fa:fa-file-code<br/>Notebooks Databricks<br/>(Ingestion & Transformation B/S/G)")]:::databricks;
        %% Un seul bloc ADLS mentionnant les zones et les ACLs
        ADLS[("fa:fa-database<br/>ADLS Gen2<br/>(Zones Bronze, Silver, Gold)<br/><b>+ ACLs Azure AD</b>")]:::storage;

        SOURCES --> DBX_NOTEBOOKS;
        %% Les notebooks lisent et écrivent dans les différentes zones d'ADLS
        DBX_NOTEBOOKS -- Écrit/Lit dans --> ADLS; 
    end

    %% --- Section 2: Gouvernance & Catalogue ---
    subgraph "2. Gouvernance & Catalogue"
        PURVIEW[("fa:fa-search-location<br/>Microsoft Purview<br/>(Catalogue & Classification)")]:::governance;

        %% Purview scanne ADLS (toutes zones) et le HMS legacy
        ADLS -. Scanné par .-> PURVIEW;
        DBX_NOTEBOOKS -. Métadonnées<br/>(Hive Metastore)<br/>scannées par .-> PURVIEW;
    end

    %% --- Section 3: Consommation & Analyse ---
    subgraph "3. Consommation & Analyse"
         DBX_SQL[("fa:fa-table<br/>Databricks SQL<br/>(Requêtes BI)")]:::analysis;
         DBX_ANA_NB[("fa:fa-chart-line<br/>Notebooks Databricks<br/>(Analyse & ML)")]:::analysis;

         %% Accès direct aux données ADLS (principalement Silver/Gold), contrôlé par les ACLs
         ADLS -- Accès direct<br/>(Contrôlé par ACLs ADLS) --> DBX_SQL;
         ADLS -- Accès direct<br/>(Contrôlé par ACLs ADLS) --> DBX_ANA_NB;
    end
```

### Diagramme d'architecture Data Lake Météo (Databricks Standard + Purview SEUL) - Police Noire
```mermaid
%% Diagramme d'architecture Data Lake Météo (Databricks Standard + Purview SEUL) - Police Noire
graph LR
    %% Définition des styles (avec police noire)
    classDef sources fill:#D6EAF8,stroke:#2980B9,stroke-width:2px,color:black;
    classDef databricks fill:#FDEBD0,stroke:#E67E22,stroke-width:2px,color:black;
    classDef storage fill:#D5F5E3,stroke:#27AE60,stroke-width:2px,color:black;
    classDef governance fill:#EBDEF0,stroke:#8E44AD,stroke-width:2px,color:black;
    classDef analysis fill:#EBF5FB,stroke:#3498DB,stroke-width:2px,color:black;

    %% --- Section 1: Sources & Préparation ---
    subgraph "1. Sources & Préparation"
        SOURCES[("fa:fa-cloud-download-alt<br/>Sources<br/>(API Météo,<br/>Fichiers INSEE/Mag.)")]:::sources;
        DBX_INGEST[("fa:fa-file-code<br/>Notebooks Databricks<br/>(Ingestion/Traitement)")]:::databricks;
        %% Note: La gouvernance repose sur les ACLs définies ici
        ADLS[("fa:fa-database<br/>ADLS Gen2<br/>(/silver/processed,<br/>/silver/reference)<br/><b>+ ACLs Azure AD</b>")]:::storage;

        SOURCES --> DBX_INGEST;
        DBX_INGEST -- Écrit dans --> ADLS;
    end

    %% --- Section 2: Gouvernance & Catalogue ---
    subgraph "2. Gouvernance & Catalogue"
        PURVIEW[("fa:fa-search-location<br/>Microsoft Purview<br/>(Catalogue & Classification)")]:::governance;
        %% Purview scanne ADLS pour découvrir les assets physiques et les ACLs (visibilité)
        ADLS -. Scanné par .-> PURVIEW;
        %% Purview peut aussi scanner le Hive Metastore legacy du workspace Databricks
        %% pour les métadonnées de tables créées par les notebooks d'ingestion
         DBX_INGEST -. Métadonnées<br/>(Hive Metastore)<br/>scannées par .-> PURVIEW;
    end

    %% --- Section 3: Consommation & Analyse ---
    subgraph "3. Consommation & Analyse"
         DBX_SQL[("fa:fa-table<br/>Databricks SQL<br/>(Requêtes)")]:::analysis;
         DBX_ANA_NB[("fa:fa-chart-line<br/>Notebooks Databricks<br/>(Analyse & ML)")]:::analysis;

         %% Accès direct aux données ADLS. L'autorisation est vérifiée par ADLS en fonction des ACLs de l'utilisateur/groupe.
         ADLS -- Accès direct<br/>(Contrôlé par ACLs ADLS) --> DBX_SQL;
         ADLS -- Accès direct<br/>(Contrôlé par ACLs ADLS) --> DBX_ANA_NB;
    end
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

### Schéma de déploiement des scripts de collecte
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