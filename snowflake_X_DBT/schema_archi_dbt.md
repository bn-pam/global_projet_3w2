```mermaid

graph TD
    subgraph "A. Mon Projet dbt (Mes Fichiers)"
        A1(<b>sources.yml</b>)
        A2(<b>dbt_project.yml</b>)
        A3(<b>macros/</b>get_custom_schema.sql)
        A4["<b>models/staging/</b>clean_trips.sql"]
        A5["<b>models/final/</b>dim_trips.sql"]
    end

    subgraph "B. Le Moteur dbt"
        B1{"<b>dbt build</b>"}
    end

    subgraph "C. Mon Data Warehouse (Snowflake)"
        C1["Schéma: <b>RAW</b><br/>(Données brutes externes)"]
        C2["Schéma: <b>STAGING</b><br/>(Créé et géré par dbt)"]
        C3["Schéma: <b>FINAL</b><br/>(Créé et géré par dbt)"]
    end

    %% -- FLUX DE CONFIGURATION --
    A1 -- "Décrit le DWH <br/>(schéma des données brutes raw pour pouvoir les lire)" --> B1
    A2 -- "Définit les noms des schémas cibles<br/>(ex: +schema: STAGING)" --> B1
    A3 -- "Redéfinit COMMENT les schémas sont nommés" --> B1
    
    %% -- FLUX DE DONNÉES --
    A4 -- "Contient le code SQL avec {{ source(...) }}" --> B1
    A5 -- "Contient le code SQL avec {{ ref(...) }}" --> B1

    B1 -- "Lit les données depuis" --> C1
    B1 -- "Crée la vue <b>stg_trips</b> dans" --> C2

    C2 -- "<b>stg_trips</b> est lu via..." ---> A5
    A5 -- "Lien logique via <b>ref()</b>" --> A4
    
    B1 -- "Crée la table <b>fct_trips</b> dans" --> C3

    %% -- STYLES AVEC TEXTE NOIR EXPLICITE --
    style A1 fill:#FFFACD,stroke:#333,stroke-width:2px,color:#000
    style A2 fill:#FFFACD,stroke:#333,stroke-width:2px,color:#000
    style A3 fill:#FFFACD,stroke:#333,stroke-width:2px,color:#000
    style A4 fill:#D8BFD8,stroke:#333,stroke-width:2px,color:#000
    style A5 fill:#D8BFD8,stroke:#333,stroke-width:2px,color:#000
    
    style C1 fill:#FFDAB9,stroke:#333,stroke-width:2px,color:#000
    style C2 fill:#ADD8E6,stroke:#333,stroke-width:2px,color:#000
    style C3 fill:#90EE90,stroke:#333,stroke-width:2px,color:#000

```