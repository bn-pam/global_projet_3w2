-- Description: Exemple de requête SQL pour obtenir les produits recommandés pour un magasin spécifique
-- sans la jointure de la table ville, certains CP ne fonctionneront pas

SELECT DISTINCT
    -- Informations sur le Magasin
    m.id AS magasin_id,
    m.ville AS magasin_ville,             -- Supposant une colonne 'nom' dans la table magasins
    m.adresse AS magasin_adresse,       -- Supposant une colonne 'adresse'
    m.code_postal AS magasin_code_postal, -- Code postal du magasin

    -- Informations sur la date du relevé météo pertinent (le plus récent)
    dm.date AS date_releve_meteo,

    -- Informations sur la condition météo ACTIVE dans la zone du magasin
    cm.id AS condition_meteo_active_id,
    cm.type_condition AS condition_meteo_active_type,
    cm.champ_meteo AS condition_meteo_active_champ,
    -- Décommentez si vous voulez voir les seuils qui ont déclenché la condition
    -- cm.seuil_min AS condition_meteo_active_seuil_min,
    -- cm.seuil_max AS condition_meteo_active_seuil_max,
    -- cm.unite AS condition_meteo_active_unite,

    -- Informations sur le Produit Recommandé pour ce magasin basé sur la météo
    cp.id AS produit_id,
    cp.sous_cat AS produit_sous_categorie,
    cp.cat AS produit_categorie,
    cp.univers_produit AS produit_univers

FROM
    magasins m -- <<-- Point de départ : la table des magasins

-- Étape 1: Joindre le magasin aux données météo de sa zone via le code postal
JOIN
    data_meteo dm ON m.code_postal = dm.code_postal

-- Étape 2: Trouver les conditions météo actives pour le relevé le plus récent de cette zone
JOIN
    data_meteo_condition dmc ON dm.id = dmc.data_meteo_id -- !!! ATTENTION : Toujours vérifier cette jointure !!!
JOIN
    conditions_meteo cm ON dmc.condition_meteo_id = cm.id

-- Étape 3: Trouver les produits associés à ces conditions météo actives
JOIN
    produit_condition_meteo mpcm ON cm.id = mpcm.condition_meteo_id
JOIN
    cat_produits cp ON mpcm.cat_produit_id = cp.id

WHERE
    -- Filtre principal : Choisissez comment vous voulez filtrer
    -- Option A : Filtrer par code postal (pour voir tous les magasins de cette zone)
    -- m.code_postal = '74000' -- Ici Annecy

    -- Option B : Filtrer par un magasin spécifique (par son ID ou son nom)
    -- m.id = 6 -- Remplacez par l'ID du magasin souhaité, ici magasin de lesquin
    m.ville = 'Lesquin' -- Remplacez par le nom exact de la ville du magasin
    -- m.code_postal LIKE '59%' -- Remplacez par le code postal ou le début du code postal (le département)
    --

    -- Condition pour s'assurer qu'on utilise uniquement le relevé météo le plus récent
    -- pour le code postal concerné (celui du magasin)
    AND dm.date = (
        SELECT MAX(sub_dm.date)
        FROM data_meteo sub_dm
        WHERE sub_dm.code_postal = m.code_postal -- Utilise le code postal du magasin (m) pour la sous-requête
    )
    -- Alternative pour une date spécifique (ex: aujourd'hui - attention à la fonction exacte)
    -- AND dm.date = CURRENT_DATE

ORDER BY
    m.ville,                    -- Regrouper les résultats par ville du magasin
    cp.univers_produit,         -- trier les produits recommandés par univers
    cp.cat,						-- trier les produits recommandés par cat
    cp.sous_cat;				-- trier les produits recommandés par sous-cat