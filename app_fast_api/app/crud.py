# app/crud.py (Version ORM) pour la logique d'accès aux données

from db_models import Ville, DataMeteo, Magasins, CatProduits, DataMeteoCondition, ProduitConditionMeteo, ConditionsMeteo, StatsClimat # Importer les CLASSES ORM depuis bis_models.py
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_, literal_column

def get_ville_meteo_from_db_orm(db: Session, code_postal_param: int) -> list[dict]:
    """
    Récupère la commune et sa température via l'ORM SQLAlchemy.
    """
    # Utilisation de db.query() - méthode classique ORM
    # On requête les colonnes spécifiques des classes ORM

    stmt = select(
             Ville.commune,
             Ville.code_postal,
             DataMeteo.temp_day
            ).join(
               DataMeteo, Ville.code_postal == DataMeteo.code_postal
            ).where(Ville.code_postal == code_postal_param)
    query_result = db.execute(stmt).fetchall()


    # Formatage des résultats
    results_list = []
    if query_result:
         for row in query_result:
             results_list.append({
                 # Accès aux éléments retournés (peuvent avoir des labels ou être indexés)
                 "ville_commune": row.commune,
                 "code_postal": row.code_postal,
                 "meteo_temp": row.temp_day
             })
    return results_list

def get_mag_meteo_from_db_orm(db: Session, code_postal_param: int) -> list[dict]:
    """
    Récupère la ville du magasin et sa température via l'ORM SQLAlchemy.
    """
    stmt = (select(
             Magasins.ville, # Magasin a un attribut 'ville' qui correspond à la commune
             DataMeteo.temp_day,# DataMeteo a un attribut 'temp_day' pour la température
            Ville.code_postal
    ).select_from(Ville
            ).join(
                Magasins, Ville.code_postal == Magasins.code_postal
            ).join(
                DataMeteo, Ville.code_postal == DataMeteo.code_postal
            ).where(Magasins.code_postal == code_postal_param))
    query_result = db.execute(stmt).fetchall()


    # Formatage des résultats
    results_list = []
    if query_result:
         for row in query_result:
             results_list.append({
                 # Accès aux éléments retournés (peuvent avoir des labels ou être indexés)
                 "magasin_ville": row.ville,
                 "code_postal": row.code_postal,
                 "meteo_temp": row.temp_day
             })
    return results_list

def get_ville_catproduit_from_db_orm(db: Session, code_postal_param: int) -> list[dict]:
    """
    Récupère la catégorie de produit de la ville grâce à sa météo via l'ORM SQLAlchemy.
    Par exemple :
    pour la ville d'Annecy avec le code postal: 74000.
    pour la ville de Chamonix : 74400.
    """
    stmt = (select(
                Ville.commune,          # Colonne de Ville
                Ville.code_postal,      # Colonne de Ville
                DataMeteo.temp_day,     # Colonne de DataMeteo
                ConditionsMeteo.type_condition, # Colonne de ConditionsMeteo
                CatProduits.cat,         # Colonne de CatProduits
                CatProduits.sous_cat     # Colonne de CatProduits
            ).select_from(Ville) # Départ explicite de Ville
            .join( # Ville -> DataMeteo
                DataMeteo, Ville.code_postal == DataMeteo.code_postal
            ).join( # DataMeteo -> DataMeteoCondition (via FK data_meteo_id)
                DataMeteoCondition, DataMeteo.id == DataMeteoCondition.data_meteo_id
            ).join( # DataMeteoCondition -> ConditionsMeteo (via FK condition_meteo_id)
                ConditionsMeteo, DataMeteoCondition.condition_meteo_id == ConditionsMeteo.id
            ).join( # ConditionsMeteo -> ProduitConditionMeteo (via FK condition_meteo_id)
                ProduitConditionMeteo, ConditionsMeteo.id == ProduitConditionMeteo.condition_meteo_id
            ).join( # ProduitConditionMeteo -> CatProduits (via FK cat_produit_id)
                CatProduits, ProduitConditionMeteo.cat_produit_id == CatProduits.id
            ).where( # Filtre final sur le code postal de la ville
                Ville.code_postal == code_postal_param
            ))

    query_result = db.execute(stmt).fetchall()

    # Formatage des résultats (reste identique)
    results_list = []
    if query_result:
         for row in query_result:
             results_list.append({
                 "ville_commune": row.commune,
                 "code_postal": row.code_postal,
                 "meteo_temp": row.temp_day,
                 "condition_meteo": row.type_condition, # Assurez-vous que 'type_condition' est bien le nom retourné
                 "catproduits_cat": row.cat, # Assurez-vous que 'cat' est bien le nom retourné
                 "catproduits_sous_cat": row.sous_cat # Assurez-vous que 'sous_cat' est bien le nom retourné
             })
    return results_list

