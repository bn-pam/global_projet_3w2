---- récupérer une vue dans le schema FINAL, par heure de pickup des KPI : volume de trajets, distance moyenne, revenu quotidien

WITH hourly_data_CTE as (SELECT
pickup_hour,
count(*) as nb_of_trips,
round(avg(trip_distance),2) as avg_trip_distance,
round(sum(total_amount),2) as total_hourly_revenue
FROM {{ ref('clean_trips') }}
GROUP BY pickup_hour
)

select * FROM hourly_data_CTE