SELECT
    -- Informations de la catégorie produit
    cp.id AS produit_id,             -- ID du produit
    cp.sous_cat,                    -- Nom de la sous-catégorie
    cp.cat AS categorie_produit,    -- Catégorie
    cp.univers_produit,             -- Univers
    cp.type_condition AS type_condition_produit, -- Le type de condition assigné au produit

    -- Informations de la condition météo
    cm.id AS condition_id,          -- ID de la condition météo
    cm.type_condition AS type_condition_meteo, -- Doit correspondre à type_condition_produit
    cm.champ_meteo,                 -- Le champ météo concerné (température, humidité...)
    cm.seuil_min,                   -- Seuil minimum
    cm.seuil_max,                   -- Seuil maximum
    cm.unite                        -- Unité

FROM
    cat_produits cp  -- Table des produits (alias cp)

JOIN
    produit_condition_meteo mpcm -- Table de jointure (alias mpcm)
    ON cp.id = mpcm.cat_produit_id      -- Liaison via l'ID du produit

JOIN
    conditions_meteo cm -- Table des conditions (alias cm)
    ON mpcm.condition_meteo_id = cm.id  -- Liaison via l'ID de la condition

WHERE
    cp.id = 250; -- <--- ID d'un produit spécifique

-- Alternative : si vous préférez chercher par nom de sous-catégorie (si unique)
-- WHERE cp.sous_cat = 'Radiateur'; -- <--- REMPLACEZ par le nom exact