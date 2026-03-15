```mermaid
graph TD
    A[Utilisateur/Pipeline CI-CD] --> B_SETUP{Préparation Manuelle OU Script Bootstrap};

    subgraph Étape 0: Bootstrap du Backend Terraform
        B_SETUP --> B1[Création RG, Compte Stockage, Conteneur pour Backend TF];
        B1 --> B_STATE_LOC[(État TF Local ou pas d'état local si créée via le portal)];
        B1 --> B_AZ_BACKEND_RES[Ressources Azure pour Backend TF Prêtes];
    end

    B_AZ_BACKEND_RES --> C_INIT_S1{terraform init : Étape 1};
    C_INIT_S1 --> C_APPLY_S1[terraform apply : Étape 1];

    subgraph Étape 1: Infrastructure de Base
        style C_APPLY_S1 fill:#f9f,stroke:#333,stroke-width:2px,color:#333;
        C_APPLY_S1 --> C_AZ_INFRA[Création ADLS Gen2, Conteneur Datalake, Key Vault, Databricks, Purview];
        C_AZ_INFRA --> C_S1_TFSTATE[/Fichier step1.tfstate dans Backend Azure/];
        C_S1_TFSTATE --> C_S1_OUTPUTS[Outputs Étape 1 : IDs ressources, Principal IDs];
    end

    C_S1_OUTPUTS --> D_INIT_S2{terraform init : Étape 2};
    D_INIT_S2 --> D_READ_S1_STATE[Lecture État Étape 1 : via data.terraform_remote_state];
    D_READ_S1_STATE --> D_APPLY_S2[terraform apply : Étape 2];

    subgraph Étape 2: Configuration Détaillée et Gestion des Droits
        style D_APPLY_S2 fill:#ccf,stroke:#333,stroke-width:2px,color:#333;
        D_APPLY_S2 -- Création --> D_AZ_DIRS[Répertoires ADLS Gen2 : bronze, silver, gold];
        D_APPLY_S2 -- Attribution via azurerm_role_assignment --> D_AZ_PERMS[Permissions RBAC Azure Appliquées];
        D_APPLY_S2 -- Configuration --> D_AZ_KV_POLICIES[Politiques d'accès Key Vault];
        D_AZ_PERMS --> D_S2_TFSTATE[/Fichier step2.tfstate dans Backend Azure/];
        D_AZ_DIRS --> D_S2_TFSTATE;
        D_AZ_KV_POLICIES --> D_S2_TFSTATE;
    end

    D_S2_TFSTATE --> E[Infrastructure Complète et Sécurisée];

    %% Styles pour clarifier - ajout de color:#333 pour le texte foncé
    classDef initState fill:#FFFACD,stroke:#333,stroke-width:2px,color:#333;
    class B_STATE_LOC,C_S1_TFSTATE,D_S2_TFSTATE initState;
    classDef azureRes fill:#D1E8FF,stroke:#333,stroke-width:1px,color:#333;
    class B_AZ_BACKEND_RES,C_AZ_INFRA,D_AZ_DIRS,D_AZ_PERMS,D_AZ_KV_POLICIES azureRes;
    classDef tfAction fill:#E8D1FF,stroke:#333,stroke-width:1px,color:#333;
    class C_INIT_S1,C_APPLY_S1,D_INIT_S2,D_READ_S1_STATE,D_APPLY_S2 tfAction;

```