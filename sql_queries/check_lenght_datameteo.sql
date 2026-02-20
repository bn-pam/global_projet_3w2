--requête pour récupérer la profondeur de date de la meteo par ville
SELECT
    v.commune AS Ville,
    v.code_postal AS Code_Postal,
    MIN(dm.date) AS Date_Debut_Histo,
    MAX(dm.date) AS Date_Fin_Histo,
    -- Calcul de la durée en jours
    DATEDIFF(day, MIN(dm.date), MAX(dm.date)) AS Duree_Totale_Jours,
    COUNT(dm.id) AS Nombre_Releves_Meteo
FROM Villes v
JOIN Data_Meteo dm ON v.code_postal = dm.code_postal
WHERE v.code_postal = 74000 -- Changer de CP ici
GROUP BY v.commune, v.code_postal;