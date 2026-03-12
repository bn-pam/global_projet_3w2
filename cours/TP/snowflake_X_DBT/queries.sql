-- Script SQL généré automatiquement pour Snowflake

-- Commandes pour la table : hosts
CREATE OR REPLACE TABLE hosts (
    "host_id" NUMBER,
    "host_name" VARCHAR,
    "host_since" VARCHAR,
    "host_location" VARCHAR,
    "host_response_time" VARCHAR,
    "host_response_rate" VARCHAR,
    "host_is_superhost" VARCHAR,
    "host_neighbourhood" VARCHAR,
    "host_identity_verified" VARCHAR
);


COPY INTO hosts
FROM 'https://raw.githubusercontent.com/gsoulat/Snowflake_and_Dbt/main/SNOWFLAKE/DATA/airbnb/hosts.csv'
FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1);

--------------------------------------------------

-- Commandes pour la table : listings
CREATE OR REPLACE TABLE listings (
    "id" NUMBER,
    "listing_url" VARCHAR,
    "name" VARCHAR,
    "description" VARCHAR,
    "neighborhood_overview" VARCHAR,
    "host_id" NUMBER,
    "latitude" FLOAT,
    "longitude" FLOAT,
    "property_type" VARCHAR,
    "room_type" VARCHAR,
    "accommodates" NUMBER,
    "bathrooms" FLOAT,
    "bedrooms" FLOAT,
    "beds" FLOAT,
    "amenities" VARCHAR,
    "price" VARCHAR,
    "minimum_nights" NUMBER,
    "maximum_nights" NUMBER
);


COPY INTO listings
FROM 'https://raw.githubusercontent.com/gsoulat/Snowflake_and_Dbt/main/SNOWFLAKE/DATA/airbnb/listings.csv'
FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1);

--------------------------------------------------

-- Commandes pour la table : reviews
CREATE OR REPLACE TABLE reviews (
    "listing_id" NUMBER,
    "date" VARCHAR
);


COPY INTO reviews
FROM 'https://raw.githubusercontent.com/gsoulat/Snowflake_and_Dbt/main/SNOWFLAKE/DATA/airbnb/reviews.csv'
FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1);

--------------------------------------------------

-- Commandes pour la table : tourists_per_year
CREATE OR REPLACE TABLE tourists_per_year (
    "year" NUMBER,
    "tourists" NUMBER
);


COPY INTO tourists_per_year
FROM 'https://raw.githubusercontent.com/gsoulat/Snowflake_and_Dbt/main/SNOWFLAKE/DATA/airbnb/tourists_per_year.csv'
FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1);

--------------------------------------------------
