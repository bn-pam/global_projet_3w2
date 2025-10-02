# app/crud.py (Version ORM) pour la logique d'accès aux données

from db_models import Ville, DataMeteo, Magasins, CatProduits, DataMeteoCondition, ProduitConditionMeteo, ConditionsMeteo # Importer les CLASSES ORM depuis bis_models.py
from sqlalchemy.orm import Session
from sqlalchemy import select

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
