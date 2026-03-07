# Documentation pour Docker

# créer mon image docker via docker compose

## 0. (re)créer l'image avec docker compose : 
> aller à la racine où se trouve le docker-compose.yaml

`cd app_fast_api/`
`docker compose build`

> optionnel : ajouter le flag --no-cache pour forcer la reconstruction de l'image sans utiliser le cache des étapes précédentes
`docker compose build --no-cache `

## une fois l'image créée, la pousser sur le repo dockerhub
## 1. Trouver l'ID ou le nom de l'image créée par compose
`docker images`

## 2. Tagger mon image : 
`docker tag <IMAGE_ID> <USER_DOCKER>/<NOM_PROJET>:v1`

## 3. se connecter à docker hub via la CLI
`docker login`

## 4. Push mon image sur le repo docker hub
`docker push NomCompteDockerhub/nom_image:v1`

## 5. Déployer (instancier) mon image via Azure containers

### 5.1 se connecter à azure via la CLI
`az login`

### 5.2 enregistrer son mot de passe docker dans une variable d'environnement locale
read -s DOCKER_PASSWORD 
> taper son mot de passe docker

### 5.3 créer un conteneur azure via l'image docker hébergée sur docker hub, en passant les variables d'environnement nécessaires au fonctionnement de l'API
### astuce : si les mdp a un $ il faut mettre des simple quotes ' ' autour du mdp, exemple ici pour DB_PASSWORD

`az container create \
  --resource-group <nom-du-groupe-de-ressources> \
  --name <nom-du-conteneur> \
  --image <ton-user-dockerhub>/mongo:<ton-tag> \
  --cpu 1 \
  --memory 2 \
  --registry-login-server index.docker.io \
  --registry-username <mon-login-docker-hub> \
  --registry-password $DOCKER_PASSWORD \
  --dns-name-label <un-nom-unique-dns> \
  --ports 8000 \
  --os-type Linux \
  --environment-variables DB_HOST=monserveursql.database.windows.net \
DB_NAME=Mabasededonnees \
DB_USER=monuser \
DB_PASSWORD='Monpa$$word' \
DB_DRIVER="ODBC Driver 17 for SQL Server" \
DB_PORT=1433 \
API_KEY="monMotdepasseAPI"
`

### 5.4 si l'app est déployée avec dagster (pull de l'image docker de dagster) vers Azure container instances
- vérifier que les variables d'environnement nécessaires au fonctionnement de dagster sont aussi passées lors du déploiement du conteneur, exemple :
- version de l'image docker utilisée pour le déploiement : `monuser/monimage:v2` (ou v3 etc.) elle doit correspondre à la version de l'image docker qui a été construite et poussée sur docker hub.

## 6.1 vérifier le déploiement :
az container show --resource-group <nom-du-groupe-de-ressources> --name <nom-du-conteneur> --query ipAddress.fqdn

## 6.2 vérifier le déploiement via dagster : 
- une tache dagster vérifie la disponibilité de l'API en faisant un test via curl ou navigateur
- la tâche dagster doit répondre que l'API est bien disponible, avec un code de status 200, et que la documentation de l'API est accessible via http://<fqdn-obtenu>:8000/docs

## 7. une fois l'ip récupérée, faire un test via curl ou navigateur :
curl http://<fqdn-obtenu>:8000/docs

## annexe : debuguer l'API une fois déployée sur azure container instances :
az container logs --resource-group <nom-du-groupe-de-ressources> --name <nom-du-conteneur>


## tests : (local) vérifier que le docker est bien présent et son nom :
>* pour obtenir les noms des images des conteneurs locaux ou bien les conteneurs id : 
`docker ps`

>* pour accéder à l'intérieur du conteneur :
`docker exec -it <nom-conteneur-ou-id> sh`

>* pour vérifier le contenu du .env une fois dans mon docker :
`env`

>* là le docker retourne tous les variables d'environnement, il faut vérifier que toutes les variables sont bien présentes et que les valeurs sont correctes.