import csv
import json
import re

# Programme pour convertir un schéma CSV en schéma BigQuery JSON

# Fonction pour parser les champs STRUCT imbriqués
def parse_struct(struct_definition):
    """Transforme une définition STRUCT en liste de champs BigQuery, en gérant les STRUCT imbriqués."""
    fields = []

    # Supprimer STRUCT<> et extraire le contenu
    struct_content = struct_definition[7:-1]  # Enlever "STRUCT<" et ">"

    # Regex pour détecter les STRUCT imbriqués
    pattern = re.compile(r"(\w+):(STRUCT<[^>]+>|[A-Z]+)")

    for match in pattern.finditer(struct_content):
        name, field_type = match.groups()
        field_type = field_type.strip().upper()

        # Vérifier si c'est un STRUCT imbriqué
        if field_type.startswith("STRUCT<"):
            fields.append({
                "name": name.lower(),
                "type": "STRUCT",
                "mode": "NULLABLE",
                "fields": parse_struct(field_type)  # Appel récursif
            })
        else:
            fields.append({
                "name": name.lower(),
                "type": field_type,
                "mode": "NULLABLE"
            })

    return fields

# fonction pour parser le csv contenant le schéma
def parse_csv_schema(csv_file):
    """Lit un fichier CSV et construit un dictionnaire de schéma BigQuery."""
    schema = {}

    with open(csv_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            column_path = row["col_name"].split(".")
            column_type = row["data_type"].strip().upper()
            column_desc = row["comment"].strip()  # Conserver la description originale
            column_mode = "NULLABLE"  # Par défaut

            # Vérifier si c'est une STRUCT avec la notation STRUCT<...>
            is_struct = column_type.startswith("STRUCT<") and column_type.endswith(">")

            # Construire la hiérarchie des STRUCT
            current_level = schema
            for i, part in enumerate(column_path):
                if part not in current_level:
                    if i == len(column_path) - 1:  # Dernier élément = vraie colonne
                        if is_struct:
                            current_level[part] = {"description": column_desc, "mode": column_mode, "type": "STRUCT",
                                                   "fields": parse_struct(column_type)}
                        else:
                            current_level[part] = {"description": column_desc, "mode": column_mode, "type": column_type}
                    else:  # STRUCT intermédiaire
                        current_level[part] = {}
                current_level = current_level[part]

    return schema

# Fonction pour convertir le schéma en format BigQuery JSON
def convert_to_bq_schema(schema_dict):
    """Convertit un dictionnaire en format JSON BigQuery récursivement."""
    bq_schema = []

    for name, details in schema_dict.items():
        if isinstance(details, dict) and "type" in details:
            field_def = {}

            # Mettre "description" en premier, puis "mode", "name" en minuscule, et "type"
            if "description" in details:
                field_def["description"] = details["description"]

            field_def["mode"] = details["mode"]

            # Convertir "name" en minuscule
            field_def["name"] = name.lower()

            field_def["type"] = details["type"]

            # Ajouter les champs imbriqués si type STRUCT
            if details["type"] == "STRUCT":
                field_def["fields"] = details["fields"]

            bq_schema.append(field_def)
        else:
            field_def = {
                "description": details["description"],
                "mode": "NULLABLE",
                "name": name.lower(),  # Convertir le nom en minuscule
                "type": "STRUCT",
                "fields": convert_to_bq_schema(details)
            }
            bq_schema.append(field_def)

    return bq_schema


def main() :
    # Conversion du schéma CSV en schéma BigQuery JSON
    csv_filename = "list_prices.csv"
    schema_dict = parse_csv_schema(csv_filename)
    bq_schema = convert_to_bq_schema(schema_dict)

    schema_metadata = {
        "schema": {
            "fields": bq_schema
        }
    }

    # Sauvegarde en fichier JSON
    json_filename = "list_prices.json"
    with open(json_filename, "w", encoding="utf-8") as json_file:
        json.dump(schema_metadata, json_file, indent=2)

    print(f"✅ Schéma généré et sauvegardé dans {json_filename}")

if __name__ == "__main__":
    main()
