```mermaid
erDiagram
     DATA_METEO {
        int id_data_meteo PK "Identifiant unique de la donnée météo"
        int code_postal FK "Référence la zone postale (ville)"
        timestamp request_date "date de la requête"
        timestamp dt "date de la donnée météo"
        timestamp sunrise "horaire du leverde soleil"
        timestamp sunset "horaire du coucher de soleil"
        float temp_day "température du jour"
        float temp_min "température minimale"
        float temp_max "température maximale"
        float temp_night "température de la nuit"
        float temp_eve "température de la soirée"
        float temp_morn "température du jour"
        float feels_like_day "température ressentie le jour"
        float feels_like_night "température ressentie la nuit"
        float feels_like_eve "température ressentie la soirée"
        float feels_like_morn "température ressentie le matin"
        int pressure "Pression atmosphérique (hPa)"
        int humidity "Humidité (%)"
        string weather_main "État général de la météo"
        string weather_description "Description de la météo"
        float wind_speed "Vitesse du vent (m/s)"
        int wind_deg "Direction du vent (°)"
        float wind_gust "Vitesse du vent (m/s)"
        int clouds "Couverture nuageuse"
        float pop "Probabilité de précipitation"
        float rain "Volume pluie (mm)"
        float snow "Volume neige (mm)"
        int timezone
    }
    
    MAGASIN_LRM {
        int id_magasin_lrm PK "Identifiant unique du magasin"
        string adresse "Adresse du magasin"
        int code_postal FK "Référence la zone postale (ville) où se trouve le magasin"
        string ville_nom "Nom de la ville (peut être redondant, mais utile)"
        string telephone "Numéro de téléphone du magasin"
        string url "URL du site web du magasin"
    }
    
    LOCALITE{
        int id_localite PK "Identifiant unique de la localité"
        string commune "Nom de la commune"
        string code_postal "Code postal de la localité"
        float center_lon "Longitude du centre approx. de la localité"
        float center_lat "Latitude du centre approx. de la localité"
    }
    CAT_PRODUIT {
        int id_cat_produit PK "Identifiant unique de la catégorie de produit"
        string univers_produit "Univers de produit (ex: jardin, bricolage, etc.)"
        string cat "Catégorie de produit"
        string sous_cat "Catégorie secondaire de produit"
        string url_sous_cat "URL de la catégorie de produit"
        string type_condition "Type de condition météo associée"
    }
    CONDITION_METEO {
        int id_condition_meteo PK "Identifiant unique de la condition météo"
        string type_condition "Type de condition (ex: pluie, vent, etc.)"
        string champ_meteo "Champ de la météo (ex: humidity, wind, etc.)"
        float seuil_min "Seuil minimum de la condition"
        float seuil_max "Seuil maximum de la condition"
        string unite "Unité de mesure (ex: %, mm, °C, etc.)"
    }
    MATCH_CAT_PRODUIT_CONDITIONMETEO {
        int id_cat_produit FK
        int id_condition_meteo FK
        
    }
    MATCH_DATA_METEO_CONDITION {
        int id_data_meteo FK
        int id_condition_meteo FK
    }

    CAT_PRODUIT ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "associée à"
    CONDITION_METEO ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "correspond à"
    CONDITION_METEO ||--o| MATCH_DATA_METEO_CONDITION : "comparée à"
    
    DATA_METEO ||--o| MATCH_DATA_METEO_CONDITION : "correspond à"
    
    LOCALITE ||--o| DATA_METEO : "est affecté par"
    MAGASIN_LRM ||--o| LOCALITE : "est situé à"


```