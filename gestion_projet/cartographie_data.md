### flux de données pour le projet de gestion de produits en fonction des conditions météorologiques

```mermaid
flowchart TD
    %% Définition des Styles
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:black;
    classDef process fill:#fff9c4,stroke:#fbc02d,stroke-width:2px,color:black;
    classDef storage fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:black;
    classDef output fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:black;

    %% Sources de Données
    subgraph SOURCES ["SOURCES DE DONNÉES"]
        API[("☁️ API OpenWeather<br>(JSON)")]:::source
        PIM[("🏢 PIM Leroy Merlin<br>(Catalogue & Stock)")]:::source
    end

    %% Traitement ETL
    subgraph ETL ["TRAITEMENT BATCH (06h00)"]
        Script(("&nbsp;&nbsp;⚙️ Script Python ETL&nbsp;&nbsp;<br>(Extract - Transform - Load)")):::process
        Rules{{"Règles de Gestion<br>(Seuils Météo + Stock > 0)"}}:::process
    end

    %% Stockage
    subgraph STORAGE ["STOCKAGE (Cloud)"]
        DB[("🗄️ Base PostgreSQL<br>(Modèle en Étoile)")]:::storage
    end

    %% Restitution
    subgraph OUTPUTS ["RESTITUTION / USAGE"]
        API_INT("🔌 API Interne<br>(JSON)"):::output
        CSV_FILE("📄 Export CSV<br>(SFTP)"):::output
        WEB("🌐 Site Web<br>(Homepage)"):::output
        EMAIL("📧 Outil Emailing<br>(Campagnes)"):::output
    end

    %% Liaisons
    API -->|1. Récupération Météo J à J+3| Script
    PIM -->|2. Récupération Produits Actifs| Script
    Script --> Rules
    Rules -->|3. Mapping & Filtrage| Script
    Script -->|4. Stockage Résultats| DB
    DB -->|5a. Lecture| API_INT
    DB -->|5b. Génération| CSV_FILE
    API_INT --> WEB
    CSV_FILE --> EMAIL
```

### Cartographie des données

```mermaid

classDiagram
    %% Définition des Domaines de Données
    namespace DONNEES_EXTERNES_METEO {
        class PREVISION_BRUTE {
            <<Source: API OpenWeather>>
            <<Format: JSON>>
            +Date_Prevision : Date
            +Code_Postal : String
            +Temp_Celsius : Float
            +Vent_Speed_KmH : Int
            +Pluie_MM : Float
            +Condition_Code : Int
            -- METADONNEES --
            #Sensibilité : Publique (Open Data)
            #Rétention : 30 jours (Purge auto)
            #Volumétrie : Moyenne
        }
    }

    namespace DONNEES_INTERNES_LEROY_MERLIN {
        class CATALOGUE_PRODUIT {
            <<Source: PIM / ERP>>
            <<Format: CSV>>
            +ID_Produit_SKU : Int
            +Libelle_Produit : String
            +ID_Categorie : Int
            +Date_Debut_Saison : Date
            +Date_Fin_Saison : Date
            -- METADONNEES --
            #Sensibilité : Stratégique (Confidentiel)
            #Propriétaire : Équipe Offre
        }

        class STOCK_MAGASIN {
            <<Source: Gestion Stock>>
            <<Format: API Interne>>
            +ID_Magasin : Int
            +ID_Produit : Int
            +Quantite_Dispo : Int
            -- METADONNEES --
            #Fréquence MAJ : Temps Réel
        }

        class CONTEXTE_CLIENT {
            <<Source: Front Web / Cookies>>
            <<Format: Session>>
            +IP_Anonymisee : String
            +Code_Postal_User : String
            +ID_Magasin_Prefere : Int
            -- METADONNEES --
            #Sensibilité : RGPD / Personnelle
            #Anonymisation : Oui
        }
    }

    namespace REGLES_METIER {
        class REGLE_MAPPING {
            <<Source: Fichier Config>>
            <<Format: SQL Table>>
            +ID_Regle : Int
            +Seuil_Min : Float
            +Seuil_Max : Float
            +Condition_Meteo_Cible : Enum
            +Categorie_Produit_Cible : Int
        }
    }

    %% Relations sémantiques (Ce qui est lié à quoi)
    PREVISION_BRUTE -- REGLE_MAPPING : "Déclenche"
    CATALOGUE_PRODUIT -- REGLE_MAPPING : "Est ciblé par"
    STOCK_MAGASIN -- CATALOGUE_PRODUIT : "Quantifie"
    CONTEXTE_CLIENT -- PREVISION_BRUTE : "Localise"

```

