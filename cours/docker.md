## Déployer une API avec Docker 🚀

Cette fiche résume le processus allant de la création de l'image Docker au lancement d'un conteneur fonctionnel, en passant par la résolution des problèmes courants.

-----

### \#\# 1. Préparer le `Dockerfile` : Le Plan de l'Application

Le **`Dockerfile`** est le fichier d'instructions qui décrit comment construire votre image. Il doit contenir toutes les dépendances, qu'elles soient système ou liées au langage.

  * **`FROM python:3.10-slim`** : Choisit une image de base Linux avec Python.
  * **`WORKDIR /app`** : Définit le répertoire de travail à l'intérieur du conteneur.
  * **`RUN apt-get ...`** : Installe les **dépendances système** nécessaires (comme les drivers ODBC pour la base de données). C'est souvent l'étape la plus complexe et sujette aux erreurs d'environnement (réseau, proxy).
  * **`COPY requirements.txt .`** et **`RUN pip install ...`** : Copie et installe les **dépendances Python**.
  * **`COPY ./app .`** : Copie le code source de votre application (depuis votre sous-dossier local `./app`) dans le conteneur.
  * **`EXPOSE 8000`** : Indique que l'application écoute sur le port 8000 à l'intérieur du conteneur.
  * **`CMD ["uvicorn", ...]`** : Spécifie la commande à exécuter pour démarrer votre application.

<!-- end list -->

```dockerfile
# Dockerfile Complet pour FastAPI avec connexion SQL Server
FROM python:3.10-slim
WORKDIR /app

# --- Installation des dépendances Système (Ex: Driver ODBC) ---
# NOTE : Cette section est la plus sensible aux problèmes de réseau/proxy.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl gnupg lsb-release unixodbc unixodbc-dev apt-transport-https \
    && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg \
    && curl -fsSL https://packages.microsoft.com/config/debian/$(lsb_release -rs)/prod.list | tee /etc/apt/sources.list.d/mssql-release.list
RUN apt-get update
ENV ACCEPT_EULA=Y
RUN apt-get install -y --no-install-recommends msodbcsql18 mssql-tools18 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
# --- Fin Section Système ---

# Installation des dépendances Python
COPY ./requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code de l'application
COPY ./app .

# Exposition du port interne
EXPOSE 8000

# Commande de démarrage
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

-----

### \#\# 2. Construire l'Image 🧱

Cette commande lit votre `Dockerfile` et exécute les instructions pour créer l'image sur votre machine.

```bash
docker build -t mon-api:latest .
```

  * **`-t mon-api:latest`** : "Tague" (nomme) votre image `mon-api` avec la version `latest`.
  * **`.`** : Indique que le `Dockerfile` se trouve dans le répertoire courant.

> **Point clé :** C'est à cette étape que les erreurs de réseau (SSL, proxy) ou de paquets introuvables (`Unable to locate package`) se produisent. Le succès de cette commande dépend de l'environnement réseau.

-----

### \#\# 3. Pousser vers un Registre (Optionnel mais Recommandé) ☁️

Pour déployer sur un serveur cloud, vous devez d'abord stocker votre image dans un registre comme **Docker Hub** ou **Azure Container Registry (ACR)**.

1.  **Se connecter au registre :**

    ```bash
    # Pour ACR
    az acr login --name <nom_de_votre_acr>
    # Pour Docker Hub
    docker login
    ```

2.  **Taguer l'image avec le nom complet du registre :**

    ```bash
    # Pour ACR
    docker tag mon-api:latest <nom_acr>.azurecr.io/mon-api:latest
    # Pour Docker Hub
    docker tag mon-api:latest <username_dockerhub>/mon-api:latest
    ```

3.  **Pousser l'image :**

    ```bash
    # Pour ACR
    docker push <nom_acr>.azurecr.io/mon-api:latest
    # Pour Docker Hub
    docker push <username_dockerhub>/mon-api:latest
    ```

-----

### \#\# 4. Exécuter le Conteneur : Le Déploiement 🏃

Cette étape prend l'image (locale ou depuis un registre) et la lance en tant que conteneur.

```bash
docker run \
  -d \
  --name mon-api-running \
  -p 8080:8000 \
  -e DB_HOST="valeur_reelle" \
  -e DB_USER="valeur_reelle" \
  -e DB_PASSWORD="valeur_reelle" \
  # ... toutes les autres variables d'environnement ...
  mon-api:latest
