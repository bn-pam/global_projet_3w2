%sql
-- =============================================================================
-- SCRIPT D'INITIALISATION ARCHITECTURE LAKEHOUSE (CATMETEO)
-- Layers : Landing (Bronze) -> Silver -> Gold
-- Technologie : Delta Lake
-- =============================================================================

-- 1. CRÉATION DES SCHEMAS (BASES DE DONNÉES)
CREATE SCHEMA IF NOT EXISTS landingzone COMMENT 'Zone Bronze : Données brutes converties en Delta';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Zone Silver : Données nettoyées, dédoublonnées et typées';
CREATE SCHEMA IF NOT EXISTS gold COMMENT 'Zone Gold : Données agrégées pour la BI';

-- =============================================================================
-- 2. ZONE LANDING (BRONZE)
-- Copie brute des CSV en format Delta (tel que fait par ton script copy_source_to_lz)
-- =============================================================================

CREATE TABLE IF NOT EXISTS landingzone.magasins (
    id_magasin STRING, -- En Bronze, on garde souvent des types larges (String) avant nettoyage
    nom_magasin STRING,
    adresse STRING,
    code_postal STRING,
    ville STRING,
    telephone STRING,
    url STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS landingzone.conditions_meteo (
    id STRING,
    type_condition STRING,
    champ_meteo STRING,
    seuil_min STRING,
    seuil_max STRING,
    unite STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS landingzone.regles_commerciales (
    type_condition STRING,
    evenement STRING,
    multiplicateur STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS landingzone.cat_produits (
    id_produit STRING,
    univers STRING,
    categorie STRING,
    souscategorie STRING,
    typecondition STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS landingzone.ventes_simulees (
    date STRING,
    id_magasin STRING,
    magasin_ville STRING,
    sous_categorie_produit STRING,
    quantite_vendue STRING
) USING DELTA;

-- =============================================================================
-- 3. ZONE SILVER (NETTOYAGE & QUALITÉ)
-- Schéma propre avec types forts (INT, DATE, DOUBLE)
-- =============================================================================

CREATE TABLE IF NOT EXISTS silver.magasins (
    ID_MAGASIN INT,
    ADRESSE STRING,
    CODE_POSTAL STRING,
    VILLE STRING,       -- Nettoyé (Majuscules, Apostrophes réparées)
    TELEPHONE STRING,   -- Nettoyé (Extrait de l'adresse)
    URL STRING,
    DATE_INGESTION TIMESTAMP,
    DATE_UPDATE TIMESTAMP
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.conditions_meteo (
    ID_CONDITION_METEO LONG GENERATED ALWAYS AS IDENTITY,
    TYPE_CONDITION STRING,
    CHAMP_METEO STRING,
    SEUIL_MIN INT,      -- Casté en Entier
    SEUIL_MAX INT,
    UNITE STRING,
    DATE_INGESTION TIMESTAMP
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.regles_commerciales (
    ID_REGLE LONG,
    TYPE_CONDITION STRING,
    EVENEMENT STRING,
    MULTIPLICATEUR DOUBLE, -- Casté en Double
    DATE_INGESTION TIMESTAMP
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.produits (
    ID_PRODUIT STRING,
    UNIVERS STRING,
    CATEGORIE STRING,
    SOUSCATEGORIE STRING,
    TYPECONDITION STRING,
    DATE_INGESTION TIMESTAMP
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.ventes_simulees (
    ID_PRODUIT STRING,     -- Récupéré via jointure
    DATE_VENTE DATE,       -- Casté en Date
    ID_MAGASIN INT,
    MAGASIN_VILLE STRING,
    QUANTITE_VENDUE INT,
    ZONE_CLIMATIQUE STRING,
    TEMPERATURE DOUBLE,
    DATE_INGESTION TIMESTAMP
) USING DELTA
PARTITIONED BY (DATE_VENTE);

-- =============================================================================
-- 4. ZONE GOLD (REPORTING)
-- Table unifiée (One Big Table) pour la performance BI
-- =============================================================================

CREATE TABLE IF NOT EXISTS gold.ventes_globales (
    DATE_VENTE DATE,
    ZONE_CLIMATIQUE STRING,
    VILLE_MAGASIN STRING,
    UNIVERS STRING,
    CATEGORIE STRING,
    NOM_PRODUIT STRING,
    TYPECONDITION STRING,
    QUANTITE_VENDUE INT
) USING DELTA
COMMENT 'Table consolidée Ventes + Produits + Magasins + Météo';

-- Vue de sécurité pour les analystes
CREATE OR REPLACE VIEW gold.vue_reporting_analystes AS
SELECT * FROM gold.ventes_globales;