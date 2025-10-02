import pandas as pd
import os

# Créer le dossier si inexistant
os.makedirs("../downloaded_files", exist_ok=True)

# Charger le JSON
df = pd.read_json("../downloaded_files/deces-2025-m01.json")

# Sauvegarder en CSV
df.to_csv("downloaded_files/deces-2025-m01.csv", index=False)