```mermaid
flowchart TD
    %% Styles
    classDef time fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:black;
    classDef action fill:#fff9c4,stroke:#fbc02d,stroke-width:2px,color:black;
    classDef outcome fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:black;

    Time(("⏰ 06h00 du Matin<br>(Avant ouverture)")):::time --> Step1

    subgraph ALGO ["LE TRAITEMENT (BATCH)"]
        Step1[1. L'Algo se réveille et regarde la météo de la journée]:::action
        Step2[2. Il sélectionne une liste de 'Produits Stars' du jour<br>Ex: Il fait chaud = Ventilateurs, Brumisateurs, Glacières]:::action
        Step3[3. Il vérifie le stock disponible ce matin]:::action
    end

    Step1 --> Step2 --> Step3

    subgraph RESULT ["RÉSULTAT (Figé pour 24h)"]
        Web("🌐 Site Web :<br>Mise en avant de la liste<br> affichée toute la journée"):::outcome
        Mag("🏪 Magasin :<br>Email au magasin 'Mettez en avant ces produits'"):::outcome
    end

    Step3 --> Web
    Step3 --> Mag
```



architecture logique du projet de gestion de produits en fonction des conditions météorologiques

```mermaid
    graph TD
        %% Définition des styles
        classDef source fill:#f9f,stroke:#333,stroke-width:2px;
        classDef storage fill:#ff9,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5;
        classDef process fill:#9cf,stroke:#333,stroke-width:2px;
        classDef serve fill:#9f9,stroke:#333,stroke-width:2px;
        classDef consumer fill:#ddd,stroke:#333,stroke-width:2px;
        
        %% ZONE 1 : SOURCES DE DONNÉES
        subgraph Sources ["1. Sources de Données Externes & Internes"]
            API_Weather(API OpenWeather<br/>JSON/HTTPS):::source
            PIM(PIM Leroy Merlin<br/>Export CSV):::source
        end
    
        %% --- ZONE 2 : ARCHITECTURE CLOUD AZURE ---
        subgraph Azure ["2. Architecture Cloud (Azure)"]
            
            %% Couche Collecte
            subgraph Ingest ["Couche Collecte (Ingestion)"]
                Orchestrator((Scheduler<br/>Cron 06:00))
                Script_Extract[Script Python<br/>Extracteur]:::process
                Raw_Storage[(Azure Blob Storage<br/>Données Brutes)]:::storage
            end
    
            %% Couche Traitement
            subgraph Process ["Couche Traitement (Processing)"]
                Script_Transform[Script Python<br/>Cleaning & Matching<br/>Règles Métier]:::process
                DB_Postgres[(PostgreSQL<br/>Données Structurées)]:::storage
            end
    
            %% Couche Exposition
            subgraph Serve ["Couche Exposition (Serving)"]
                API_Internal[API Interne<br/>Endpoint REST]:::serve
            end
        end
    
        %% --- ZONE 3 : UTILISATEURS ---
        subgraph Users ["3. Consommateurs"]
            Web_LM[Site Web/App<br/>Front-End]:::consumer
            Email_Tool[Outil Marketing<br/>Campagnes Email]:::consumer
        end
    
        %% --- RELATIONS ---
        Orchestrator -->|Déclenche| Script_Extract
        API_Weather -->|GET JSON| Script_Extract
        PIM -->|SFTP Get| Script_Extract
        
        Script_Extract -->|Stocke J+8| Raw_Storage
        Raw_Storage -->|Lit| Script_Transform
        
        Script_Transform -->|Applique Règles & Seuils| Script_Transform
        Script_Transform -->|Insert/Update| DB_Postgres
        
        DB_Postgres -->|Query SQL| API_Internal
        
        API_Internal -->|JSON Response| Web_LM
        DB_Postgres -.->|Export CSV| Email_Tool
 ```

