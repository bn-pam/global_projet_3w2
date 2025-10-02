SELECT
    -- Informations ddata meteo
    dm.id AS data_meteo_id,             -- ID du produit
    dm.date,                    -- Nom de la sous-catégorie (ou autre colonne pertinente)
    dm.code_postal,    -- Catégorie

    -- Informations de la condition météo associée
    cm.id AS condition_id,          -- ID de la condition météo
    cm.type_condition AS type_condition_meteo, -- Doit correspondre à type_condition_produit
    cm.champ_meteo,                 -- Le champ météo concerné (température, humidité...)
    cm.seuil_min,                   -- Seuil minimum
    cm.seuil_max,                   -- Seuil maximum
    cm.unite                        -- Unité

FROM
    data_meteo dm  -- Table des produits (alias cp)

JOIN
    data_meteo_condition dmc -- Table de jointure (alias dmc)
    ON dm.id = dmc.id      -- Liaison via l'ID du produit

JOIN
    conditions_meteo cm -- Table des conditions (alias cm)
    ON dmc.condition_meteo_id = cm.id  -- Liaison via l'ID de la condition

WHERE
    dm.code_postal = 74000; -- code postal d'annecy (montagne)
-- ou sans where : ORDER BY type_condition_meteo ASC