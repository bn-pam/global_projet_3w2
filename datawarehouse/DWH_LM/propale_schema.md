```mermaid
graph TD
    %% Couche RAW
    subgraph RAW [Données Brutes : Couche RAW]
        direction LR
        A1["Fichier Ventes"]
        A2["Fichier Stocks"]
        A3["Fichier Magasins"]
        A4["API Météo Quotidienne"]
        A5["Référentiel Codes Postaux"]
        A6["Fichier Produits"]
        A7["Fichier Règles Météo"]
    end

    %% Couche SILVER
    subgraph SILVER [Données Nettoyées : Couche SILVER]
        direction LR
        B1["Ventes_Transactionnelles"]
        B2["Stocks_Journaliers"]
        B3["Magasins_Enrichis"]
        B4["Meteo_Quotidienne"]
        B5["Produits"]
        B6["Evenements_Meteo_Actifs"]
    end

    %% Couche GOLD
        subgraph GOLD [Data Warehouse d'Analyse ✨]
        %% Dimensions (les branches de l'étoile)
        D1["Dim_Temps"]
        D2["Dim_Magasins"]
        D3["Dim_Produits"]
        D4["Dim_Evenements_Meteo"]

        %% Faits (le coeur de l'étoile)
        C1["Fact_Ventes"]
        C2["Fact_Stocks"]

        %% Liaisons
        D1 & D2 & D3 & D4  --> C1
        D1 & D2 & D3 & D4  --> C2
    end

    %% ---- Liaisons ----

    %% Flux de RAW vers SILVER
    A1 --> B1
    A2 --> B2
    A3 & A5 --> B3
    A4 --> B4
    A6 --> B5
    A4 & A7 --> B6

    %% Flux de SILVER vers GOLD
    B1 --> C1
    B2 --> C2
    B3 --> D2
    B5 --> D3
    B6 --> D4
    B1 & B2 --> D1
```