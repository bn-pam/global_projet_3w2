# app/crud.py (Version ORM) pour la logique d'accès aux données
from db_models import Ville, DataMeteo, Magasins, CatProduits, DataMeteoCondition, ProduitConditionMeteo, ConditionsMeteo, StatsClimat # Importer les CLASSES ORM depuis bis_models.py
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_, literal_column, Date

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
            ).join( # ProduitConditionMeteo -> CatProduits (via FKcat_produit_id)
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

    # --- ÉTAPE 1 : Agrégation des stats historiques pour éviter les doublons d'années ---
    # On crée la moyenne unique par semaine/CP (12 années fusionnées en 1 seule ligne moyenne)
    stats_avg = (
        select(
            StatsClimat.code_postal,
            StatsClimat.semaine,
            func.avg(StatsClimat.temp_moy_hist).label("temp_moy_normale")
        )
        .group_by(StatsClimat.code_postal, StatsClimat.semaine)
        .subquery()
    )

    # --- ÉTAPE 2 : Requête principale avec jointure sur la sous-requête ---
    stmt = (select(
        Ville.commune,
        Ville.code_postal,
        DataMeteo.date,
        DataMeteo.temp_day,  # La température actuelle (Réel)
        stats_avg.c.temp_moy_normale,  # La température moyenne historique (Norme consolidée)
        stats_avg.c.semaine  # Le numéro de semaine utilisé pour la comparaison
    ).select_from(Ville)
            .join(
        DataMeteo, Ville.code_postal == DataMeteo.code_postal
    )
            # --- C'est ICI que la magie opère (Jointure sur la subquery) ---
            .join(
        stats_avg,
        and_(
            # 1. On joint sur le code postal
            Ville.code_postal == stats_avg.c.code_postal,

            # 2. On calcule le numéro de semaine de la date actuelle (SQL Server)
            # "DATEPART(iso_week, date)" transforme '2026-03-06' en '10'
            stats_avg.c.semaine == func.datepart(literal_column("iso_week"), DataMeteo.date)
        )
    )
            .where(Ville.code_postal == code_postal_param))

    query_result = db.execute(stmt).fetchall()

    results_list = []
    if query_result:
        for row in query_result:
            # 1. Calcul de l'écart basé sur la moyenne consolidée
            ecart = row.temp_day - row.temp_moy_normale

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
                "temp_normale": round(row.temp_moy_normale, 2),
                "ecart": round(ecart, 2),
                "status": status  # le résultat ici
            })
    return results_list

def get_ville_produit_and_stats_from_db(db: Session, code_postal_param: int) -> list[dict]:
    """
    Combine la comparaison aux normales historiques et la suggestion de produits
    basée sur la table Ville (sans dépendance aux Magasins).
    """

    # --- ÉTAPE 1 : Agrégation des stats historiques (Moyenne sur 10-12 ans par semaine) ---
    stats_avg = (
        select(
            StatsClimat.code_postal,
            StatsClimat.semaine,
            func.avg(StatsClimat.temp_moy_hist).label("temp_moy_normale")
        )
        .group_by(StatsClimat.code_postal, StatsClimat.semaine)
        .subquery()
    )

    # --- ÉTAPE 2 : Requête principale avec jointures météo et produits ---
    stmt = (
        select(
            Ville.commune,
            Ville.code_postal,
            DataMeteo.date,
            DataMeteo.temp_day,            # Température réelle
            stats_avg.c.temp_moy_normale,  # Normale de saison
            stats_avg.c.semaine,           # Numéro de semaine ISO
            ConditionsMeteo.type_condition,
            CatProduits.cat,
            CatProduits.sous_cat
        )
        .distinct()
        .select_from(Ville)
        # Jointure Ville -> Météo réelle
        .join(DataMeteo, Ville.code_postal == DataMeteo.code_postal)
        # Jointure Météo -> Conditions -> Produits
        .join(DataMeteoCondition, DataMeteo.id == DataMeteoCondition.data_meteo_id)
        .join(ConditionsMeteo, DataMeteoCondition.condition_meteo_id == ConditionsMeteo.id)
        .join(ProduitConditionMeteo, ConditionsMeteo.id == ProduitConditionMeteo.condition_meteo_id)
        .join(CatProduits, ProduitConditionMeteo.cat_produit_id == CatProduits.id)
        # Jointure sur la semaine ISO (SQL Server / PostgreSQL)
        .join(
            stats_avg,
            and_(
                Ville.code_postal == stats_avg.c.code_postal,
                stats_avg.c.semaine == func.datepart(literal_column("iso_week"), DataMeteo.date)
            )
        )
        .where(Ville.code_postal == code_postal_param)
        .order_by(DataMeteo.date.desc())
    )

    query_result = db.execute(stmt).fetchall()

    results_list = []
    for row in query_result:
        # Calcul de l'écart thermique
        ecart = row.temp_day - row.temp_moy_normale

        # Logique de statut (identique à votre fonction de référence)
        if ecart > 5: status = "Beaucoup plus chaud"
        elif ecart > 1: status = "Plus chaud"
        elif ecart < -5: status = "Beaucoup plus froid"
        elif ecart < -1: status = "Plus froid"
        else: status = "De saison"

        results_list.append({
            "ville": row.commune,
            "code_postal": row.code_postal,
            "date": row.date,
            "meteo_temp": round(row.temp_day, 1),
            "meteo_condition": row.type_condition,
            "meteo_analyse": status,
            "ecart_normale": round(ecart, 1),
            "temp_normale_saison": round(row.temp_moy_normale, 1),
            "produit_categorie": row.cat,
            "produit_suggestion": row.sous_cat
        })

    return results_list

