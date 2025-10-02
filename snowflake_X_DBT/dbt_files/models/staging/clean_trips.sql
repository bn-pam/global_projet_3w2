WITH cleaned_trips_CTE as (
SELECT
    VendorID,
    COALESCE(passenger_count, 1) AS passenger_count, -- Si le nb de passagers est NULL, on met 1 par défaut (car une personne est forcément à l'orgine du trajet),
    trip_distance,
    RatecodeID,
    store_and_fwd_flag,
    PULocationID,
    DOLocationID,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    COALESCE(tip_amount, 0) AS tip_amount, -- Si le pourboire est NULL, on le remplace par 0 pour l'analyse future,
    tolls_amount,
    improvement_surcharge,
    total_amount,
    congestion_surcharge,
    CASE --on crée une règle pour traiter les suites de chiffre différemment selon le nb de chiffres
        -- D'abord, on traite les suite de microsecondes (16 chiffres)
        WHEN LENGTH(tpep_pickup_datetime::TEXT) = 16
        THEN TO_TIMESTAMP(tpep_pickup_datetime / 1000000.0) -- On divise pour obtenir des secondes

        -- Ensuite, on traite les suites de secondes (entre 8 et 10 chiffres)
        WHEN LENGTH(tpep_pickup_datetime::TEXT) BETWEEN 8 AND 10
        THEN TO_TIMESTAMP(tpep_pickup_datetime) -- On l'utilise directement

        -- Tout le reste est invalide
        ELSE NULL
    END AS pickup_datetime,

    -- même chose pour la date de fin
    CASE
        WHEN LENGTH(tpep_dropoff_datetime::TEXT) = 16
        THEN TO_TIMESTAMP(tpep_dropoff_datetime / 1000000.0) --on convertit en secondes

        WHEN LENGTH(tpep_dropoff_datetime::TEXT) BETWEEN 8 AND 10
        THEN TO_TIMESTAMP(tpep_dropoff_datetime) --c'est déjà en secondes

        ELSE NULL
    END AS dropoff_datetime

FROM {{ source('raw_nyc_taxi', 'YELLOW_TAXI_TRIPS') }} --on reprend notre source brute RAW comme source de données
)
,
filtered_CTE as (SELECT * FROM cleaned_trips_CTE
WHERE total_amount>0 -- exclure les montants négatifs
AND dropoff_datetime > pickup_datetime -- exclure les dates incohérentes (arrivée avant le départ)
AND pickup_datetime IS NOT NULL -- exclure les date de pickup nulles
AND PULocationID IS NOT NULL -- exclure les dates nulles et les location_ID nulles (inexploitables pour l'analyse)
AND trip_distance < 100 -- exclure les distances trop grandes
AND trip_distance > 0.1 -- exclure les trajets inférieurs à 0,1 mile
)
,
enriched_CTE as (
select *,
(datediff(minutes, pickup_datetime, dropoff_datetime)) as trip_duration_min,
round((tip_amount/total_amount * 100),2) as tip_percent,
-- Transformation et ajout des dimensions temporelles
DATE_PART('hour', pickup_datetime) AS pickup_hour,
DATE_PART('dayofweek', pickup_datetime) AS pickup_day,
DATE_PART('month', pickup_datetime) AS pickup_month,
from filtered_CTE
)

select *,
CASE WHEN trip_duration_min > 0  --on ne choisit que les trajets supérieurs à 0 min pour calculer la vitesse
    THEN round((trip_distance/(trip_duration_min/60)),2) --calcul de la vitesse
    ELSE null
    END
as avg_speed_mph
from enriched_CTE