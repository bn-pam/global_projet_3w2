### DWH_LM_factory - Data Warehouse Médaillon avec Databricks et Azure Data Lake Storage Gen2


### Schéma de flux de données et d'authentification pour le DWH Médaillon

#### version avec databricks pour le traitement et azure datalake gen2 médaillon (1 conteneur par couche médaillon)
```mermaid
graph TD
    subgraph "Gestion des Secrets"
        DSS[["Databricks Secret Scope"]]
    end

    subgraph "Sources Externes"
        SourceDL[("Data Lake Source\n(Fichiers RAW)")]
    end

    subgraph "Traitement Databricks"
        NB_L["Notebook Landing"]
        NB_B["Notebook Bronze"]
        NB_S["Notebook Silver"]
        NB_G["Notebook Gold"]
    end
    
    subgraph "Data Lake Cible (Conteneurs Séparés)"
        CONT_L[("Conteneur: landing")]
        CONT_B[("Conteneur: bronze")]
        CONT_S[("Conteneur: silver")]
        CONT_G[("Conteneur: gold")]
    end

    subgraph "Analyse & BI"
        SYN_WS("Synapse Workspace")
        PBI("Power BI")
    end

    %% Flux des Secrets
    DSS -.->|Auth| NB_L & NB_B & NB_S & NB_G

    %% Flux de Données entre Notebooks et Conteneurs
    SourceDL -->|Lecture| NB_L
    NB_L -->|Écriture| CONT_L
    
    CONT_L -->|Lecture| NB_B
    NB_B -->|Écriture| CONT_B
    
    CONT_B -->|Lecture| NB_S
    NB_S -->|Écriture| CONT_S
    
    CONT_S -->|Lecture| NB_G
    NB_G -->|Écriture| CONT_G

    %% Sortie vers BI
    CONT_G -->|Interrogé par| SYN_WS
    SYN_WS --> PBI

    style CONT_L fill:#ffffff,stroke:#333,color:black
    style CONT_B fill:#bf8970,stroke:#333,color:black
    style CONT_S fill:#C0C0C0,stroke:#333,color:black
    style CONT_G fill:#FFFF00,stroke:#333,color:black
```

### schéma de flux de données - 
### DWH Médaillon avec Databricks et Azure Data Lake Storage Gen2 - intégrant les noms des notebooks

```mermaid
flowchart TD
    subgraph SEC["Sécurité"]
        DSS["Databricks Secret Scope"]
    end

    subgraph SRC["Sources Externes (Fichiers Bruts)"]
        CSV_V["Ventes.csv"]
        CSV_M["Météo.csv"]
        CSV_P["Produits.csv"]
        CSV_R["Regles.csv"]
        CSV_M2["Magasins.csv"]
    end

    subgraph AZ["Azure Data Lake Storage (ADLS Gen2)"]
        direction TB
        L[("Landing (Format: PARQUET)")]
        B[("Bronze (Format: DELTA)")]
        S[("Silver (Format: DELTA)")]
        G[("Gold (Format: DELTA)")]
    end

    subgraph DBX["Traitement Databricks (PySpark)"]
        direction TB
        NB0["00_ingestion_source_to_LZ_ALL"]
        
        subgraph B_Procs["Passage au Delta (Typage & Nettoyage)"]
            NB1A["01A_COND"]
            NB1B["01B_MAG"]
            NB1C["01C_PDT"]
            NB1D["01D_RC"]
            NB1E["01E_VENTES"]
        end

        subgraph S_Procs["Modélisation (Schéma en Étoile)"]
            NB2A["02A_DIMS"]
            NB2B["02B_FACTS"]
        end

        NB3A["03A_silver_to_gold (OBT)"]
        NB3B["03B_gold_views"]
    end

    %% Flux de données
    CSV_V & CSV_M & CSV_P & CSV_R & CSV_M2 --> NB0
    NB0 -- "Copie en parquet" --> L
    
    L -- "Lecture CSV" --> B_Procs
    B_Procs -- "Écriture DELTA" --> B
    
    B --> S_Procs
    S_Procs -- "Écriture DELTA" --> S
    
    S --> NB3A
    NB3A -- "Écriture DELTA" --> G
    G --> NB3B
    
    %% Sortie BI
    NB3B --> PBI["Power BI"]

    %% Sécurité
    DSS -.-> DBX

    %% Styles
    style L fill:#ffffff,stroke:#333,color:black
    style B fill:#cd7f32,stroke:#333,color:black
    style S fill:#C0C0C0,stroke:#333,color:black
    style G fill:#ffd700,stroke:#333,color:black

```

