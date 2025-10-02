SELECT DISTINCT -- Utiliser DISTINCT car une même condition peut s'appliquer à plusieurs produits,
                -- ou plusieurs conditions actives pour une ville peuvent recommander le même produit.

    -- Informations sur la localisation et la date du relevé météo
    dm.code_postal,
    dm.date AS date_releve_meteo,

    -- Informations sur la condition météo ACTIVE dans cette ville à cette date
    cm.id AS condition_meteo_active_id,
    cm.type_condition AS condition_meteo_active_type,
    cm.champ_meteo AS condition_meteo_active_champ,
    cm.seuil_min AS condition_meteo_active_seuil_min,
    cm.seuil_max AS condition_meteo_active_seuil_max,
    cm.unite AS condition_meteo_active_unite,

    -- Informations sur le produit recommandé
    cp.id AS produit_id,
    cp.sous_cat AS produit_sous_categorie,
    cp.cat AS produit_categorie,
    cp.univers_produit AS produit_univers
    -- Vous pouvez ajouter d'autres colonnes de cp si nécessaire
    -- cp.type_condition AS produit_type_condition -- Peut être utile pour vérification

FROM
    data_meteo dm -- Table contenant les relevés météo par code postal et date

-- Étape 1: Trouver les conditions météo (prédéfinies) qui sont actives
--          pour le relevé météo de la localisation souhaitée.
JOIN
    data_meteo_condition dmc ON dm.id = dmc.data_meteo_id -- !!! ATTENTION : Adaptez cette jointure !!!
                                                         -- Vérifiez le nom de la colonne dans 'dmc' qui référence 'data_meteo.id'.
                                                         -- Votre requête initiale utilisait 'dm.id = dmc.id', ce qui est probablement incorrect.
JOIN
    conditions_meteo cm ON dmc.condition_meteo_id = cm.id -- Jointure avec les détails de la condition météo active

-- Étape 2: Trouver les produits qui sont associés à ces conditions météo actives.
JOIN
    produit_condition_meteo mpcm ON cm.id = mpcm.condition_meteo_id -- Jointure via l'ID de condition météo commun

JOIN
    cat_produits cp ON mpcm.cat_produit_id = cp.id -- Jointure pour obtenir les détails du produit recommandé

WHERE
    -- Filtre sur la localisation souhaitée (à paramétrer idéalement)
    dm.code_postal = '74000' -- Exemple: Annecy

    -- Filtre pour ne prendre que le relevé météo le plus récent pour ce code postal
    AND dm.date = (
        SELECT MAX(sub_dm.date)
        FROM data_meteo sub_dm
        WHERE sub_dm.code_postal = dm.code_postal -- Sous-requête corrélée pour le même code postal
    )
    -- Alternative si vous voulez une date spécifique (aujourd'hui par exemple):
    -- AND dm.date = CURRENT_DATE -- Syntaxe standard SQL, peut varier (NOW(), GETDATE()...)
    -- Ou une date fixe :
    -- AND dm.date = '2025-03-28' -- Remplacez par la date souhaitée

ORDER BY
    dm.code_postal,         -- Regrouper par localisation
    cp.univers_produit,     -- Puis par type de produit
    cp.cat,
    cp.sous_cat;            -- Trier les produits pour la lisibilité