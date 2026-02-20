
| Compétence | Critère d'évaluation | Actions / Justifications dans ton projet (Preuves) |
| :--- | :--- | :--- |
| **C13. Modéliser la structure des données** | Les données nécessaires aux analyses sont listées. | Liste définie : Ventes (Fait), Magasins, Produits, Météo (Dimensions). Les fichiers sources CSV contiennent exactement ces champs. |
| | La liste des données nécessaires aux analyses est exhaustive. | Oui, le script de génération couvre toutes les dimensions requises : ID Produit, ID Magasin, Date, Quantité, Température, Zone Climatique. |
| | Les modélisations logiques et physiques sont explicitées sans erreur. | **Logique :** Entités Ventes, Produits, Magasins.<br>**Physique :** Schémas définis dans Spark (Integer pour IDs, Date pour dates, String pour catégories). |
| | Les modélisations appliquent les pratiques (étoile, flocon, etc.). | <br>**Schéma en Étoile (Star Schema) :**<br> - Table de Fait centrale : `gold.ventes_globales`<br> - Tables de Dimension : `silver.produits`, `silver.magasins`. |
| | L’approche (top-down / bottom-up) est justifiée. | **Approche Bottom-Up :** Construction de l'entrepôt à partir des données sources disponibles (CSV générés) vers les usages analytiques.<br>*Justification :* Rapidité de mise en œuvre et source de données unique simulée. |
| **C14. Créer un entrepôt de données** | L’entrepôt de données remplit les fonctionnalités attendues. | L'entrepôt permet l'analyse croisée demandée : Ventes par Saison, par Zone Climatique et Performance par Catégorie. |
| | Les configurations principales appliquées sont explicitées. | Utilisation de **PySpark** pour le traitement distribué (nécessaire pour 17M lignes) et format **Parquet/Delta** pour la performance. |
| | Les accès aux données opérationnelles sources sont configurés. | Script d'ingestion Spark (`spark.read.csv`) configuré pour lire le fichier généré `ventes_simulees_144_magasins_reels.csv`. |
| | Les accès pour les équipes analytiques sont configurés. | Création de la table `gold.ventes_globales` : vue simplifiée, pré-jointe et performante, prête pour le requêtage SQL ou BI. |
| | La procédure de test est présentée. | Tests fonctionnels SQL réalisés :<br>1. Vérification saisonnalité (Pic chauffage hiver).<br>2. Vérification géographique (Ventes clim Sud vs Nord). |
| | La procédure de test couvre l’ensemble du spectre. | Tests techniques (volumétrie, unicité des IDs) et tests métiers (cohérence des courbes de ventes) effectués. |
| | La documentation technique détaille l’architecture. | Architecture Medallion :<br>**Raw** (CSV Python) -> **Silver** (Nettoyage & Typage Spark) -> **Gold** (Jointure & Enrichissement). |
| | Un retour d’expérience est fait sur la pile technique. | **Python :** Excellent pour la simulation de règles métier.<br>**Spark :** Indispensable pour gérer la volumétrie (~1Go) là où Pandas/Excel auraient échoué. |
| **C15. Intégrer les ETL** | Les formats et le volume des données sont connus. | **Volume :** ~17.5 millions de lignes.<br>**Format d'entrée :** CSV (séparateur `;`, UTF-8). |
| | Les ETL sont alimentés avec les données identifiées. | Le script Python génère les données en utilisant les référentiels réels (308 produits, 144 magasins). |
| | Les formats des zones de sortie sont connus. | **Format de sortie :** Table Delta ou Parquet (optimisé pour l'analytique). |
| | Les données en sortie respectent le format attendu. | Contrôle de type dans Spark : `cast("int")` pour les mesures, `to_date` pour le temps. |
| | Les ETL appliquent les traitements de mise en conformité. | Transformation des données brutes (string) en types structurés et renommage des colonnes pour le modèle cible. |
| | Les ETL appliquent les traitements de nettoyage. | Gestion des doublons et cohérence référentielle garantie par l'utilisation des IDs (ID_PRODUIT, ID_MAGASIN) dès la génération. |
| | Le fonctionnement des ETL est explicité. | **ETL 1 (Generation) :** Script Python simulant les transactions selon météo.<br>**ETL 2 (Transform) :** Script Spark assurant la jointure (Ventes + Produits + Magasins). |