def get_mag_catproduit_from_db_orm(db: Session, code_postal_param: int) -> list[dict]:
    """
        Récupère la catégorie de produit de la ville grâce à sa météo via l'ORM SQLAlchemy.
        Par exemple :
        pour la ville d'Annecy avec le code postal: 74000.
        pour la ville de Chamonix : 74400.
        """
    stmt = (select(
        Magasins.ville,  # Colonne de Ville
        Ville.code_postal,  # Colonne de Ville
        DataMeteo.temp_day,  # Colonne de DataMeteo
        ConditionsMeteo.type_condition,  # Colonne de ConditionsMeteo
        CatProduits.cat,  # Colonne de CatProduits
        CatProduits.sous_cat  # Colonne de CatProduits
    ).select_from(Magasins)  # Départ explicite de Magasins
    .join(  # Magasins -> Ville
        Ville, Magasins.code_postal == Ville.code_postal
    ).join(  # Ville -> DataMeteo
        DataMeteo, Ville.code_postal == DataMeteo.code_postal
    ).join(  # DataMeteo -> DataMeteoCondition (via FK data_meteo_id)
        DataMeteoCondition, DataMeteo.id == DataMeteoCondition.data_meteo_id
    ).join(  # DataMeteoCondition -> ConditionsMeteo (via FK condition_meteo_id)
        ConditionsMeteo, DataMeteoCondition.condition_meteo_id == ConditionsMeteo.id
    ).join(  # ConditionsMeteo -> ProduitConditionMeteo (via FK condition_meteo_id)
        ProduitConditionMeteo, ConditionsMeteo.id == ProduitConditionMeteo.condition_meteo_id
    ).join(  # ProduitConditionMeteo -> CatProduits (via FK cat_produit_id)
        CatProduits, ProduitConditionMeteo.cat_produit_id == CatProduits.id
    ).where(  # Filtre final sur le code postal de la ville
        Ville.code_postal == code_postal_param
    ))

    query_result = db.execute(stmt).fetchall()

    # Formatage des résultats (reste identique)
    results_list = []
    if query_result:
        for row in query_result:
            results_list.append({
                "magasin_ville": row.ville,
                "code_postal": row.code_postal,
                "meteo_temp": row.temp_day,
                "condition_meteo": row.type_condition,  # Assurez-vous que 'type_condition' est bien le nom retourné
                "catproduits_cat": row.cat,  # Assurez-vous que 'cat' est bien le nom retourné
                "catproduits_sous_cat": row.sous_cat  # Assurez-vous que 'sous_cat' est bien le nom retourné
            })
    return results_list


