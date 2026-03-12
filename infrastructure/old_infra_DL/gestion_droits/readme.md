Comment ça marche :

Fichier .env : Centralise toutes les variables de configuration (noms, identifiant principal, type, permissions par dossier). 
le script exécute 


### --- Configuration pour le script ACL ADLS Gen2 ---

```bash
    # Détails du Compte de Stockage
    STORAGE_ACCOUNT_NAME="votre_nom_compte_stockage"
    FILESYSTEM_NAME="datalake" # Nom de votre conteneur/filesystem
    
    ### Principal auquel donner les permissions
    ### Peut être un email utilisateur, un nom de groupe, ou l'App ID (Client ID) d'un SP
    PRINCIPAL_IDENTIFIER="example.dataingenieur@gmail.com"
    PRINCIPAL_TYPE="user" # Options: user, group, servicePrincipal
    
    ### Permissions pour les dossiers principaux (Format POSIX: rwx ou ---)
    ### Le premier triplet est pour l'accès, le second (optionnel) pour le défaut
    ### Donner Execute sur la racine pour la traversée
    ROOT_ACCESS_PERMS="--x"
    ROOT_DEFAULT_PERMS="" # Pas de défaut pertinent pour la racine
    
    ### Donner Read/Execute sur bronze (accès + défaut)
    BRONZE_ACCESS_PERMS="r-x"
    BRONZE_DEFAULT_PERMS="r-x"
    
    ### Donner Read/Write/Execute sur silver (accès + défaut)
    SILVER_ACCESS_PERMS="rwx"
    SILVER_DEFAULT_PERMS="rwx"
    
    ### Ajoutez d'autres chemins/permissions si nécessaire
    ### GOLD_ACCESS_PERMS="rwx"
    ### GOLD_DEFAULT_PERMS="rwx"
```

### --- Fonctionnement du script ---
Chargement .env : Le script commence par charger les variables définies dans .env.

Fonction get_principal_oid : Récupère l'Object ID (OID) dans Azure AD en fonction de l'identifiant 
(email, nom de groupe, App ID de SP) et du type fournis. 
C'est réutilisable si vous voulez cibler différents types d'identités.

Fonction apply_acl : C'est la fonction cœur, réutilisable. Elle prend l'OID, le chemin, les permissions d'accès et (optionnellement) les permissions par défaut, construit la chaîne --acl correcte et exécute la commande az storage fs access set. Elle inclut une gestion basique des erreurs.
Script Principal : La logique principale est maintenant très simple : elle récupère l'OID cible puis appelle la fonction apply_acl pour chaque chemin avec les permissions correspondantes lues depuis les variables d'environnement (chargées depuis .env).
Avantages :

