```mermaid
graph TD
    subgraph "Sources & Secrets"
        SourceDL[("Data Lake Source\n(Fichiers RAW)")]
        KV("Key Vault\n(Secrets: SAS Source, SAS Cible, PAT Databricks, SQL Synapse)")
    end

    subgraph "Traitement & Orchestration"
        ADF("Azure Data Factory")
        DBR("Azure Databricks\n(Notebooks - SKU Standard)")
    end
    
    subgraph "Stockage & Analyse (Créé)"
        CreatedDL("Data Lake Créé\n(pbostoragemedaillon)\nConteneur (pboastroconteneur)\n[Dossiers: bronze, silver, gold (Delta Lake)]")
        SYN_WS("Synapse Workspace\n(pbo-synapse)")
    end

    %% Flux de données et d'authentification
    KV -- "ADF récupère PAT Databricks" --> ADF;
    KV -- "DBS récupère SAS Data Lakes & SQL Synapse Credentials" --> DBR;
    ADF -- "Lance Notebook" --> DBR;
    SourceDL -- "DBR lit données brutes via SAS Source" --> DBR;
    DBR -- "Écrit données nettoyées (SILVER)" --> CreatedDL;
    DBR -- "Écrit données finales (GOLD - Delta Lake)" --> CreatedDL;

    %% "En fait, DBS écrit sur DL et Synapse interroge DL"

    SYN_WS -- "Interroge dossiers GOLD" --> CreatedDL; 
    %% Lien direct pour Serverless

    %% Lien structurel (optionnel)
    ADF --- DBR;

```


### 1. 🚀 Déploiement des ressources avec Terraform
*Résumé : Créer les ressources Azure nécessaires via Terraform.*

Lancer le script Terraform pour créer les ressources Azure nécessaires :
* un Resource Group avec les ressources suivantes :
  - Azure Data Lake Storage Account avec 4 conteneurs (landing, raw, silver, gold)
  - Azure Databricks (workspace + cluster standard)
  - Azure Synapse Workspace (pour l'instant vide, juste le workspace)
  - Azure Data Factory (vide pour l'instant)
  - Azure Key Vault (vide pour l'instant)

---
### 2. 🔑 Configuration des Secrets dans le Key Vault
*Résumé : Générer et stocker 3 secrets principaux.*

#### A. Jeton Databricks (PAT) (par exemple: `token-df`)
1.  **Générer :** Aller dans le **Workspace Databricks** -> `Paramètres utilisateur` -> `Développeur` -> `Jetons d'accès` -> `Générer un nouveau jeton` (valable 90 jours min).
2.  Copier le jeton.
3.  **Stocker :** Aller dans le **Key Vault** -> `Secrets` -> `Générer/Importer`.
    * **Nom :** `token-df` (le nom défini dans `terraform.tfvars`).
    * **Valeur :** Coller le jeton.
    * Cliquer sur `Créer`.

#### B. Jetons SAS pour les Data Lakes (Source "A" & Cible "B")
1.  **Générer le Jeton Source (`datalake-source`) :**
    * Aller sur le **Compte de Stockage Source**.
    * Partage d'accès sécurisé.
    * `Signature d'accès partagé` -> Cocher `Lire (r)` et `Lister (l)`.
    * Définir une date d'expiration lointaine -> Générer le SAS.
    * **Copier le jeton SAS** (commence par `?sv=...`).
    
2.  **Générer le Jeton Cible (`datalake-cible`) :**
    * Aller sur le **Compte de Stockage Créé**
    * * Partage d'accès sécurisé.
    * `Signature d'accès partagé` -> Cocher `Lire`, `Écrire`, `Lister`, `Créer`, `Supprimer`.
    * Définir une date d'expiration lointaine -> Générer le SAS.
    * **Copier le jeton SAS**.
    
3.  **Stocker :**
    * Aller dans le **Key Vault** -> `Secrets` -> `Générer/Importer`.
    * Créer un secret `datalake-source` avec le premier jeton (nommer et coller le jeton).
    * Créer un secret `datalake-cible` avec le second jeton (idem).

---
### 3. 🛡️ Configuration des Accès au Key Vault
*Résumé : Donner les droits nécessaires à Databricks et Data Factory pour lire les secrets.*

#### A. Donner les droits à Databricks (pour lire les jetons SAS)
1.  **Créer un "Secret Scope" :**
    * Ouvrir le **Workspace Databricks**.
    * Modifier l'URL en ajoutant : `#secrets/createScope`. (Ex: `https://<votre-instance>.azuredatabricks.net/?o=....#secrets/createScope`)
2.  **Remplir les champs :**
    * **Nom du Scope :** Choisir un nom (ex: `kv-databricks-scope`).
    * **Nom DNS du Key Vault :** Se trouve dans `Portail Azure`-> `Key Vault` -> `Vue d'ensemble` -> `Nom DNS`.
    * **ID de Ressource :** Se trouve dans `Portail Azure`-> `Key Vault` -> `Propriétés` -> `ID de ressource`.
3.  Cliquer sur `Créer`.
    * *(Vérification)* : Cette action ajoute automatiquement le Service Principal `AzureDatabricks` à vos `Stratégies d'accès` dans le Key Vault avec les permissions `Get` et `List`. 
    * Vérifier dans le Key Vault.

#### B. 🏭 Donner les droits à Data Factory (pour lire le Jeton PAT)
1.  **Récupérer l'Identité d'ADF :**
    * Aller sur la ressource **Data Factory** dans le portail Azure.
    * Cliquer sur `Propriétés`.
    * Copier l'**"ID d'objet de l'identité managée"**.
2.  **Autoriser l'Identité dans Key Vault :**
    * Aller dans le **Key Vault** -> `Stratégies d'accès` -> `+ Créer`.
    * **Autorisations de secret :** Cocher `Obtenir (Get)` et `Lister (List)`.
    * **Principal :** Coller l'ID d'objet que vous venez de copier. Sélectionner votre Data Factory.
    * `Suivant` -> `Créer`.


######## pas forcément nécessaire si on utilise Databricks pour lire le data lake source
#### C. Donner les droits à Synapse (pour lire le token source)
1.  **Récupérer l'Identité de Synapse :**
    * Aller sur la ressource **Synapse Workspace** dans le portail Azure.
    * Cliquer sur `Propriétés`.
    * Copier l'**"ID d'objet de l'identité managée"**.
2.  **Autoriser l'Identité dans Key Vault :**
    * Aller dans le **Key Vault** -> `Stratégies d'accès` -> `+ Créer`.
    * **Autorisations de secret :** Cocher `Obtenir (Get)` et `Lister (List)`.
    * **Principal :** Coller l'ID d'objet que vous venez de copier. Sélectionner le Synapse Workspace correspondant.
    * `Suivant` -> `Créer`.
#########
    
---
### 4. 🔗 Configuration des Accès Inter-Services

* **Synapse :** Configurer Synapse pour accéder au Data Lake source (via le token `datalake-source` stocké dans Key Vault).
* **Databricks :** Déployer les notebooks pour créer les tables et charger les données.

### 5. Développer le pipeline de traitement des données
- Créer les notebooks Databricks pour le traitement des données (bronze -> silver -> gold)
- Créer les pipelines ADF pour orchestrer l'exécution des notebooks Databricks