```mermaid
classDiagram
    direction BT
    
    %% --- Classes ---

    class Entity {
        <<Base Class>>
        +write_df()
        +apply_schema_casting()
        +provide_kraken_columns()
    }

    class ABC {
        <<Python Built-in>>
    }

    class EntityCustomer {
        <<Abstract>>
        +calculs_generiques_clients()
    }

    class EntityProfiles {
        +logique_standardisation_profils()
    }

    class EntityProfilesKia {
        <<Concrete Implementation>>
        +regles_specifiques_kia()
    }

    %% --- Relations ---
    
    Entity <|-- EntityCustomer
    ABC <|-- EntityCustomer
    EntityCustomer <|-- EntityProfiles
    EntityProfiles <|-- EntityProfilesKia
```

Pour comprendre ce code, il faut visualiser cela comme une **chaîne de montage automobile** où chaque étape ajoute une spécificité.

Voici l'explication simplifiée des concepts de **Classe** et d'**Héritage** basés exactement sur ton code `Moradin`.

### 1\. Le Concept de Classe (Le Plan de construction)

Une **Classe** est un plan (un moule). Elle ne contient pas de données en soi, mais elle définit **ce qu'on va pouvoir faire** avec les données plus tard.

Dans ton code :

  * `EntityProfilesKia` est le plan pour traiter les données Kia.
  * Quand tu lanceras le programme, Spark créera une **Instance** (un objet réel) basée sur ce plan pour traiter les vraies lignes de données.

### 2\. Le Concept d'Héritage (Les Poupées Russes)

C'est le cœur de ton code. Au lieu de réécrire le code pour se connecter à Spark dans chaque fichier client, on utilise l'héritage.

Imagine une pyramide :

1.  **Tout en haut (`Entity`) : Le Technicien**

      * C'est la classe de base. Elle contient les méthodes "tuyauterie" : `write_df` (écrire les données), `get_spark_session` (démarrer Spark).
      * *Elle ne connaît rien au business.*

2.  **Au milieu (`EntityCustomer`) : Le Gestionnaire Client**

      * Elle hérite de `Entity`. Donc, elle sait "écrire des données" automatiquement.
      * Elle ajoute la logique "Client" : calculer l'âge (`months_between`), nettoyer les noms (`upper`).
      * *Note :* Elle est marquée `ABC` (Abstract Base Class). Cela signifie qu'elle est **incomplète**. On ne peut pas l'utiliser seule, elle sert juste de base pour la suite.

3.  **En bas (`EntityProfilesKia`) : Le Spécialiste**

      * C'est la classe finale. Elle hérite de tout le monde au-dessus.
      * Elle a accès aux outils techniques (`Entity`) ET aux calculs clients (`EntityCustomer`).
      * Elle n'a plus qu'à ajouter les petites règles spécifiques à **Kia**.

-----

### Schéma de l'accumulation des compétences

Voici comment les "méthodes" (les fonctions/compétences) s'accumulent en descendant vers ta classe finale.

```mermaid
graph TD
    %% Nodes
    A[Entity<br><i>(Le Socle Technique)</i>]
    B[EntityCustomer<br><i>(Le Socle Métier)</i>]
    C[EntityProfilesKia<br><i>(L'Implémentation Finale)</i>]

    %% Edges
    A -->|Donne les méthodes techniques<br>write_df, log, spark| B
    B -->|Donne les méthodes métier<br>calcul_age, nettoyage_nom| C
    
    %% Styling
    style A fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style B fill:#fff9c4,stroke:#fbc02d,stroke-width:2px
    style C fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
```

### 3\. Les Méthodes (Les Actions)

