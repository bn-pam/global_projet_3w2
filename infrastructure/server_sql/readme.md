# Terraform pour Azure SQL Database Simple

Ce projet Terraform déploie une infrastructure Azure SQL de base comprenant :

1.  Un **serveur Azure SQL**.
2.  Une **base de données SQL** sur ce serveur (édition Basic).
3.  Une **règle de pare-feu** pour autoriser l'accès au serveur depuis une plage d'adresses IP spécifiée.

## Prérequis

Avant de commencer, assurez-vous d'avoir :

1.  **Terraform** installé (version >= 0.14.9). ([Instructions d'installation](https://learn.hashicorp.com/tutorials/terraform/install-cli))
2.  Un **compte Azure** avec un abonnement actif.
3.  L'**Azure CLI** installé et configuré. ([Instructions d'installation](https://docs.microsoft.com/fr-fr/cli/azure/install-azure-cli))
    * Connectez-vous à votre compte Azure via l'interface de commande : `az login`
    * Assurez-vous d'être sur le bon abonnement : `az account set --subscription "VOTRE_ID_OU_NOM_ABONNEMENT"`
4.  Un **Groupe de Ressources Azure** existant dans lequel déployer les ressources.

## Configuration

Ce projet utilise des variables pour personnaliser le déploiement. Vous pouvez les définir de plusieurs manières, mais la méthode recommandée est de créer un fichier `terraform.tfvars` à la racine du projet.

**Variables requises :**

* `resource_group`: (String) Le nom du groupe de ressources Azure existant où les ressources seront créées.
* `location`: (String) La région Azure où déployer les ressources (ex: "West Europe", "East US").
* `sqlservername`: (String) Le nom souhaité pour le serveur Azure SQL. **Ce nom doit être unique globalement dans Azure**.
* `servername`: (String) Le nom d'utilisateur pour l'administrateur du serveur SQL.
* `serverpass`: (String) Le mot de passe pour l'administrateur du serveur SQL. **Choisissez un mot de passe complexe et sécurisé.**
* `firewallrule`: (String) Un nom pour la règle de pare-feu (ex: "AllowMyIP").
* `startipaddress`: (String) L'adresse IP de début de la plage autorisée par le pare-feu. Pour autoriser une seule IP, utilisez la même valeur que `endipaddress`.
* `endipaddress`: (String) L'adresse IP de fin de la plage autorisée par le pare-feu. Pour autoriser une seule IP, utilisez la même valeur que `startipaddress`.
* `dbname`: (String) Le nom de la base de données SQL à créer sur le serveur.

**Exemple de fichier `terraform.tfvars` :**

```hcl
resource_group = "mon-groupe-de-ressources-existant"
location       = "West Europe"
sqlservername  = "mon-sql-serveur-unique-12345"
servername     = "adminuser"
serverpass     = "MotDePasseTresComplexe!123"
firewallrule   = "AllowSpecificIP"
startipaddress = "YOUR_PUBLIC_IP_ADDRESS" # Remplacez par votre IP publique
endipaddress   = "YOUR_PUBLIC_IP_ADDRESS" # Remplacez par votre IP publique
dbname         = "MaBaseDeDonnees"