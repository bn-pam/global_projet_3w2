----

# 📔 Notebook : Sécuriser son API FastAPI

Ce notebook a pour but de vous guider à travers les étapes essentielles pour sécuriser une API FastAPI, en partant d'une méthode simple et en évoluant vers des concepts plus robustes.

## 🎯 1. Pourquoi sécuriser une API ?

Avant de coder, il est crucial de comprendre *pourquoi* on sécurise une API. Les raisons principales sont :

  * **Contrôler l'accès (Authentification)** : S'assurer que seules les personnes ou applications autorisées peuvent utiliser votre API. C'est la question : "**Qui êtes-vous ?**".
  * **Gérer les permissions (Autorisation)** : Une fois qu'un client est authentifié, définir ce qu'il a le droit de faire (par exemple, lire des données mais ne pas les modifier). C'est la question : "**Qu'avez-vous le droit de faire ?**".
  * **Protéger les données** : Empêcher les fuites de données sensibles.
  * **Éviter les abus** : Prévenir le spam, les attaques par déni de service (DoS), etc.

-----

## 🛡️ 2. Méthode 1 : La Clé d'API Partagée

C'est la méthode la plus simple pour commencer. Elle est parfaite pour des services internes ou des cas d'usage où tous les clients ont le même niveau de confiance.

### Théorie

