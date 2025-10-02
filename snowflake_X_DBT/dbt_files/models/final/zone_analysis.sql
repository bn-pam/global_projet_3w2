-- créer une vue par zone géographique des KPI : revenu, volume de trajets, popularité (rang) et % de popularité (fréquence des trajets par zone)
WITH zone_data_CTE as (SELECT
PULocationID as pickup_zone_id,
count(*) as nb_of_trips,
round(sum(total_amount),2) as total_zone_revenue
FROM {{ ref('clean_trips') }}
GROUP BY PULocationID
ORDER BY nb_of_trips DESC
)

SELECT *,
    RANK() OVER (ORDER BY nb_of_trips DESC) AS popularity_zone,
    ROUND(nb_of_trips * 100.0 / SUM(nb_of_trips) OVER (), 2) AS popularity_percent
FROM zone_data_CTE
ORDER BY popularity_zone ASC