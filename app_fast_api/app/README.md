### Documentation de l'API
Ce document est la documentation de l'API rest. 
Il contient les informations nécessaires pour comprendre l'API, l'installer et s'en servir.

### Objectifs de l'API
- Mettre à disposition de chaque magasin des données de catégorie produit relatives à sa météo
dans le but de mieux orienter son offre (en fonction des conditions météorologiques qui l'affectent géographiquement).
- obtenir la météo par magasin
- obtenir la météo par catégorie produit


### Benchmarking et choix techniques
- **FastAPI** a été choisi pour sa rapidité d'exécution et sa facilité de mise en place.
- **SQLAlchemy** a été choisi pour sa facilité d'utilisation et sa compatibilité avec FastAPI et Azure SQL.
- **Pydantic** a été choisi pour sa simplicité et sa compatibilité avec FastAPI.

| Caractéristique | FastAPI                    | Flask                        | Django REST Framework (DRF) |
| :-------------- |:---------------------------| :--------------------------- |:----------------------------|
| **Type** | Microframework API moderne | Microframework généraliste   | Toolkit API sur Django      |
| **Performance** | +++ Très Élevée            | + Modérée                    | ++ Bonne                    |
| **Async** | Natif                      | Supporté                     | Supporté (via Django)       |
| **Validation** | Intégrée (Pydantic)        | Extensions                   | Intégrée (Serializers)      |
| **Docs API** | Auto (OpenAPI)             | Extensions                   | Intégrée + Extensions       |
| **Courbe App.** | Facile -> Modérée          | Très Facile                  | Modérée -> Élevée (Django)  |
| **Écosystème** | Actif, Croissant           | Mature, Large                | Mature, Très Large (Django) |
| **Forces** | Perf, Types, Async, Docs   | Simplicité, Flexibilité      | Intégration Django, Complet |

### Architecture de l'API
L'API est organisée comme suit : 
- **app** : dossier principal de l'application
- **app/config.py** : configuration de l'API
- **app/main.py** : point d'entrée de l'application
- **app/models.py** : modèles de données
- **app/schemas.py** : schémas de validation des données
- **app/routers.py** : dossier contenant les routes de l'API
- **app/crud.py** : dossier contenant les opérations CRUD
- **app/database.py** : dossier contenant la configuration de la base de données
- **.env** : fichier contenant les variables d'environnement
- **requirements.txt** : fichier contenant les dépendances de l'application
- **README.md** : fichier contenant la documentation de l'application

## Lancer l'API
# Pour lancer l'application 
> aller sur le dossier racine du projet, celui qui contient 'app/'
> exécuter cette commande : 
> > uvicorn app.main:app --reload
> 
> consulter http://127.0.0.1:8000/docs/ pour tester les routes disponibles
>

# sécurisation de l'api
> l'API est sécurisée par un mot de passe.
> Pour accéder à l'API, vous devez fournir un mot de passe dans l'en-tête de la requête.
> Le mot de passe est stocké dans une variable d'environnement appelée 

# déploiement avec docker 

L'image docker ne contient pas le mot de passe source. 
Lors de l'utilisation de l'image il faut utiliser la commande suivante dans votre terminal 
en remplaçant la variable "le_vrai_mot_de_passe" par le vrai mot de passe de l'API (celui qui donne accès 
et auquel doit correspondre celui qui sera renseigné par l'utilisateur).

>docker run -p 8080:8000 -e API_KEY="le_vrai_mot_de_passe" mon-api-image

Cela permet injecter les variables d'environnement lors de la création de l'image docker

# docker push
préalablement taguer l'image locale avec la cmd suivante :
> docker tag mon-api-catmeteo bnpam/projet-catmeteo:latest

puis push l'image docker ainsi taguée : 
> docker push bnpam/projet-catmeteo:latest

# docker pull
pour récupérer l'image docker sur azure, il faut utiliser la commande suivante :
> docker pull bnpam/projet-catmeteo:latest
> 
pour utiliser l'image docker, il faut utiliser la commande suivante (remplacer les "votre..." par vos valeurs) :
["/bin/bash","-c","docker run -d --name mon-api-container -p 8080:8000 
-e DB_HOST=\\\"sqlserverpbo5678.database.windows.net\\\" 
-e DB_USER=\\\"votre_user_db\\\" 
-e DB_PORT=\\\"1433\\\"
-e DB_DRIVER=\\\"ODBC Driver 17 for SQL Server\\\"
-e DB_PASSWORD=\\\"votre_mot_de_passe_db\\\" 
-e DB_NAME=\\\"votre_nom_db\\\" 
-e API_KEY=\\\"votre_cle_api_secrete\\\" mon-api-catmeteo"
]

