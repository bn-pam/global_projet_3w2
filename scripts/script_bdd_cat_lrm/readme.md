### Script pour la récupération de données stockées dans une base de données relationnelle (BDD) --> vers un fichier plat (CSV)

Voici les étapes pour utiliser le script `script_bdd_cat_lrm`:

### Étape 1 : Préparation de l'environnement
- Assurez-vous d'avoir Python installé sur votre machine.
- assurez-vous d'avoir accès à la base de données relationnelle où les données seront stockées, 
et que les informations de connexion sont renseignées dans les variables d'environnement (`.env`)
- Installez les dépendances nécessaires en exécutant la commande suivante dans votre terminal :
   ```bash
   pip install -r requirements.txt
   ```
  
### Étape 2 : Exécution du script
- Exécutez le script en utilisant la commande suivante :
   ```bash
   python script_bdd_cat_lrm.py
   ```
  
### Étape 3 : Vérification des résultats
- Après l'exécution du script, vérifiez les résultats dans la base de données ou dans les fichiers de sortie générés par le script.
- Assurez-vous que les données ont été correctement récupérées et stockées selon vos attentes.
- Si des erreurs surviennent, consultez les logs pour identifier et résoudre les problèmes éventuels.