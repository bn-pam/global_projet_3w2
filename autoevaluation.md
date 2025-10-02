## Grille d'Évaluation des Livrables E4 et E7

**Légende des Niveaux :**
* 🔴 **Non atteint :** Le critère n'est pas du tout rempli ou présente des lacunes majeures.
* 🟠 **Partiellement atteint :** Le critère est partiellement rempli, des améliorations significatives sont nécessaires.
* 🟢 **Atteint :** Le critère est rempli de manière satisfaisante et répond aux attentes principales.
* 🌟 **Dépassé :** Le critère est non seulement rempli, mais dépasse les attentes (qualité exceptionnelle, optimisation poussée, etc.).

---

### Livrable E4 : Création d'un ETL (Basé sur Bloc 2 : C8, C9, C10, C11)

| Critère d'évaluation                                      | Niveau (🔴 / 🟠 / 🟢 / 🌟) | Commentaires / Justification                                               |
| :-------------------------------------------------------- | :------------------------- | :------------------------------------------------------------------------- |
| **Fonctionnalité globale de l'ETL** |      🟢                      | _Le pipeline s'exécute-t-il de bout en bout ?_                             |
| **Extraction des données (C8, C9)** |     🟢                       | _Sources multiples (API, fichier, BDD...), données correctement extraites._ |
| **Transformation et Agrégation (C8, C10)** |  🟢                          | _Règles logiques implémentées, transformations correctes, agrégations justes._ |
| **Chargement des données (C11 - script import)** |  🟢                          | _Chargement dans la cible (BDD, fichier...), format respecté._            |
| **Qualité du code et Versioning (C8, C10)** |    🌟                        | _Code lisible, commenté, structuré, utilisation de Git._                    |
| **Gestion des erreurs (C8)** |    🟢                        | _Gestion basique des erreurs (ex: connexion, format), logs éventuels._      |
| **Documentation technique (C8, C9, C10, C11)** |  🟢                          | _Dépendances, procédure d'exécution, explication de la logique._         |
| **Optimisation (si applicable) (C9)** |      🟢                      | _Efforts d'optimisation des requêtes ou du traitement (bonus)._            |

---

### Livrable E7 : Conception d'un Data Lake (Basé sur Bloc 4 : C18, C19, C20, C21)

| Critère d'évaluation                                                  | Niveau (🔴 / 🟠 / 🟢 / 🌟)                                      | Commentaires / Justification                                                          |
|:----------------------------------------------------------------------|:----------------------------------------------------------------| :------------------------------------------------------------------------------------ |
| **Schéma d'architecture global (C18)**                                | 🟢                                                              | _Clarté, utilisation d'un formalisme adapté, pertinence globale._                      |
| **Prise en compte des contraintes (Volume, Vélocité, Variété) (C18)** | 🟢                                                              | _Justification des choix par rapport aux caractéristiques des données (les 3 V)._       |
| **Choix des composants d'infrastructure (C19)**                       | 🔴                                                              | _Pertinence du stockage (ex: S3), des outils batch/temps réel envisagés._             |
| **Stratégie d'ingestion et d'alimentation (C20)**                     | 🔴                                                              | _Méthodes d'import des différentes sources justifiées._                                |
| **Approche pour le catalogue de données (C20)**                       | 🔴                                                              | _Comment les données seront découvertes/documentées (métadonnées)._                  |
| **Conception de la gouvernance et de la sécurité (C21)**              | 🔴                                                              | _Principes de gestion des accès (groupes), conformité (RGPD), sécurité._            |
| **Documentation de la conception (C18, C21)**                         | 🔴                                                              | _Qualité et complétude de la documentation décrivant l'architecture et la gouvernance._ |
| **Accompagnement des utilisateurs**                                   | 🟢                                                              | _Planification et pertinence des sessions d'accompagnement._      |