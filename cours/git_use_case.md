# Mémo Git & VS Code : Notre parcours de dépannage

Ce document résume les concepts clés, les commandes essentielles et les solutions aux problèmes que nous avons résolus ensemble. C'est votre aide-mémoire personnel.

---

## ✅ Les Concepts Clés à retenir

### 1. Configuration Globale vs. Locale
- **Globale (`--global`)** : Votre identité par défaut (sûrement votre compte personnel). S'applique à tous vos projets.
- **Locale** : Votre identité pour un projet spécifique (votre compte entreprise). Elle **écrase toujours** la configuration globale.
- **Commande clé** : `git config user.name "Votre Nom"` (sans `--global` pour une configuration locale).

### 2. Le Workflow en 4 temps
Git sépare votre travail en quatre zones distinctes. Rien n'arrive sur le serveur (GitHub) tant que vous n'avez pas franchi les 4 étapes.
1.  **Fichiers locaux** : Le code que vous modifiez.
2.  **Zone de "staging"** (`git add`) : Les modifications que vous sélectionnez pour le prochain "paquet".
3.  **Commit local** (`git commit`) : Le "paquet" (snapshot) est créé et sauvegardé sur votre ordinateur.
4.  **Serveur distant** (`git push`) : Vous envoyez vos "paquets" sur le serveur pour les partager.

### 3. La Branche "en retard"
Si votre branche locale n'a pas les dernières modifications de la branche principale du serveur (`main`, `DWH`, etc.), vous devez la synchroniser **avant** d'ajouter votre propre travail. C'est un `merge` ou un `rebase`.

---

## 🚀 Le Workflow Essentiel dans VS Code

- **Voir les changements** : Icône "Source Control" ( bifurcation) dans la barre de gauche.
- **"Stager" un fichier** (`git add`) : Cliquez sur le `+` à côté du fichier.
- **Faire un commit** : Écrivez votre message en haut et cliquez sur la coche (✓).
- **Publier une nouvelle branche** : Le gros bouton "Publish Branch".
- **Synchroniser** (`pull` puis `push`) : Le bouton avec les flèches en bas à gauche dans la barre de statut.

---

## 🔧 Guide de Dépannage : Problèmes et Solutions

| Problème | Solution |
| :--- | :--- |
| **Mon fichier est trop gros pour GitHub** (>100 Mo) | 1. `git reset --soft HEAD~1` <br> 2. Choisir : <br>    - **Option A (Ignorer)** : Ajouter le fichier au `.gitignore` <br>    - **Option B (Partager)** : Le suivre avec `git lfs track "..."` <br> 3. Refaire le commit et pousser. |
| **Je me suis trompé de compte sur mon dernier push** | 1. `git commit --amend --author="Nom <email>"` <br> 2. `git push --force-with-lease <remote> <branche>` |
| **Je veux modifier mon dernier push** (code ou message) | 1. `git add .` <br> 2. `git commit --amend` <br> 3. `git push --force-with-lease <remote> <branche>` |
| **`fatal: 'origin' does not appear to be a git repository`** | Votre remote a un nom différent (ex: `3w2`). <br> 1. **Solution rapide** : Remplacer `origin` par `3w2`. <br> 2. **Solution durable** : `git remote rename 3w2 origin`. |
| **Ma branche est en retard et il manque des fichiers** | 1. `git stash` (met vos changements de côté) <br> 2. `git pull <remote> <branche_principale>` (ex: `git pull 3w2 DWH`) <br> 3. `git stash pop` (récupère vos changements) <br> 4. Résoudre les conflits s'il y en a. |
| **J'ai l'impression d'avoir tout perdu !** | 1. **Vérifier l'état** : `git status` (ne modifie rien, décrit juste la situation). <br> 2. **Consulter le journal de bord** : `git reflog` (montre toutes vos actions et permet de revenir en arrière). |

---

## 🛠️ Commandes Utiles en Vrac

- `git status` : La commande la plus importante. Vous dit toujours où vous en êtes.
- `git remote -v` : Affiche les noms et URLs de vos serveurs distants.
- `git reset --soft HEAD~1` : Annule le dernier commit mais **garde toutes vos modifications**.
- `git reset --hard <commit>` : **Attention, dangereux !** Ramène le projet à un état antérieur en **détruisant** le travail non commité.
- `git reflog` : Votre filet de sécurité. Montre l'historique de toutes vos actions, même les commits "perdus".
- `git push --force-with-lease` : La manière la plus sûre de forcer un push après avoir modifié l'historique.