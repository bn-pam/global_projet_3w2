```mermaid
classDiagram
    direction LR

    class DONNEE_METEO {
        +id_data_meteo (PK)
        +request_date : timestamp
        +dt : timestamp
        +sunrise : timestamp
        +sunset : timestamp
        +temp_day : float
        +temp_min : float
        +temp_max : float
        +temp_night : float
        +temp_eve : float
        +temp_morn : float
        +feels_like_day : float
        +feels_like_night : float
        +feels_like_eve : float
        +feels_like_morn : float
        +pressure : int
        +humidity : int
        +weather_main : string
        +weather_description : string
        +wind_speed : float
        +wind_deg : int
        +wind_gust : float
        +clouds : int
        +pop : int
        +rain : int
        +snow : int
        +timezone : int
        +id_localite (FK)
    }

    class MAGASIN {
        +id_magasin_lrm (PK)
        +adresse : string
        +code_postal : string
        +ville : string
        +telephone : string
        +url : string
        +id_localite (FK)
    }

    class LOCALITE {
        +id_localite (PK)
        +commune : string
        +code_postal : string
        +center_lon : float
        +center_lat : float
    }

    class CATEGORIE_PRODUIT {
        +id_cat_produit (PK)
        +univers_produit : string
        +cat : string
        +sous_cat : string
        +url_sous_cat : string
        +type_condition : string
    }

    class CONDITION_METEO {
        +id_condition_meteo (PK)
        +type_condition : string
        +champ_meteo : string
        +seuil_min : float
        +seuil_max : float
        +unite : string
    }

    class ASSOCIER_PRODUIT_CONDITION {
         # Classe représentant l'association N:N
         # Contient implicitement les FKs vers les entités liées
         # +id_cat_produit (FK)
         # +id_condition_meteo (FK)
    }

    class SATISFAIRE_METEO_CONDITION {
         # Classe représentant l'association N:N
         # Contient implicitement les FKs vers les entités liées
         # +id_data_meteo (FK)
         # +id_condition_meteo (FK)
    }

    LOCALITE "1" -- "0..*" DONNEE_METEO : concerne
    LOCALITE "1" -- "0..*" MAGASIN : se_situe_dans

    CATEGORIE_PRODUIT "1" -- "0..*" ASSOCIER_PRODUIT_CONDITION : est_associé_par
    CONDITION_METEO "1" -- "0..*" ASSOCIER_PRODUIT_CONDITION : est_associé_par

    DONNEE_METEO "1" -- "0..*" SATISFAIRE_METEO_CONDITION : satisfait_via
    CONDITION_METEO "1" -- "0..*" SATISFAIRE_METEO_CONDITION : est_satisfaite_via

```