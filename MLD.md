```mermaid
erDiagram
    LOCALITE {
        int id_localite PK
        string commune
        string code_postal
        float center_lon
        float center_lat
    }
    MAGASIN_LRM {
        int id_magasin_lrm PK
        int id_localite FK
        string adresse
        string code_postal
        string ville
        string telephone
        string url
    }
 
   DATA_METEO {
        int id_data_meteo PK
        int id_localite FK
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
    CATEGORIE_PRODUIT {
        int id_cat_produit PK
        string univers_produit
        string cat
        string sous_cat
        string url_sous_cat
        string type_condition
    }
    CONDITION_METEO {
        int id_condition_meteo PK
        string type_condition
        string champ_meteo
        float seuil_min
        float seuil_max
        string unite
    }
    MATCH_CAT_PRODUIT_CONDITIONMETEO {
        int id_cat_produit PK, FK
        int id_condition_meteo PK, FK
    }
    MATCH_DATA_METEO_CONDITION {
        int id_data_meteo PK, FK
        int id_condition_meteo PK, FK
    }

    LOCALITE ||--o{ DATA_METEO : "concerne"
    LOCALITE ||--o{ MAGASIN_LRM : "localise"

    CATEGORIE_PRODUIT ||--o{ MATCH_CAT_PRODUIT_CONDITIONMETEO : "définit_association"
    CONDITION_METEO ||--o{ MATCH_CAT_PRODUIT_CONDITIONMETEO : "participe_association"

    DATA_METEO ||--o{ MATCH_DATA_METEO_CONDITION : "participe_satisfaction"
    CONDITION_METEO ||--o{ MATCH_DATA_METEO_CONDITION : "est_satisfaite_par"



```