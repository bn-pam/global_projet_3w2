theme: default
    title: Orchestration des Scripts Python pour la Récupération de Données
    description: Diagramme de flux pour l'orchestration des scripts Python de récupération de données météorologiques, INSEE, scraping de magasins et BDD Azure.

```mermaid
graph TD
    subgraph "Orchestrateur (dagster)"
        A[Lancement du script] --> B[Script insee];
        B --> C[Écrire sur Data Lake: insee.csv];
        A[Lancement du script] --> D[Script INSEE];
        D --> E[Écrire sur Data Lake: insee.csv];
        A[Lancement du script] --> F[Script Scraping];
        F --> G[Écrire sur Data Lake: magasins.json];
        G --> H[Script BDD Azure];
        H --> I[Écrire sur Data Lake: bdd_azure.parquet];
    end

    I --> J[Fin du script];
```




```mermaid
graph TD
    subgraph "Orchestrateur (_old_scripts_all.py)"
        A[Lancement du script] --> B[Script Météo];
        B --> C[Écrire sur Data Lake: meteo.json];
        C --> D[Script INSEE];
        D --> E[Écrire sur Data Lake: insee.csv];
        E --> F[Script Scraping];
        F --> G[Écrire sur Data Lake: magasins.json];
        G --> H[Script BDD Azure];
        H --> I[Écrire sur Data Lake: bdd_azure.parquet];
    end

    I --> J[Fin du script];
```