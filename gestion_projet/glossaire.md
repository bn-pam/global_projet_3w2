# Glossaire du projet "Cat-Météo"

Ce glossaire vise à clarifier les termes techniques et métier utilisés dans le projet "Cat-Météo", qui consiste à fournir des recommandations de produits à pousser en fonction des conditions météorologiques. Il est structuré en quatre sections principales : Architecture & Exposition, Logique Métier & Recommandations, Données Sources & Géographie, et Gouvernance & Sécurité.
Il est destiné à être un document de référence pour tous les membres de l'équipe, afin d'assurer une compréhension commune et une communication efficace tout au long du projet.

## 🌐 I. Architecture & Exposition (Le mode "API")

Cette partie du glossaire détaille comment les recommandations sont calculées et mises à disposition des équipes marketing de Leroy Merlin.

* **Orchestration :** Processus de planification et d'automatisation des tâches (ex: collecte de données, calcul des recommandations) pour garantir que l'API soit alimentée chaque matin.
* **Scraping Selenium :** Technique d'extraction de données à partir de sites web (ex: pour récupérer les adresses des magasins Leroy Merlin) en simulant la navigation humaine.
* **Azure :** Plateforme cloud utilisée pour héberger les données, exécuter les calculs et déployer l'API de recommandations.
* **Microsoft Purview :** Service de gouvernance des données qui permet de cataloguer, classer et sécuriser les données utilisées dans le projet.
* **OpenWeather API :** Service de données météorologiques fournissant les prévisions nécessaires pour alimenter ton moteur de règles.
* **DAG (Directed Acyclic Graph) :** Structure de données utilisée par Dagster pour organiser les tâches de manière séquentielle et éviter les boucles infinies.
* **Dagster :** Outil d'orchestration de données qui permet de planifier et de surveiller l'exécution des tâches (ex: collecte, calcul, exposition) de manière fiable.
* **Base de données :** Stockage centralisé des données (ex: prévisions météo, résultats de calcul) qui alimente ton API. Cependant, l'API expose les recommandations sans que les utilisateurs aient besoin d'accéder directement à cette base.

* **API (Application Programming Interface) :** Interface logicielle permettant aux outils de Retail Media de consommer tes recommandations sans accéder directement à la base de données.
* **FastAPI :** Framework Python haute performance utilisé pour exposer tes résultats de calcul sous forme de service web léger et rapide.
* **Endpoint (Point de terminaison) :** Adresse URL spécifique de ton API (ex: `/recommendations/dept/59`) que les systèmes tiers interrogent pour obtenir la liste des produits à pousser.
* **JSON (JavaScript Object Notation) :** Format d'échange de données léger et structuré utilisé par ton API pour transmettre les recommandations (format clé/valeur).
* **Contrat d'Interface :** Accord sur la structure du JSON entre ton API et l'utilisateur final (Leroy Merlin) pour garantir que la donnée est lisible par tous.
* **Ingestion Batch :** Mode de collecte des données par lots (ici quotidien), opposé au "Streaming" (temps réel), choisi pour optimiser les coûts Azure.
* **Identité Managée (IAM) :** Système d'authentification sans mot de passe permettant à Purview de se connecter aux données de manière sécurisée (Zero Trust).
* **Sémantique des Données :** Définition précise du sens de chaque champ (ex: distinguer la "Température ressentie" de la "Température réelle").

---

## 🎯 II. Logique Métier & Recommandations

*Le cœur de l'algorithme d'aide à la décision.*

* **Matrice de Correspondance :** Table de référence liant une catégorie (ex: "Peinture") à une règle climatique spécifique (ex: "Sec et > 15°C").
* **Statut de Pousse (Boolean) :** Résultat binaire (Vrai/Faux) généré par ton code pour chaque catégorie. Il indique si la recommandation doit être activée ou non.
* **Payload (Charge utile) :** Le contenu informatif de ton JSON qui contient la liste finale des catégories "éligibles" pour un département donné.
* **Trigger (Déclencheur) :** Condition logique qui, une fois validée par les données de l'API OpenWeather, fait basculer le statut de pousse à "Vrai".
* **Retail Media (RTM) :** Écosystème publicitaire permettant à Leroy Merlin de vendre des espaces de visibilité sur son site ou en magasin à des marques partenaires (ex: Bosch, Gardena).
* **Météo-sensibilité :** Indice mesurant la corrélation entre les variations climatiques et les volumes de vente d'un produit (ex: les climatiseurs ont une météo-sensibilité élevée).
---

## 🌦️ III. Données Sources & Géographie

*La matière première du service.*

* **Données Inne (Magasins) :** Informations récupérées par scraping Selenium servant à localiser les points de vente et à les rattacher à un département.
* **Données Externe (Météo) :** Flux de prévisions provenant d'OpenWeather, servant d'input à ton moteur de règles.
* **Normales de saison (ISO) :** Moyennes calculées sur 30 ans par les instituts météorologiques. Elles servent de point de comparaison pour déterminer si une journée est "anormale".
* **Écart à la normale :** Différence entre la température constatée et la normale saisonnière. C'est souvent cet écart qui déclenche l'acte d'achat plus que la température brute.
* **Point de rosée :** Température à laquelle l'humidité de l'air se condense. Utile pour les prévisions de gel ou d'humidité dans le secteur du bâtiment.
* **Code INSEE :** Référentiel géographique officiel permettant de lier les données météo (par coordonnées GPS) aux zones de chalandise des magasins Leroy Merlin.
---

## 🛡️ IV. Gouvernance & Sécurité (C20/C21)

*Ce qui entoure l'API.*

* **Authentification par API Key :** Jeton de sécurité obligatoire pour interroger ton API, garantissant que seuls les partenaires autorisés accèdent aux recommandations.
* **Data Expert :** Référent capable d'expliquer la logique de calcul JSON et de maintenir le framework FastAPI.
* **Disponibilité (SLA) :** Engagement sur le fait que l'API soit accessible chaque matin pour les équipes marketing (garanti par l'orchestration Dagster).
* **Data Steward :** Responsable de la qualité et de la conformité réglementaire (RGPD) de la donnée au sein du projet Cat-Meteo.
* **Classification de données :** Étiquetage du niveau de sensibilité (ex: Public, Interne, Confidentiel).
* **Rétention des données :** Durée légale de conservation des données (fixée à 36 mois pour ce projet afin de permettre des analyses historiques sur 3 ans).

---

Ce glossaire est disponible en format PDF balisé et respecte les contrastes de couleurs pour garantir son accessibilité à l'ensemble de l'équipe projet