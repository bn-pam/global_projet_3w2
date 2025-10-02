```mermaid
erDiagram
    DATA_METEO{
        int id PK
        int city_id
        string city_name
        string country
        string coord_lon
        string coord_lat
        int population
        timestamp request_date
        timestamp dt
        timestamp sunrise
        timestamp sunset
        float temp_day
        float temp_min
        float temp_max
        float temp_night
        float temp_eve
        float temp_morn
        float feels_like_day
        float feels_like_night
        float feels_like_eve
        float feels_like_morn 
        int pressure
        int humidity
        string weather_main
        string weather_description
        float wind_speed
        int wind_deg
        float wind_gust
        int clouds
        int pop
        int rain
        int snow
        int timezone
    }
    MAGASINS_LRM{
        int id PK
        int adresse 
        int code_postal
        string id_ville
        string telephone
        string url
    }
    VILLES{
        int id PK
        string nom_ville
        string code_insee
        string nom_ville
        int iris
        string code_iris
        string typ_iris
        float center_lon
        float center_lat
        
    }
    PERSONNE_DECES{
        int id PK
        string noms
        string prenoms
        int sexe
        timestamp date_naissance
        int CP_naissance
        string commune_naissance
        string pays_naissance
        timestamp date_deces
        int CP_deces
        int acte_deces
    }
    CAT_PRODUITS{
        int id PK
        string univers_produit
        string cat
        string Sous_cat
        string url_sous_cat 
        string type_condition
    }
    CONDITIONS_METEO {
        int id PK
        string type_condition
        string champ_meteo
        float seuil_min
        float seuil_max
        string unite
    }
    PRODUIT_CONDITION_METEO {
        int produit_id FK
        int condition_meteo_id FK
        int magasin_id FK
    }
    DATA_METEO_CONDITION {
        int data_meteo_id FK
        int condition_meteo_id FK
    }

    CAT_PRODUITS ||--o| PRODUIT_CONDITION_METEO : "associée à"
    CONDITIONS_METEO ||--o| PRODUIT_CONDITION_METEO : "associée à"
    CONDITIONS_METEO ||--o| DATA_METEO_CONDITION : "comparée à"
    
    DATA_METEO ||--o| DATA_METEO_CONDITION : "correspond à"
    
    MAGASINS_LRM ||--o| DATA_METEO : "est affecté par"
    MAGASINS_LRM ||--o| VILLES : "est situé à"
    MAGASINS_LRM ||--o| PRODUIT_CONDITION_METEO : "suggère"
    PERSONNE_DECES ||--o| MAGASINS_LRM : "lié à"


```