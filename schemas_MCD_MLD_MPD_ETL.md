### Modèle Conceptuel de Données (MCD)
```mermaid
classDiagram
direction TB
    class DATA_METEO {
	    request_date
	    dt
	    sunrise
	    sunset
	    temp_day
	    temp_min
	    temp_max
	    temp_night
	    temp_eve
	    temp_morn
	    feels_like_day
	    feels_like_night
	    feels_like_eve
	    feels_like_morn
	    pressure
	    humidity
	    weather_main
	    weather_description
	    wind_speed
	    wind_deg
	    wind_gust
	    clouds
	    pop
	    rain
	    snow
	    timezone
	    id_data_meteo
    }
	class STATS_CLIMATIQUES {
        code_postal
        semaine
		annee
        temp_moy_historique
		pluie_moy_hist
		temp_min_record
		temp_max_record
    }
    class MAGASIN {
	    adresse
	    code_postal
	    ville
	    telephone
	    url
	    id_magasin
    }
    class VILLE {
	    commune
	    code_postal
	    center_lon
	    center_lat
    }
    class CAT_PRODUITS {
	    univers_produit
	    cat
	    sous_cat
	    url_sous_cat
	    type_condition
	    id_cat_produit
    }
    class CONDITION_METEO {
	    type_condition
	    champ_meteo
	    seuil_min
	    seuil_max
	    unite
	    id_condition_meteo
    }
    %% RELATIONS LOGIQUES
    VILLE "1,1" -- "0,N" DATA_METEO : Concerner
    VILLE "1,1" -- "0,N" MAGASIN : Accueillir
    
    %% Relation pivot par Code Postal
    VILLE "0,N" -- "1,1" STATS_CLIMATIQUES : Possède_historique
    
    %% Relations N:N (Plusieurs à Plusieurs)
    CAT_PRODUITS "0,N" -- "0,N" CONDITION_METEO : Est_éligible_à
    DATA_METEO "0,N" -- "0,N" CONDITION_METEO : Satisfaire
```
### Modèle Logique de Données (MLD)
```mermaid
erDiagram
	VILLES {
		int code_postal PK ""  
        string commune  ""  
		float center_lon  ""  
		float center_lat  ""  
	}

	MAGASINS {
		int id_magasin PK ""  
		string adresse  ""  
		int code_postal FK ""  
		string ville  ""  
		string telephone  ""  
		string url  ""  
	}

	DATA_METEO {
		int id_data_meteo PK ""  
		int code_postal FK ""  
		timestamp request_date  ""  
		timestamp dt  ""  
		timestamp sunrise  ""  
		timestamp sunset  ""  
		float temp_day  ""  
		float temp_min  ""  
		float temp_max  ""  
		float temp_night  ""  
		float temp_eve  ""  
		float temp_morn  ""  
		float feels_like_day  ""  
		float feels_like_night  ""  
		float feels_like_eve  ""  
		float feels_like_morn  ""  
		int pressure  ""  
		int humidity  ""  
		string weather_main  ""  
		string weather_description  ""  
		float wind_speed  ""  
		int wind_deg  ""  
		float wind_gust  ""  
		int clouds  ""  
		int pop  ""  
		int rain  ""  
		int snow  ""  
		int timezone  ""  
	}

	STATS_CLIMATIQUES {
		int id_stat_climat PK ""  
		int code_postal FK ""  
		int semaine  ""  
		int annee  ""  
		float temp_moy_historique  ""  
		float pluie_moy_hist  ""  
		float temp_min_record  ""  
		float temp_max_record  ""  
	}

	CAT_PRODUITS {
		int id_cat_produit PK ""  
		string univers_produit  ""  
		string cat  ""  
		string sous_cat  ""  
		string url_sous_cat  ""  
		string type_condition  ""  
	}

	CONDITION_METEO {
		int id_condition_meteo PK ""  
		string type_condition  ""  
		string champ_meteo  ""  
		float seuil_min  ""  
		float seuil_max  ""  
		string unite  ""  
	}

	PRODUIT_CONDITION_METEO {
		int id_cat_produit PK,FK ""  
		int id_condition_meteo PK,FK ""  
	}

	DATA_METEO_CONDITION {
		int id_data_meteo PK,FK ""  
		int id_condition_meteo PK,FK ""  
	}

	VILLES||--o{DATA_METEO:"concerne"
	VILLES||--o{MAGASINS:"accueille"
	CAT_PRODUITS||--o{PRODUIT_CONDITION_METEO:"est_éligible_à"
	CONDITION_METEO||--o{PRODUIT_CONDITION_METEO:"participe_éligibilité"
	DATA_METEO||--o{DATA_METEO_CONDITION:"participe_satisfaction"
	CONDITION_METEO||--o{DATA_METEO_CONDITION:"est_satisfaite_par"
	VILLES||--o{STATS_CLIMATIQUES:"possède_historique"
```

