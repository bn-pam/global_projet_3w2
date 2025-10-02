# bis_app_v1/bis_crud.py (Version avec Expression Language)
import sqlalchemy
from sqlalchemy.orm import Session
# Import relatif des objets Table définis dans bis_models.py
from .bis_models import villes_table, data_meteo_table

def get_ville_meteo_from_db_expr(db: Session, code_postal_param: int) -> list[dict]:
    """
    Exécute la requête JOIN pour récupérer la température d'une ville
    via son code postal en utilisant SQLAlchemy Expression Language.
    """
    # Construction de la requête via les objets Python importés
    query = sqlalchemy.select(
        villes_table.c.code_postal,    # Accède à la colonne 'code_postal' de l'objet villes_table
        data_meteo_table.c.temperature # Accède à la colonne 'temperature' de l'objet data_meteo_table
    ).join(
        # Jointure avec l'objet data_meteo_table. SQLAlchemy utilise le nom de table réel "data_meteo"
        data_meteo_table,
        # Condition de jointure utilisant les objets Table et leurs colonnes
        villes_table.c.code_postal == data_meteo_table.c.code_postal
    ).where(
        # Condition WHERE utilisant l'objet villes_table et la variable Python
        villes_table.c.code_postal == code_postal_param
    )

    print("Requête SQLAlchemy Expression:", query)
    # Vous pouvez aussi voir le SQL compilé si besoin (pour déboguer)
    # from sqlalchemy.dialects import mssql
    # print("SQL Compilé:", query.compile(dialect=mssql.dialect(), compile_kwargs={"literal_binds": True}))

    results_list = []
    try:
        # Exécute la requête construite
        cursor_result = db.execute(query)
        rows = cursor_result.fetchall()

        # Formatage identique
        for row in rows:
            results_list.append({
                "ville_cp": row.code_postal,
                "meteo_temp": row.temperature
            })

    except sqlalchemy.exc.SQLAlchemyError as e:
        print(f"Erreur SQLAlchemy dans get_ville_meteo_from_db_expr: {e}")
        return []

    return results_list