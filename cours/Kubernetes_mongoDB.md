# KUBERNETES

### 1\. 🧠 Le Récap Théorique (Les Concepts)

Kubernetes est un **orchestrateur**. Son travail est de gérer des applications "conteneurisées" (comme Docker) à grande échelle. Il s'assure qu'elles sont toujours en ligne, qu'elles ont les ressources dont elles ont besoin, et qu'on peut les mettre à jour sans les arrêter.

Il fonctionne sur le principe de **l'état désiré** : vous ne lui donnez pas d'ordres (comme "démarre ce conteneur"), vous lui donnez un "plan" (comme "je veux 3 copies de cette application"), et il se débrouille pour que la réalité y corresponde en permanence.

#### Les 4 "Objets" Essentiels pour Débuter :

1.  **Pod :** C'est la brique de base. C'est une petite "enveloppe" qui contient votre (ou vos) conteneur(s) applicatif(s). **On ne gère presque jamais un Pod directement.**
2.  **Deployment (Déploiement) :** C'est votre "plan". C'est là que vous décrivez votre application. Vous dites :
      * "Je veux un déploiement nommé `mon-app`."
      * "Il doit utiliser l'image Docker `nginx`."
      * "Je veux **3 répliques** (copies) de ce Pod."
3.  **Service :** Un Pod peut mourir et être remplacé (il change d'IP). Un Service est une "adresse postale" **stable** (une IP fixe et un nom DNS) qui se place devant vos Pods. Quand vous parlez au Service, il se charge de transférer la requête à l'un des Pods qui est en bonne santé.
4.  **Node (Nœud) :** C'est la machine (serveur physique ou virtuel) qui fait le travail. C'est là que vos Pods tournent. Dans Minikube, vous n'avez qu'un seul Node.

-----

### 2\. 💻 Le Récap Pratique (La Config "Hello, World\!")

Voici la séquence de commandes "standard" pour déployer une application, de A à Z.

#### Outils Requis :

  * **`minikube` :** L'outil qui *construit* votre mini-cluster de test.
  * **`kubectl` :** La "télécommande" pour *parler* à votre cluster (ou à n'importe quel cluster K8s).

-----

#### Étape 1 : Démarrer le Cluster

C'est l'étape où nous avons dû nous adapter à votre environnement.

> **La Commande "Normale" (sans pare-feu/proxy)**
>
> ```bash
> minikube start
> ```

> **La Commande Pour *Votre* Cas (qui contourne l'erreur de certificat)**
> C'est celle-ci que vous devriez utiliser sur votre machine actuelle.
>
> ```bash
> minikube start --insecure-registry="docker.io"
> ```

-----

#### Étape 2 : Créer le Déploiement

On demande à K8s de créer un "plan" (un Deployment) pour lancer un serveur Nginx.

```bash
kubectl create deployment hello-nginx --image=nginx
```

  * **Ce qui se passe :** K8s crée un objet `Deployment` qui, à son tour, demande la création d'un `Pod` qui utilise l'image `nginx`.

-----

#### Étape 3 : Vérifier que le Pod tourne

On vérifie que l'étape 2 a fonctionné et que le Pod est bien en cours d'exécution.

```bash
kubectl get pods
```

  * **Résultat attendu :**
      * `ContainerCreating` (le temps qu'il télécharge l'image)
      * Puis `Running` (Succès \!)
  * **Ce que vous aviez :** `ImagePullBackOff` (Échec, à cause du certificat).

-----

#### Étape 4 : Exposer le Déploiement (Créer le Service)

Le Pod tourne, mais il n'est accessible que *de l'intérieur* du cluster. On crée un `Service` pour l'exposer à l'extérieur.

```bash
kubectl expose deployment hello-nginx --type=LoadBalancer --port=80
```

  * **Ce qui se passe :** K8s crée un objet `Service` nommé `hello-nginx` qui redirige tout le trafic du port 80 vers les Pods gérés par le `Deployment hello-nginx`.

-----

#### Étape 5 : Accéder à l'application

On utilise la commande magique de Minikube pour qu'il trouve l'IP de notre service et l'ouvre dans le navigateur.

```bash
minikube service hello-nginx
```

  * **Résultat attendu :** Votre navigateur s'ouvre et affiche la page "Welcome to nginx\!".

-----

#### Étape 6 : Nettoyer

Une fois que vous avez terminé, vous pouvez tout supprimer.

```bash
# Supprimer le Service
kubectl delete service hello-nginx

# Supprimer le Déploiement (ce qui supprime les Pods)
kubectl delete deployment hello-nginx

# Arrêter le cluster
minikube stop
```

Voilà \! C'est le flux de travail de base que vous utiliserez 90% du temps. Vous créez un `Deployment` pour votre application et un `Service` pour l'exposer.

# KUBERNETES_MONGODB

Absolument. Reprenons là où nous en étions.

Pour rappel, dans Minikube (ou tout cluster Kubernetes) :

  * Un **Pod** est la plus petite unité, contenant votre application (par exemple, votre API ou votre backend).
  * Un **Deployment** est un objet qui *gère* ces Pods. Son rôle principal est de s'assurer que le nombre souhaité de copies (réplicas) de votre Pod est toujours en cours d'exécution. Si un Pod plante, le Deployment (via son ReplicaSet) en crée un nouveau.
  * Un **Service** est l'interface réseau *stable*. Les Pods ont des adresses IP qui changent (ils sont "éphémères"). Un Service fournit une adresse IP fixe et un nom DNS pour que d'autres applications (comme votre frontend, ou même MongoDB) puissent trouver vos Pods de manière fiable.

Voici comment créer un `Deployment` (qui crée des `Pods` et des `ReplicaSets`) et un `Service` pour exposer cette application.

Nous allons utiliser un exemple simple : une application web `nginx`.

-----

### 1\. Le Fichier de Déploiement (`deployment.yaml`)

Cet objet décrit l'état *désiré* de votre application.

  * `replicas: 3` : Nous demandons à Kubernetes de s'assurer qu'il y a **toujours 3 Pods** exécutant cette application.
  * `selector` : Indique au Deployment quels Pods il doit gérer (ceux ayant l'étiquette `app: mon-app`).
  * `template` : C'est le plan (le "moule") pour créer les Pods. Notez que le `labels` du template (`app: mon-app`) *doit* correspondre au `selector` ci-dessus.

Créez un fichier nommé `deployment.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mon-app-deployment # Nom du déploiement
spec:
  replicas: 3 # Nous voulons 3 copies (Pods)
  selector:
    matchLabels:
      app: mon-app # Doit correspondre aux étiquettes du Pod
  template:
    metadata:
      labels:
        app: mon-app # L'étiquette que le Deployment et le Service utiliseront
    spec:
      containers:
      - name: mon-app-container
        image: nginx:latest # L'image Docker à utiliser
        ports:
        - containerPort: 80 # Le port que l'application écoute DANS le conteneur
```

-----

### 2\. Le Fichier de Service (`service.yaml`)

Cet objet expose vos Pods sur le réseau.

  * `selector: {app: mon-app}` : C'est la partie cruciale. Le Service recherche tous les Pods ayant cette étiquette (ceux créés par notre Deployment) et répartit le trafic entre eux.
  * `type: NodePort` : Rend le service accessible depuis l'extérieur du cluster Minikube via un port spécifique sur l'IP de Minikube.
  * `port: 80` : Le port sur lequel le Service écoute (à l'intérieur du cluster).
  * `targetPort: 80` : Le port vers lequel le Service envoie le trafic (doit correspondre au `containerPort` de vos Pods).

Créez un fichier nommé `service.yaml` :

```yaml
apiVersion: v1
kind: Service
metadata:
  name: mon-app-service # Nom du service
spec:
  type: NodePort # Type de service (facile à tester avec Minikube)
  selector:
    app: mon-app # Cible les Pods avec cette étiquette
  ports:
  - protocol: TCP
    port: 80 # Port interne du service
    targetPort: 80 # Port cible sur les Pods
```

-----

### 3\. Appliquer et Vérifier (dans Minikube)

Assurez-vous que Minikube est démarré (`minikube start`).

**1. Appliquez les configurations :**
Ouvrez un terminal et exécutez :

```bash
# Appliquer le déploiement
kubectl apply -f deployment.yaml

# Appliquer le service
kubectl apply -f service.yaml
```

**2. Vérifiez ce qui a été créé :**

```bash
# Vérifier le Deployment (il devrait montrer 3/3 READY)
kubectl get deployment

# Vérifier les Pods (vous devriez en voir 3)
kubectl get pods

# Vérifier le ReplicaSet (créé automatiquement par le Deployment)
kubectl get replicaset

# Vérifier le Service (notez le port assigné après "80:")
kubectl get service mon-app-service
```

**3. Accédez à votre application :**
Minikube facilite l'accès aux services de type `NodePort` :

```bash
minikube service mon-app-service
```

Cela devrait ouvrir automatiquement votre navigateur et afficher la page d'accueil de `nginx`.

-----

### 4\. Le Lien avec MongoDB

Le `Deployment` que nous venons de créer est votre *application* (par exemple, une API Node.js, Python ou Java). Ce n'est **pas** MongoDB.

Votre application (exécutée dans les Pods `mon-app`) doit maintenant se connecter à une base de données MongoDB.

  * **Si MongoDB est aussi dans Kubernetes :** Vous créeriez un autre `Deployment` (ou mieux, un `StatefulSet` pour les bases de données) et un autre `Service` pour MongoDB (par exemple, `mongo-service`). Votre application se connecterait alors simplement à l'adresse `mongo-service`.
  * **Si MongoDB est à l'extérieur (ex: Atlas, ou sur votre PC) :** Votre application utiliserait l'adresse IP externe ou l'URL de connexion de cette base de données.

Dans le `deployment.yaml` de votre application, vous ne mettriez pas l'URL de connexion en dur. Vous la passeriez via un **Secret** ou une **ConfigMap** Kubernetes, que vous injecteriez comme variable d'environnement dans vos conteneurs.

-----
### 5\. schéma récap pour le TP

```mermaid

graph TD
    subgraph "Internet (Extérieur)"
        Utilisateur[💻 Utilisateur]
    end

    subgraph "Réseau Azure"
        IP[🌐 IP Publique <br>4.251.145.205]
    end

    subgraph "Cluster Kubernetes (Namespace: pbo)"

        subgraph "Fichier 05 : Ingress (Le Portier)"
            Ingress(룰 Ingress: api-ingress <br> /pbo/*)
        end

        subgraph "Fichier 04 : Application API"
            APIService(🛎️ Service: api-service <br> Port 80 ➔ 8000)
            APIDeploy(🚀 Deployment: api-deployment <br> replicas: 2)
            APIPods(📦 Pod API 1 <br> 📦 Pod API 2 <br> Image: ...brief-api <br> Écoute sur 8000 <br> Probe: /health)
            APIService --> APIDeploy --> APIPods
        end

        subgraph "Fichier 03 : Base de données MySQL"
            DBService(🛎️ Service: mysql-service <br> Port 3306)
            DBDeploy(🚀 Deployment: mysql-deployment <br> replicas: 1)
            DBPod(📦 Pod MySQL <br> Image: ...brief-mysql)
            DBService --> DBDeploy --> DBPod
        end

        subgraph "Fichier 01 & 04 : Secrets & Variables"
            Vars[🔧 Variables ENV <br> MYSQL_HOST=mysql-service <br> MYSQL_DB=clients]
            Secret(🔑 Secret: mysql-secret <br> MYSQL_PASSWORD)
        end

        subgraph "Fichier 02 : Stockage Persistant"
            PVC(💾 PVC: mysql-pvc <br> Demande 1Gi) --> Disk[💿 Disque Azure]
        end

    end

    %% --- Les Connexions ---
    Utilisateur --> IP --> Ingress
    Ingress -- Traduit /pbo en / --> APIService
    APIPods -- Utilise les variables --> Vars
    APIPods -- Se connecte à --> DBService
    Vars -- Fait référence à --> DBService
    Vars -- Fait référence à --> Secret
    DBPod -- Lit/Écrit --> PVC
    DBPod -- Utilise le secret --> Secret

```