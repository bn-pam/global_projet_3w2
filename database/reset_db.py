from db_connection import get_engine
from db_models import Base
# Importe TOUS tes modèles ici pour que SQLAlchemy les trouve
from db_models import Ville, Magasins, DataMeteo, CatProduits, ConditionsMeteo, ProduitConditionMeteo, \
    DataMeteoCondition, StatsClimat


def reset_database():
    engine = get_engine()
    print("⚠️  Attention : Suppression de TOUTES les tables...")

    # C'est cette commande magique qui fait tout le travail
    Base.metadata.drop_all(engine)

    print("✅  Toutes les tables ont été supprimées.")


if __name__ == "__main__":
    reset_database()