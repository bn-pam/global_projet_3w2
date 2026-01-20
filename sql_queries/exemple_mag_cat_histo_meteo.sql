SELECT
    m.ville AS Magasin,
    dm.date AS Date_Mesure,

    -- 1. Températures
    dm.temp_day AS Temp_Actuelle,
    CAST(Stats_Calculees.Moyenne_Historique AS DECIMAL(5,2)) AS Temp_Normale, -- On arrondit pour faire propre
    (dm.temp_day - Stats_Calculees.Moyenne_Historique) AS Ecart,

    -- 2. Logique Business (Calcul du statut)
    CASE
        WHEN (dm.temp_day - Stats_Calculees.Moyenne_Historique) > 5 THEN 'Beaucoup plus chaud 🔥'
        WHEN (dm.temp_day - Stats_Calculees.Moyenne_Historique) > 1 THEN 'Plus chaud ☀️'
        WHEN (dm.temp_day - Stats_Calculees.Moyenne_Historique) < -5 THEN 'Beaucoup plus froid 🥶'
        WHEN (dm.temp_day - Stats_Calculees.Moyenne_Historique) < -1 THEN 'Plus froid 🧥'
        ELSE 'De saison 🌱'
    END AS Status_Meteo,

    -- 3. Suggestion Marketing
    cm.type_condition AS Condition_Ciel,
    cp.cat AS Categorie,
    cp.sous_cat AS Produit_Suggere

FROM Magasins m

-- Jointures Géographiques
JOIN Villes v ON m.code_postal = v.code_postal
JOIN Data_Meteo dm ON v.code_postal = dm.code_postal

-- Jointures Produits
JOIN Data_Meteo_Condition dmc ON dm.id = dmc.data_meteo_id
JOIN Conditions_Meteo cm ON dmc.condition_meteo_id = cm.id
JOIN Produit_Condition_Meteo pcm ON cm.id = pcm.condition_meteo_id
JOIN Cat_Produits cp ON pcm.cat_produit_id = cp.id

-- 🚨 LA CORRECTION EST ICI 🚨
-- Au lieu de joindre la table brute, on joint une version "résumée"
JOIN (
    SELECT
        code_postal,
        semaine,
        AVG(temp_moy_hist) AS Moyenne_Historique -- On fait la moyenne de 2023, 2024, etc.
    FROM Stats_Climat
    GROUP BY code_postal, semaine
) Stats_Calculees
ON v.code_postal = Stats_Calculees.code_postal
AND Stats_Calculees.semaine = DATEPART(iso_week, dm.date)

-- Filtre : On cast en string pour être sûr que le LIKE fonctionne
-- ici on prend par exemple lesquin
WHERE m.ville like 'Lesquin'

-- Tri
ORDER BY dm.date DESC;