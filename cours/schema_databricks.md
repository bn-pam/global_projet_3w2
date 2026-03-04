Le **Schema Enforcement** (ou application du schéma) est une fonctionnalité de sécurité fondamentale dans Databricks, particulièrement avec le format **Delta Lake**.

Pour faire simple : c'est le "videur" à l'entrée de votre table. Il empêche l'insertion de données qui ne correspondent pas exactement à la structure définie, évitant ainsi la corruption de vos données (le fameux "data pollution").

---

## Comment ça fonctionne ?

Lorsque vous essayez d'écrire des données dans une table Delta, le système vérifie si les colonnes et les types de données de votre nouveau DataFrame correspondent à ceux de la table existante.

### Ce qui déclenche un rejet :

* **Colonnes supplémentaires :** Si vos données contiennent une colonne `adresse` qui n'existe pas dans la table cible.
* **Types de données incompatibles :** Si vous essayez d'insérer du texte (`String`) dans une colonne configurée pour des nombres entiers (`Integer`).
* **Noms de colonnes différents :** Même si le contenu est le même, une différence de casse (majuscule/minuscule) peut provoquer un rejet selon la configuration.

---

## Pourquoi est-ce important ?

Sans le Schema Enforcement, vos pipelines de données pourraient devenir un chaos total :

1. **Qualité des données :** Vous avez la garantie que chaque ligne respecte le contrat défini.
2. **Stabilité des analyses :** Vos outils de BI (Tableau, PowerBI) ne planteront pas à cause d'un changement de type de colonne inattendu.
3. **Confiance :** Les utilisateurs finaux savent que la donnée est structurée et prévisible.

---

## Et si je veux volontairement changer le schéma ?

Parfois, votre source de données évolue (par exemple, un nouvel outil marketing ajoute un champ "ID_Client"). Dans ce cas, on utilise le **Schema Evolution**.

Pour forcer l'acceptation de nouvelles colonnes sans bloquer l'écriture, on utilise l'option `.option("mergeSchema", "true")` dans le code Spark :

```python
df.write.format("delta") \
  .mode("append") \
  .option("mergeSchema", "true") \
  .save("/mnt/delta/ma_table")

```

> **Note importante :** Le Schema Evolution permet d'ajouter des colonnes, mais il ne permet généralement pas de changer le type d'une colonne existante (ex: passer de Integer à String) sans une réécriture complète, car cela casserait la compatibilité ascendante.

---

## Résumé : Enforcement vs Evolution

| Caractéristique | Schema Enforcement | Schema Evolution |
| --- | --- | --- |
| **Objectif** | Protéger la structure actuelle | Adapter la structure aux changements |
| **Action** | Rejette l'écriture si non conforme | Modifie la table pour inclure les nouveaux champs |
| **Usage par défaut** | Activé par défaut dans Delta Lake | Doit être activé explicitement |

Souhaitez-vous que je vous montre un exemple concret de message d'erreur Spark lorsque le Schema Enforcement bloque une insertion ?