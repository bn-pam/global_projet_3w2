## 🎓 Mini-Cours : Le SQL pour Construire un Pitch

#### Leçon 1 : La Photo de Famille (L'agrégation avec `GROUP BY`)

La première chose que nous avons faite a été de comprendre la "vue d'ensemble" de nos données. Nous avions des tables avec des millions de lignes et de segments, ce qui est inutile pour un pitch.

Nous avons utilisé `GROUP BY` pour "écraser" ces lignes en résumés utiles.

  * **Votre Question :** "J'ai 50 lignes pour 'ALI' (Actifs, Inactifs, Promophiles...). Je veux juste *un* chiffre total pour 'ALI'."
  * **La Commande SQL :** `GROUP BY from_member`
  * **La Logique :** C'est l'équivalent d'un **Tableau Croisé Dynamique** dans Excel. On dit à SQL : "Prends toutes les lignes qui ont 'ALI' dans la colonne `from_member`, et fais-en un seul groupe. Puis, fais la `AVG()` (moyenne) ou le `SUM()` (la somme) de leurs chiffres."

**Votre Requête Corrigée :**

```sql
SELECT
    from_member AS enseigne,
    AVG(base_customers) AS total_clients_12m,
    ROUND(AVG(base_rpc), 2) AS revenu_moyen_par_client_12m
    /* ... etc. ... */
FROM
    `shared_customers_profile_last12m`
GROUP BY
    from_member; -- La commande clé
```

-----

#### Leçon 2 : Le Double-Clic (Le filtrage avec `WHERE`)

Une fois la vue d'ensemble obtenue, nous avons voulu "zoomer" sur les détails les plus importants.

  * **Votre Question :** "OK, j'ai les totaux. Maintenant, montrez-moi *seulement* les clients de 'LRM' qui sont *vraiment* partagés (plus de 15%) et qui ont un RPC 'moyen' (entre 100€ et 300€)."
  * **La Commande SQL :** `WHERE`
  * **La Logique :** Le `WHERE` est votre **filtre**. C'est la commande la plus puissante pour affiner votre analyse et ne garder que les lignes qui vous intéressent.

**L'Écueil (Le Piège) :**
C'est là que nous avons eu notre premier "bug". Vous avez filtré `base_rpc < 300` pour `from_member = "LRM"`. Mais comme le RPC de LRM est en fait de 1200€, le filtre n'a **rien retourné**. Cela a prouvé que LRM est une enseigne à "gros panier".

```sql
SELECT
    from_member, to_member, pct_shared, base_rpc
FROM
    `shared_customers_profile_last12m`
WHERE
    from_member = 'LRM'
    AND pct_shared > 0.15  -- Filtre 1
    AND base_rpc > 100     -- Filtre 2
    AND base_rpc < 300;    -- Filtre 3 (celui qui bloquait)
```

-----

#### Leçon 3 : L'Enrichissement (La Jointure avec `JOIN`)

C'est là que la vraie magie opère. Nous avions deux tables, chacune avec une partie de la réponse :

1.  `shared_customers_profile` (Table A) : "Le client LRM-\>BOU rapporte **150€ de plus**."
2.  `shared_customers_last12m` (Table B) : "Il y a **1.5 Million** de clients LRM-\>BOU."

<!-- end list -->

  * **Votre Question :** "Quel est le **volume d'affaires supplémentaire total** ? (c'est-à-dire 150€ \* 1.5 Million)"
  * **La Commande SQL :** `JOIN ... ON ...`
  * **La Logique :** Le `JOIN` permet de fusionner deux tables en une seule grande table, en les "zippant" ensemble grâce à une clé commune (ici, le couple `from_member` et `to_member`).

**Votre Requête Corrigée :**

```sql
SELECT
    T1.from_member,
    T1.to_member,
    -- Le calcul magique, rendu possible par le JOIN --
    (T1.shared_rpc_in_from - T1.base_rpc) * T2.shared_customers AS volume_affaires_supplementaire
FROM
    `shared_customers_profile_last12m` AS T1 -- Table A
JOIN
    `shared_customers_last12m` AS T2 -- Table B
ON
    T1.from_member = T2.from_member AND T1.to_member = T2.to_member -- La "fermeture éclair"
WHERE
    T1.from_member = 'LRM';
```

-----

#### Leçon 4 (La Plus Importante) : La "Grammaire" de vos Données

Au-delà du SQL, notre plus grande découverte a été de comprendre la **signification** de vos colonnes. C'est 90% du travail.

1.  **Le Piège du "Total" (`customer_activity`) :** Nous avons réalisé que faire un `SUM()` sur une table de scores était "délirant". Pourquoi ? Parce que la table contenait à la fois les détails ("Actifs", "Inactifs") et le total ("Ensemble"). Additionner tout cela revenait à compter 3 fois chaque client.

      * **La Leçon :** Toujours investiguer (`SELECT DISTINCT customer_activity`) pour trouver la ligne "Total" (`'Scope Valiuz : Ensemble'` ou autre) et filtrer dessus.