Configuration Externe : Facile de changer le compte de stockage, le nom du conteneur, l'utilisateur/groupe cible ou les permissions en modifiant juste le fichier .env.
Réutilisabilité : La fonction apply_acl peut être appelée autant de fois que nécessaire pour différents chemins ou même différents principaux (il suffirait d'adapter la logique principale pour boucler sur une liste de configurations).
Lisibilité : Le script principal est plus facile à lire car la complexité de la construction de la commande az est encapsulée dans la fonction.
N'oubliez pas de donner les droits d'exécution au script (chmod +x apply_adls_acls_modular.sh) et de l'exécuter depuis un environnement où Azure CLI est installé et connecté avec les bonnes permissions

### --- Rappel concernant les permissions ADLS Gen2 ---
- Permissions pour les dossiers principaux (Format POSIX: rwx ou ---)
  - Les permissions sont définies comme suit: 
```  
  r pour read, 
  w pour write
  x pour execute
  - pour none
```
- Les permissions sont appliquées de manière récursive sur les sous-dossiers
>Exemple: `"rwx"` signifie que l'utilisateur a les permissions rwx (read, write, execute) sur le dossier et tous ses sous-dossiers

- Les permissions sont séparées par des espaces et appliquées dans l'ordre suivant:
1. Accès (permissions d'accès)
2. Défaut (permissions par défaut pour les nouveaux fichiers/dossiers)

- Les permissions par défaut sont appliquées aux nouveaux fichiers/dossiers créés dans le dossier
- Les permissions d'accès sont appliquées immédiatement aux fichiers/dossiers existants
- Exemple: "rwx r-x" signifie que l'utilisateur a les permissions rwx (lecture, écriture, exécution) sur le dossier et r-x (lecture, exécution) sur les fichiers/dossiers créés à l'intérieur
- Le premier triplet est pour l'accès, le second (optionnel) pour le défaut


### Vérification des Permissions sur les Ressources Azure via Azure CLI
Ce document fournit un guide pour vérifier les configurations de permissions sur diverses ressources Azure en utilisant Azure CLI. Il est essentiel d'avoir les droits de lecture appropriés sur les ressources pour exécuter ces commandes.

#### Prérequis :

Azure CLI Installé et Configuré : Assurez-vous que l'interface de ligne de commande Azure est installée et configurée sur votre machine.
Connexion à Azure : Connectez-vous à votre compte Azure via la commande az login.
Sélection de l'Abonnement : Vérifiez que vous travaillez sur le bon abonnement Azure avec az account show et, si nécessaire, changez-le avec az account set --subscription "<nom_ou_id_de_votre_abonnement>".

### Azure Data Lake Storage Gen2 (ADLS Gen2)
Les permissions sur ADLS Gen2 sont principalement gérées via les listes de contrôle d'accès (ACLs) au niveau des fichiers et des dossiers, ainsi que par les rôles Azure RBAC pour l'accès aux données.

Vérification des ACLs (Access Control Lists)
Pour afficher les ACLs d'un chemin spécifique (racine du conteneur ou un dossier) :

Bash

#### Pour les ACLs à la racine du filesystem (conteneur)
```bash
     az storage fs access show \
    --path / \
    --filesystem-name "<nom_du_filesystem>" \
    --account-name "<nom_du_compte_de_stockage>" \
    --auth-mode login \
    --output jsonc
```
#### Pour les ACLs d'un dossier spécifique (ex: "bronze")
```bash 
    az storage fs access show \
    --path "bronze" \
    --filesystem-name "<nom_du_filesystem>" \
    --account-name "<nom_du_compte_de_stockage>" \
    --auth-mode login \
    --output jsonc
```

* Explication :
az storage fs access show: Commande pour afficher les ACLs d'un chemin.
--path /: Spécifie le chemin. / pour la racine du filesystem.
--filesystem-name "<nom_du_filesystem>": Le nom de votre conteneur ADLS Gen2.
--account-name "<nom_du_compte_de_stockage>": Le nom de votre compte de stockage.
--auth-mode login: Utilise votre identité Azure AD. Assurez-vous d'avoir un rôle Azure RBAC approprié sur les données (ex: "Lecteur des données Blob du stockage") pour lire les ACLs.
--output jsonc: Affiche la sortie au format JSON avec commentaires, ce qui est souvent plus lisible pour la structure des ACLs. La propriété clé à inspecter dans la sortie est généralement "acl".

### Azure Key Vault
Les permissions sur Azure Key Vault sont gérées via des stratégies d'accès (Access Policies) qui définissent quels principaux (utilisateurs, groupes, applications) peuvent effectuer quelles opérations (lire des secrets, lister des clés, etc.).

Vérification des Stratégies d'Accès
```bash
az keyvault show \
    --name "<nom_du_key_vault>" \
    --resource-group "<nom_du_groupe_de_ressources_du_kv>" \
    --query "properties.accessPolicies" \
    --output table
```
Explication :
az keyvault show: Récupère les détails d'un Key Vault.
--name "<nom_du_key_vault>": Le nom de votre Key Vault.
--resource-group "<nom_du_groupe_de_ressources_du_kv>": Le groupe de ressources où se trouve le Key Vault.
--query "properties.accessPolicies": Filtre la sortie pour afficher uniquement la section contenant les stratégies d'accès.
--output table: Formate la sortie en tableau pour une meilleure lisibilité.

### Azure Purview
Les permissions pour Azure Purview sont gérées à deux niveaux : le plan de gestion (Azure RBAC sur la ressource Purview) et le plan de données (rôles internes à Purview sur les collections).

Vérification des Rôles Azure RBAC (Plan de Gestion)
Ces rôles déterminent qui peut gérer la ressource Purview elle-même dans Azure.

```bash
  az role assignment list \
    --scope $(az purview account show --name "<nom_du_compte_purview>" --resource-group "<nom_du_groupe_de_ressources_purview>" --query id --output tsv) \
    --output table
```
Explication :
La sous-commande $(az purview account show ... --query id --output tsv) récupère l'ID de ressource de votre compte Purview.
az role assignment list --scope ...: Liste toutes les attributions de rôles Azure (ex: "Lecteur Purview", "Contributeur de données Purview") pour la portée (scope) de cette ressource Purview.
Vérification des Rôles de Données Purview (Plan de Données)
Ces rôles déterminent qui peut accéder et gérer les métadonnées à l'intérieur de Purview (ex: "Data Curator", "Data Reader" sur des collections). 
Il n'y a pas de commande Azure CLI unique et simple pour lister toutes ces attributions internes via az purview account show --query ....

Méthode recommandée : Utiliser le Portail Azure Purview Studio (section "Gestion des accès" ou "Rôles de collection").
Alternative CLI ciblée (exemple pour une collection spécifique) :
Vous devrez peut-être ajuster le nom de la collection (ex: la collection racine de votre compte)
```bash
  az purview role-assignment list \
      --account-name "<nom_du_compte_purview>" \
      --resource-group "<nom_du_groupe_de_ressources_purview>" \
      --collection-name "<nom_de_la_collection_ou_root>" \
      --output table
```

Note : La disponibilité et le comportement exact de --collection-name peuvent varier. L'API REST ou le SDK Purview offrent plus de granularité pour des requêtes programmatiques complexes.
### Azure Databricks
Similairement à Purview, les permissions pour Azure Databricks sont gérées via Azure RBAC pour la ressource de l'espace de travail et par des contrôles d'accès internes à Databricks.

Vérification des Rôles Azure RBAC (Plan de Gestion)
Ces rôles déterminent qui peut gérer la ressource Azure Databricks Workspace elle-même.

```bash
  az role assignment list \
    --scope $(az databricks workspace show --name "<nom_du_workspace_databricks>" --resource-group "<nom_du_groupe_de_ressources_databricks>" --query id --output tsv) \
    --output table
```
Explication :
La sous-commande `az databricks workspace show ... --query id --output tsv` récupère l'ID de la ressource de votre espace de travail Databricks.
`az role assignment list --scope ...`: Liste toutes les attributions de rôles Azure pour la portée de cette ressource.

#### Vérification des Permissions Internes à Databricks (Plan de Données)
Ces permissions contrôlent l'accès aux notebooks, clusters, jobs, tables, etc., à l'intérieur de l'espace de travail Databricks.
Ces permissions ne sont généralement pas gérées ou listées en détail via la commande `az databricks workspace show --query .... `

Pour vérifier ces permissions, vous devez utiliser :

* L'interface utilisateur de Databricks (Admin Console, permissions sur les objets).
* L'API REST de Databricks.
* Des outils d'Infrastructure as Code (IaC) comme Terraform avec le fournisseur Databricks, si vous les utilisez pour gérer ces permissions.
Note Générale : N'oubliez pas de remplacer tous les placeholders <...> par vos valeurs réelles. Si une commande ne retourne pas le résultat attendu ou génère une erreur, vérifiez que les noms des ressources et des groupes de ressources sont corrects et que votre identité dispose des permissions de lecture adéquates sur ces ressources. Pour une exploration plus détaillée de la sortie d'une commande, vous pouvez retirer l'option --query ou utiliser --output json à la place de table.