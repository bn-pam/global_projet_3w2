-- Utiliser un rôle avec les droits de créer et d'assigner des rôles
USE ROLE ACCOUNTADMIN;

-- ===================================================================
-- 1. Création du Rôle
-- ===================================================================

CREATE ROLE IF NOT EXISTS TRANSFORM;

-- ===================================================================
-- 2. Permissions de Base (Warehouse et Base de Données)
-- ===================================================================

-- Droit d'utiliser le warehouse pour exécuter les requêtes
GRANT USAGE ON WAREHOUSE NYC_TAXI_WH TO ROLE TRANSFORM;

-- Droit d'utiliser la base de données
GRANT USAGE ON DATABASE NYC_TAXI_DB TO ROLE TRANSFORM;

-- ===================================================================
-- 3. Permissions sur les Données Sources (Lecture seule sur RAW)
-- ===================================================================

-- Droit d'accéder au schéma des sources
GRANT USAGE ON SCHEMA NYC_TAXI_DB.RAW TO ROLE TRANSFORM;

-- Droit de lire les tables existantes et futures dans le schéma source
GRANT SELECT ON ALL TABLES IN SCHEMA NYC_TAXI_DB.RAW TO ROLE TRANSFORM;
GRANT SELECT ON FUTURE TABLES IN SCHEMA NYC_TAXI_DB.RAW TO ROLE TRANSFORM;

-- ===================================================================
-- 4. Permissions sur le Schéma Cible (Écriture sur STAGE)
-- ===================================================================

-- Droit de créer le(s) schéma(s) cible :
-- À exécuter avec un rôle comme SYSADMIN ou ACCOUNTADMIN
GRANT CREATE SCHEMA ON DATABASE NYC_TAXI_DB TO ROLE TRANSFORM;

-- Droit d'accéder au schéma cible où dbt écrira
GRANT USAGE ON SCHEMA NYC_TAXI_DB.STAGE TO ROLE TRANSFORM;

-- Droit de créer des tables et des vues dans ce schéma
GRANT CREATE TABLE, CREATE VIEW ON SCHEMA NYC_TAXI_DB.STAGE TO ROLE TRANSFORM;

-- Droit de gérer les données des futures tables créées par dbt
GRANT SELECT, INSERT, UPDATE, DELETE ON FUTURE TABLES IN SCHEMA NYC_TAXI_DB.STAGE TO ROLE TRANSFORM;


-- ===================================================================
-- 5. Permissions sur le Schéma Cible (Écriture sur FINAL)
-- ===================================================================

-- Droit de créer le(s) schéma(s) cible déjà défini plus haut

-- Droit d'accéder au schéma cible où dbt écrira
GRANT USAGE ON SCHEMA NYC_TAXI_DB.FINAL TO ROLE TRANSFORM;

-- Droit de créer des tables et des vues dans ce schéma
GRANT CREATE TABLE, CREATE VIEW ON SCHEMA NYC_TAXI_DB.FINAL TO ROLE TRANSFORM;

-- Droit de gérer les données des futures tables créées par dbt
GRANT SELECT, INSERT, UPDATE, DELETE ON FUTURE TABLES IN SCHEMA NYC_TAXI_DB.FINAL TO ROLE TRANSFORM;

-- ===================================================================
-- 5. Assignation du Rôle à l'Utilisateur dbt
-- ===================================================================

-- Assigner le rôle à l'utilisateur que dbt utilise pour se connecter
-- Remplace DBT par le bon nom d'utilisateur
GRANT ROLE TRANSFORM TO USER DBT;