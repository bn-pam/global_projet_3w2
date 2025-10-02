
## Projet ETL, source 2 : Scraping de données,  avec Selenium
### --- Inventaire des fichiers ---
* ```main.py``` est le fichier principal du scraper
* ```config.py``` est le fichier de configuration du scraper
* ```mag_list``` est le programme qui va scraper la page récap magasin html et en faire un fichier csv (magasins.csv)
* ```magasins.csv``` contient la liste des urls des pages à scraper (disponible après scraping du plan de site)
* ```mag_url_scrap.py``` est le programme qui va lire le csv et scraper les pages magasins
* ```user_agent_list.csv``` contient la liste de 1000 user-agents à utiliser
* ```mags.json``` est l'output du scraping (l'ensemble des résultats du scraping brut), disponible uniquement après le scraping des url de chaque magasin
* ```pipeline_mag.py``` est le programme qui va lire le fichier json et transformer les données en csv
* ```data_magasins.csv``` est le fichier csv contenant les données magasin semi-structurées (non typées) mais propres, 
il n'est disponible qu'une fois le programme (scrapings et pipeline) exécutés
* ```ìnsertion.py``` est le programme qui va insérer les données dans une base de données
* ```README.md``` est le fichier de documentation du programme, que vous lisez actuellement
* ```requirements.txt``` est le fichier qui contient les librairies nécessaires pour exécuter le programme

### --- Scraping page Tous les magasins---
Le scraping contenu dans ```mag_list.py``` dans ce projet se déroule de la manière suivante :

Un user agent est obtenu de manière aléatoire dans le fichier ```user_agent_list.csv```,
puis le navigateur chrome est lancé avec ce user agent.

L'url principale de la liste des magasins est ouverte et lue ligne par ligne,
et pour chaque lien de magasin le programme :

> * trouve une url d'un magasin grâce à son xpath,
> * récupère le nom et l'url de la page du magasin,
> * l'inscrit dans un fichier csv : ```magasins.csv```,
> * scrolle dans la page pour simuler un comportement humain et permettre la lecture de la page

puis le scraping de cette page reprend avec le même user agent pour chaque lien de magasin trouvé.
A la fin du scraping de la page récap magasin, le fichier ```magasins.csv``` est généré et contient l'ensemble des urls des pages magasins.

### --- Scraping page magasin ---
Le scraping contenu dans ```url_scrap.py``` dans ce projet se déroule de la manière suivante :
le fichier ```magasins.csv``` est lu ligne par ligne, et pour chaque ligne le programme :

> * récupère l'url de la page à scraper,
> * récupère un user agent aléatoire dans le fichier ```user_agent_list.csv```,
> * (re)démarre chrome avec un nouveau user-agent aléatoire choisi dans la liste,
> * lance le scraping de la page avec l'url et le user agent,
> * récupère le contenu de la page,
> * extrait les informations nécessaires (les adresses brutes des magasins et numéro de téléphone),
> * stocke ces informations (adresses brutes et tel) dans un dictionnaire,
> * ajoute ce dictionnaire à une liste,
> * écrit cette liste dans un fichier json : ```mags.json```,
> * quitte le navigateur chrome

