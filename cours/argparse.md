# 🐍 Introduction à `argparse` en Python

## 🤷‍♂️ Qu'est-ce que `argparse` ?

En bref, `argparse` est une bibliothèque intégrée à Python qui vous permet de "parser" (analyser) les **arguments** passés à votre script dans le terminal.

Au lieu de gérer manuellement la liste `sys.argv` (ce qui est vite fastidieux), `argparse` vous permet de **définir** les arguments que votre script attend.

**Les avantages sont énormes :**
* Il gère les arguments **positionnels** (ex: `mon_script.py fichier.txt`) et **optionnels** (ex: `mon_script.py --verbose`).
* Il convertit automatiquement les **types** (ex: `"--port 8080"` devient l'entier `8080`).
* Il génère **automatiquement** des messages d'**aide** (`-h` ou `--help`) pour l'utilisateur.
* Il génère des **erreurs** claires si l'utilisateur se trompe (ex: "argument manquant").

---

## 🏛️ L'Anatomie d'un Script `argparse`

Un script utilisant `argparse` suit toujours 3 étapes :

1.  **Importer** la bibliothèque et **créer l'analyseur** (le "Parser").
2.  **Ajouter** les arguments que vous attendez (`add_argument`).
3.  **Analyser** les arguments fournis par l'utilisateur (`parse_args`).

```python
import argparse

# 1. Créer l'analyseur
parser = argparse.ArgumentParser(description="Description de ce que fait mon script.")

# 2. Ajouter les arguments
# (C'est ici que toute la magie opère, voir ci-dessous)
parser.add_argument(...) # Exemple

# 3. Analyser ce que l'utilisateur a tapé
args = parser.parse_args()

# 'args' est maintenant un objet qui contient vos arguments
# print(args.votre_argument)
````

-----

## Arguments Optionnels vs. Positionnels

C'est la distinction la plus importante.

### 1\. Arguments Optionnels (Flags)

Ce sont les arguments qui commencent par `-` (court) ou `--` (long). Ils sont, comme leur nom l'indique, **optionnels**.

**Exemple d'utilisation :** `python3 mon_script.py --nom "Chloé"`

```python
import argparse
parser = argparse.ArgumentParser()

# On ajoute un argument optionnel
# 'dest' est le nom de la variable où sera stocké le résultat
parser.add_argument(
    '-n', '--nom',
    dest="nom_utilisateur",
    help="Le nom de l'utilisateur à saluer."
)

args = parser.parse_args()

# --- Utilisation ---
if args.nom_utilisateur:
    print(f"Bonjour, {args.nom_utilisateur} !")
else:
    print("Bonjour, monde !")
```

**Testez-le :**

  * `python3 mon_script.py` → "Bonjour, monde \!"
  * `python3 mon_script.py --nom "Chloé"` → "Bonjour, Chloé \!"
  * `python3 mon_script.py -n "Chloé"` → "Bonjour, Chloé \!"
  * `python3 mon_script.py -h` → (Affiche un message d'aide détaillé \!)

### 2\. Arguments Positionnels

Ce sont les arguments **obligatoires** qui n'ont pas de préfixe. L'**ordre** compte.

**Exemple d'utilisation :** `python3 mon_script.py "fichier.txt"`

```python
import argparse
parser = argparse.ArgumentParser()

# On ajoute un argument positionnel (pas de '-' ou '--')
parser.add_argument(
    'fichier_entree',
    help="Le fichier à traiter."
)

args = parser.parse_args()

# --- Utilisation ---
print(f"Traitement du fichier : {args.fichier_entree}...")
```

**Testez-le :**

  * `python3 mon_script.py rapport.csv` → "Traitement du fichier : rapport.csv..."
  * `python3 mon_script.py` → (Erreur \! `argparse` vous dira "the following arguments are required: fichier\_entree")

-----

## ⚙️ Options Courantes de `add_argument()`

La fonction `add_argument()` est très puissante. Voici les options les plus utiles :

  * `help="..."` : Le message qui s'affiche avec `-h`.
  * `required=True` : Rend un argument *optionnel* (comme `--nom`) obligatoire.
  * `default="..."` : Fournit une valeur par défaut si l'argument n'est pas fourni.
  * `type=int` (ou `float`, etc.) : Convertit automatiquement la valeur. Si l'utilisateur tape `"texte"`, `argparse` générera une erreur.
  * `choices=['System', 'Custom']` : (Comme dans notre script \!) N'autorise que les valeurs de cette liste.
  * `action='store_true'` : Pour les "flags" booléens. Si l'utilisateur tape `--verbose`, `args.verbose` devient `True`. S'il ne le tape pas, il devient `False`.

**Exemple avec ces options :**

```python
parser.add_argument(
    '-p', '--port',
    type=int,
    default=80,
    help="Le port du serveur (défaut: 80)"
)

parser.add_argument(
    '-v', '--verbose',
    action='store_true',
    help="Affiche des logs détaillés."
)
```

-----

## 🚀 Le Concept Avancé : les Sous-Commandes (Sub-parsers)

C'est ce que nous avons utilisé dans le script Purview. C'est la même logique que `git` : vous avez une commande principale (`git`), et des sous-commandes (`push`, `pull`, `commit`) qui ont leurs *propres* arguments.

`argparse` gère cela avec `add_subparsers()`.

### Comment ça marche :

1.  Vous créez votre analyseur principal.
2.  Vous lui dites qu'il va avoir des sous-commandes.
3.  Vous créez un analyseur "enfant" pour chaque sous-commande.

### Exemple de sous-commandes

```python
import argparse

# --- Analyseur Principal ---
parser = argparse.ArgumentParser(description="Un outil qui fait des choses.")
# On lui dit qu'il va avoir des sous-commandes
subparsers = parser.add_subparsers(dest="command", required=True, help="L'action à exécuter")

# --- 1. Sous-commande : "saluer" ---
parser_saluer = subparsers.add_parser("saluer", help="Dit bonjour à quelqu'un.")
# On ajoute des arguments JUSTE pour "saluer"
parser_saluer.add_argument("nom", help="La personne à saluer")
parser_saluer.add_argument("--majuscules", action="store_true", help="Crie le nom")


# --- 2. Sous-commande : "partir" ---
parser_partir = subparsers.add_parser("partir", help="Dit au revoir.")
# On ajoute des arguments JUSTE pour "partir"
parser_partir.add_argument("--vite", action="store_true", help="Partir rapidement")

# --- Analyser les arguments ---
args = parser.parse_args()

# --- Exécuter la bonne logique ---
if args.command == "saluer":
    if args.majuscules:
        print(f"BONJOUR, {args.nom.upper()} !")
    else:
        print(f"Bonjour, {args.nom}.")

elif args.command == "partir":
    if args.vite:
        print("Au revoir (vite) !")
    else:
        print("Au revoir.")
```

**Testez-le :**

  * `python3 mon_outil.py saluer Chloé` → "Bonjour, Chloé."
  * `python3 mon_outil.py saluer Chloé --majuscules` → "BONJOUR, CHLOÉ \!"
  * `python3 mon_outil.py partir` → "Au revoir."
  * `python3 mon_outil.py partir --majuscules` → (Erreur \! L'argument `--majuscules` n'existe pas pour `partir`.)
  * `python3 mon_outil.py -h` → (Affiche l'aide principale avec la liste des commandes `saluer`, `partir`.)
  * `python3 mon_outil.py saluer -h` → (Affiche l'aide *spécifique* à la commande `saluer`.)

<!-- end list -->

```
```