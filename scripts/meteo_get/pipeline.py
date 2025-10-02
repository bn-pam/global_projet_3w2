import csv
import json
from datetime import datetime, timezone

# this function to flatten a dictionary into a unique key_value
def flatten_dict(d, parent_key="", sep="_"): # aplatit un dictionnaire en clé_valeur unique
    """Aplatit un dictionnaire en clé_valeur unique"""
    items = [] # Pour stocker les éléments aplatits
    for k, v in d.items(): # itérer sur les éléments du dictionnaire
        new_key = f"{parent_key}{sep}{k}" if parent_key else k # créer une nouvelle clé avec ses sous-clés
        if isinstance(v, dict): # si la valeur rencontrée est elle-meme est un dictionnaire
            items.extend(flatten_dict(v, new_key, sep=sep).items()) # aplatir le dictionnaire
        elif isinstance(v, list): # si la valeur est une liste
            if len(v) > 0 and isinstance(v[0], dict):  #si la longueur de la liste est supérieure à 0 et que le premier élément est un dictionnaire
                for i, item in enumerate(v): # itérer sur les éléments de la liste
                    items.extend(flatten_dict(item, f"{new_key}", sep=sep).items()) # aplatir le dictionnaire sur le modèle : nouvelle_clé + index + sous-clé + valeur du dictionnaire
            else:  # si la liste est vide ou que le premier élément n'est pas un dictionnaire
                items.append((new_key, v)) # ajouter la clé et la valeur à la liste
        else: # Valeur simple (pas un dictionnaire ni une liste)
            items.append((new_key, v)) # ajouter la clé et la valeur à la liste
    return dict(items) # retourner les éléments aplatits sous forme de dictionnaire