puis le scraping recommence ces étapes pour chaque ligne du csv`
A la fin du scraping, le fichier ```mags.json``` est généré et contient l'ensemble des résultats du scraping brut.

### --- Pipeline ---
Le pipeline contenu dans ```pipeline_mag.py``` dans ce projet se déroule de la manière suivante :
le fichier ```mags.json``` est lu dictionnaire par dictionnaire, où un dictionnaire correspond aux données d'un 
magasin, et pour chacun le programme :

> * récupère le nom (adresse complète avec téléphone) et l'url du magasin,
> * récupère les informations nécessaires (les adresses brutes des magasins et numéro de téléphone),
> * extrait le numéro de téléphone, le code postal, la ville, et l'adresse
> * écrit cette liste de magasins semi-structurée dans un fichier csv : ```data_magasins.csv```,

| Adresse                                 | Code Postal | Ville      | Téléphone           | URL                                                                                      |
|-----------------------------------------|-------------|------------|---------------------|------------------------------------------------------------------------------------------|
| 460 rue Auguste Biblocq, Route de Berck | 62155       | Merlimont  | +33 3 21 89 66 00   | https://www.leroymerlin.fr/magasins/merlimont-le-touquet-paris-plage.html|
| 10 rue de Paris                         | 75001       | Paris      | +33 1 23 45 67 89   | https://www.leroymerlin.fr/magasins/paris.html|

### TODO :
> - ✅ script de scraping de la page récap magasin (xml ou html) (13 min)
> - ✅ script de scraping pour les pages magasin (<2h)
> - ✅ pipeline pour récupérer les données brutes, et transformer les données nettoyées en .csv
> - ❌ pipeline ou script pour nettoyer les données brutes et les transformer en données structurées
> - ⚠️ pipeline ou script pour créer une BDD {à tester}
> - ⚠️ script d'insertion des données dans la base de données {à tester}
> - 🔄 requirements.txt à créer ($ pip freeze > requirements.txt)
> - 🔄 README.md à compléter
> - ❌ tests unitaires à écrire
> - ❌ tests fonctionnels à écrire
> - ❌ tests d'intégration à écrire
> - ❌ tests de performance à écrire
> - ❌ factoriser en CRUD
> - ❌ améliorer le pipeline pour obtenir les noms des mags en plus des adresses

### --- Schéma de la BDD ---


| Nom du champ | Type SQL | Détails      | 
|--------------|----------|--------------|
|id|	SERIAL (PostgreSQL) / INT AUTO_INCREMENT (MySQL) / IDENTITY(1,1) (SQL Server)|	Clé primaire unique auto-incrémentée|
|adresse|	VARCHAR(255)|	Adresse postale complète|
|code_postal|	VARCHAR(10)|	Peut contenir des formats variés (75001, H3Z 2Y7, etc.)|
|ville|	VARCHAR(100)|	Nom de la ville|
|telephone|	VARCHAR(20)|	Permet d'inclure des indicatifs internationaux (+33, +1, etc.)|
|url|	TEXT (PostgreSQL) / VARCHAR(2083) (MySQL, SQL Server)|	URL des magasins (2083 est la longueur max des URLs en HTTP)|


📂 Structure cible du projet

```
/leroymerlin_scraper

│── /scraper 
│   │── __init__.py
│   │── main.py              # Point d'entrée du scraping et insertion en BDD
│   │── config.py            # Configuration (URLs, chemins, accès DB, etc.)
│   │── mag_list.py          # Scraping des pages du plan de site
│   │── mag_url_scrap.py     # Scraping des pages des magasins
│   │── pipeline_mag.py      # Traitement et collecte des données
│   │── driver.py            # Configuration du WebDriver
│
│── /database                # Nouveau dossier pour la gestion de la base de données
│   │── __init__.py
│   │── db_connection.py      # Gestion de la connexion à PostgreSQL
│   │── db_setup.py           # Création des tables et schéma
│   │── db_insert.py          # Insertion des données JSON et CSV
│
│── /data                    # Stockage des fichiers CSV et JSON
│   │── magasins.json
│   │── magasins.csv
│
│── requirements.txt         # Librairies nécessaires
│── .env                     # Variables d’environnement (credentials DB, config Selenium)
│── README.md                # Documentation du projet
```

🎯 Pourquoi cette architecture ?
✅ Modularité → Facile d’ajouter d'autres scripts.
✅ Lisibilité → Séparation claire des responsabilités.
✅ Facilité de maintenance → Chaque partie peut être modifiée indépendamment.
✅ Réutilisabilité → Les utilitaires (functions.py) peuvent être utilisés dans d'autres projets.