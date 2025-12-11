# 🛠️ Méthodo : Réconciliation de Données (PySpark)

Cette méthode repose sur une comparaison par la **théorie des ensembles** (Set Difference) : on compare l'intégralité du contenu des lignes, pas seulement les IDs.

## 1. Le Principe Fondamental : "Compare Like with Like"
Pour que la comparaison fonctionne, les deux datasets (CSV et Table) doivent être des miroirs parfaits : **même schéma, mêmes types, même ordre de colonnes.**

[Image of set difference venn diagram]
![img.png](diag_venn.png)



## 2. Préparation de la Référence (Table Cible)
La table en base de données est considérée comme la "Vérité Terrain" (Ground Truth), mais elle doit être nettoyée des éléments techniques.

* **Filtrage Temporel :** Restriction du périmètre (`date_ref >= ...`) pour ne comparer que ce qui est pertinent et alléger le traitement.
* **Exclusion Technique (Drop) :** Suppression impérative des colonnes générées automatiquement par la base (ex: `UID`, `Insert_Timestamp`) qui n'existent pas dans le fichier source.
* **Capture du Schéma :** On sauvegarde la liste des colonnes (`cols_reference`) pour l'imposer plus tard au CSV.

## 3. Transformation du Source (CSV)
C'est l'étape critique de **Normalisation**. Le CSV brut (souvent tout en string) est forcé pour matcher la table.

### Règles de Transformation appliquées :
| Type de Donnée | Transformation PySpark | Point d'Attention |
| :--- | :--- | :--- |
| **Dates** | `to_date(col, fmt)` | S'assurer que le format d'entrée (ex: `yyyy-MM-dd`) est correct. |
| **IDs (Clés)** | `.cast("long")` | Indispensable pour les grands nombres (BigInt) sinon perte de précision. |
| **Métriques (Qte)**| `.cast("int")` | Pour les nombres entiers simples (Impressions, Clicks). |
| **Monétaire** 💰 | `regexp_replace(col, ",", ".")` | **CRUCIAL :** Remplacer la virgule par un point *avant* de caster en `decimal(18,5)`. |
| **Strings** | `.alias("NOM_COLONNE")` | Renommage simple pour matcher les noms de la BDD. |

## 4. Alignement Strict (Le "Safety Check")
* **Commande :** `df_csv.select(cols_reference)`
* **But :** Réorganiser les colonnes du CSV transformé pour qu'elles soient **exactement** dans le même ordre que la table.
* **Effet :** Si une colonne manque ou est mal nommée, le script plante *avant* de lancer le calcul coûteux (Fail Fast).

## 5. Moteur de Comparaison (Logique `Subtract`)
On utilise la fonction `subtract()` qui retire les lignes identiques et ne garde que les différences.

* **Test A (`CSV - Table`) :**
    * *Commande :* `diff_manquant = df_csv.subtract(df_table)`
    * *Signification :* Lignes présentes dans le fichier mais **absentes** (ou différentes) en base. = **Problème d'insertion.**
* **Test B (`Table - CSV`) :**
    * *Commande :* `diff_trop = df_table.subtract(df_csv)`
    * *Signification :* Lignes en base mais **absentes** du fichier. = **Doublons ou données fantômes.**

