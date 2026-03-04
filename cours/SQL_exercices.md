Parfait \! C'est la meilleure façon de solidifier la compréhension.

Imaginons que nous travaillons avec ces deux tables très simples. Prends une minute pour bien les regarder.

-----

### Le Contexte : Nos Données

**Table `Clients`**
| ID\_Client | Nom |
| :--- | :--- |
| 1 | Alice |
| 2 | Bob |
| 3 | Carole |

**Table `Commandes`**
| ID\_Commande | Produit | ID\_Client |
| :--- | :--- | :--- |
| 101 | Vélo | 2 |
| 102 | Casque | 1 |
| 103 | Gants | 2 |
| 104 | Sonnette | 4 |

-----

### Exercice 1 : La base (L'intersection)

**Objectif** : Lister uniquement les clients qui ont passé une commande, en affichant leur nom et le produit commandé.

**Ta mission** : Tu veux voir une liste qui ressemble à :

  * Bob, Vélo
  * Alice, Casque
  * Bob, Gants

**Quel type de jointure utiliserais-tu et pourquoi ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`INNER JOIN`**.

**Explication** : L'**`INNER JOIN`** est parfait ici car il ne garde que les lignes qui ont une correspondance des deux côtés. Il va ignorer **Carole** (qui n'a pas de commande) et la commande de la **sonnette** (qui a un `ID_Client` invalide). Il ne montre que les associations réussies.

\</details\>

-----

### Exercice 2 : Tout le monde à bord \! (La jointure de gauche)

**Objectif** : Je veux voir **tous** mes clients, et s'ils ont passé une commande, afficher le produit. S'ils n'ont rien commandé, je veux quand même les voir dans la liste.

**Ta mission** : Tu veux voir une liste qui ressemble à :

  * Alice, Casque
  * Bob, Vélo
  * Bob, Gants
  * Carole, (vide)

**Quel type de jointure utiliserais-tu et pourquoi ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`LEFT JOIN`** (`Clients` étant la table de gauche).

**Explication** : Le **`LEFT JOIN`** part de la table de gauche (`Clients`) et y ramène les informations de la table de droite (`Commandes`). Comme il garde **toutes** les lignes de la table de gauche, Carole reste dans la liste, même si la colonne "Produit" est vide (`NULL`) pour elle.

\</details\>

-----

### Exercice 3 : Les oubliés (L'exclusion)

**Objectif** : Donner la liste des clients qui n'ont **jamais** passé de commande.

**Ta mission** : Tu veux que le résultat final soit uniquement :

  * Carole

**Quelle combinaison de jointure et de clause utiliserais-tu ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`LEFT JOIN`** avec une clause **`WHERE ... IS NULL`**.

**Explication** : C'est l'astuce que nous avons vue.

1.  On fait un `LEFT JOIN` de `Clients` vers `Commandes`. On obtient la liste de l'exercice 2.
2.  On ajoute un filtre (`WHERE Commandes.ID_Commande IS NULL`) pour ne garder que les lignes où la partie "Commande" est vide. La seule ligne qui correspond à ce critère est celle de Carole.

\</details\>

-----

### Exercice 4 : Les orphelins (L'exclusion inverse)

**Objectif** : Y a-t-il des commandes dans le système qui ne sont associées à aucun client connu ? Si oui, lesquelles ?

**Ta mission** : Tu veux que le résultat final soit uniquement :

  * Sonnette

**Quel type de jointure (ou quelle astuce) utiliserais-tu ici ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`RIGHT JOIN`** avec une clause `WHERE ... IS NULL`. (Ou un `LEFT JOIN` en inversant les tables).

**Explication** : C'est le problème inverse de l'exercice 3.

1.  On fait un `RIGHT JOIN` pour garder **toutes** les commandes, qu'elles aient un client valide ou non.
2.  On filtre ensuite avec `WHERE Clients.ID_Client IS NULL` pour ne garder que les commandes pour lesquelles aucun client n'a été trouvé. La commande "Sonnette", liée à l'ID 4 inexistant, est la seule à correspondre.

\</details\>

-----

Prends ton temps pour chaque exercice. L'important est de visualiser le résultat avant de penser au code. Dis-moi comment tu t'en sors \!
Parfait \! C'est la meilleure façon de solidifier la compréhension.