## this function to save the results in a CSV file, not cleaned
def save_results_to_csv2(results, filename): # save the results in a CSV file
    """Transforme et enregistre les données météo en CSV"""
    all_rows = [] # Pour stocker toutes les lignes
    fieldnames = set()  # Pour collecter toutes les clés uniques

    for result in results: # itérer sur les résultats
        city_info = flatten_dict(result["city"]) # aplatir les informations de la ville

        for day_data in result["list"]: # itérer sur les données de chaque jour
            day_flat = flatten_dict(day_data) # aplatir les données du jour

            # Ajouter des valeurs vides pour les champs manquants (comme 'snow')
            day_flat['snow'] = day_flat.get('snow', '')  # Si 'snow' est absent, l'ajouter avec une valeur vide

            row = {**city_info, **day_flat} # Fusionner les informations de la ville et les données du jour
            all_rows.append(row) # Ajouter la ligne à la liste

            # Ajouter les clés de cette ligne aux fieldnames
            fieldnames.update(row.keys())  # On garantit que toutes les clés sont présentes

    # Convert 'fieldnames' in a list in order
    fieldnames = list(fieldnames)

    # Write in CSV
    with open(filename, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

## this function to save the results in a CSV file, but cleaned
def save_results_to_csv(results, filename):
    with (open(filename, mode='w', encoding='utf-8') as file):
        headers = [
            'commune', 'code_postal', 'coord_lon', 'coord_lat', 'population', 'request_date', 'date', 'sunrise', 'sunset',
            'temp_day', 'temp_min', 'temp_max', 'temp_night', 'temp_eve', 'temp_morn', 'timezone',
            'feels_like_day', 'feels_like_night', 'feels_like_eve', 'feels_like_morn',
            'pressure', 'humidity', 'weather_main', 'weather_description', 'weather_id',
            'wind_speed', 'wind_deg', 'wind_gust', 'clouds', 'pop', 'rain', 'snow'
        ]
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()

        for daily_data in results:
            city_info = daily_data["city"]
            request_date = datetime.now().strftime('%Y-%m-%d')
            for daily_data_entry in daily_data["list"]:
                # Extraire les informations pour chaque jour de prévision
                date = datetime.fromtimestamp(daily_data_entry["dt"]).strftime('%Y-%m-%d')
                sunrise = datetime.fromtimestamp(daily_data_entry["sunrise"])#.strftime('%H:%M:%S')
                # heure du lever du soleil
                sunset = datetime.fromtimestamp(daily_data_entry["sunset"])#strftime('%H:%M:%S')
                # heure du coucher du soleil
                # Vérification de la clé "weather" pour accéder à "main" et "description"
                weather_main = daily_data_entry["weather"][0]["main"] if daily_data_entry["weather"] else None
                weather_description = daily_data_entry["weather"][0]["description"] if daily_data_entry["weather"] else None
                weather_id = daily_data_entry["weather"][0]["id"] if daily_data_entry["weather"] else None
                # Vérification de la présence de "rain"
                rain = daily_data_entry.get("rain", 0) if isinstance(daily_data_entry.get("rain"),dict) else daily_data_entry.get("rain", 0)
                snow = daily_data_entry.get("snow", 0) if isinstance(daily_data_entry.get("snow"),dict) else daily_data_entry.get("snow", 0)

                row = {
                    "commune": city_info["commune"], # nom de la ville (info envoyée en source)
                    "code_postal": city_info["code_postal"], # code postal de la ville (info envoyée en source)
                    "population": city_info["population"],
                    "timezone": city_info["timezone"],  # décalage horaire en secondes par rapport à UTC
                    "coord_lon": city_info["coord"]["lon"],
                    "coord_lat": city_info["coord"]["lat"],
                    "request_date": request_date, # date de la requête
                    "date": date,  # date de la prévision
                    "sunrise": sunrise,  # heure du lever du soleil
                    "sunset": sunset,  # heure du coucher du soleil
                    "temp_day": daily_data_entry["temp"]["day"],
                    "temp_min": daily_data_entry["temp"]["min"],
                    "temp_max": daily_data_entry["temp"]["max"],
                    "temp_night": daily_data_entry["temp"]["night"],
                    "temp_eve": daily_data_entry["temp"]["eve"],
                    "temp_morn": daily_data_entry["temp"]["morn"],
                    "feels_like_day": daily_data_entry["feels_like"]["day"],
                    "feels_like_night": daily_data_entry["feels_like"]["night"],
                    "feels_like_eve": daily_data_entry["feels_like"]["eve"],
                    "feels_like_morn": daily_data_entry["feels_like"]["morn"],
                    "pressure": daily_data_entry["pressure"],
                    "humidity": daily_data_entry["humidity"],
                    "weather_main": weather_main,
                    "weather_description": weather_description,  # description de la météo
                    "weather_id": weather_id,  # identifiant de la météo
                    "wind_speed": daily_data_entry["speed"],  # vitesse du vent en m/s
                    "wind_deg": daily_data_entry["deg"],  # direction du vent en degrés
                    "wind_gust": daily_data_entry["gust"],  # rafales de vent en m/s
                    "clouds": daily_data_entry["clouds"],  # couverture nuageuse en %
                    "pop": daily_data_entry["pop"],  # probabilité de précipitation entre 0 et 1
                    "rain": rain,  # précipitations, défaut à 0 si non trouvé
                    "snow": snow  # neige, défaut à 0 si non trouvé
                }
                writer.writerow(row)
    return filename  # retourner le nom du fichier créé

def save_results_to_json(results, filename): # save the results in a JSON file
    with open(filename, mode='w', encoding='utf-8') as file: # open the file in write mode
        json.dump(results, file, ensure_ascii=False, indent=4) # write the results in the file


def save_results_to_ndjson(results, filename): # save the results in a NDJSON file
    with open(filename, mode='w', encoding='utf-8') as file: # open the file in write mode
        for i, result in enumerate(results): # enumerate to get the index of the result
            json.dump(result, file, ensure_ascii=False) # write the result in the file
            file.write("\n") # add a new line after each result