## 6. Interprétation des Résultats
* **Succès :** `Count == 0` des deux côtés. Intégrité parfaite.
* **Échec :** Si `Count > 0`, on affiche un échantillon (`display`) pour diagnostiquer (souvent un problème d'arrondi ou de format de date subtil).

---


```python
from pyspark.sql.functions import col, to_date, min, max
# lire le csv depuis la LZ
df_csv_raw = spark.read.csv("/Volumes/report.csv", header=True, inferSchema=True)
# transformer la colonne day timestamp en date
df_csv = df_csv_raw.withColumn("date_ref", to_date(col("DAY"), "yyyy-MM-dd"))

# déduire la période de référence du csv
bornes = df_csv.select(min("date_ref").alias("min_d"), max("date_ref").alias("max_d")).first()
date_debut = bornes["min_d"] # bornes donne la date de début et de fin
date_fin = bornes["max_d"]
print(f"Comparaison sur la période : {date_debut} à {date_fin}")

from pyspark.sql.functions import col, to_date, regexp_replace, trim

# chargement de la table + élimination des colonnes inutiles
df_table_clean = spark.table("`prd-equativ`.`raw`.equ_business_details") \
    .filter("DAY >= '2025-11-03'") \
    .drop("MEDIA_BUSINESS_DETAILS_UID") \
    .drop("KRA_CREATION_DATE_TIME") \
    .drop("KRA_UPDATE_DATE_TIME") \
    .drop("KRA_CREATION_RUN_ID")\
    .drop("KRA_UPDATE_RUN_ID")

# la table comme référence de structure
cols_reference = df_table_clean.columns

# Renommage + Typage + Nettoyage
df_csv_aligned = df_csv_raw.select(
    # dates
    to_date(col("Day"), "yyyy-MM-dd").alias("day"),

    # strings
    col("Auction Package Deal Name").alias("DEAL_NAME"),
    col("Seat Name").alias("SEAT_NAME"),
    col("Partner Name").alias("PARTNER_NAME"),
    col("Format Type Name").alias("FORMAT_TYPE_NAME"),

    # bigints
    col("Auction Package Deal Id").cast("long").alias("DEAL_ID"),
    col("Seat Id").cast("long").alias("EXTERNAL_SEAT_ID"),
    
    # integers
    col("Auctions").cast("int").alias("AUCTIONS"),
    col("Impressions").cast("int").alias("IMPRESSIONS"),
    col("Clicks").cast("int").alias("CLICKS"),
    col("Video Complete").cast("int").alias("VIDEO_COMPLETE"),
    col("Viewable Impressions").cast("int").alias("VIEWABLE_IMPRESSIONS"),

    # remplacer ',' par '.' puis caster en decimal
    regexp_replace(col("Curator Margin"), ",", ".").cast("decimal(18,5)").alias("COMPANY_VENDOR_COST_IN_EURO"),
    regexp_replace(col("Buyer Spend"), ",", ".").cast("decimal(18,5)").alias("BUYER_SPEND_EURO")
)

# On force le CSV à avoir exactement le même ordre de colonnes que la table nettoyée
df_csv_final = df_csv_aligned.select(cols_reference)

# Comparaison
print("--- Lancement de la comparaison ---")

# Lignes présentes dans le CSV mais pas dans la Table
diff_manquant = df_csv_final.subtract(df_table_clean)

# Lignes présentes dans la table mais pas dans le CSV
diff_trop = df_table_clean.subtract(df_csv_final)

cnt_csv = diff_manquant.count()
cnt_table = diff_trop.count()

if cnt_csv == 0 and cnt_table == 0:
    print("✅ SUCCÈS : Les données sont parfaitement identiques !")
else:
    print(f"⚠️ ÉCARTS DÉTECTÉS :")
        
    if cnt_csv > 0:
        print(f"{cnt_csv} Lignes du CSV qui manquent dans la table par rapport au csv :")
        display(diff_manquant)
        print(f"{cnt_table} Lignes présentes dans la table mais manquantes au csv :")
        display(diff_trop)
```

**outil de diagnostic "Microscopique"**.

Ce script n'est pas un script de transformation, c'est un **outil d'investigation (Forensics)**. On l'utilise quand Spark dit que deux lignes sont différentes (`subtract`), mais qu'on ne comprend pas pourquoi à l'œil nu.

-----

# 🕵️‍♂️ Méthodo : Diagnostic "Microscopique" (Python Pur)

Cette méthode consiste à extraire les données du moteur distribué (Spark) pour les analyser avec la rigueur du langage Python standard.

## 1\. L'Objectif

Comprendre **pourquoi** une jointure ou une soustraction échoue entre deux lignes qui semblent identiques.
Spark masque souvent la complexité des types (tout ressemble à un nombre ou un texte). Python, lui, est explicite sur la nature des objets (`int` vs `long`, `date` vs `datetime`).

## 2\. Le Mécanisme (Comment ça marche)

Le script fonctionne en trois phases logiques :

### Phase A : Extraction "Driver" (`.first()`)

  * **Action :** On utilise `.filter(...).first()`.
  * **Pourquoi :** Spark traite des milliards de lignes sur plusieurs serveurs. Ici, on ramène **une seule ligne** physiquement sur la machine pilote (le driver) pour pouvoir la manipuler comme une variable locale.
  * **Sécurité :** On vérifie immédiatement si `row is None` pour distinguer un problème de *donnée* (valeur différente) d'un problème de *clé* (ID introuvable ou type d'ID incompatible).

### Phase B : Transmutation (`.asDict()`)

  * **Action :** On transforme l'objet `pyspark.sql.Row` en `dict` Python natif.
  * **Pourquoi :** Cela permet d'itérer facilement sur les colonnes (`keys()`) et de comparer les valeurs indépendamment du schéma Spark.

### Phase C : L'Inspection (`repr()` & `type()`)

