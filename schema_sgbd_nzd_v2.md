```mermaid
erDiagram
    COMMUNE {
        int id_commune PK "Identifiant unique de la commune"
        string nom_commune UK "Nom unique de la commune"
        string code_insee UK "Code INSEE (optionnel, mais bon identifiant unique)"
    }

    VILLE {
        int code_postal PK "Code Postal unique de la zone"
        int id_commune FK "Référence la commune"
        float longitude "Longitude du centre approx. de la zone postale"
        float latitude "Latitude du centre approx. de la zone postale"
    }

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


    COMMUNE ||--|{ VILLE : "rattachée à"
    VILLE ||--o{ MAGASIN_LRM : "localise"
    VILLE ||--o{ DATA_METEO : "concerne"

    CAT_PRODUIT ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "associée_à"
    CONDITION_METEO ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "correspond_à"
    CONDITION_METEO ||--o| MATCH_DATA_METEO_CONDITION : "évaluée_pour"
    DATA_METEO ||--o| MATCH_DATA_METEO_CONDITION : "remplit_condition"


```

```mermaid
erDiagram
    COMMUNE {
        int id_commune PK
        string nom_commune UK
        string code_insee UK
    }

    VILLE {
        int code_postal PK "Pivot géographique"
        int id_commune FK
        float longitude
        float latitude
    }

    %% --- DONNEES DU JOUR (SOURCE API) ---
    DATA_METEO {
        int id_data_meteo PK
        int code_postal FK
        timestamp request_date
        timestamp dt "Date de la donnée (Jour)"
        float temp_day
        float temp_min
        float temp_max
        string weather_main
        float rain
        %% ... tes autres colonnes
    }

    %% --- NOUVELLE TABLE (SOURCE PARQUET AGREGÉE) ---
    STATS_CLIMAT {
        int id_stat PK
        int code_postal FK "Lien vers la ville (ou zone)"
        int mois "1 à 12"
        float temp_moy_hist "Moyenne calculée sur 10 ans"
        float temp_min_record "Record de froid"
        float temp_max_record "Record de chaud"
    }

    MAGASIN_LRM {
        int id_magasin_lrm PK
        int code_postal FK
        string adresse
    }

    %% ... Tes tables Produits/Conditions restent inchangées ...
    CAT_PRODUIT { int id_cat_produit PK }
    CONDITION_METEO { int id_condition_meteo PK }
    MATCH_CAT_PRODUIT_CONDITIONMETEO { int id_fk FK }
    MATCH_DATA_METEO_CONDITION { int id_fk FK }

    %% RELATIONS
    COMMUNE ||--|{ VILLE : "rattachée à"
    VILLE ||--o{ MAGASIN_LRM : "localise"
    
    %% La symétrie entre le Réel et l'Historique
    VILLE ||--o{ DATA_METEO : "a pour météo du jour"
    VILLE ||--o{ STATS_CLIMAT : "a pour normales de saison"

    CAT_PRODUIT ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "x"
    CONDITION_METEO ||--o| MATCH_CAT_PRODUIT_CONDITIONMETEO : "x"
    CONDITION_METEO ||--o| MATCH_DATA_METEO_CONDITION : "x"
    DATA_METEO ||--o| MATCH_DATA_METEO_CONDITION : "x"
```