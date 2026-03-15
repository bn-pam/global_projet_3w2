## moke data

Ce dossier contient des données factices (mock data) utilisées pour les tests et démonstrations dans le projet. Ces données sont structurées pour simuler des scénarios réels et permettre de valider les pipelines de données, les transformations et les analyses sans utiliser de données sensibles ou réelles.

### Contenu du dossier
- `BDD_cat_LRM` : Contient un module terraform pour la création d'un serveur et d'une bdd SQL Azure, avec un script d'insertion de données factices.
- `script_gen_ventes_3.py` : Contient les scripts utilisés pour générer ou transformer les données factices.
- `README.md` : Ce fichier, fournissant des instructions sur l'utilisation des données factices.
- `real_time` : contient un script simulant un flux de données temps_réel.


### Utilisation des données factices de catégories (pour la source BDD de l'ETL)
#### prérequis :renseigner les variables d'environnement nécessaires à la connexion à la base de données (ex: nom du serveur, nom de la base, utilisateur, mot de passe) dans le fichier `terraform.tfvars`

```terraform
tenant_id = "id_tenant_azure"
resource_group = "nom_groupe_de_ressources"
sqlservername = "nom_serveur_sql"
servername = "nom_db"
serverpass = "mdp_complexe_db"
location = "germanywestcentral"
key_vault_name = "nom_key_vault"
dbname = "nom_db"
dbpass = "mdp_complexe_db"
startipaddress = "mon_ip_publique"
endipaddress = "mon_ip_publique"
```

0. **Déploiement de la base de données :**
   - Se rendre dans le dossier `BDD_cat_LRM/`.
   - Exécuter le script d'orchestration Terraform pour créer les ressources Azure nécessaires (serveur SQL, base de données).
   - Commandes pour déployer l'infrastructure :
```terraform
terraform init
```

```terraform
terraform apply
```
1. création d'un .env avec les variables d'environnement nécessaires à la connexion à la base de données (ex: nom du serveur, nom de la base, utilisateur, mot de passe).
```bash
DB_NAME="BDD_cat_LRM"
DB_USER="BDD_cat_LRM"
DB_PASS="monMotDePasseComplexe123!"
DB_HOST="monserveur.database.windows.net"
DB_PORT="1433"
DB_SERVER ="monserveur"
DB_TABLE_NAME ="cat_pdt"
DB_DRIVER="ODBC Driver 17 for SQL Server"
```
2. **Insertion des données :**
   - Une fois la base de données créée, exécuter le script SQL d'insertion pour peupler les tables avec les données factices.
   - Commande pour insérer les données :

```bash
python3 populate_table.py
```

### Utilisation des données factices de ventes (pour le datawarehouse)
1. **Génération des données :**
   - Le script dans le dossier `moke_data/` peut être exécutés pour générer le fichier de données factices. 
   - Assurez-vous d'avoir les dépendances nécessaires installées (ex: Python, bibliothèques spécifiques).
   - Commande pour générer les données :
```bash
python script_gen_ventes_3.py
```
