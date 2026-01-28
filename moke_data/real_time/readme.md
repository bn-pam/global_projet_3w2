Ce module permet de générer de la donnée moquée en temps réel pour microsoft fabric.
Il génère des données de type JSON.
Ici les données moquées sont des données de stocks pour Leroy Merlin.

## prérequis 
- Avoir un compte Microsoft Azure
- Avoir un namespace Azure Event Hub + un Event Hub dans le namespace (avec les droits d'envoi sur l'Event Hub)
- Avoir un compte Microsoft Fabric avec un workspace 
- avoir un eventhouse dans le workspace Microsoft Fabric
- créer un eventstream dans le workspace Microsoft Fabric (avec comme source le namespace eventhub azure créée précédemment)

### modules python
time
json
random

### librairies
pip install azure-eventhub


