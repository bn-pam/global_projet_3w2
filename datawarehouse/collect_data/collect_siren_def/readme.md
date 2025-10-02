# script de transformation des données SIRET INSEE en CSV

Ce script transforme les données SIRET INSEE en un fichier CSV exploitable par le datawarehouse 
### prérequis :
- il faut télécharger le fichier CSV de l'INSEE contenant les données SIRET à l'adresse suivante
- https://sirene.fr/sirene/public/creation-fichier#activite-principale
- choisir la catégorie 47.52B (commerce de détail de quincaillerie, peintures et verres en magasin spécialisé dont la surface de vente est supérieure à 400 m²)
- télécharger la liste, puis la renommer en 'siret_insee.csv' dans le même répertoire que ce script