```mermaid

graph TD
    A[Airflow Worker Exécutant votre Script de Collecte] --> B(Azure Key Vault);
    B -- Récupère secrets --> C{Service Principal Client ID, Tenant ID, Client Secret};
    C -- S'authentifie avec --> D[Azure Active Directory];
    D -- Retourne Token d'Accès --> C;
    C -- Utilise Token pour Accéder --> E[Azure Data Lake Storage Gen2];
    E -- Écrit les Données --> F[Fichiers Bruts sur Data Lake];

    subgraph Préparation Manuelle ou Terraform/ARM
        G[Créer Service Principal dans AAD] --> H[Accorder Rôles ADLS Gen2 ex: Contributeur aux Données Blob de Stockage];
        H --> I[Stocker Client ID, Tenant ID, Client Secret<br>dans Azure Key Vault];
    end

    subgraph Configuration Airflow Airflow Connections/Variables d'Env
        J[Airflow Connection<br>ou Variable d'Env] --> K[Référence au Key Vault Nom du Key Vault, Noms des secrets];
    end

    J --> A;

```