## aide pour Docker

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