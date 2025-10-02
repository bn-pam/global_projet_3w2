## Projet ETL, source 3 : Récupération de données météo avec appels API

### --- Inventaire des fichiers ---
* ```api_call_day.py``` est le programme qui va envoyer les requêtes à l'API de meteo pour récupérer les données
* ```pipeline.py``` est le pipeline qui va sauvegarder les données dans un fichier csv
* ```main.py``` est le programme principal qui va appeler les deux programmes précédents
* ```requirements.txt``` contient les librairies nécessaires pour le bon fonctionnement du programme
* ```tests``` contient les fichiers sauvegardés dans 3 formats différents (json, ndjson, csv) (choix à faire)
* ```contours``` est le dossier qui contient les contours INSEE à analyser (dont une version small pour les tests)

### --- Fonctionnement du programme principal ---
Le programme contenu dans ```main.py``` de ce projet se déroule de la manière suivante :

> * Lecture du fichier de contours INSEE, regroupant toutes les villes qui nous intéressent.
> * Pour chaque coordonnée contenu dans le contours INSEE, le programme :
> *  - fait une requête API avec les coordonnées d'une ville (via ``api_call_day.py``)
> *  - récupère les données météo de la ville (via ``api_call_day.py``)
> *  - sauvegarde les données dans un fichier (via ``pipeline.py``)


### --- Pipeline ---
Le pipeline contenu dans ```pipeline.py``` se déroule de la manière suivante :
la réponse API est lue élément par élément, où un dictionnaire correspond aux données d'une ville, et pour chaque élément le programme :

> * récupère les informations météo ville par ville au format json,
> * aplatit toutes les informations des dictionnaires à un même niveau, 
> * en transformant le couple clé valeur en colonnes (noms des clés) contenant des valeurs (valeurs correspondant aux clés),
> * de manière récursive pour prendre en compte tous les niveaux de dictionnaires,
> * pour finalement les sauvegarder dans un fichier csv,

| city_id  | city_name | country | lon    | lat    | population | request_date | date                | sunrise            | sunset             | temp_day | temp_min | temp_max | temp_night | temp_eve | temp_morn | feels_like_day | feels_like_night | feels_like_eve | feels_like_morn | pressure | humidity | weather_main | weather_description | wind_speed | wind_deg | wind_gust | clouds | pop | rain |
|---------|-----------|---------|--------|--------|------------|--------------|---------------------|--------------------|--------------------|----------|----------|----------|------------|---------|----------|---------------|----------------|---------------|---------------|----------|----------|-------------|-------------------|------------|----------|-----------|--------|-----|------|
| 2994928 | Mayet     | FR      | 0.2797 | 47.7645 | 3048       | 2025-02-11   | 2025-02-11 13:00:00 | 2025-02-11 08:11:30 | 2025-02-11 18:14:54 | 4.11     | -1.19    | 7.48     | 6.15       | 5.64    | 0.9      | 1.43          | 4.11            | 3.24          | -0.89          | 1019     | 74       | Clouds      | overcast clouds   | 3.8        | 124      | 5.99      | 87     | 0   | 0    |



### TODO :
> - ✅ script de récupération des données météo
> - ✅ pipeline pour récupérer les données brutes, et transformer les données nettoyées en .json et en .csv
> - ✅ logging pour les erreurs et les logs
> - 🔄 requirements.txt à créer ($ pip freeze > requirements.txt)
> - 🔄 README.md à compléter
> - ✅ optimisation de multithreading pour les appels API
> - ❌ tests unitaires à écrire
> - ❌ tests fonctionnels à écrire
> - ❌ tests d'intégration à écrire
> - ❌ tests de performance à écrire
> - ❌ améliorer le pipeline pour obtenir les noms des mags en plus des adresses

> decorateurs pour les erreurs et les logs : 429, 500, 502,503,504 : numéros d'erreurs à gérer
> logging.info ou logging.error pour les erreurs plutôt que les prints : permet de passer dans les programmes qu'on utilise
> voir si les données histo sont dispo sur un laps de temps court
> intégrer request date dans le pipeline pour différencier la date de la requête de la date de la prévision (à insérer dans les données brutes)

### --- Schéma de la table ---