C'est le cœur de la méthode. On n'affiche pas juste la valeur (`print(val)`), on affiche sa **représentation technique** (`print(repr(val))`).

| Commande | Ce qu'elle révèle | Exemple de piège détecté |
| :--- | :--- | :--- |
| **`type(val)`** | La nature profonde de l'objet. | `Decimal` vs `float` (problème d'arrondi) ou `date` vs `datetime`. |
| **`repr(val)`** | La valeur brute avec les caractères invisibles. | `"Paris"` vs `"Paris "` (espace caché) ou `None` vs `""`. |

-----

## 3\. Guide d'Interprétation des Résultats

Le script génère un tableau de comparaison. Voici comment lire les statuts `❌ DIFF` :

### Cas 1 : Le conflit de Type (Dates)

```text
DAY | datetime.date(2025,11,12) (date) | datetime.datetime(2025,11,12,0,0) (datetime) | ❌ DIFF
```

  * **Diagnostic :** Python ne considère pas une date (jour) égale à un timestamp (jour + heure).
  * **Action :** Utiliser `to_date()` sur la colonne timestamp dans la préparation Spark.

### Cas 2 : L'Incertitude Décimale

```text
COST | Decimal('0.66827') (Decimal) | Decimal('0.668268') (Decimal) | ❌ DIFF
```

  * **Diagnostic :** La table a plus de précision que le fichier.
  * **Action :** Utiliser `round(col, 5)` sur la colonne la plus précise.

### Cas 3 : Le Typage Numérique

```text
ID | 12345 (int) | 12345 (str) | ❌ DIFF
```

  * **Diagnostic :** L'un est un nombre, l'autre du texte.
  * **Action :** Caster explicitement l'ID (`.cast("long")` ou `.cast("string")`).

-----

## 4\. Quand utiliser ce script ?

1.  Après avoir lancé un `subtract` qui retourne des écarts (`count > 0`).
2.  Après avoir identifié un ID présent dans les écarts.
3.  **Avant** de modifier le code de production à l'aveugle. Ce script sert à **prouver** la correction nécessaire.


script pour montrer les différences entre un csv et une table en base de données en utilisant python sur un ID.
```python

# --- PARAMÈTRES ---
id_a_tester = 822837220767            
col_id_name = "DEAL_ID"

# --- 1. EXTRACTION EN PYTHON PUR ---
print(f"🔍 Recherche de l'ID {id_a_tester}...")

# On récupère la ligne du CSV sous forme de dictionnaire Python
row_csv = df_csv_final.filter(col(col_id_name) == id_a_tester).first()

# On récupère la ligne de la TABLE sous forme de dictionnaire Python
row_tbl = df_table_clean.filter(col(col_id_name) == id_a_tester).first()

# la ligne existe-t-elle ?
if row_csv is None:
    print("❌ L'ID est introuvable dans le DataFrame CSV ! (Vérifie le filtre ou le type)")
if row_tbl is None:
    print("❌ L'ID est introuvable dans le DataFrame TABLE ! (Vérifie le filtre ou le type)")

# arrêt si un manquant
if row_csv is None or row_tbl is None:
    print("⚠️ Impossible de comparer : une des deux lignes n'a pas été trouvée avec ce filtre.")

else:
    print("✅ Lignes trouvées des deux côtés. Lancement de l'analyse microscopique...\n")
    
    # comparaison par champ, et itération sur toutes les colonnes
    dict_csv = row_csv.asDict()
    dict_tbl = row_tbl.asDict()
    
    # mise en page de l'en-tête du tableau
    print(f"{'COLONNE':<30} | {'CSV (Type)':<25} | {'TABLE (Type)':<25} | {'STATUS'}")
    print("-" * 100)
    
    all_match = True
    
    for col_name in dict_csv.keys():
        val_csv = dict_csv.get(col_name)
        val_tbl = dict_tbl.get(col_name)
        
        # comparaison de la valeur et du type
        match = (val_csv == val_tbl)
        
        # Astuce : repr() permet de voir les caractères invisibles (espaces, \n, etc)
        display_csv = f"{repr(val_csv)} ({type(val_csv).__name__})"
        display_tbl = f"{repr(val_tbl)} ({type(val_tbl).__name__})"
        
        status = "✅ OK" if match else "❌ DIFF"
        if not match: all_match = False
        
        # On affiche la ligne
        print(f"{col_name:<30} | {display_csv:<25} | {display_tbl:<25} | {status}")

    print("-" * 100)
    if all_match:
        print("🎉 lignes sans mismatch ")
    else:
        print(" ❌ : lignes avec un mismatch")

```