```mermaid
graph TD
    subgraph "Landing Zone"
        LZ[(Fichiers Bruts)]
    end

    subgraph "Bronze (Historisation)"
        B[(Données Brutes Delta)]
    end

    subgraph "Silver (Nettoyage & Standardisation)"
        S_MAG[("Magasins (Clean)")]:::current
        S_PROD[("Produits (Clean)")]
        S_VENTES[("Ventes (Clean)")]
    end

    subgraph "Gold (Modèle en Étoile)"
        DIM_MAG[("Dim_Magasins")]
        DIM_PROD[("Dim_Produits")]
        FACT[("Fact_Ventes")]
    end

    LZ --> B
    B --> S_MAG
    B --> S_PROD
    B --> S_VENTES

    S_MAG --> DIM_MAG
    S_PROD --> DIM_PROD
    S_VENTES --> FACT
    S_MAG & S_PROD --> FACT

    classDef current fill:#f96,stroke:#333,stroke-width:4px;
```