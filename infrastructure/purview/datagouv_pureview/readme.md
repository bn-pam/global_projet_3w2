## Procédure d'ajout automatisé d'utilisateurs Pureview à un groupe de sécurité via un script Bash et Azure CLI

###  Vérifier les prérequis avant d'exécuter le script
- avoir rempli le fichier CSV avec les emails des utilisateurs (voir section "Pré-requis")
- avoir créé le groupe de sécurité dans Azure AD (voir section "Pré-requis")

### 1. fichier CSV (`users.csv`)

Créer un fichier simple avec une seule colonne (l'en-tête est important pour le script). avec les emails des utilisateurs à ajouter au groupe.

```csv
UserEmail
sophie.m@tonentreprise.onmicrosoft.com
pierre.d@tonentreprise.onmicrosoft.com
julie.t@tonentreprise.onmicrosoft.com
```

### Utilisation du script Bash avec Azure CLI

1. **Rendre le script exécutable :**
```bash
chmod +x add_users_to_group.sh

```

2. **Se connecter à Azure :**
```bash
az login

```

3. **Lancer le script :**
```bash
./add_users_to_group.sh

```

### Explications de la gouvernance

Le script bash interface mon fichier de demande d'accès (CSV) avec l'API Azure.

> Ce script utilise **Azure CLI** pour :
> 1. Récupérer l'ID technique du groupe de sécurité (`az ad group show`).
> 2. Identifier les utilisateurs actuels (`az ad user show`).
> 3. Ajouter les membres dans le groupe (`az ad group member add`).
> 
> 
> Cela garantit que les droits Purview sont toujours synchronisés avec l'annuaire d'entreprise, évitant les comptes orphelins."


### Accorder des permissions en lecture sur un catalogue Purview
Pour accorder des permissions en lecture sur un catalogue Purview, il faut ajouter les utilisateurs au groupe de sécurité qui a les droits appropriés dans Purview. Le script ci-dessus facilite cette tâche en automatisant l'ajout des utilisateurs à ce groupe.
ensuite, le script 'grant_reader_rights.sh' peut être utilisé pour accorder les droits de lecture sur le catalogue Purview au groupe de sécurité créé préalablement.

### Utilisation du script Bash avec Azure CLI

1. **Rendre le script exécutable :**
```bash
chmod +x grant_reader_rights.sh

```

2. **Se connecter à Azure :**
```bash
az login

```

3. **Lancer le script :**
```bash
./grant_reader_rights.sh

```







## Pré-requis

### se logger dans Azure CLI

```bash
az login
```

### Trouver les noms d'utilisateurs (pour ton fichier CSV)

chercher les **UserPrincipalName** (c'est souvent l'email, mais pas toujours).

```bash
az ad user list --output table

```

*infos affichées :  `DisplayName`, `UserPrincipalName` *

**Pour chercher quelqu'un de précis (ex: Sophie) :**

```bash
az ad user list --filter "startswith(displayName, 'Sophie')" --output table

```

 `UserPrincipalName` est à coller dans `users.csv`.

---

### 3. Créer le Groupe de Sécurité

`$TargetGroupName` dans le script.

**Option A : Le groupe existe déjà, on cherche le nom du groupe**

```bash
az ad group list --output table

```

Repérer le nom souhaité (ex: `PURVIEW_GRP_CATMETEO_ANALYSTS_PBO`) et l'insérer dans le script.

**Option B : Le groupe n'existe pas, on le crée avec la CLI**

```bash
az ad group create --display-name "PURVIEW_GRP_CATMETEO_ANALYSTS_PBO" --mail-nickname "grp_catmeteo_analysts_pbo"

```
Le nom du groupe (`PURVIEW_GRP_CATMETEO_ANALYSTS_PBO`) est à insérer dans le script powershell.