2.  **La Magie de `_in_from` :** Nous nous sommes demandé "Où va le gain ? Chez A ou B ?".

      * **La Leçon :** Le nom de la colonne `shared_rpc_in_from` nous a donné la réponse. Le revenu est mesuré **"in from\_member"**. Le gain de 230M€ est donc bien pour LRM, et non pour BOU.

3.  **Le Mystère du `VLZ` (`member = 'VLZ'`) :** Nous voulions le "total de tous les clients de l'alliance".

      * **La Leçon :** Nous avons découvert que le `member = 'VLZ'` n'était pas une enseigne, mais la **vue dédupliquée de tout l'écosystème**. C'était la clé pour trouver le nombre total de clients uniques de l'alliance, sans avoir à faire des estimations fausses.

### Résumé des Compétences Vues

  * `SELECT` : Choisir vos colonnes.
  * `FROM` : Choisir votre table.
  * `WHERE` : **Filtrer** vos lignes (essentiel pour zoomer et pour ne pas compter en double).
  * `GROUP BY` : **Agréger** vos lignes en groupes (passer du détail au résumé).
  * `JOIN` : **Fusionner** plusieurs tables pour enrichir votre analyse.
  * `ORDER BY` : **Trier** le résultat (pour trouver le `TOP 10`).


-----
## Bonus : 4 Fonctions SQL Utilitaires

### 1\. Les Alias (`AS`) - L'Art de Renommer

C'est le concept le plus important pour la lisibilité de votre pitch. Nous l'avons utilisé dans *chaque* requête.

  * **La Commande :** `AS`
  * **Ce qu'elle fait :** Elle renomme une colonne ou une table. Sans elle, vos colonnes s'appelleraient `(shared_rpc_in_from - base_rpc)` ce qui est illisible.
  * **Exemple :**
    ```sql
    SELECT
        (T1.shared_rpc_in_from - T1.base_rpc) * T2.shared_customers AS volume_affaires_supplementaire
    FROM
        `...profile...` AS T1 -- T1 est un alias pour le nom de la table
    JOIN
        `...last12m...` AS T2 -- T2 est un alias
    ```
    `AS volume_affaires_supplementaire` est ce qui donne un nom propre à votre KPI.

### 2\. Les Fonctions d'Agrégation (`SUM`, `AVG`, `MIN`, `MAX`) - Le Cœur du Calcul

J'ai parlé de `GROUP BY`, mais ce sont ces fonctions qui font le vrai travail de calcul à l'intérieur de chaque groupe.

  * **Les Commandes :** `SUM()` (Somme), `AVG()` (Moyenne), `MIN()` (Minimum), `MAX()` (Maximum), `COUNT()` (Compter).
  * **Ce qu'elles font :** Elles prennent un ensemble de lignes et le réduisent à un seul chiffre.
  * **Exemple :**
    ```sql
    /* La requête pour trouver le total des clients uniques
       de l'alliance (VLZ)
    */
    SELECT
        SUM(nb_cust_vlz) AS total_clients_uniques_ecosysteme
    FROM
        `...gold_count_vlz_promo_sensitivity`
    WHERE
        member = 'VLZ'
        AND customer_activity = 'Scope Valiuz : Ensemble'; -- (Le fameux filtre anti-doublon)
    ```

### 3\. Les Fonctions de Formatage (`ROUND`) - La Propreté

Vos chiffres (`37.036641656`) étaient inutilisables en l'état.

  * **La Commande :** `ROUND(valeur, nombre_de_décimales)`
  * **Ce qu'elle fait :** Elle arrondit un chiffre pour le rendre propre et lisible sur un slide.
  * **Exemple :**
    ```sql
    SELECT
        ROUND((shared_rpc_in_from - base_rpc), 2) AS gain_de_revenu_par_client
    FROM
        `...profile...`
    ```

### 4\. Les Fonctions de Fenêtrage (`ROW_NUMBER`) - L'Analyse Avancée

Nous l'avons utilisée une fois, pour la table mensuelle. C'est un concept plus avancé que le `GROUP BY`.

  * **La Commande :** `ROW_NUMBER() OVER(PARTITION BY ... ORDER BY ...)`
  * **Ce qu'elle fait :** Elle ne "réduit" pas les lignes comme `GROUP BY`. Elle "numérote" les lignes à l'intérieur d'un groupe.
  * **Exemple :**
    ```sql
    /* La requête pour trouver le DERNIER mois
       de données pour chaque enseigne
    */
    WITH LatestData AS (
        SELECT
            member,
            month_start,
            active_customers,
            ROW_NUMBER() OVER(PARTITION BY member ORDER BY month_start DESC) as rn
        FROM
            `...table_mensuelle...`
    )
    SELECT * FROM LatestData WHERE rn = 1; -- On ne garde que la ligne n°1
    ```

-----