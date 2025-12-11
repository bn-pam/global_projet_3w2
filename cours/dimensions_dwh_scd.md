# SCD 1, 2 et 3 : Les Dimensions à Évolution Lente dans un DWH

Dans la méthodologie de Ralph Kimball, les données de référence (Clients, Produits, Employés) ne sont pas statiques ; elles changent, mais de manière irrégulière et moins fréquente que les transactions. On appelle cela les **SCD (Slowly Changing Dimensions)** ou Dimensions à Évolution Lente.

Voici un topo théorique structuré sur les trois types classiques (1, 2 et 3) pour gérer ces changements.

---

### 1. Le Type 1 : L'Écrasement (Overwrite)

C'est l'approche la plus simple, souvent utilisée pour corriger des erreurs de saisie ou lorsque l'historique n'a aucune valeur analytique pour le métier.



* **Le principe :** On remplace l'ancienne valeur par la nouvelle.
* **Mécanisme :** Si un attribut change dans le système source, on met à jour la colonne correspondante dans la dimension. Aucune nouvelle ligne n'est créée.
* **Conséquence :** L'information précédente est définitivement perdue. Tous les faits passés (fact table) pointeront désormais vers cette nouvelle valeur, comme si elle avait toujours existé.

> **Exemple :** Un client s'appelle "Jean Dupont". On se rend compte d'une faute de frappe et on corrige en "Jean Dupont". On ne veut pas garder la trace de "Dupont".

**Avantages :** Très simple à implémenter, économie d'espace disque.
**Inconvénients :** Perte totale de l'historique. Fausse la réalité historique des rapports passés.

---

### 2. Le Type 2 : L'Historisation par Ligne (Add New Row)

C'est la méthode la plus courante et la plus "pure" au sens de Kimball pour suivre l'évolution précise d'une entité.



* **Le principe :** On conserve l'ancienne ligne telle quelle et on insère une **nouvelle ligne** pour la nouvelle version de l'entité.
* **Mécanisme technique :**
    * Nécessite l'utilisation d'une **clé de substitution (Surrogate Key)** différente de la clé métier (Business Key).
    * On ajoute souvent des colonnes de gestion : `Date_Début`, `Date_Fin`, et un drapeau `Est_Actif` (Current Flag).
* **Conséquence :** L'historique est parfaitement préservé. Les ventes réalisées en 2022 pointent vers la ligne "version 2022" du client. Les ventes de 2024 pointent vers la ligne "version 2024".

> **Exemple :** Le client Jean déménage de Paris à Lyon.
> * Ligne 1 (Paris) : Date de fin mise à jour à hier. Statut = Inactif.
> * Ligne 2 (Lyon) : Créée aujourd'hui. Date de début = aujourd'hui. Statut = Actif.

**Avantages :** Historique complet et précis. Permet de rejouer l'activité passée dans son contexte exact.
**Inconvénients :** Augmente la taille de la table dimension (explosion du volume si changements fréquents). Complexifie un peu l'ETL.

---

### 3. Le Type 3 : L'Historisation par Colonne (Add New Attribute)

Ce type est plus rare. Il est utilisé pour une analyse comparative spécifique ("Avant vs Maintenant").



