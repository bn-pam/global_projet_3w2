## aide pour Docker

## recréer l'image avec docker compose : 
> aller à la racine où se trouve le docker-compose.yaml
`docker compose build`

## une fois l'image créée, la pousser sur le repo dockerhub
# 1. Trouver l'ID ou le nom de l'image créée par compose
docker images

# 2. Lui donner un tag (exemple)
# 2.a exemple pour azure container registry (équiv docker hub mais azure)
# chercher mon ACR dans celles qui existent
az acr list --output table
# tagger mon image
docker tag monimagedocker:latest <MonRegistry>.azurecr.io/monimagedocker:v1

# 2.b exemple pour docker hub
docker login
# Tagger mon image : 
docker tag <IMAGE_ID> <USER_DOCKER>/<NOM_PROJET>:v1

# 3. Push
# azure ACR
docker push <TonRegistry>.azurecr.io/nom_image:v1 #(pour azure)
# docker hub
docker push NomCompteDockerhub/nom_image:v1

# 4. déploiement via Azure containers
read -s DOCKER_PASSWORD 
> taper son mot de passe docker

az container create \
  --resource-group <nom-du-groupe-de-ressources> \
  --name <nom-du-conteneur> \
  --image <ton-user-dockerhub>/mongo:<ton-tag> \
  --registry-login-server index.docker.io \
  --registry-username <ton-login-docker-hub> \
  --registry-password $DOCKER_PASSWORD \
  --dns-name-label <un-nom-unique-dns> \
  --ports 8000
  --environment-variables variable1=valeur1 \
"variable2 = valeur 2 si besoin espace" \
motdepasse="motdepasse" \ 

(si le mdp a un $ il faut mettre des simple quotes)


### lancement grâce à docker compose et vérifications locales du docker :

#### exécuter le conteneur grâce à docker compose (attention le mdp est avec des guillemets simples en cas de caractères spéciaux) : 
>`DB_HOST="Monserveur" \                                  
DB_NAME="Madatabase" \
DB_USER="Monlogin" \
DB_PASSWORD='Monmotdepassecomplexe$%' \
DB_DRIVER="Nomdemondriverdatabase" \
DB_PORT="Monport" \
API_KEY="Monmotdepasseapi" \
docker-compose up`

#### vérifier que le docker est bien présent et son nom :
>* pour obtenir les noms des images des conteneurs locaux ou bien les conteneurs id : 
`docker ps`

>* pour accéder à l'intérieur du conteneur :
`docker exec -it <nom-conteneur-ou-id> sh`

>* pour vérifier le contenu du .env une fois dans mon docker :
`env`

>* là le docker retourne tous les variables d'environnement, il faut vérifier que toutes les variables sont bien présentes et que les valeurs sont correctes.