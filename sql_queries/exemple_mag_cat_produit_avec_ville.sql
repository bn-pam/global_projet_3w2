SELECT DISTINCT
    -- Informations sur le Magasin
    m.id AS magasin_id,
    m.ville AS magasin_ville,
    m.adresse AS magasin_adresse,
    m.code_postal AS magasin_code_postal_original, -- Le code (potentiellement CEDEX) du magasin

    -- Informations de la Ville Mappée (depuis la table de mapping 'villes')
    v.commune AS nom_ville,                      -- Nom de la ville via mapping
    v.code_postal AS code_postal_utilise_pour_meteo, -- Le code postal standard utilisé pour la météo

    -- Informations sur la date du relevé météo pertinent
    dm.date AS date_releve_meteo,

    -- Informations sur la condition météo ACTIVE dans la zone mappée
    cm.id AS condition_meteo_active_id,
    cm.type_condition AS condition_meteo_active_type,
    cm.champ_meteo AS condition_meteo_active_champ,
    -- cm.seuil_min AS condition_meteo_active_seuil_min,
    -- cm.seuil_max AS condition_meteo_active_seuil_max,
    -- cm.unite AS condition_meteo_active_unite,

    -- Informations sur le Produit Recommandé
    cp.id AS produit_id,
    cp.sous_cat AS produit_sous_categorie,
    cp.cat AS produit_categorie,
    cp.univers_produit AS produit_univers

FROM
    magasins m -- <<-- On part toujours du magasin spécifique

-- Étape 1: Mapper le code postal (original) du magasin vers le code postal météo standard via la table 'villes'
JOIN
    villes v ON m.code_postal = v.code_postal -- *** ADAPTER les noms de colonnes si besoin ***
                                                     -- (ex: m.code_postal et v.code_postal_input ou v.code_postal)
-- Étape 2: Joindre avec les données météo en utilisant le code postal standard/mappé obtenu de la table 'villes'
JOIN
    data_meteo dm ON v.code_postal = dm.code_postal -- *** ADAPTER le nom de colonne v.code_postal_meteo si besoin ***

-- Étape 3: Trouver les conditions météo actives pour le relevé le plus récent de cette zone (basé sur le code postal mappé)
JOIN
    data_meteo_condition dmc ON dm.id = dmc.data_meteo_id -- !!! TOUJOURS VÉRIFIER CETTE JOINTURE !!!
JOIN
    conditions_meteo cm ON dmc.condition_meteo_id = cm.id

-- Étape 4: Trouver les produits associés à ces conditions météo actives
JOIN
    produit_condition_meteo mpcm ON cm.id = mpcm.condition_meteo_id
JOIN
    cat_produits cp ON mpcm.cat_produit_id = cp.id

WHERE
    -- Filtre principal : Sélectionner UN magasin spécifique
    --m.id = 102 -- Ici le magasin de beauvais par son ID
	m.ville LIKE 'beauvais' -- Ici le magasin de Beauvais par son nom de ville

    -- Condition pour s'assurer qu'on utilise uniquement le relevé météo le plus récent
    -- pour le CODE POSTAL MÉTÉO (v.code_postal_meteo) correspondant à la localisation du magasin
    --AND dm.date = (
    --    SELECT MAX(sub_dm.date)
    --    FROM data_meteo sub_dm
    --    WHERE sub_dm.code_postal = v.code_postal -- <<-- Changement ici: utilise le code postal mappé (v.code_postal_meteo)
    --)
    -- Alternative pour une date spécifique
    -- AND dm.date = CURRENT_DATE

ORDER BY
    -- Tri par produit, car le magasin et la ville sont fixes pour ce filtrage
    cp.univers_produit,
    cp.cat,
    cp.sous_cat;