Dans tes extraits, tu as des fonctions importées (`from ... import ...`) et des méthodes définies dans les classes (bien qu'invisibles dans les extraits, elles sont là).

Il y a deux types de méthodes importantes ici :

#### A. Les Méthodes héritées

Quand `EntityProfilesKia` veut sauvegarder le résultat, elle appelle probablement une méthode comme `self.write_df()`.

  * Cette méthode n'est **pas** écrite dans le fichier `EntityProfilesKia`.
  * Python remonte la chaîne : "Est-ce que `EntityProfiles` l'a ? Non. `EntityCustomer` ? Non. `Entity` ? **Oui \!**" et il l'exécute.

#### B. Les Méthodes abstraites (Le contrat)

Tu vois `from abc import abstractmethod` dans `Entity`.
Cela force les enfants à travailler. Si `Entity` dit : *"Je veux une méthode `transform()` mais je ne sais pas comment la faire"*, alors `EntityProfilesKia` **est obligée** de contenir le code de `transform()`, sinon le programme plante au démarrage. C'est un "contrat" de développement.

### En résumé

  * **La Classe** = Le plan de travail.
  * **L'Objet** = Le travailleur créé à partir du plan (qui fera le job Spark).
  * **L'Héritage** = `EntityProfilesKia` est un `EntityProfiles`, qui est un `EntityCustomer`, qui est un `Entity`. Il a tous les pouvoirs de ses ancêtres.

**Veux-tu que je te montre un exemple de code simulé de ce qui se passe probablement à l'intérieur de `transform()` pour Kia ?*


```mermaid

classDiagram
    %% Définition de la hiérarchie
    Entity <|-- EntityCustomer : Hérite de
    EntityCustomer <|-- EntityProfiles : Hérite de

    %% Détail de la classe Mère (Technique)
    class Entity {
        <<Framework_Technique>>
        +__call__() : LANCE TOUT LE JOB 🚀
        +process_df() : Exécute les sélections
        +write_df() : Écrit dans la base
        -- Rôle --
        C'est le "Moteur"
        Gère Spark, les logs, les types
    }

    %% Détail de la classe Intermédiaire (Métier)
    class EntityCustomer {
        <<Logique_Métier>>
        +get_age_ens() : 🧠 Calcule l'âge
        +get_gender_ens() : 🧠 Nettoie le genre
        -- Rôle --
        C'est la "Boîte à Outils"
        Fournit les formules mathématiques
    }

    %% Détail de la classe Enfant (Recette)
    class EntityProfiles {
        <<Implémentation_Concrète>>
        +load_df() : 📥 Lit "raw.customers"
        +mapping : 📝 Dict "Colonne_Fin : Colonne_Source"
        -- Rôle --
        C'est la "Recette"
        Assemble les données pour créer la table
    }
```

| Classe | Niveau / Type | Rôle Principal | Ce qu'elle contient (Code) | Analogie |
| :--- | :--- | :--- | :--- | :--- |
| **`Entity`** | **Classe Mère**<br>*(Framework Technique)* | **Orchestrateur**<br>Elle gère la mécanique globale du job (Start → Load → Process → Write). | • `__call__` (le flux d'exécution)<br>• `write_df` (l'écriture en base)<br>• Gestion de la session Spark | **Le Chef de Chantier**<br>*(Il dirige les travaux et la logistique, mais ne pose pas les briques)* |
| **`EntityCustomer`** | **Classe Intermédiaire**<br>*(Logique Métier / Abstraite)* | **Bibliothèque de Règles**<br>Elle centralise les formules de calcul communes (Âge, Genre) pour éviter les doublons. | • `get_age_ens` (Logique des tranches)<br>• `get_gender_ens` (Nettoyage)<br>• Méthodes statiques (`@staticmethod`) | **L'Architecte / La Boîte à Outils**<br>*(Il fournit les plans et les outils pour travailler)* |
| **`EntityProfiles`** | **Classe Enfant**<br>*(Implémentation Concrète)* | **Exécutant (Le Job)**<br>C'est la seule classe qu'on lance. Elle fait le lien entre la source RAW et la cible SILVER. | • `load_df` (Cible la table RAW)<br>• `default_output_expr` (Dictionnaire de mapping)<br>• Appelle les fonctions du parent | **L'Ouvrier / La Recette**<br>*(Il suit le plan pour fabriquer le produit fini)* |

