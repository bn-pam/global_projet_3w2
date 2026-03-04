```mermaid
graph TD
    A(API Data_Meteo) --> Z[Collecte, Traitement python]
    C(Scrapping Site web Magasin) --> Z
    D(Fichier plat Villes) --> Z
    E[(BDD SQL Cat_Produits)] --> Z
    F(csv Conditions_Météo) --> Z 
    H(Parquet historiques météo) --> Z

    Z --> B[Chargement en Base de données] 
    B --> Y[(BDD Cat_Meteo_LRM)]

    Y --> G("⚙️API REST") 

    G --> X["/endpoint/meteomagasin"]
    G --> L["/endpoint/meteoville"]
    G --> M["/endpoint/catmeteomag"]

    %% Optional: Styling nodes for clarity
    classDef source fill:#0e8000,stroke:#333,stroke-width:2px;
    classDef process fill:#ccf,stroke:#333,stroke-width:2px;
    classDef database fill:#315ef8,stroke:#333,stroke-width:2px;
    classDef api fill:#d09e01,stroke:#333,stroke-width:2px;
    classDef endpoint fill:#d0c001,stroke:#333,stroke-width:2px;
    %% Définition de la classe pour forcer le texte en noir
    classDef texteNoir color:black;

    %% Application de la classe à tous les noeuds (A, B, C, ...)
    class A,B,C,D,E,F,G,X,L,M,Y,Z,H texteNoir
    class A,C,D,E,F,H source;
    class Z,B process;
    class Y,E database; 
    class G api;
    class X,L,M endpoint; 

```
```mermaid
graph TD
    subgraph Sources ["Sources de données"]
        A(API OpenWeather) 
        C(Scraping Magasin Selenium)
        D(CSV INSEE)
        E[(BDD SQL Cat Produits)]
        H(Parquet Historiques météo)
    end

    subgraph Pipeline ["Orchestration Dagster"]
        Z[Collecte scripts Python / Pandas]
        B[Nettoyage & Agrégation]
    end

    subgraph Stockage ["Double Destination"]
        subgraph DataLake ["Azure Data Lake Storage"]
            Y{{Fichiers CSV & Parquet}}
        end
        subgraph Database ["Azure SQL Server"]
            Y2[(Azure SQL Database 
            &
            Tables relationnelles)] 
        end
    end

    subgraph Exposition ["API FastAPI (C12)"]
        G{⚙️ Router} 
        G1["/mag-catproduit/ : 
        Recommandations produit Magasin"]
        G2["/ville-catproduit/ : 
        Recommandations produit par ville"]
    end

    A & C & D & E & H --> Z
    Z --> B
    B -- Historisation --> Y
    B -- Ingestion --> Y2
    Y2 --> G
    G --> G1 & G2

  
     %% Optional: Styling nodes for clarity
    classDef source fill:#0e8000,stroke:#333,stroke-width:2px;
    classDef process fill:#ccf,stroke:#333,stroke-width:2px;
    classDef database fill:#315ef8,stroke:#333,stroke-width:2px;
    classDef api fill:#d09e01,stroke:#333,stroke-width:2px;
    classDef endpoint fill:#d0c001,stroke:#333,stroke-width:2px;
    classDef routes fill:#d0c001,stroke:#333,stroke-width:2px;
    %% Définition de la classe pour forcer le texte en noir
    classDef texteNoir color:black;

    %% Application de la classe à tous les noeuds (A, B, C, ...)
    class A,B,C,D,E,F,G,X,L,M,Y2,Z,H texteNoir;
    class A,C,D,E,F,H source;
    class Z,B process;
    class Y2,E database; 
    class G api;
    class X,L,M endpoint; 
    class G1,G2 routes;
    class G1,G2 texteNoir; 
```


```mermaid

graph TD
    subgraph Sources
        A(API Data_Meteo)
        C(Scrapping Site web Magasin)
        D(Fichier plat Villes)
        E[(BDD SQL Cat_Produits)]
        F(csv Conditions_Météo)
    end

    subgraph Ingestion
        I1[Script Python/Outil Ingestion A] --> DL{Stockage Datalake}
        I2[Script Python/Outil Ingestion C] --> DL
        I3[Script Python/Outil Ingestion D] --> DL
        I4[Script Python/Outil Ingestion E] --> DL
        I5[Script Python/Outil Ingestion F] --> DL
    end

    subgraph Traitement_&_Chargement
        DL --> T{Traitement Python/SQL/Outil ETL}
        T --> B[Chargement en Base de données]
        B --> Y[(BDD Cat_Meteo_LRM)]
    end

    subgraph Exposition
        Y --> G("⚙️API REST")
        G --> X["/endpoint/meteo_mag"]
        G --> L["/endpoint/meteo_ville"]
        G --> M["/endpoint/cat_meteo_mag"]
    end

    Sources --> Ingestion
    Ingestion --> Traitement_&_Chargement

    %% Optional: Styling nodes for clarity (repris de votre code)
    classDef source fill:#0e8000,stroke:#333,stroke-width:2px;
    classDef process fill:#ccf,stroke:#333,stroke-width:2px;
    classDef database fill:#315ef8,stroke:#333,stroke-width:2px;
    classDef api fill:#d09e01,stroke:#333,stroke-width:2px;
    classDef endpoint fill:#d0c001,stroke:#333,stroke-width:2px;
    %% Définition de la classe pour forcer le texte en noir
    classDef texteNoir color:black;
    %% Application de la classe à tous les noeuds (A, B, C, ...)
    class A,B,C,D,E,F,G,X,L,M,Y,Z,DL,T,I1,I2,I3,I4,I5 texteNoir;
    class A,C,D,E,F source;
    class T,B,I1,I2,I3,I4,I5 process; 
    class Y,E database;
    class G api;
    class X,L,M endpoint;
    class DL fill:#f9f,stroke:#333,stroke-width:2px; 
    
```