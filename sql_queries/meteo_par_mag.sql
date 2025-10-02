SELECT
    m.id AS magasin_id,
    m.adresse,
    m.code_postal AS magasin_cp,
    m.ville AS magasin_ville,
    d.id AS meteo_id,
    d.date AS meteo_date, -- Date de la météo
    d.temp_day,           -- Température en journée
    d.weather_description -- Description du temps
    -- Ajouter d'autres colonnes de 'd' (data_meteo) ici
FROM
    magasins m -- Nom réel de la table
JOIN
    data_meteo d ON m.code_postal = d.code_postal -- Jointure sur le code postal
-- Optionnel: Filtrer pour un magasin ou une date spécifique
-- WHERE
--    m.id = 42 -- Remplacez par l'ID d'un magasin
--    AND d.date = '2025-03-26' -- Remplacez par la date souhaitée
ORDER BY
    m.id, d.date; -- Tri par ID de magasin puis date de météo