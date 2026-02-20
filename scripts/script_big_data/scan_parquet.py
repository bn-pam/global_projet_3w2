# SCRIPT DE PREUVE POUR LE JURY
import pyarrow.parquet as pq
import json

nom_fichier = "meteo_FRANCE_doc_integree.parquet"

print(f"--- INSPECTION DU FICHIER : {nom_fichier} ---")

# Lecture des métadonnées SEULEMENT (c'est instantané, pas besoin de lire les données)
fichier = pq.read_table(nom_fichier)
meta = fichier.schema.metadata

# Vérification
if b'm_france_doc' in meta:
    print("✅ Documentation interne DÉTECTÉE !")

    # Décodage
    doc_json = json.loads(meta[b'm_france_doc'].decode('utf-8'))

    print("\nExemple de définitions extraites du fichier :")
    print(f"- RR  : {doc_json['COLONNES'].get('RR')}")
    print(f"- FFM : {doc_json['COLONNES'].get('FFM')}")
    print(f"- Note Qualité : {doc_json['NOTE']}")
else:
    print("❌ Pas de documentation trouvée.")