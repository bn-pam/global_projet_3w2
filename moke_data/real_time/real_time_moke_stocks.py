import time
import json
import random
from azure.eventhub import EventHubProducerClient, EventData
from load_dotenv import load_dotenv
import os

load_dotenv()  # Charge les variables d'environnement depuis le fichier .env

# Configuration d'Azure Event Hubs
# Remplacez ces valeurs par celles de votre instance Event Hubs
EVENTHUB_CONNECTION_STR = os.getenv("EVENTHUB_CONNECTION_STR")
EVENTHUB_NAME = os.getenv("EVENTHUB_NAME")

# Liste des catégories et des magasins à simuler
categories = ["Peinture", "Outillage", "Jardin", "Luminaires", "Quincaillerie"]
magasins = ["Magasin_Paris_1", "Magasin_Lyon_2", "Magasin_Marseille_3", "Magasin_Lille_4"]


def generate_stock_data():
    """Génère un dictionnaire de données de stock aléatoires pour un magasin."""
    data = {
        "magasin": random.choice(magasins),
        "categorie": random.choice(categories),
        "stock_level": random.randint(0, 100),
        "timestamp": int(time.time() * 1000)  # Timestamp en millisecondes
    }
    return data


def send_data_to_event_hub():
    """Génère des données de stock et les envoie à Azure Event Hubs."""

    # Crée un client producteur Event Hubs
    producer = EventHubProducerClient.from_connection_string(
        conn_str=EVENTHUB_CONNECTION_STR,
        eventhub_name=EVENTHUB_NAME
    )

    with producer:
        while True:
            # Crée un lot d'événements
            event_data_batch = producer.create_batch()

            # Génère les données et les ajoute au lot
            stock_data = generate_stock_data()
            event_data_batch.add(EventData(json.dumps(stock_data)))

            print(f"Envoi des données : {stock_data}")

            # Envoi du lot d'événements à Event Hubs
            producer.send_batch(event_data_batch)

            # Attendre un peu avant d'envoyer la prochaine donnée
            time_to_sleep = random.uniform(0.5, 2.5)
            time.sleep(time_to_sleep)


if __name__ == "__main__":
    print("Début de la simulation de génération de données de stock pour Azure Event Hubs...")
    try:
        send_data_to_event_hub()
    except KeyboardInterrupt:
        print("\nArrêt de la simulation.")
    except Exception as e:
        print(f"Une erreur est survenue : {e}")