| Nom du champ        | Type SQL                                                                        | Détails                                         | 
|---------------------|---------------------------------------------------------------------------------|-------------------------------------------------|
| data_id             | 	SERIAL (PostgreSQL) / INT AUTO_INCREMENT (MySQL) / IDENTITY(1,1) (SQL Server)  | 	Clé primaire unique auto-incrémentée           |
| city_id             | 	INT                                                                            | 	identifiant ville                              |
| city_name           | 	VARCHAR(100)                                                                   | 	ville                                          |
| country             | 	VARCHAR(10)                                                                    | 	initiales pays                                 |
| lon                 | 	DECIMAL(9,6)                                                                   | 	coordonnées longitude                          |
| lat                 | 	DECIMAL(9,6)                                                                   | 	coordonnées longitude                          |
| population          | 	INT                                                                            | 	population de la ville en nb d'habitants       |
| request_date        | 	TIMESTAMP                                                                      | 	date de la requête API                         |
| date                | 	TIMESTAMP                                                                      | 	date de la prévision                           |
| sunrise             | 	TIMESTAMP                                                                      | 	date et heure du lever de soleil               |
| sunset              | 	TIMESTAMP                                                                      | 	date et heure du coucher de soleil             |
| temp_day            | 	DECIMAL(2,2)                                                                   | 	température en journée prévue pour cette date  |
| temp_min            | 	DECIMAL(2,2)                                                                   | 	température minimale prévue pour cette date    |
| temp_max            | 	DECIMAL(2,2)                                                                   | 	température maximale prévue pour cette date    |
| temp_night          | 	DECIMAL(2,2)                                                                   | 	température la nuit prévue pour cette date     |
| temp_eve            | 	DECIMAL(2,2)                                                                   | 	température en soirée prévue pour cette date   |
| temp_morn           | 	DECIMAL(2,2)                                                                   | 	température le matin prévue pour cette date    |
| feels_like_day      | 	DECIMAL(2,2)                                                                   | 	ressenti en journée prévu pour cette date      |
| feels_like_night    | 	DECIMAL(2,2)                                                                   | 	ressenti la nuit prévu pour cette date         |
| feels_like_eve      | 	DECIMAL(2,2)                                                                   | 	ressenti en soirée prévu pour cette date       |
| feels_like_morn     | 	DECIMAL(2,2)                                                                   | 	ressenti le matin prévu pour cette date        |
| pressure            | 	INT                                                                            | 	pression atmosphérique (unité : hPa)           |
| humidity            | 	INT                                                                            | 	indice d'humidité de 0 à 100                   |
| weather_main        | 	VARCHAR(100)                                                                   | 	titre du temps prévu                           |
| weather_description | 	VARCHAR(100)                                                                   | 	description du temps prévu                     |
| wind_speed          | 	DECIMAL(2,2)                                                                   | 	vitesse du vent par défaut en m/s              |
| wind_deg            | 	INT                                                                            | 	direction du vent en degrés                    |
| wind_gust           | 	DECIMAL(2,2)                                                                   | 	vitesse du vent en rafale                      |
| clouds              | 	INT                                                                            | 	probabilité de nuages (entre 0 et 100)         |
| pop                 | 	INT                                                                            | 	probabilité de précipitation (entre 0 et 100)  |
| rain                | 	INT                                                                            | 	précipitations en mm                           |





📂 Structure du projet

> /meteo_get
> 
> │── /data 
> 
> │── __init__.py            # fichier d'initialisation du module
> 
> │── main.py                   # Point d'entrée du programme
> 
> │── config.py                 # configuration du projet (paramètres de requêtes, dates, etc.)
> 
> │── api_call_day.py           # récupération des données météo en requête API
> 
> │── pipeline.py               # Traitement et collecte des données
> 
> │── requirements.txt          # Librairies nécessaires
> 
> └── README.md                 # Documentation


1️⃣ main.py (Point d'entrée du script)
Contient trois appel de fonctions principales :

* load_coordinates_from_csv(): Récupère toutes les coordonnées GPS des villes souhaitées.
* call_api() : Appelle l'API pour chaque coordonnée et enregistre les données dans une liste.
* save_results_to_csv() : Enregistre les données de la liste dans un fichier CSV.

2️⃣ api_call_day.py (Appel de l'API)
Gère l'appel à l'API OpenWeatherMap pour récupérer les données météo.
Il utilise la bibliothèque requests pour envoyer des requêtes HTTP et récupérer les données au format JSON.
Il est important de noter que l'API OpenWeatherMap nécessite une clé API valide pour fonctionner. Cette clé doit être stockée dans un fichier .env pour des raisons de sécurité.
Le fichier .env doit contenir la clé API sous la forme suivante :
```
API_KEY=your_api_key_here
```
Le fichier .env doit être placé dans le même répertoire que le script Python.
Le code utilise la bibliothèque dotenv pour charger la clé API à partir du fichier .env. 
Assurez-vous d'installer la bibliothèque dotenv si vous ne l'avez pas déjà fait.


2️⃣ config.py (Centralisation des configurations)
Permet de modifier facilement les paramètres d'extraction des données météo en séparation des préoccupations, notamment : 
- URL de l'API
- Clé API (appelée depuis le .env)
- Paramètres de la requête
- durée de la prévision
- système d'unités (métrique ou impérial)

3️⃣ pipeline.py (transformation des données)
Gère l'extraction des URLs et le scraping des magasins.

save_results_to_csv () : fonction qui permet d'enregistrer les données de la liste dans un fichier CSV
définir les header des colonnes du csv, aplatir les données structurées, transformer les date au format unix en timestamp, 
et enregistrer les données dans un fichier CSV.


✅ Modularité → Facile d’ajouter d'autres fonctions.
✅ Lisibilité → Séparation claire des responsabilités.
✅ Facilité de maintenance → Chaque partie peut être modifiée indépendamment.