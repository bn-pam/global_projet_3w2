but : créer un TF permettant la création notamment de :
1 workspace databricks lié à 1 factory qu'on crée dans le meme temps

a la fin on aura les ressources suivantes créées : 
- datafactory 
- workspace databricks 
- keyvault
- synapse workspace
- pool synapse sql dédié
- datalake gen2 + conteneur (pour stocker les données transformées)

DBS_PBO_Medaillon (databricks)
df-pbo-medaillon (data factory)
pbo-synapse (synapse workspace)
dwh_pool_medaillon (syn-pbo-lrm-mdl/dwh_pool_medaillon) (pool de sql dédié de synapse)
kv-medaillon (keyvault)
pbostoragemedaillon (datalake gen2)

prérequis : 
- un datalake source avec les données brutes + un token pour y accéder depuis databricks
- un groupe de ressources existant
- un abonnement azure
- un utilisateur avec les droits pour créer les ressources dans le groupe de ressources

choses à faire après la création des ressources :
> générer les tokens d'accès nécessaires :
- héberger le token d'accès au datalake source dans le keyvault
- configurer databricks pour accéder au datalake gen2 source "A" (via un token "source-dl-sas" stocké dans le keyvault, avec des permissions en lecture seule : Lire et Lister)
- configurer databricks pour accéder au datalake gen2 créé "B" (via un token "target-dl-sas" stocké dans le keyvault, avec des permissions en écriture : Lire, Écrire, Lister, Créer, Supprimer)
- configurer datafactory pour accéder à databricks (via un token "token-df" à générer dans databricks et à stocker dans le keyvault)

> configurer les accès au keyvault :
- configurer dans azure keyvault les accès :
   - donner les droits d'accès au secret vault à datafactory (via le nom de service principal de datafactory) pour pouvoir lire le token d'accès à databricks
   - donner les droits d'accès au secret vault à databricks (via le nom de service principal de databricks) pour pouvoir lire les token d'accès aux 2 DL

> configurer les accès entre les services :
- configurer synapse pour accéder au datalake gen2 source (via un token stocké dans le keyvault)
- déployer les notebooks databricks pour créer les tables et charger les données


voici à quoi ressemble l'architecture cible :

```mermaid
graph TD
    subgraph "Sources & Secrets"
        SourceDL[("Data Lake Source (Fichiers RAW)")]
        KV("Key Vault (Jeton Databricks)")
    end

    subgraph "Traitement & Orchestration"
        ADF("Azure Data Factory")
        DBR("Azure Databricks (Notebooks)")
    end

    subgraph "Stockage & Analyse (Créé)"
        CreatedDL("Data Lake Créé (Fichiers SILVER)")
        SYN_POOL("Synapse SQL Pool (Tables GOLD)")
    end

    %% Flux de données et d'authentification
    KV -- "ADF récupère Jeton Databricks" --> ADF;
    KV -- "DBS récupère Jeton SAS Data Lakes (source + destination)" --> DBR;

    ADF -- "Lance Notebook" --> DBR;

    SourceDL -- "DBS lit données brutes (via Jeton SAS dans keyvault)" --> DBR;
    DBR -- "Écrit données nettoyées" --> CreatedDL;
    DBR -- "Charge données finales" --> SYN_POOL;

    %% Lien structurel (optionnel)
    ADF --- DBR;
```

pourquoi choisir cette architecture (modulaire) plutôt qu'une architecture synapse seule (tout intégrée) ?
- permet de choisir best of breed (meilleurs outils pour chaque tâche)
- permet une meilleure modularité et maintenabilité : en séparant les responsabilités entre databricks et synapse, il est plus facile de gérer, mettre à jour et faire évoluer chaque composant indépendamment.
-- Séparation Claire des Rôles et efficacité : ADF est l'expert de l'orchestration (le chef d'orchestre 🎶), tandis que Databricks est l'expert de la transformation de données à grande échelle (l'usine de traitement Spark ✨). Chaque outil fait ce qu'il fait de mieux.
-- Flexibilité : Si demain vous vouliez remplacer ADF par un autre orchestrateur (comme Airflow) ou utiliser un autre moteur de calcul, l'architecture modulaire le rend plus simple.

-- Débogage Ciblé : En cas de problème, il est plus facile d'identifier si le souci vient de l'orchestration (ADF) ou de la transformation (Databricks).
-- Évolutions Indépendantes : Les mises à jour ou les nouvelles fonctionnalités de chaque service (ADF et Databricks) peuvent être adoptées indépendamment.
-- Expertise Équipe : Les équipes peuvent se spécialiser plus facilement sur un outil (experts ADF vs. experts Databricks).