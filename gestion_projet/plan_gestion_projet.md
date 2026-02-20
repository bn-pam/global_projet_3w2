Note de cadrage projet : Suggestions produits en fonction de la météo (Leroy Merlin)
### 1. Synthèse et Analyse du Besoin

1.1 Contexte et Activités Métiers
Le marketing Leroy Merlin envoie des offres peu pertinentes et anticipe peu sa mise en rayon par rapport à la météo (ex: salon de jardin quand il pleut).
Les activités impactées sont : les équipes Marketing (promotion, mises en avant etc.), les équipes techniques du site web, la supply chain (pour anticiper les stocks).
Le besoin consiste en une base de données capable de lier des conditions météo selon la météo à des catégories de produits.

1.2 Objectifs SMART [C1]
Spécifique : Créer un moteur de suggestion liant l'API Météo au référentiel produit : PIM (Product Information Management).
Mesurable : Couvrir 100% des catégories dites "saisonnières" (Jardin, Chauffage, Isolation) d'ici la fin du projet.
Atteignable : Utiliser des APIs existantes (OpenWeather) et l'export catalogue actuel.
Réaliste : Budget de X€ et équipe de 3 personnes.
Temporel : MVP (Produit Minimum Viable) livré sous 6 semaines.

1.3 Périmètre (Scope)
IN : France métropolitaine, Produits Jardin/Chauffage, Données J.
OUT : Outre-mer, Gestion temps réel des stocks magasin, prévisions météo.

### 2. Cartographie des Données (Data Topography) [C2]

Dimension
Description pour le projet Météo
1. Sémantique
Définition des termes : "Canicule" (>30°C), "Gel" (<0°C), "Vent Fort" (>60km/h). Dictionnaire des catégories de produits concernées.
2. Modèles
Schéma en étoile. Table de faits : Conditions_Meteo. Tables de dimension : Produits, Magasins, Zones_Geo.
3. Traitements
ETL quotidien : Récupération JSON API Météo -> Transformation (Matching règles) -> Chargement en Base SQL.
4. Accès/Dispo
Données mises à jour chaque matin à 6h00. Accessibles via API REST pour l'équipe Web et via export CSV pour l'équipe Emailing.


### 3. Cadre Technique et Architecture [C3]
3.1 Architecture et Matrice des Flux
Il faut décrire comment la donnée circule.
Matrice des Flux :
Flux A (Entrant) : API OpenWeather (Extérieur) -> Serveur Data (Interne) | Fréquence : 4x/jour | Volumétrie : Faible.
Flux B (Entrant) : PIM Leroy Merlin -> Serveur Data | Fréquence : Hebdo.
Flux C (Sortant) : Serveur Data -> CRM Marketing | Fréquence : Quotidienne.
3.2 Choix Techniques et Moyens du SI
Infrastructure : Utilisation du Cloud existant (ex: GCP ou Azure) pour éviter l'achat de serveurs physiques (cohérence ressources SI).
Base de données : PostgreSQL (Open source, robuste pour le relationnel).
3.3 Stratégie Éco-responsabilité (Green IT) [C3]
Architecture : Choix d'un traitement par "Batch" (une fois par jour) plutôt que "Temps réel" (trop énergivore et inutile pour de la météo à J+3).
Stockage : Purge automatique des données météo passées de plus de 30 jours (réduction empreinte stockage).

### 4. Conformité, Risques et Accessibilité [C1] [C3]
4.1 Conformité RGPD
Donnée sensible : La géolocalisation du client (nécessaire pour la météo locale).
Mesure : Anonymisation des codes postaux (agrégation) ou demande de consentement explicite ("Voulez-vous la météo de votre magasin ?"). Pas de stockage de coordonnées GPS précises d'individus.
4.2 Accessibilité (Projet & Livrables)
Pour valider C1 et C3, tu dois penser aux handicapés ou aux contraintes ergonomiques.
Pour l'équipe projet : Environnement de développement adapté (IDE avec contraste élevé, supports écrits et oraux).
Pour les livrables (Dashboard/Outil Marketing) :
Respect des normes WCAG (couleurs contrastées sur les tableaux de bord).
Documentation technique compatible avec les lecteurs d'écran.
4.3 Analyse des Risques
Risque technique : Changement de l'API Météo (passage en payant).
Risque métier : Incohérence (proposer un barbecue en hiver à cause d'un bug).

### 5. Organisation et Planification [C5] [C6]
5.1 Équipe et Ressources
Chef de Projet Data (Toi) : Pilotage, Cadrage.
Data Engineer : Pipelines ETL.
Data Analyst : Création des règles de gestion (Seuils T°).
5.2 Budget Prévisionnel
Coût API Météo (Tier Pro) : X €/mois.
Coût Compute/Stockage Cloud : Y €/mois.
Jours/Homme (Prestation) : Z k€.
5.3 Feuille de Route (Roadmap)
Semaine 1-2 : Cadrage, Choix techniques, Veille [C4].
Semaine 3-4 : Développement des connecteurs (Flux).
Semaine 5 : Implémentation des règles de gestion et Base de données.
Semaine 6 : Recette, Tests d'accessibilité, Validation RGPD.

### 6. Communication et Suivi [C6] [C7]
Rituels : Daily stand-up (15 min), Revue de sprint (Hebdo).
Outils : Jira/Trello (accessible à tous).
KPI de suivi :
% d'avancement des tâches.
Budget consommé.
Précision des suggestions (Taux de clic sur les produits météo).