### Modèle Physique de Données (MPD)
```mermaid
erDiagram
	DATA_METEO {
		int id_data_meteo PK "Identifiant unique de la donnée météo"  
		int code_postal FK "Référence la zone postale (ville)"  
		timestamp request_date  "date de la requête"  
		timestamp dt  "date de la donnée météo"  
		timestamp sunrise  "horaire du leverde soleil"  
		timestamp sunset  "horaire du coucher de soleil"  
		float temp_day  "température du jour"  
		float temp_min  "température minimale"  
		float temp_max  "température maximale"  
		float temp_night  "température de la nuit"  
		float temp_eve  "température de la soirée"  
		float temp_morn  "température du jour"  
		float feels_like_day  "température ressentie le jour"  
		float feels_like_night  "température ressentie la nuit"  
		float feels_like_eve  "température ressentie la soirée"  
		float feels_like_morn  "température ressentie le matin"  
		int pressure  "Pression atmosphérique (hPa)"  
		int humidity  "Humidité (%)"  
		string weather_main  "État général de la météo"  
		string weather_description  "Description de la météo"  
		float wind_speed  "Vitesse du vent (m/s)"  
		int wind_deg  "Direction du vent (°)"  
		float wind_gust  "Vitesse du vent (m/s)"  
		int clouds  "Couverture nuageuse"  
		float pop  "Probabilité de précipitation"  
		float rain  "Volume pluie (mm)"  
		float snow  "Volume neige (mm)"  
		int timezone  ""  
	}

	STATS_CLIMATIQUES {
		int id_stat_climat PK "identifiant unique de la statistique climatique"  
		int code_postal FK "code postal de la mesure"  
		int semaine  "semaine de mesure"  
		int annee  "année de mesure"  
		float temp_moy_historique  "température moyenne sur la période"  
		float pluie_moy_hist  "pluie moyenne sur la période"  
		float temp_min_record  "température la plus basse sur la période"  
		float temp_max_record  "température la plus élevée sur la période"  
	}

	MAGASINS {
		int id_magasin_lrm PK "Identifiant unique du magasin"  
		string adresse  "Adresse du magasin"  
		int code_postal FK "Référence la zone postale (ville) où se trouve le magasin"  
		string ville_nom  "Nom de la ville (peut être redondant, mais utile)"  
		string telephone  "Numéro de téléphone du magasin"  
		string url  "URL du site web du magasin"  
	}

	VILLES {
		string commune  "Nom de la commune"  
		string code_postal PK "Code postal de la localité, identifiant unique"  
		float center_lon  "Longitude du centre approx. de la localité"  
		float center_lat  "Latitude du centre approx. de la localité"  
	}

	CAT_PRODUITS {
		int id_cat_produit PK "Identifiant unique de la catégorie de produit"  
		string univers_produit  "Univers de produit (ex: jardin, bricolage, etc.)"  
		string cat  "Catégorie de produit"  
		string sous_cat  "Catégorie secondaire de produit"  
		string url_sous_cat  "URL de la catégorie de produit"  
		string type_condition  "Type de condition météo associée"  
	}

	CONDITION_METEO {
		int id_condition_meteo PK "Identifiant unique de la condition météo"  
		string type_condition  "Type de condition (ex: pluie, vent, etc.)"  
		string champ_meteo  "Champ de la météo (ex: humidity, wind, etc.)"  
		float seuil_min  "Seuil minimum de la condition"  
		float seuil_max  "Seuil maximum de la condition"  
		string unite  "Unité de mesure (ex: %, mm, °C, etc.)"  
	}

	CAT_PRODUIT_CONDITION_METEO {
		int id_cat_produit FK ""  
		int id_condition_meteo FK ""  
	}

	DATA_METEO_CONDITION {
		int id_data_meteo FK ""  
		int id_condition_meteo FK ""  
	}
	CAT_PRODUITS||--o{CAT_PRODUIT_CONDITION_METEO:"est éligible à"
	CONDITION_METEO||--o{CAT_PRODUIT_CONDITION_METEO:"correspond à"
	CONDITION_METEO||--o{DATA_METEO_CONDITION:"est satisfaite par"
	DATA_METEO||--o{DATA_METEO_CONDITION:"correspond à"
	VILLES||--o{DATA_METEO:"concerne"
	VILLES||--o{STATS_CLIMATIQUES:"possède_historique"
    VILLES||--o{MAGASINS:"accueille"

```

```mermaid
graph TD
    subgraph Asset_References ["Asset: Référentiels (Couleur: Bleu)"]
        direction TB
        F04[(Table Villes)]:::blue
        F10[(Table Seuils)]:::blue
        F02[(Table Catégories)]:::blue
        F_Cond[(Table Conditions)]:::blue
    end

    subgraph Asset_Retail ["Asset: Retail (Couleur: Vert)"]
        F03[(Table Magasins)]:::green
    end

    subgraph Asset_Measures ["Asset: Insertion Quotidienne (Couleur: Orange)"]
        F01[(Table MesuresMeteo)]:::orange
    end

    subgraph Asset_History ["Asset: Historique (Couleur: Violet)"]
        F05[(Table StatsClimat)]:::purple
    end

    %% Liens de dépendance (Jointures)
    F04 --> F03
    F03 --> F02
    
    F04 --> F01
    F_Cond --> F01
    
    F04 --> F05
    F10 --> F05

    %% Styles
    classDef blue fill:#d1e9ff,stroke:#007bff,stroke-width:2px;
    classDef green fill:#d4edda,stroke:#28a745,stroke-width:2px;
    classDef orange fill:#fff3cd,stroke:#ffc107,stroke-width:2px;
    classDef purple fill:#f3e5f5,stroke:#9c27b0,stroke-width:2px;
```

### Schéma global de l'ETL depuis les sources jusqu'à la mise à disposition des données :
```mermaid
graph TD
    subgraph Sources ["Sources de données"]
        A(API OpenWeather) 
        C(Scraping Magasin Selenium)
        D(CSV INSEE)
        E[(BDD SQL Cat Produits)]
        H(Parquet Historiques météo)
        F(CSV Conditions Météo)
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

    A & C & D & E & H & F --> Z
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