### MLD - modèle logique des données (Data Lake Storage - Médaillon)
```mermaid
erDiagram
    FACT_VENTES ||--o{ DIM_MAGASINS : "se déroule dans"
    FACT_VENTES ||--o{ DIM_PRODUITS : "concerne"
    FACT_VENTES ||--o{ DIM_TEMPS : "est réalisée à"
    FACT_VENTES ||--o{ DIM_CONDITIONS_METEO : "subit"
    DIM_PRODUITS }o--|| DIM_REGLES_COMMERCIALES : "est soumis à"

    FACT_VENTES {
        date date_vente
        string zone_meteo
        int quantite_vendue
        float temperature_reelle
    }
    
    DIM_MAGASINS {
        string nom_magasin
        string ville
        string code_postal
        float latitude
        float longitude
    }

    DIM_TEMPS {
        date date_jour
        int annee
        string mois_nom
        string saison
        string est_weekend
    }

    DIM_PRODUITS {
        string nom_produit
        string categorie
        string univers
        string type_condition_cible
    }

    DIM_CONDITIONS_METEO {
        string type_condition
        float seuil_min
        float seuil_max
    }

    DIM_REGLES_COMMERCIALES {
        string nom_evenement
        float multiplicateur_ventes
    }
```


### MPD - modèle physique des données (Data Lake Storage - Médaillon)
```mermaid
erDiagram
    FACT_VENTES ||--o{ DIM_MAGASINS : "id_magasin"
    FACT_VENTES ||--o{ DIM_TEMPS : "id_temps"
    FACT_VENTES ||--o{ DIM_CATEGORIES : "id_produit"
    FACT_VENTES ||--o{ DIM_CONDITIONS_METEO : "id_condition"
    DIM_CATEGORIES }o--|| DIM_REGLES_COMMERCIALES : "via type_condition"
    FACT_VENTES {
        int date_vente PK
        int id_produit FK
        int id_magasin FK
        int quantite_vendue
        int temperature
        string zone_meteo
        int id_temps FK
        string source_metadata
        date date_ingestion_bronze
        date date_update_bronze
        date date_ingestion_silver
        date date_update_silver
    }
    
    DIM_MAGASINS {
        int id_magasin PK
        string adresse
        string code_postal
        string ville
        string telephone
        string url
        string source_metadata
        date date_ingestion_bronze
        date date_update_bronze
        date date_ingestion_silver
        date date_update_silver
    }

    DIM_TEMPS {
        int id_temps PK
        date date_jour
        int annee
        int mois_num
        string mois_nom
        int trimestre
        int semaine
        string jour_nom
        int jour_semaine_num
        string est_weekend
        string saison
        date date_ingestion_silver
        date date_update_silver
    }

    DIM_CATEGORIES {
        int id_produit PK
        string univers
        string categorie
        string sous_categorie
        string url_sous_categorie
        string type_condition
        int id_univers
        int id_categorie
        int id_sous_categorie
        string source_metadata
        date date_ingestion_bronze
        date date_update_bronze
        date date_ingestion_silver
        date date_update_silver
        
    }

    DIM_REGLES_COMMERCIALES {
        int id_regle PK
        string evenement
        int mutliplicateur
        string source_metadata
        date date_ingestion_bronze
        date date_update_bronze
        date date_ingestion_silver
        date date_update_silver
    }
    
    DIM_CONDITIONS_METEO {
        int id_condition PK
        string type_condition
        string champ_meteo
        string seuil_min
        string seuil_max
        string unite
        string source_metadata
        date date_ingestion_bronze
        date date_update_bronze
        date date_ingestion_silver
        date date_update_silver
    }
```

### schéma infrastructure terraform
```mermaid
graph TD
    %% Définition du Resource Group principal
    RG[Resource Group: azurerm_resource_group.rg]
    
    %% Ressources principales
    KV[Key Vault: azurerm_key_vault.kv]
    SA[Storage Account: azurerm_storage_account.datalake]
    DBR[Databricks Workspace: azurerm_databricks_workspace.dbr]
    
    %% Sous-ressources (Les 4 conteneurs du Data Lake)
    subgraph DL_Containers [Data Lake Gen2 Filesystems]
        C1[Conteneur 1 : landingzone]
        C2[Conteneur 2 : bronze]
        C3[Conteneur 3 : silver]
        C4[Conteneur 4 : gold]
    end

    %% Relations de dépendance
    RG --> KV
    RG --> SA
    RG --> DBR
    
    %% Relation spécifique au Data Lake
    SA --> C1
    SA --> C2
    SA --> C3
    SA --> C4

    %% Stylisation
    style RG fill:#0072C6,stroke:#fff,color:#fff
    style KV fill:#0072C6,stroke:#fff,color:#fff
    style SA fill:#0072C6,stroke:#fff,color:#fff
    style DBR fill:#0072C6,stroke:#fff,color:#fff
    
    %% Style pour les conteneurs (Vert clair, texte noir)
    style C1 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style C2 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style C3 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style C4 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style DL_Containers fill:#f5f5f5,stroke:#333,stroke-dasharray: 5 5
```



