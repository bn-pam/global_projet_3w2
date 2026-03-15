-- 1. Sélection des champs principaux :
-- Magasin (code_postal), Température actuelle, Température normale,
-- Ecart, Catégorie et Sous-catégorie
SELECT
    m.code_postal AS Magasin,
    dm.temp_day AS Temp_Actuelle,
    -- Syntaxe Azure SQL pour l'arrondi et le calcul de moyenne
    ROUND(AVG(sc.temp_moy_hist), 1) AS Temp_Normale,
    ROUND((dm.temp_day - AVG(sc.temp_moy_hist)), 1) AS Ecart,
    cp.cat AS Categorie,
	cp.sous_cat AS Sous_Categorie
FROM Magasins m
-- 2. Jointures géographiques
INNER JOIN Villes v ON m.code_postal = v.code_postal
INNER JOIN Data_Meteo dm ON v.code_postal = dm.code_postal
-- 3. Jointure historique (DATEPART pour Azure SQL)
INNER JOIN Stats_Climat sc ON v.code_postal = sc.code_postal
    AND sc.semaine = DATEPART(iso_week, dm.date)
-- 4. Jointures recommandations Cat produits
INNER JOIN Data_Meteo_Condition dmc ON dm.id = dmc.data_meteo_id
INNER JOIN Conditions_Meteo cm ON dmc.condition_meteo_id = cm.id
INNER JOIN Produit_Condition_Meteo pcm ON cm.id = pcm.condition_meteo_id
INNER JOIN Cat_Produits cp ON pcm.cat_produit_id = cp.id
WHERE m.code_postal LIKE '59810' -- Filtre sur la ville (ex: Lesquin)
GROUP BY m.code_postal, dm.temp_day, cp.cat, cp.sous_cat;