def get_mag_produit_and_stats_from_db(db: Session, code_postal_param: int) -> list[dict]:
    """
    1. Récupère le Magasin et sa météo actuelle.
    2. Trouve les produits adaptés à la météo (via ConditionsMeteo).
    3. Compare avec la normale de saison (StatsClimat consolidée) pour le contexte business.
    """

    # --- ÉTAPE 1 : Agrégation des stats historiques sur 10 ans ---
    # On calcule la moyenne unique par semaine/CP pour éviter les doublons d'années
    stats_avg = (
        select(
            StatsClimat.code_postal,
            StatsClimat.semaine,
            func.avg(StatsClimat.temp_moy_hist).label("temp_moy_normale")
        )
        .group_by(StatsClimat.code_postal, StatsClimat.semaine)
        .subquery()
    )

    # --- ÉTAPE 2 : Requête principale avec jointures ---
    stmt = (select(
        Magasins.ville,
        Ville.code_postal,
        DataMeteo.date,
        DataMeteo.temp_day,  # Température actuelle
        stats_avg.c.temp_moy_normale,  # Moyenne historique (consolidée)
        ConditionsMeteo.type_condition,
        CatProduits.cat,
        CatProduits.sous_cat
    ).distinct() # Ajout de distinct pour stopper l'erreur 500
    .select_from(Magasins)
    .join(Ville, Magasins.code_postal == Ville.code_postal)
    .join(DataMeteo, Ville.code_postal == DataMeteo.code_postal)
    .join(DataMeteoCondition, DataMeteo.id == DataMeteoCondition.data_meteo_id)
    .join(ConditionsMeteo, DataMeteoCondition.condition_meteo_id == ConditionsMeteo.id)
    .join(ProduitConditionMeteo, ConditionsMeteo.id == ProduitConditionMeteo.condition_meteo_id)
    .join(CatProduits, ProduitConditionMeteo.cat_produit_id == CatProduits.id)
    # Jointure sur la sous-requête agrége
    .join(
        stats_avg,
        and_(
            Ville.code_postal == stats_avg.c.code_postal,
            # Correction subtile ici : s'assurer que le type de jointure est bien calé sur la semaine ISO
            stats_avg.c.semaine == func.datepart(literal_column("iso_week"), func.cast(DataMeteo.date, Date))
        )
    )
    .where(Magasins.code_postal == code_postal_param)
    .order_by(DataMeteo.date.desc())
    .limit(100)) # Sécurité pour le timeout

    query_result = db.execute(stmt).fetchall()

    results_list = []
    if query_result:
        for row in query_result:
            # Calcul de l'écart basé sur la normale consolidée (le fameux 7.33 par exemple)
            ecart = row.temp_day - row.temp_moy_normale

            # Interprétation métier de l'anomalie
            if ecart > 5: status = "Beaucoup plus chaud"
            elif ecart > 1: status = "Plus chaud"
            elif ecart < -5: status = "Beaucoup plus froid"
            elif ecart < -1: status = "Plus froid"
            else: status = "De saison"

            results_list.append({
                "magasin_ville": row.ville,
                "code_postal": row.code_postal,
                "date": row.date,
                "meteo_temp": round(row.temp_day, 1),
                "meteo_condition": row.type_condition,
                "meteo_analyse": status,
                "ecart_normale": round(ecart, 1),
                "temp_normale_saison": round(row.temp_moy_normale, 1),
                "produit_categorie": row.cat,
                "produit_suggestion": row.sous_cat
            })

    return results_list