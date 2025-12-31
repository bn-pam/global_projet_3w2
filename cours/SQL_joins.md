```mermaid
graph TD
    A(JOINTURES SQL) --> B[INNER JOIN<br/><i>Jointure interne</i><br/>Lignes où la condition<br/>est vraie dans <u>les deux</u> tables];
    A --> C(OUTER JOINS);
    A --> E[CROSS JOIN<br/><i>Jointure croisée</i><br/>Produit cartésien :<br/><u>Toutes</u> les combinaisons de lignes];

    subgraph "OUTER JOINS (Jointures externes)"
        C --> D[LEFT JOIN<br/><i>Jointure gauche</i><br/><u>Toutes</u> les lignes de la table de <u>gauche</u>,<br/>+ correspondances de droite sinon NULL];
        C --> F[RIGHT JOIN<br/><i>Jointure droite</i><br/><u>Toutes</u> les lignes de la table de <u>droite</u>,<br/>+ correspondances de gauche sinon NULL];
        C --> G[FULL OUTER JOIN<br/><i>Jointure externe complète</i><br/><u>Toutes</u> les lignes des <u>deux</u> tables,<br/>avec NULL là où il n'y a pas de correspondance];
    end
    

```

```mermaid
graph TD
    A(JOINTURES SQL) --> B[INNER JOIN<br/><i>Intersection</i><br/>Uniquement les correspondances];
    
    A --> C(OUTER JOINS);
    subgraph "OUTER JOINS (Jointures externes)"
        C --> D[LEFT JOIN<br/><u>Tout</u> Gauche + Correspondances Droite];
        C --> F[RIGHT JOIN<br/><u>Tout</u> Droite + Correspondances Gauche];
        C --> G[FULL OUTER JOIN<br/><u>Tout</u> Gauche + <u>Tout</u> Droite];
    end

    A --> E[CROSS JOIN<br/><i>Produit cartésien</i>];

```

SQL COMPARAISON: FULL OUTER JOIN POUR LA RECONCILIATION DE DONNÉES

C'est la commande **reine** pour faire une comparaison (Data Reconciliation).

Dans le monde des jointures (Left, Right, Inner), le `full_outer` est celui qui dit : **"Je ne veux perdre personne."**

Voici l'explication simple et visuelle :

### 1\. Le Concept

Le `full_outer` prend **TOUTES** les lignes de ta `source` (CSV) et **TOUTES** les lignes de ta `target` (Table) et essaie de les coller ensemble via les `join_keys`.

### 2\. Les 3 cas de figure générés

Dans ton résultat `comparison`, tu auras forcément l'une de ces 3 situations pour chaque ligne :

  * **Cas A : Le Match (L'idéal)**

      * La clé existe dans la `source` ET dans la `target`.
      * **Résultat :** Les colonnes sont remplies des deux côtés. C'est là que tu pourras comparer les valeurs (prix, dates, etc.).

  * **Cas B : Seulement dans la Source (Ligne manquante en base)**

      * La clé est dans la `source` mais PAS dans la `target`.
      * **Résultat :** Les colonnes `target` seront remplies de **`NULL`**.
      * *Interprétation :* C'est une nouvelle ligne dans ton CSV qui n'est pas encore en base.

  * **Cas C : Seulement dans la Target (Ligne en trop en base)**

      * La clé est dans la `target` mais PAS dans la `source`.
      * **Résultat :** Les colonnes `source` seront remplies de **`NULL`**.
      * *Interprétation :* C'est une ligne qui existe en base mais qui a disparu de ton CSV (ou qui n'a pas été extraite).

-----

### 3\. Exemple Concret

Imagine que tu compares sur la clé `ID` :

**Source (CSV)**
| ID | Val |
| :--- | :--- |
| 1 | A |
| 2 | B |

**Target (Table)**
| ID | Val |
| :--- | :--- |
| 1 | A |
| 3 | C |

**Résultat du `full_outer` :**

| ID | Source\_Val | Target\_Val | Analyse |
| :--- | :--- | :--- | :--- |
| **1** | A | A | **Match** (Présent partout) |
| **2** | B | `NULL` | **Source Only** (Absent de la table) |
| **3** | `NULL` | C | **Target Only** (Absent du CSV) |

### Pourquoi c'est parfait pour ton besoin ?

Si tu avais fait un `inner_join`, tu aurais perdu les IDs 2 et 3. Tu n'aurais jamais su qu'il y avait des différences.
Avec le `full_outer`, tu as une vue panoramique des écarts.

**Astuce PySpark pour la suite :**
Une fois cette jointure faite, pour filtrer les différences, tu chercheras souvent :

```python
# Lignes présentes d'un seul côté
diffs = comparison.filter("source_col IS NULL OR target_col IS NULL")
```