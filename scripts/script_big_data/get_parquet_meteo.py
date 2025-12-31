import pandas as pd
import requests
import gzip
import shutil
import os
import json
import pyarrow as pa
import pyarrow.parquet as pq
from dotenv import load_dotenv

# --- Imports relatifs depuis le config.py du même dossier ---
from .config import (
    repertoire,
    subrepertoire,
    datedoc,
    URL_TEMPLATE,
    DEPARTEMENTS,
    DOC_METEO,
    DATE_DEBUT
)

load_dotenv()


def main():
    """
    Script principal de récupération et consolidation des données météo en Parquet.
    """
    # 1. Définition des chemins via le config
    filename = f"meteo_bigdata_{datedoc}.parquet"

    # Construction des chemins complets
    # Local : data/meteo_bigdata_2024-05-30.parquet
    local_path = os.path.join(repertoire, filename)

    # Distant : data/histo_meteo/meteo_bigdata_2024-05-30.parquet
    distant_path = os.path.join(repertoire, subrepertoire, filename)

    # S'assurer que le répertoire local existe
    os.makedirs(repertoire, exist_ok=True)

    print(f"--- Début de la génération du fichier Parquet : {local_path} ---")

    all_dataframes = []

    # 2. Boucle sur les départements (Imports depuis config)
    for code_dept in DEPARTEMENTS:
        url = URL_TEMPLATE.format(code=code_dept)
        # Fichiers temporaires (on les met dans le répertoire data pour éviter de polluer la racine)
        fichier_gz = os.path.join(repertoire, f"temp_{code_dept}.csv.gz")
        fichier_csv = os.path.join(repertoire, f"temp_{code_dept}.csv")

        print(f"[{code_dept}]", end=" ", flush=True)

        try:
            # Téléchargement
            with requests.get(url, stream=True) as r:
                if r.status_code == 404:
                    print("❌ (Skip)", end=" ")
                    continue
                r.raise_for_status()
                with open(fichier_gz, 'wb') as f:
                    shutil.copyfileobj(r.raw, f)

            # Décompression
            with gzip.open(fichier_gz, 'rb') as f_in:
                with open(fichier_csv, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            # Lecture Pandas
            df = pd.read_csv(fichier_csv, sep=';', low_memory=False)

            col_date = 'AAAAMMJJ' if 'AAAAMMJJ' in df.columns else 'DATE'
            if col_date in df.columns:
                df['AAAAMMJJ'] = pd.to_datetime(df[col_date], format='%Y%m%d', errors='coerce')
                # Utilisation de la constante DATE_DEBUT du config
                df_filtre = df[df['AAAAMMJJ'] >= DATE_DEBUT].copy()

                if not df_filtre.empty:
                    df_filtre['CODE_DEPT'] = code_dept
                    all_dataframes.append(df_filtre)
                    print("✅", end=" ")
                else:
                    print("⚠️ (Vide)", end=" ")

        except Exception as e:
            print(f"❌ Err: {e}", end=" ")

        finally:
            # Nettoyage
            if os.path.exists(fichier_gz): os.remove(fichier_gz)
            if os.path.exists(fichier_csv): os.remove(fichier_csv)

    print("\n\n--- 🏗️ Consolidation et documentation ---")

    if len(all_dataframes) > 0:
        df_final = pd.concat(all_dataframes, ignore_index=True)
        print(f"Volume total : {len(df_final):,} lignes.")

        # Conversion et documentation (DOC_METEO vient du config)
        table = pa.Table.from_pandas(df_final)
        custom_meta = table.schema.metadata or {}
        custom_meta[b'm_france_doc'] = json.dumps(DOC_METEO, ensure_ascii=False).encode('utf-8')
        custom_meta[b'projet_source'] = b'ETL Meteo France Exam 2025'

        table_documentee = table.replace_schema_metadata(custom_meta)

        # Sauvegarde au chemin local
        pq.write_table(table_documentee, local_path, compression='snappy')

        print(f"🏆 SUCCÈS ! Fichier généré : {local_path}")

        # Retour pour Dagster
        return {
            "local_file_path_parquet": local_path,
            "distant_file_path_parquet": distant_path
        }

    else:
        error_msg = "❌ Aucune donnée n'a pu être récupérée."
        print(error_msg)
        raise ValueError(error_msg)


if __name__ == "__main__":
    main()