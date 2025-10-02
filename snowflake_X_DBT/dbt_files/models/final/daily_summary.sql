-- récupérer une vue dans le schema FINAL, par jour de pickup (joursem) des KPI : volume de trajets, distance moyenne, revenu quotidien
WITH daily_data_CTE as (SELECT
pickup_day,
count(*) as nb_of_trips,
round(avg(trip_distance),2) as avg_trip_distance,
round(sum(total_amount),2) as total_daily_revenue
FROM {{ ref('clean_trips') }}
GROUP BY pickup_day
)

select * FROM daily_data_CTE