```

  * **`-d`** : Lance le conteneur en mode "détaché" (en arrière-plan).
  * **`--name mon-api-running`** : Donne un nom facile à gérer au conteneur.
  * **`-p 8080:8000`** : Fait un **mappage de port**. Le trafic arrivant sur le port `8080` de la machine hôte est redirigé vers le port `8000` du conteneur.
  * **`-e VARIABLE="valeur"`** : **Crucial \!** Injecte les **variables d'environnement** au moment de l'exécution (secrets, configuration). L'application à l'intérieur lit ces variables pour se configurer.
  * **`mon-api:latest`** : Le nom de l'image à utiliser.

-----

### \#\# 5. Déboguer en Cas de Problème 🩺

Si le conteneur s'arrête immédiatement ("stoppe direct") ou si l'application est inaccessible (`Connection reset by peer`), la première chose à faire est de **consulter les logs**.

1.  **Trouver le conteneur arrêté :**

    ```bash
    docker ps -a
    ```

2.  **Afficher les logs :**

    ```bash
    docker logs <nom_ou_id_du_conteneur>
    ```

> Les logs vous montreront la sortie de votre application (Uvicorn, FastAPI) et, surtout, le **message d'erreur Python (Traceback)** qui explique pourquoi elle a crashé. Les causes fréquentes sont une variable d'environnement manquante/incorrecte ou un problème de connexion à la base de données.




## Use_case : Docker

Absolument. Voici un récapitulatif en Markdown qui synthétise nos échanges, en mêlant les concepts théoriques de Docker et les cas pratiques que vous avez rencontrés.

---

## Récapitulatif Docker & API : De la Théorie à la Pratique

L'objectif était de conteneuriser une API Python (FastAPI) pour la déployer. Ce parcours a mis en lumière plusieurs concepts fondamentaux de Docker, chacun illustré par un problème pratique que nous avons rencontré.

---

### 1. Le `Dockerfile` : Le Plan de l'Image 🏗️

* **Théorie :** Un `Dockerfile` est un fichier texte qui contient une série d'instructions pour construire une **image Docker**. Une image est un "plan" ou un "template" statique et non modifiable qui contient tout le nécessaire pour exécuter une application : le code, les dépendances (Python), les bibliothèques système et la configuration.
* **Notre Cas Pratique :**
    * Nous avons commencé avec un `Dockerfile` de base.
    * Nous l'avons optimisé en copiant d'abord `requirements.txt` seul, puis en installant les dépendances, avant de copier le reste du code (`COPY ./app .`).
    * **Concept Illustré : Le Cache de Layers.** Docker exécute chaque instruction dans un "layer" (une couche). En séparant la copie des dépendances (qui changent rarement) de la copie du code (qui change souvent), on accélère les builds suivants car Docker réutilise les layers déjà construits et non modifiés.

---

### 2. La Grande Séparation : Build Time vs. Run Time 🧱 | 🏃

C'est le concept le plus important que nous ayons abordé, illustré par deux problèmes distincts.

* **Théorie :**
    * **Build Time :** C'est la phase où `docker build` lit le `Dockerfile` et crée l'image. Tout ce qui est dans l'image est figé à ce moment-là.
    * **Run Time :** C'est la phase où `docker run` prend l'image et en crée une instance vivante et exécutable : un **conteneur**. C'est à ce moment que l'application démarre réellement.
* **Notre Cas Pratique (Les Secrets) :**
    * **Problème :** Comment gérer le mot de passe de la base de données (`.env`) ?
    * **Solution :** On n'inclut **jamais** les secrets dans l'image au **Build Time**. On modifie le code pour qu'il lise les secrets depuis les variables d'environnement du système. Ensuite, on injecte ces variables d'environnement au **Run Time** via la commande `docker run -e VARIABLE="secret"` ou via un fichier `docker-compose.yml`.
* **Notre Cas Pratique (Le Crash au Démarrage) :**
    * **Problème :** L'image est construite, mais le conteneur "stoppe direct en lançant" ou les requêtes échouent avec `Connection reset by peer`.
    * **Explication :** L'image a été construite avec succès (**Build Time OK**), mais l'application à l'intérieur rencontre une erreur fatale au moment où elle démarre (**Run Time KO**). La cause est souvent une variable d'environnement manquante/incorrecte, ou une impossibilité de se connecter à la base de données.

---

### 3. L'Épreuve du Build : Dépendances et Environnement 🌐

* **Théorie :** Les applications ont souvent deux types de dépendances : celles du langage (`pip` pour Python) et celles du système d'exploitation (`apt-get` pour Debian/Linux). `pip` ne peut pas installer les dépendances système.
* **Notre Cas Pratique (Le Driver ODBC) :**
    * **Problème :** Notre application utilise `pyodbc` pour se connecter à SQL Server. `pip install pyodbc` fonctionne, mais l'application plante car `pyodbc` a besoin du **driver système** `msodbcsql17` (ou `18`).
    * **Solution (Théorique) :** Ajouter des commandes `RUN apt-get install ...` dans le `Dockerfile` pour installer ces dépendances système Linux.
* **Théorie (L'Isolation Docker vs. l'Hôte) :** Un conteneur Docker exécute un environnement Linux isolé, peu importe si votre machine hôte est un Mac, Windows ou Linux.
* **Notre Cas Pratique (Le Mac vs. le Conteneur) :**
    * **Problème :** Le `docker build` échouait avec `SSL certificate problem` ou `Unable to locate package`.
    * **Explication :** Ce n'est pas "parce que c'est un Mac" directement. C'est parce que l'environnement de l'hôte **influence indirectement** le build :
        1.  **Le Réseau de l'Hôte :** Si votre Mac est sur un réseau d'entreprise avec un **proxy/pare-feu**, le trafic réseau du conteneur en construction est intercepté, causant les erreurs SSL.
        2.  **L'Architecture de l'Hôte :** Si votre Mac est ARM64 (M1/M2), le build cherche des paquets Linux `arm64`. L'erreur `Unable to locate package` peut signifier que Microsoft ne fournit pas le paquet pour cette combinaison OS/architecture.

---

### 4. Le Déploiement : Exposer et Accéder à l'API 🚀

* **Théorie :** Pour accéder à une application qui tourne dans un conteneur depuis l'extérieur, il faut mapper un port de la machine hôte à un port du conteneur.
* **Notre Cas Pratique (Le Port 80 vs. 8000) :**
    * **Problème :** On n'arrivait pas à accéder à l'API sur ACI.
    * **Explication :** Notre `Dockerfile` expose le port `8000` (`EXPOSE 8000`) et Uvicorn écoute sur ce port (`--port 8000`). Mais dans Azure, vous aviez configuré ACI pour exposer publiquement le **port 80** et le rediriger vers le port **8000** du conteneur. L'URL d'accès correcte était donc `http://<ip_ou_fqdn>/`, sans le `:8000`. C'est un exemple parfait de **mappage de port**.

---

### 5. Quand le Chemin est Bloqué : Les Alternatives 🗺️

* **Théorie :** Il existe plusieurs modèles de déploiement. Le modèle CaaS (Container-as-a-Service, comme ACI) où vous fournissez un conteneur, et le modèle PaaS (Platform-as-a-Service, comme App Service) où vous fournissez le code.
* **Notre Cas Pratique (Simplifier le Déploiement) :**
    * **Problème :** La construction de l'image Docker est bloquée par des problèmes d'environnement complexes (réseau/proxy).
    * **Solution Alternative :** Utiliser **Azure App Service en mode "déploiement depuis le code source"**. Dans ce scénario, on évite le `docker build` local. On donne notre code Python à Azure, et la plateforme PaaS tente de gérer elle-même la construction, l'installation des dépendances Python (`requirements.txt`) et même les dépendances système courantes, contournant ainsi les problèmes de notre environnement de build local.

---