```mermaid
graph TD
    %% Définition des zones (Subgraphs)
    subgraph SOURCES [Sources de Données]
        direction TB
        A(API Data_Meteo)
        C(Scrapping Site Web)
        D(Fichier Villes)
        E[(BDD Produits)]
        F(CSV Météo)
    end

    subgraph PYTHON [Moteur de Traitement]
        Z[Collecte & Transformation Python]
    end

    subgraph DATA [Stockage Central]
        Y[(BDD Cat_Meteo_LRM)]
    end

    subgraph API [Interface & Exposition]
        G("⚙️ API REST")
        X["/meteo_mag"]
        L["/meteo_ville"]
        M["/cat_meteo_mag"]
    end

    %% Connexions
    A & C & D & E & F --> Z
    Z --> Y
    Y --> G
    G --> X & L & M

    %% Styles (Optionnel pour faire joli)
    classDef storage fill:#eee,stroke:#333,stroke-width:2px;
    classDef process fill:#d4edda,stroke:#28a745,stroke-width:2px;
    class Y,E storage;
    class Z,G process;
```



```mermaid
graph LR
    %% SOURCES
    subgraph SOURCES [1. Sources de Données]
        direction TB
        EXT(Météo & Web)
        INT(Systèmes Internes)
    end

    %% COEUR DU SYSTEME
    subgraph DATA_PLATFORM [2. Plateforme Data Backend]
        direction TB
        ORCHestrateur[⏱️ Orchestrateur\n Pilotage des flux]
        LAKE[💾 Data Lake\n Stockage Fichiers]
        ENGINE[⚙️ Moteur de Traitement\n Nettoyage & Matching]
        DB[🗄️ Base de Données\n produits & Météo]
    end

    %% EXPOSITION
    subgraph EXPO [3. Utilisation]
        API(🔌 API de Recommandation)
        WEB(🖥️ Site E-Commerce)
    end

    %% LIENS
    EXT & INT -->|Collecte quotidienne| ORCHestrateur
    ORCHestrateur -->|Stockage| LAKE
    LAKE -->|Transformation| ENGINE
    ENGINE -->|Données enrichies| DB
    DB -->|Lecture rapide| API
    API -->|Appel JSON| WEB

    %% STYLE (Simple et Corporate)
    style SOURCES fill:#f9f9f9,stroke:#666,stroke-width:1px,color:black;
    style DATA_PLATFORM fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:black;
    style EXPO fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px, color:black;

```


```mermaid
graph TD
    %% ZONE 1 : SOURCES DE DONNÉES (ENTRANTS)
    subgraph SOURCES [1. SOURCES DE DONNÉES]
        direction TB
        %% Les 5 sources distinctes
        S1(API Météo OpenWeather)
        S2(PIM Produits Leroy Merlin)
        S3(Site Web Magasins)
        S4(Fichier Référentiel Villes)
        S5(CSV Historique Météo)
    end

    %% ZONE 2 : PLATEFORME DATA (COEUR DU SYSTÈME)
    subgraph PLATFORM [2. PLATEFORME DATA CENTRALE]
        direction TB
        
        %% Étape 1 : Collecte & Stockage
        subgraph INGEST [Collecte & Stockage]
            ORCHESTRATEUR[⏱️ Orchestrateur Dagster]
            LAKE[💾 Data Lake / Stockage Fichiers]
        end

        %% Étape 2 : Traitement
        subgraph PROCESS [Moteur de Traitement]
            ENGINE[⚙️ Script Python ETL & Matching]
            DB[(🗄️ Base de Données Métier)]
        end
    end

    %% ZONE 3 : EXPOSITION (SORTANTS)
    subgraph EXPO [3. UTILISATION & EXPOSITION]
        direction TB
        API(🔌 API REST Recommandation)
        WEB(🖥️ Site E-Commerce / App)
        CRM(📢 CRM Marketing)
    end

    %% --- RELATIONS ---
    
    %% Sources vers Orchestrateur
    S1 & S2 & S3 & S4 & S5 -->|Collecte Planifiée| ORCHESTRATEUR
    
    %% Interne Plateforme
    ORCHESTRATEUR -->|Dépôt Fichiers Bruts| LAKE
    LAKE -->|Lecture & Nettoyage| ENGINE
    ENGINE -->|Données Enrichies| DB

    %% Sorties
    DB -->|Interrogation Temps Réel| API
    DB -.->|Export Batch| CRM
    API -->|Réponse JSON| WEB

    %% --- STYLES ---
    classDef source fill:#f9f9f9,stroke:#666,stroke-width:1px;
    classDef platform fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef expo fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;

    class S1,S2,S3,S4,S5 source;
    class ORCHESTRATEUR,LAKE,ENGINE,DB platform;
    class API,WEB,CRM expo;

```