Imaginons que nous travaillons avec ces deux tables très simples. Prends une minute pour bien les regarder.

-----

### Le Contexte : Nos Données

**Table `Clients`**
| ID\_Client | Nom |
| :--- | :--- |
| 1 | Alice |
| 2 | Bob |
| 3 | Carole |

**Table `Commandes`**
| ID\_Commande | Produit | ID\_Client |
| :--- | :--- | :--- |
| 101 | Vélo | 2 |
| 102 | Casque | 1 |
| 103 | Gants | 2 |
| 104 | Sonnette | 4 |

-----

### Exercice 1 : La base (L'intersection)

**Objectif** : Lister uniquement les clients qui ont passé une commande, en affichant leur nom et le produit commandé.

**Ta mission** : Tu veux voir une liste qui ressemble à :

  * Bob, Vélo
  * Alice, Casque
  * Bob, Gants

**Quel type de jointure utiliserais-tu et pourquoi ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`INNER JOIN`**.

**Explication** : L'**`INNER JOIN`** est parfait ici car il ne garde que les lignes qui ont une correspondance des deux côtés. Il va ignorer **Carole** (qui n'a pas de commande) et la commande de la **sonnette** (qui a un `ID_Client` invalide). Il ne montre que les associations réussies.

\</details\>

-----

### Exercice 2 : Tout le monde à bord \! (La jointure de gauche)

**Objectif** : Je veux voir **tous** mes clients, et s'ils ont passé une commande, afficher le produit. S'ils n'ont rien commandé, je veux quand même les voir dans la liste.

**Ta mission** : Tu veux voir une liste qui ressemble à :

  * Alice, Casque
  * Bob, Vélo
  * Bob, Gants
  * Carole, (vide)

**Quel type de jointure utiliserais-tu et pourquoi ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`LEFT JOIN`** (`Clients` étant la table de gauche).

**Explication** : Le **`LEFT JOIN`** part de la table de gauche (`Clients`) et y ramène les informations de la table de droite (`Commandes`). Comme il garde **toutes** les lignes de la table de gauche, Carole reste dans la liste, même si la colonne "Produit" est vide (`NULL`) pour elle.

\</details\>

-----

### Exercice 3 : Les oubliés (L'exclusion)

**Objectif** : Donner la liste des clients qui n'ont **jamais** passé de commande.

**Ta mission** : Tu veux que le résultat final soit uniquement :

  * Carole

**Quelle combinaison de jointure et de clause utiliserais-tu ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`LEFT JOIN`** avec une clause **`WHERE ... IS NULL`**.

**Explication** : C'est l'astuce que nous avons vue.

1.  On fait un `LEFT JOIN` de `Clients` vers `Commandes`. On obtient la liste de l'exercice 2.
2.  On ajoute un filtre (`WHERE Commandes.ID_Commande IS NULL`) pour ne garder que les lignes où la partie "Commande" est vide. La seule ligne qui correspond à ce critère est celle de Carole.

\</details\>

-----

### Exercice 4 : Les orphelins (L'exclusion inverse)

**Objectif** : Y a-t-il des commandes dans le système qui ne sont associées à aucun client connu ? Si oui, lesquelles ?

**Ta mission** : Tu veux que le résultat final soit uniquement :

  * Sonnette

**Quel type de jointure (ou quelle astuce) utiliserais-tu ici ?**

\<details\>
\<summary\>Clique ici pour voir la solution\</summary\>

**Solution** : Un **`RIGHT JOIN`** avec une clause `WHERE ... IS NULL`. (Ou un `LEFT JOIN` en inversant les tables).

**Explication** : C'est le problème inverse de l'exercice 3.

1.  On fait un `RIGHT JOIN` pour garder **toutes** les commandes, qu'elles aient un client valide ou non.
2.  On filtre ensuite avec `WHERE Clients.ID_Client IS NULL` pour ne garder que les commandes pour lesquelles aucun client n'a été trouvé. La commande "Sonnette", liée à l'ID 4 inexistant, est la seule à correspondre.

\</details\>

-----

Prends ton temps pour chaque exercice. L'important est de visualiser le résultat avant de penser au code. Dis-moi comment tu t'en sors \!