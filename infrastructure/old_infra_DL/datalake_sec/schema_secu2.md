```mermaid
graph TD
    A[Airflow Worker Exécutant votre Script de Collecte] --> B(Identité Managée du Worker);
    B -- S'authentifie avec --> C[Azure Active Directory AAD];
    C -- Retourne Token d'Accès --> B;

    B -- Utilise Token d'Accès & RBAC pour Accéder --> D[Azure Data Lake Storage Gen2];
    D -- Écrit les Données --> E[Fichiers Bruts sur Data Lake];

    B -- Utilise Token d'Accès & RBAC pour Accéder --> F[Azure Key Vault];
    F -- Lit d'Autres Secrets si besoin --> G[Autres Secrets ex: clés API tierces];

    subgraph Préparation des Permissions Via Terraform
        H[Attribuer Rôle ADLS Gen2 Contributeur aux Données Blob de Stockage] --> I[À l'Identité Managée];
        J[Attribuer Rôle Key Vault Utilisateur de secrets Key Vault] --> K[À l'Identité Managée];
    end

```