```mermaid
flowchart TD
    %% --- DÉFINITION DES STYLES (Palette Pastel) ---
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:black;
    classDef process fill:#fff9c4,stroke:#fbc02d,stroke-width:2px,color:black;
    classDef storage fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:black;
    classDef output fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:black;

    %% --- ZONE 1 : SOURCES DE DONNÉES ---
    subgraph SOURCES ["SOURCES DE DONNÉES (Entrants)"]
        direction TB
        S1("☁️ API OpenWeather<br>(Prévisions)"):::source
        S2("🏢 PIM Leroy Merlin<br>(Produits)"):::source
        S3("🌐 Site Web Magasins<br>(Scraping)"):::source
        S4("📄 Fichier Villes<br>(Référentiel)"):::source
        S5("📄 Historique Météo<br>(Archives)"):::source
    end

    %% --- ZONE 2 : TRAITEMENT & INTELLIGENCE ---
    subgraph ETL ["TRAITEMENT BATCH (Orchestré par Dagster)"]
        Script(("&nbsp;&nbsp;⚙️ Script Python ETL&nbsp;&nbsp;<br>(Extract - Transform - Load)")):::process
        Rules{{"Règles de Gestion<br>(Matching Météo + Stock)"}}:::process
    end
    %% saut de ligne entre les zones
    
    
    %% --- ZONE 3 : STOCKAGE ---
    subgraph STORAGE ["STOCKAGE CENTRAL"]
        TD[("🗄️ Base PostgreSQL<br>(Données Nettoyées & Enrichies)")]:::storage
    end

    %% --- ZONE 4 : RESTITUTION ---
    subgraph OUTPUTS ["RESTITUTION / USAGE"]
        API_INT("🔌 API REST Interne<br>(FastAPI)"):::output
        WEB("🌐 Site Web<br>(Recommandations)"):::output
    end

    %% --- LIAISONS (FLUX) ---
    
    %% 1. Collecte
    S1 & S2 & S3 & S4 & S5 -->|Collecte & Normalisation| Script
    
    %% 2. Logique Métier
    Script --> Rules
    Rules -->|Application du Matching| Script
    
    %% 3. Stockage
    Script -->|Insertion Données Propres| TD
    
    %% 4. Exposition
    TD -->|Lecture Temps Réel| API_INT
    
    %% 5. Consommation
    API_INT -->|JSON| WEB
    API_INT -->|JSON| MAGASIN("🏪 Magasins<br>(Recommandations)"):::output
```


```mermaid

flowchart TD
    %% STYLES
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:black;
    classDef process fill:#fff9c4,stroke:#fbc02d,stroke-width:2px,color:black;
    classDef storage fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:black;
    classDef output fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:black;

    %% ZONE 1 : SOURCES
    subgraph SOURCES ["SOURCES DE DONNÉES"]
        direction TB
        S1("☁️ Prévisions OpenWeather<br>(API)"):::source
        S2("🏢 Catégories Produits Leroy Merlin<br>(DB)"):::source
        S3("🌐 Référentiel Magasins<br>(Scraping)"):::source
        S4("📄 Fichier Villes<br>(CSV)"):::source
        S5("📄 Historique Météo<br>(Archives)"):::source
    end

    %% ZONE 2 : LA COLONNE VERTÉBRALE (ETL -> STOCKAGE -> API)
    %% L'astuce est de tout mettre dans un grand groupe pour forcer l'alignement
    subgraph CORE ["PLATEFORME DATA"]
        direction TB
        
        %% ETL
        subgraph ETL_ZONE ["TRAITEMENT"]
            Script(("&nbsp;&nbsp;⚙️ Script Python ETL&nbsp;&nbsp;")):::process
            Rules{{"Règles Métier"}}:::process
        end

        %% STORAGE
        DB[("🗄️ Base PostgreSQL")]:::storage

        %% EXPO
        API_INT("🔌 API REST (FastAPI)"):::output
    end

    %% ZONE 3 : CONSUMERS
    subgraph USAGE ["CONSOMMATEURS"]
        direction TB
        WEB("🌐 Site Web"):::output
        MAGASIN("🏪 Magasins"):::output
    end

    %% --- LIENS ---
    
    %% Sources vers Script
    S1 & S2 & S3 & S4 & S5 --> Script

    %% ETL Loop
    Script <--> Rules

    %% FLUX PRINCIPAL VERTICAL (C'est ici qu'on force la ligne)
    Script --> DB
    DB --> API_INT

    %% EXPORTS FINAUX
    
    %% L'API distribue vers le bas
    API_INT --> WEB
    API_INT --> MAGASIN

```