### créer les ressources nécessaires pour le projet DWH_LM_factory grâce au dossier creation_dwh_2

Ce dossier contient les scripts et instructions pour créer les ressources nécessaires à la mise en place du projet DWH_LM_factory. Suivez les étapes ci-dessous pour configurer votre environnement de travail.
#### Étapes pour créer les ressources
1. installer terraform si ce n'est pas déjà fait.
2. Configurer vos identifiants cloud (AWS, Azure, GCP) selon le fournisseur que vous utilisez.
3. Cloner le dépôt Git contenant le dossier `creation_dwh_2`.
4. Naviguer vers le dossier `creation_dwh_2` dans votre terminal.
5. Exécuter la commande `terraform init` pour initialiser le projet Terraform.
6. Exécuter la commande `terraform plan` pour prévisualiser les ressources qui seront créées.
7. Exécuter la commande `terraform apply` pour créer les ressources. Confirmez l'opération lorsque vous y êtes invité.
8. Une fois les ressources créées, vérifiez dans votre navigateur que toutes les ressources sont bien présentes sur le portail azure

#### configuration de databricks pour accéder aux secrets stockés dans keyvault
1. Accéder à l'environnement de travail configuré par Terraform (databricks workspace)
2. Configurer le secret scope pour donner à databricks l'accès au keyvault (et y voir les secrets):
- Créer un secret scope nommé `exemple_databricks_scope`, en accédant à l'url suivante dans votre navigateur : `https://<votre-databricks-workspace>#secrets/createScope`
- Ajouter les informations suivantes dans le secret scope :
  - `DNS Name`: adresse du coffre keyvault où est stocké le secret pour databricks. (ex : https://monkv.vault.azure.net/)
  - `Resource ID`: resource id du coffre keyvault où sont stockés les secrets (ex : /subscriptions/xxxx/resourceGroups/rg-xxxx/providers/Microsoft.KeyVault/vaults/monkv)
  - `Manage Principal`: Creator, donne accès au créateur du scope.

#### utilité du secret scope
- crée une stratégie d'accès entre databricks et keyvault "AzureDatabricks"
- donne les permissions "Get" et "List" sur les secrets du keyvault à databricks via cette stratégie d'accès.

#### tester l'accès aux secrets depuis un notebook databricks 

```python
# Lister les scopes disponibles
print(dbutils.secrets.listScopes())

# Lister les secrets à l'intérieur du scope "exemple_databricks_scope"
print(dbutils.secrets.list("exemple_databricks_scope"))
```

#### compte databricks community, dans le cas de limitations de ressources azure : 
- créer un compte databricks communautaire (community edition) sur https://databricks.com/try-databricks
- l'uitlisation de keyvault n'est pas possible dans cette version gratuite, il faudra donc :
- utiliser le secret scope databricks pour stocker les tokens SAS d'accès au data lake source et cible (créer les secrets "datalake-source" et "datalake-cible" dans le secret scope databricks)
- les notebook fournis sont déjà configurés pour lire les tokens dans un secret scope databricks nommé "exemple_databricks_scope", si vous utilisez un autre nom de scope, il faudra adapter les notebooks en conséquence.

#### configurer le médaillon dans databricks
- créer un dossier notebooks ETL medaillon dans le workspace databricks (Workspace/Users/votre_email/notebooks_dwh_lm_factory)
- importer les notebooks situés dans le dossier `notebooks_dwh_lm_factory` dans votre workspace databricks à l'emplacement créé précédemment.
- adapter la configuration du cluster databricks avec les informations de votre environnement (cluster_conf.json)
- créer un cluster databricks avec les configurations données dans cluster_conf.json
- adapter la configuration du yaml `orchestration_pipeline_dbs.yaml` avec les informations de votre environnement (notebook_path remplacer tous les débuts de chemin par Workspace/Users/votre_email/)
- créer un job databricks pour automatiser l'exécution des notebooks avec la config orchestration_pipeline_dbs.yaml

### données sources
- creation_dwh2/data_sources contient les fichiers CSV sources de dimensions du projet DWH_LM_factory, ils contiennent les données de météo, les données de produits, les données de magasins et les règles commerciales appliquées pour la génération des données de ventes.
- moke_data/script_gen_ventes_3.py permet d'obtenir les données de faits sources du projet DWH_LM_factory, il génère un fichier CSV de données de ventes simulées en fonction de la météo, pour 308 produits et 144 magasins sur une période d'un an (2023).