def get_meteo_stats_comparison(db: Session, code_postal_param: int) -> list[dict]:
    """
    Récupère la météo du jour ET la compare à la moyenne historique (StatsClimat).
    Fait une jointure intelligente sur le numéro de semaine.
    """
    stmt = (select(
        Ville.commune,
        Ville.code_postal,
        DataMeteo.date,
        DataMeteo.temp_day,  # La température actuelle (Réel)
        StatsClimat.temp_moy_hist,  # La température moyenne historique (Norme)
        StatsClimat.pluie_moy_hist,  # La pluie moyenne historique
        StatsClimat.semaine  # Le numéro de semaine utilisé pour la comparaison
    ).select_from(Ville)
            .join(
        DataMeteo, Ville.code_postal == DataMeteo.code_postal
    )
            # --- C'est ICI que la magie opère ---
            .join(
        StatsClimat,
        and_(
            # 1. On joint sur le code postal
            Ville.code_postal == StatsClimat.code_postal,

            # 2. On calcule le numéro de semaine de la date actuelle (SQL Server)
            # "DATEPART(iso_week, date)" transforme '2026-01-19' en '4'
            StatsClimat.semaine == func.datepart(literal_column("iso_week"), DataMeteo.date)        )
    )
            .where(Ville.code_postal == code_postal_param))

    query_result = db.execute(stmt).fetchall()

    results_list = []
    if query_result:
        for row in query_result:
            # 1. Calcul de l'écart
            ecart = row.temp_day - row.temp_moy_hist

            # 2. Détermination du status vs histo
            if ecart > 5:
                status = "Beaucoup plus chaud"
            elif ecart > 1:
                status = "Plus chaud"
            elif ecart < -5:
                status = "Beaucoup plus froid"
            elif ecart < -1:
                status = "Plus froid"
            else:
                # Entre -1 et 1, on considère que c'est conforme à la normale
                status = "De saison"

            results_list.append({
                "ville": row.commune,
                "date": row.date,
                "semaine": row.semaine,
                "temp_reelle": row.temp_day,
                "temp_normale": row.temp_moy_hist,
                "ecart": round(ecart, 2),
                "status": status  # le résultat ici
            })
    return results_list


def get_mag_produit_and_stats_from_db(db: Session, code_postal_param: int) -> list[dict]:
    """
    1. Récupère le Magasin et sa météo actuelle.
    2. Trouve les produits adaptés à la météo (via ConditionsMeteo).
    3. Compare avec la normale de saison (StatsClimat) pour donner un contexte marketing/business.
    exemple de code postal de ville avec magasin :
    """

    stmt = (select(
        Magasins.ville,
        Ville.code_postal,
        DataMeteo.date,
        DataMeteo.temp_day,  # Température actuelle
        StatsClimat.temp_moy_hist,  # Température normale (Saison)
        ConditionsMeteo.type_condition,  # Ex: "Pluie", "Ensoleillé"
        CatProduits.cat,  # Ex: "Vêtements"
        CatProduits.sous_cat  # Ex: "Impermeables"
    ).select_from(Magasins)
            # localisation et météo du jour
            .join(
        Ville, Magasins.code_postal == Ville.code_postal
    ).join(
        DataMeteo, Ville.code_postal == DataMeteo.code_postal
    )
            # reco produit en fonction de la météo
            .join(
        DataMeteoCondition, DataMeteo.id == DataMeteoCondition.data_meteo_id
    ).join(
        ConditionsMeteo, DataMeteoCondition.condition_meteo_id == ConditionsMeteo.id
    ).join(
        ProduitConditionMeteo, ConditionsMeteo.id == ProduitConditionMeteo.condition_meteo_id
    ).join(
        CatProduits, ProduitConditionMeteo.cat_produit_id == CatProduits.id
    )
            # calcul de semaine pour rapprochement histo
            .join(
        StatsClimat,
        and_(
            Ville.code_postal == StatsClimat.code_postal,
            # Matcher la semaine de la date météo avec la semaine des stats
            StatsClimat.semaine == func.datepart(literal_column("iso_week"), DataMeteo.date)        )
    )
            .where(
        Magasins.code_postal == code_postal_param
    )
            .order_by(DataMeteo.date.desc())
            )

    query_result = db.execute(stmt).fetchall()

    results_list = []
    if query_result:
        for row in query_result:
            # écart température
            ecart = row.temp_day - row.temp_moy_hist

            # interprétation de l'écart
            if ecart > 5:
                status = "Beaucoup plus chaud"
            elif ecart > 1:
                status = "Plus chaud"
            elif ecart < -5:
                status = "Beaucoup plus froid"
            elif ecart < -1:
                status = "Plus froid"
            else:
                status = "De saison"

            results_list.append({
                # Info Magasin
                "magasin_ville": row.ville,
                "code_postal": row.code_postal,
                "date": row.date,

                # Analyse Météo Complexe
                "meteo_temp": row.temp_day,
                "meteo_condition": row.type_condition,  # Ex: Pluie forte
                "meteo_analyse": status,  # Ex: Beaucoup plus froid
                "ecart_normale": round(ecart, 1),

                # Suggestion Produit
                "produit_categorie": row.cat,  # Ex: Vêtements
                "produit_suggestion": row.sous_cat  # Ex: Doudoune
            })

    return results_list