* **Le principe :** On conserve l'ancienne valeur dans une colonne dédiée sur la **même ligne**.
* **Mécanisme :** On ajoute une colonne à la structure de la table, souvent appelée `Ancienne_Valeur` ou `Valeur_Initiale`.
* **Conséquence :** On ne garde qu'une portion limitée de l'histoire (généralement juste la valeur précédente ou la valeur d'origine). Si le client change une troisième fois, la première valeur est écrasée par la deuxième.

> **Exemple :** Une réorganisation des forces de vente. Un vendeur change de "Région Est" à "Région Nord".
> * Colonne `Région_Actuelle` : devient "Nord".
> * Colonne `Région_Précédente` : devient "Est".

**Avantages :** Permet de comparer facilement l'ancien et le nouveau statut dans une même requête SQL sans jointure complexe.
**Inconvénients :** Historique limité (on ne garde que la dernière modification). Nécessite de modifier la structure de la table (ALTER TABLE) si on n'a pas prévu les colonnes à l'avance.

---

### Synthèse Comparative

Pour visualiser rapidement les différences :

| Caractéristique | Type 1 (Écrasement) | Type 2 (Nouvelle Ligne) | Type 3 (Nouvelle Colonne) |
| :--- | :--- | :--- | :--- |
| **Action** | UPDATE | INSERT | UPDATE (avec déplacement) |
| **Conservation Historique** | Aucune | Totale (Illimitée) | Partielle (Limitée) |
| **Complexité ETL** | Faible | Moyenne/Haute | Moyenne |
| **Impact Stockage** | Nul | Fort | Faible |
| **Cas d'usage typique** | Correction d'erreurs | Changement d'adresse, de statut marital | Réorganisation commerciale |

### Note de l'expert
Bien que ces trois types soient les fondamentaux, Kimball a par la suite défini des types hybrides (comme le **Type 6**, qui combine 1+2+3) ou le **Type 4** (table d'historique séparée) pour répondre à des besoins plus complexes de performance et de traçabilité.

## Exemples pratiques pour chaque type

Prenons un **scénario unique** pour les trois exemples afin de bien comparer :
> **Le Scénario :** L'employé **Paul Martin** travaille à **Paris**. Il est muté à **Lyon** le 1er Février 2024.

Voici comment la table de dimension réagit pour chaque type.

---

### 1. Exemple SCD Type 1 (Écrasement)
Ici, nous n'avons besoin que de la clé métier (ID de l'employé).

**AVANT le changement (au 31 Janvier) :**

| ID_Employé | Nom | Ville |
| :--- | :--- | :--- |
| 1001 | Paul Martin | Paris |

**APRÈS le changement (au 1er Février) :**

| ID_Employé | Nom | Ville |
| :--- | :--- | :--- |
| 1001 | Paul Martin | **Lyon** |

> **Observation :** La mention "Paris" a disparu. Si vous sortez un rapport sur les ventes de Janvier, elles seront attribuées à "Lyon", ce qui est historiquement faux.

---

### 2. Exemple SCD Type 2 (Nouvelle Ligne)
Ici, c'est plus complexe. Nous avons besoin d'une **Clé Technique** (clé primaire de la table, auto-incrémentée) différente de l'**ID_Employé** (clé métier qui reste fixe), ainsi que de dates de validité.

**AVANT le changement :**

| Clé_Tech | ID_Employé | Nom | Ville | Date_Début | Date_Fin | Actif |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55 | 1001 | Paul Martin | Paris | 01/01/2020 | NULL | Oui |

**APRÈS le changement (au 1er Février) :**

| Clé_Tech | ID_Employé | Nom | Ville | Date_Début | Date_Fin | Actif |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 55 | 1001 | Paul Martin | Paris | 01/01/2020 | **31/01/2024** | **Non** |
| **89** | 1001 | Paul Martin | **Lyon** | **01/02/2024** | NULL | **Oui** |

> **Observation :**
> * La ligne 55 est "fermée" (Date de fin remplie, statut Non).
> * La ligne 89 est créée pour le nouveau statut. L'historique est sauf.

---

### 3. Exemple SCD Type 3 (Nouvelle Colonne)
Ici, on revient à une ligne unique par employé, mais on a prévu une colonne spécifique pour stocker la valeur précédente.

**AVANT le changement :**

| ID_Employé | Nom | Ville_Actuelle | Ville_Précédente |
| :--- | :--- | :--- | :--- |
| 1001 | Paul Martin | Paris | NULL |

**APRÈS le changement (au 1er Février) :**

| ID_Employé | Nom | Ville_Actuelle | Ville_Précédente |
| :--- | :--- | :--- | :--- |
| 1001 | Paul Martin | **Lyon** | **Paris** |

> **Observation :** On sait qu'il est à Lyon et qu'il vient de Paris. Mais s'il déménage ensuite à Marseille, "Paris" sera écrasé par "Lyon" dans la colonne précédente. On perd l'historique "profond".

---