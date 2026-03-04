Si je fais git stash est-ce que mes fichiers .tfvars vont être aspirés dans le stash ?

C'est une excellente question, et c'est là que le comportement de Git peut être un peu traître.

La réponse courte est : **Non, par défaut, Git ne touche pas aux fichiers ignorés.**

Mais il y a une nuance importante selon la commande que tu as utilisée :

### 1. Si tu as fait `git stash` (standard)

Tes fichiers `.tfvars` sont **en sécurité**. Git ne regarde que les fichiers qu'il suit déjà (tracked). Il ne touche ni aux nouveaux fichiers, ni aux fichiers ignorés par le `.gitignore`.

### 2. Si tu as fait `git stash -u` (untracked)

Tes fichiers `.tfvars` sont toujours **en sécurité**. Le `-u` n'aspire que les nouveaux fichiers que Git ne connaît pas encore, mais qui **ne sont pas** dans le `.gitignore`.

### 3. Si tu as fait `git stash -a` (all) — *C'est le mode dangereux*

Le `-a` (ou `--all`) aspire **tout**, y compris les fichiers listés dans ton `.gitignore`. Si tu as utilisé cette commande, tes `.tfvars` ont disparu de ton dossier et sont cachés dans le stash.

---

### Comment vérifier si tes `.tfvars` sont dans le stash ?

Si tu ne les vois plus dans ton dossier, ne panique pas. Tu peux vérifier le contenu de ton dernier stash sans rien extraire avec cette commande :

```bash
git stash show -u  # Montre les fichiers untracked du dernier stash

```

*(Si tu veux voir les fichiers ignorés qui auraient pu être pris par erreur, il faut regarder plus en détail, mais `stash pop` te les rendra de toute façon).*

### 💡 Le conseil de pro :

Pour être serein, tes fichiers `.tfvars` ne devraient jamais bouger de ton disque dur. Si tu les vois disparaître quand tu changes de branche ou quand tu fais un stash, c'est que :

1. Soit ton `.gitignore` est mal configuré (et Git croit que ce sont des fichiers "normaux").
2. Soit tu as utilisé le flag `-a`.

**Vérification immédiate :** Fais un `ls *.tfvars` dans ton terminal.

* S'ils sont là : Tout va bien.
* S'ils ne sont plus là : Fais ton `git stash pop` sur ta branche actuelle pour les récupérer.

**Est-ce qu'ils sont toujours présents dans ton dossier actuellement ?**