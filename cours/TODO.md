📌 TODO GLOBALE

## E4 : ETL et exposition des données via une API
- ✅ terraform pour créer un datalake
- ✅ terraform pour créer SQL server + DB
- ✅ requêtes API pour obtenir les données météo, et catégories produits par magasin ou par ville (code_postal)
- ✅ déploiement/hébergement API (azure ?)
  - ✅ docker build (souci SSL)
  - ✅ docker push sur dockerhub
  - ✅ générer une image docker de l'API sur azure
- ✅ authentification API (une route de login)
- ✅ sécurisation de l'API (authentification par mot de passe)
  (avoir un .env et c'est via lui qu'on check que la clé envoyée dans la requête api est la même que dans le .env)
- ✅ script de collecte du fichier INSEE villes 
- ❌ script de transformation du fichier INSEE villes 
- ❌ modifier schema pour v2 et insertion SQL pour la table commune (ajout table commune + villes au lieu de localite)
- ❌ script de copie des fichiers sur le DL
  (collecte et transfo actuelle sont locaux)
- 📝 ajouter des routes à l'API
- ❌ ajouter des tests pytest pour l'API
- ❌ ajouter des tests pytest pour le module de collecte et transformation
- ✅ RGPD 
- ❌ compléter la documentation :
    - ❌ Définition de chaque table et à quoi elle sert (dashboard, projet…)
    - ✅Signification des colonnes, et des catégories des colonnes
    - ✅Format des colonnes et exemples de valeurs
    - ✅ Modèle conceptuel, logique et physique de données

- ✅ pipeline ou script pour nettoyer les données brutes et les transformer en données structurées
- ✅ script pour créer une BDD {à tester}
- ✅ script d'insertion des données dans la base de données {à tester}

## E7 : Datalake, accès et catalogue de données :

### TODO DATALAKE
- ✅ créer un datalake Gen2 (Azure Storage)
- ❌ créer un conteneur dans le datalake 
- ❌ créer autant de répertoires dans le conteneur que de sources de données
- ❌ créer un script pour copier les fichiers dans le datalake

### TODO CATALOGUE DE DONNÉES
- ❌ créer un compte Purview ?
- ❌ créer un script pour enregistrer les sources de données, le schémas de données, les métadonnées, 
les relations et les données dans le catalogue de données

### TODO ACCES AUX DONNÉES
- ❌ créer un compte Databricks ?
- ❌ créer un script pour créer les répertoires dans le datalake
- ❌ créer un script pour créer les permissions sur le datalake
- ❌ créer un script pour créer les permissions sur le key vault
- ❌ créer un script pour créer les permissions sur le purview
- ❌ créer un script pour créer les permissions sur le databricks
- ❌ créer un script pour créer les permissions sur le SQL server
- ❌ créer un script pour créer les permissions sur la BDD
- ❌ créer un script pour créer les permissions sur l'API
- ❌ créer un script pour créer les permissions sur le dashboard
- ❌ créer un script pour créer les permissions sur le projet