Le principe est simple : il y a **un seul secret partagé** (la clé d'API). Toute application cliente qui connaît ce secret peut accéder aux routes protégées.

  * **Analogie** : C'est comme le mot de passe d'un club privé. Tous les membres connaissent le même mot de passe pour entrer.

  * **Avantages** :

      * ✅ Très simple et rapide à mettre en place.
      * ✅ Efficace pour bloquer tout accès anonyme.

  * **Inconvénients** :

      * ❌ **N'identifie pas un utilisateur spécifique**, seulement l'application qui appelle.
      * ❌ Si la clé fuite, vous devez la changer pour **tous** les clients.
      * ❌ Pas de permissions granulaires (c'est tout ou rien).

### Implémentation Pratique

**1. Le Fichier `.env`**
À la racine de votre projet, créez un fichier `.env` pour y stocker votre secret. **Ne mettez jamais de secrets directement dans le code \!**

```.env
# Fichier .env
API_KEY="myS3cr3tK3y_ultr4_s3cr3t"
```

**2. Le Code FastAPI**
Voici un exemple complet utilisant une dépendance pour vérifier la clé.

```python
# main.py
import os
from fastapi import FastAPI, Request, Depends, HTTPException, status
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

app = FastAPI()

# --- Configuration de la sécurité ---
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key" # Le nom du header HTTP attendu

# --- Dépendance de vérification ---
def check_api_key(request: Request):
    """Vérifie la présence et la validité de la clé d'API dans les headers."""
    api_key = request.headers.get(API_KEY_NAME)
    if not api_key or api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé d'API invalide ou manquante."
        )

# --- Routes de l'API ---
@app.get("/")
def read_root():
    """Route publique accessible par tous."""
    return {"message": "Bienvenue sur l'API publique !"}

@app.get("/protected", dependencies=[Depends(check_api_key)])
def read_protected_data():
    """Route protégée. Nécessite une clé d'API valide."""
    return {"message": "Accès autorisé ! Voici vos données secrètes."}

```

### 🧪 Tester avec cURL

1.  **Sans la clé (doit échouer)** :
    ```sh
    curl http://127.0.0.1:8000/protected
    # Réponse attendue : {"detail":"Clé d'API invalide ou manquante."}
    ```
2.  **Avec la bonne clé (doit réussir)** :
    ```sh
    curl -H "x-api-key: myS3cr3tK3y_ultr4_s3cr3t" http://127.0.0.1:8000/protected
    # Réponse attendue : {"message":"Accès autorisé ! Voici vos données secrètes."}
    ```

-----

## 🤖 3. Intégration avec la Documentation (Swagger UI /docs)

Le code précédent fonctionne, mais il n'est pas pratique pour tester dans `/docs`. Le bouton "Try it out" ne saura pas qu'il doit envoyer un header `x-api-key`.

### Le Problème & La Solution

Il faut *décrire* notre méthode de sécurité à FastAPI pour qu'il puisse l'intégrer dans la documentation OpenAPI (utilisée par Swagger UI). On utilise pour cela `APIKeyHeader` et `Security`.

### Mise à jour du code

Cette version est considérée comme plus "idiomatique" (plus dans l'esprit de FastAPI).

```python
# main_with_docs.py
import os
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import APIKeyHeader # Importation clé
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# --- Configuration de la sécurité ---
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key"

# 1. Définir le schéma de sécurité
api_key_header_scheme = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# 2. Mettre à jour la dépendance pour utiliser le schéma
async def get_api_key(api_key_header: str = Security(api_key_header_scheme)):
    """Extrait et valide la clé API via le schéma de sécurité."""
    if api_key_header == API_KEY:
        return api_key_header
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé d'API invalide ou manquante."
        )

# --- Routes de l'API ---
@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API publique !"}

# 3. Utiliser la nouvelle dépendance dans la route
@app.get("/protected")
def read_protected_data(api_key: str = Depends(get_api_key)):
    """
    Route protégée.
    Swagger UI affichera maintenant un bouton 'Authorize'.
    """
    return {"message": "Accès autorisé ! Voici vos données secrètes."}
```

### Résultat dans `/docs`

Après avoir lancé cette nouvelle version, rechargez la page `/docs`. Vous verrez un bouton **"Authorize"**.

En cliquant dessus, vous pourrez entrer votre clé API. Elle sera alors automatiquement ajoutée à vos requêtes lorsque vous utiliserez "Try it out", et l'exemple `curl` affichera le header (ce qui peut être gênant, comme nous en avons discuté).

-----

## 🚀 4. Passage en Production

Déployer une API en production nécessite des précautions supplémentaires.

  * **HTTPS Partout** : Votre API **doit** être servie via HTTPS (avec un certificat SSL/TLS). Envoyer une clé API ou tout autre secret via HTTP (non crypté) revient à l'écrire sur une carte postale.
  * **Gestion des Secrets** : Le fichier `.env` est idéal pour le développement. En production, utilisez les systèmes de gestion de secrets de votre plateforme (variables d'environnement Docker, secrets Kubernetes, AWS Secrets Manager, etc.).
  * **Désactiver la Documentation** : Il est **fortement recommandé** de désactiver la documentation interactive en production pour ne pas exposer la structure de votre API.
    ```python
    app = FastAPI(docs_url=None, redoc_url=None)
    ```

### Clé d'API vs. Mot de Passe : Le Rappel

Il est crucial de ne pas les confondre.

| Critère | Clé d'API | Mot de Passe |
| :--- | :--- | :--- |
| **Authentifie** | Une **application**, un script, un service | Un **utilisateur humain** |
| **Utilisation** | Accès programmatique, répété | Connexion interactive, unique |
| **Transmission** | Envoyée à **chaque** requête (ex: header) | Envoyé **une fois** pour obtenir un jeton/session |

-----

## 📈 5. L'Étape Suivante : Authentification par Utilisateur avec JWT

Quand la clé partagée ne suffit plus (car vous avez besoin de gérer des utilisateurs individuels avec des permissions différentes), la méthode standard est d'utiliser des **JSON Web Tokens (JWT)**.

### Le concept des Tokens JWT

  * **Analogie** : C'est comme un badge d'accès pour un festival.
    1.  Vous montrez votre pièce d'identité (username/password) une fois à l'entrée.
    2.  On vous donne un badge (le JWT) avec votre nom et vos droits (ex: "Accès VIP").
    3.  Pour le reste du festival, vous ne montrez plus votre pièce d'identité, juste votre badge.
    4.  Les agents de sécurité peuvent vérifier que le badge est authentique et voir vos droits.

### Le Flux d'Authentification

1.  Le client envoie son `username` et `password` à une route `/token`.
2.  Le serveur vérifie les identifiants.
3.  Si c'est correct, le serveur crée un JWT (qui contient l'ID de l'utilisateur, ses rôles, une date d'expiration) et le signe avec une clé secrète.
4.  Le serveur renvoie ce JWT au client.
5.  Pour chaque requête suivante vers une route protégée, le client inclut le JWT dans le header `Authorization: Bearer <le_token_jwt>`.
6.  Le serveur vérifie la signature du JWT, sa validité, et extrait les informations de l'utilisateur pour traiter la requête.

Cette méthode est beaucoup plus sécurisée et flexible pour gérer des utilisateurs, mais aussi plus complexe à mettre en place.

-----
----

# 📔 Notebook : Sécuriser son API FastAPI

Ce notebook a pour but de vous guider à travers les étapes essentielles pour sécuriser une API FastAPI, en partant d'une méthode simple et en évoluant vers des concepts plus robustes.

## 🎯 1. Pourquoi sécuriser une API ?

Avant de coder, il est crucial de comprendre *pourquoi* on sécurise une API. Les raisons principales sont :

  * **Contrôler l'accès (Authentification)** : S'assurer que seules les personnes ou applications autorisées peuvent utiliser votre API. C'est la question : "**Qui êtes-vous ?**".
  * **Gérer les permissions (Autorisation)** : Une fois qu'un client est authentifié, définir ce qu'il a le droit de faire (par exemple, lire des données mais ne pas les modifier). C'est la question : "**Qu'avez-vous le droit de faire ?**".
  * **Protéger les données** : Empêcher les fuites de données sensibles.
  * **Éviter les abus** : Prévenir le spam, les attaques par déni de service (DoS), etc.

-----

## 🛡️ 2. Méthode 1 : La Clé d'API Partagée

C'est la méthode la plus simple pour commencer. Elle est parfaite pour des services internes ou des cas d'usage où tous les clients ont le même niveau de confiance.

### Théorie

Le principe est simple : il y a **un seul secret partagé** (la clé d'API). Toute application cliente qui connaît ce secret peut accéder aux routes protégées.

  * **Analogie** : C'est comme le mot de passe d'un club privé. Tous les membres connaissent le même mot de passe pour entrer.

  * **Avantages** :

      * ✅ Très simple et rapide à mettre en place.
      * ✅ Efficace pour bloquer tout accès anonyme.

  * **Inconvénients** :

      * ❌ **N'identifie pas un utilisateur spécifique**, seulement l'application qui appelle.
      * ❌ Si la clé fuite, vous devez la changer pour **tous** les clients.
      * ❌ Pas de permissions granulaires (c'est tout ou rien).

### Implémentation Pratique

**1. Le Fichier `.env`**
À la racine de votre projet, créez un fichier `.env` pour y stocker votre secret. **Ne mettez jamais de secrets directement dans le code \!**

```.env
# Fichier .env
API_KEY="myS3cr3tK3y_ultr4_s3cr3t"
```

**2. Le Code FastAPI**
Voici un exemple complet utilisant une dépendance pour vérifier la clé.

```python
# main.py
import os
from fastapi import FastAPI, Request, Depends, HTTPException, status
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

app = FastAPI()

# --- Configuration de la sécurité ---
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key" # Le nom du header HTTP attendu

# --- Dépendance de vérification ---
def check_api_key(request: Request):
    """Vérifie la présence et la validité de la clé d'API dans les headers."""
    api_key = request.headers.get(API_KEY_NAME)
    if not api_key or api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé d'API invalide ou manquante."
        )

# --- Routes de l'API ---
@app.get("/")
def read_root():
    """Route publique accessible par tous."""
    return {"message": "Bienvenue sur l'API publique !"}

@app.get("/protected", dependencies=[Depends(check_api_key)])
def read_protected_data():
    """Route protégée. Nécessite une clé d'API valide."""
    return {"message": "Accès autorisé ! Voici vos données secrètes."}

```

### 🧪 Tester avec cURL

1.  **Sans la clé (doit échouer)** :
    ```sh
    curl http://127.0.0.1:8000/protected
    # Réponse attendue : {"detail":"Clé d'API invalide ou manquante."}
    ```
2.  **Avec la bonne clé (doit réussir)** :
    ```sh
    curl -H "x-api-key: myS3cr3tK3y_ultr4_s3cr3t" http://127.0.0.1:8000/protected
    # Réponse attendue : {"message":"Accès autorisé ! Voici vos données secrètes."}
    ```

-----

## 🤖 3. Intégration avec la Documentation (Swagger UI /docs)

Le code précédent fonctionne, mais il n'est pas pratique pour tester dans `/docs`. Le bouton "Try it out" ne saura pas qu'il doit envoyer un header `x-api-key`.

### Le Problème & La Solution

Il faut *décrire* notre méthode de sécurité à FastAPI pour qu'il puisse l'intégrer dans la documentation OpenAPI (utilisée par Swagger UI). On utilise pour cela `APIKeyHeader` et `Security`.

### Mise à jour du code

Cette version est considérée comme plus "idiomatique" (plus dans l'esprit de FastAPI).

```python
# main_with_docs.py
import os
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import APIKeyHeader # Importation clé
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# --- Configuration de la sécurité ---
API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "x-api-key"

# 1. Définir le schéma de sécurité
api_key_header_scheme = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# 2. Mettre à jour la dépendance pour utiliser le schéma
async def get_api_key(api_key_header: str = Security(api_key_header_scheme)):
    """Extrait et valide la clé API via le schéma de sécurité."""
    if api_key_header == API_KEY:
        return api_key_header
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé d'API invalide ou manquante."
        )

# --- Routes de l'API ---
@app.get("/")
def read_root():
    return {"message": "Bienvenue sur l'API publique !"}

# 3. Utiliser la nouvelle dépendance dans la route
@app.get("/protected")
def read_protected_data(api_key: str = Depends(get_api_key)):
    """
    Route protégée.
    Swagger UI affichera maintenant un bouton 'Authorize'.
    """
    return {"message": "Accès autorisé ! Voici vos données secrètes."}
```

### Résultat dans `/docs`

Après avoir lancé cette nouvelle version, rechargez la page `/docs`. Vous verrez un bouton **"Authorize"**.

En cliquant dessus, vous pourrez entrer votre clé API. Elle sera alors automatiquement ajoutée à vos requêtes lorsque vous utiliserez "Try it out", et l'exemple `curl` affichera le header (ce qui peut être gênant, comme nous en avons discuté).

-----

## 🚀 4. Passage en Production

Déployer une API en production nécessite des précautions supplémentaires.

  * **HTTPS Partout** : Votre API **doit** être servie via HTTPS (avec un certificat SSL/TLS). Envoyer une clé API ou tout autre secret via HTTP (non crypté) revient à l'écrire sur une carte postale.
  * **Gestion des Secrets** : Le fichier `.env` est idéal pour le développement. En production, utilisez les systèmes de gestion de secrets de votre plateforme (variables d'environnement Docker, secrets Kubernetes, AWS Secrets Manager, etc.).
  * **Désactiver la Documentation** : Il est **fortement recommandé** de désactiver la documentation interactive en production pour ne pas exposer la structure de votre API.
    ```python
    app = FastAPI(docs_url=None, redoc_url=None)
    ```

### Clé d'API vs. Mot de Passe : Le Rappel

Il est crucial de ne pas les confondre.

| Critère | Clé d'API | Mot de Passe |
| :--- | :--- | :--- |
| **Authentifie** | Une **application**, un script, un service | Un **utilisateur humain** |
| **Utilisation** | Accès programmatique, répété | Connexion interactive, unique |
| **Transmission** | Envoyée à **chaque** requête (ex: header) | Envoyé **une fois** pour obtenir un jeton/session |

-----

## 📈 5. L'Étape Suivante : Authentification par Utilisateur avec JWT

Quand la clé partagée ne suffit plus (car vous avez besoin de gérer des utilisateurs individuels avec des permissions différentes), la méthode standard est d'utiliser des **JSON Web Tokens (JWT)**.

### Le concept des Tokens JWT

  * **Analogie** : C'est comme un badge d'accès pour un festival.
    1.  Vous montrez votre pièce d'identité (username/password) une fois à l'entrée.
    2.  On vous donne un badge (le JWT) avec votre nom et vos droits (ex: "Accès VIP").
    3.  Pour le reste du festival, vous ne montrez plus votre pièce d'identité, juste votre badge.
    4.  Les agents de sécurité peuvent vérifier que le badge est authentique et voir vos droits.

### Le Flux d'Authentification

1.  Le client envoie son `username` et `password` à une route `/token`.
2.  Le serveur vérifie les identifiants.
3.  Si c'est correct, le serveur crée un JWT (qui contient l'ID de l'utilisateur, ses rôles, une date d'expiration) et le signe avec une clé secrète.
4.  Le serveur renvoie ce JWT au client.
5.  Pour chaque requête suivante vers une route protégée, le client inclut le JWT dans le header `Authorization: Bearer <le_token_jwt>`.
6.  Le serveur vérifie la signature du JWT, sa validité, et extrait les informations de l'utilisateur pour traiter la requête.

Cette méthode est beaucoup plus sécurisée et flexible pour gérer des utilisateurs, mais aussi plus complexe à mettre en place.

-----