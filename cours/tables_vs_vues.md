### \#\# La différence clé : Tables vs Vues Temporaires

#### 🧊 Tables Permanentes

Une table permanente dans Databricks est une métadonnée enregistrée dans un catalogue (comme le Hive Metastore ou Unity Catalog) qui pointe vers des fichiers de données (par exemple, au format Parquet ou Delta Lake) dans votre cloud storage.

  * **Persistance :** Elle existe même après le redémarrage du cluster ou la fin de votre session.
  * **Visibilité :** Elle est visible et interrogeable par d'autres utilisateurs et d'autres notebooks (si les permissions le permettent).
  * **Listée par :** `SHOW TABLES`.

C'est ce que vous créez généralement avec une commande comme `CREATE TABLE nom_de_table AS SELECT ...` ou en utilisant `df.write.saveAsTable("nom_de_table")`.

#### 💨 Vues Temporaires (Temporary Views)

Une vue temporaire est simplement un alias ou un pointeur vers un DataFrame qui n'existe que **pendant la durée de votre session Spark**. Elle n'est pas enregistrée dans le catalogue.

  * **Persistance :** Elle est détruite dès que vous détachez votre notebook du cluster ou que le cluster s'arrête.
  * **Visibilité :** Elle n'est visible et utilisable **que dans le notebook où elle a été créée**.
  * **Listée par :** `SHOW VIEWS` ou `spark.catalog.listTables()` en PySpark, mais **pas** par `SHOW TABLES`.

C'est ce que vous créez typiquement en Python ou Scala avec une commande comme `votre_dataframe.createOrReplaceTempView("nom_de_la_vue")`.

-----

### \#\# L'indice : `_sqldf`

Le nom `_sqldf` est un très fort indicateur. Il est souvent généré automatiquement par des bibliothèques ou des fonctions qui permettent d'exécuter des requêtes SQL sur des DataFrames. Par exemple, lorsque vous utilisez `spark.sql()` dans une cellule Python, Spark peut créer une vue temporaire en arrière-plan pour exécuter la requête.

Le résultat que vous voyez `_sqldf | true` est probablement la manière dont l'interface de Databricks vous montre qu'une vue temporaire de ce nom existe et est... une vue temporaire (la colonne `isTemporary` est à `true`).

-----

### \#\# Comment vérifier et solutionner ?

#### 1\. Confirmez que c'est une vue

Pour lister les vues temporaires actives dans votre session, exécutez cette commande dans une cellule SQL :

```sql
SHOW VIEWS;
```

Vous devriez y voir apparaître votre `_sqldf` ou un nom similaire.

#### 2\. Comment rendre votre table permanente ?

Si vous souhaitez que cette "table" soit visible avec `SHOW TABLES` et accessible depuis d'autres notebooks, vous devez la matérialiser en tant que table permanente.

La solution la plus simple est de créer une nouvelle table à partir du contenu de votre vue temporaire :

```sql
-- Assurez-vous d'être dans la bonne base de données (USE DATABASE ma_base;)
CREATE TABLE ma_nouvelle_table_permanente
AS SELECT * FROM _sqldf; -- Remplacez _sqldf par le nom de votre vue
```

Après avoir exécuté cette commande :

  * Si vous faites `SHOW TABLES`, vous verrez maintenant `ma_nouvelle_table_permanente`.
  * Vous pourrez faire `SELECT COUNT(*) FROM ma_nouvelle_table_permanente` et obtenir le même résultat.
  * Cette table persistera après la fin de votre session.


#### Comment savoir si vous modifiez une **table permanente** ou une **vue temporaire** dans Databricks \?
C'est un point crucial pour ne pas perdre son travail ou modifier des données par erreur. On le sait **uniquement grâce aux commandes que l'on exécute**.

En résumé :

  * Les transformations sur un DataFrame en mémoire ne remplissent **rien** par défaut. Elles préparent juste un nouveau DataFrame.
  * Pour "remplir" une **vue temporaire**, on la remplace par un nouveau DataFrame (`createOrReplaceTempView`).
  * Pour "remplir" une **table permanente**, on utilise des commandes d'écriture explicites qui modifient le stockage (`saveAsTable`, `INSERT INTO`, `MERGE INTO`).

Voici les scénarios détaillés pour bien faire la différence.

-----

### \#\# Scénario 1 : Vous travaillez avec une Vue Temporaire

Quand vous travaillez avec des vues temporaires, le processus est un cycle de **"lecture -\> transformation -\> remplacement"**. La vue n'est qu'un alias pour le résultat d'une série de transformations.

**Comment ça se passe dans le code ?**

1.  **Création initiale :** Vous partez d'une table ou d'un fichier et vous créez une vue temporaire.

    ```python
    # Étape 1: On lit une table permanente et on crée une vue temporaire
    df_initial = spark.table("ma_table_source_permanente")
    df_initial.createOrReplaceTempView("ma_vue_de_travail")
    ```

2.  **Transformation :** Vous lisez depuis votre vue, appliquez des transformations, ce qui crée un **nouveau** DataFrame en mémoire. À ce stade, ni la table source, ni la vue initiale n'ont changé.

    ```python
    # Étape 2: On applique des transformations
    df_transforme = spark.sql("""
      SELECT *, YEAR(date_commande) AS annee
      FROM ma_vue_de_travail
      WHERE montant > 100
    """)
    ```

3.  **"Remplissage" (Remplacement) :** Pour que `ma_vue_de_travail` reflète vos changements, vous devez explicitement la remplacer avec votre nouveau DataFrame.

    ```python
    # Étape 3: On écrase la vue temporaire avec le nouveau résultat
    df_transforme.createOrReplaceTempView("ma_vue_de_travail")
    ```

➡️ **L'indice clé :** Si votre code se termine par `createOrReplaceTempView("nom_de_la_vue")`, vous mettez à jour une vue temporaire. La table permanente d'origine (`ma_table_source_permanente`) est **intacte**.

-----

### \#\# Scénario 2 : Vous remplissez une Table Permanente

Pour modifier une table permanente, vous devez utiliser des commandes qui **écrivent physiquement les données** dans le stockage cloud (Data Lake).

**Comment ça se passe dans le code ?**

Les commandes sont beaucoup plus directes et ressemblent à des opérations de base de données classiques.

1.  **Remplissage complet (Écrasement) :** Vous remplacez tout le contenu de la table.

    ```python
    # Option A: Avec un DataFrame
    df_transforme.write.mode("overwrite").saveAsTable("ma_table_permanente")

    # Option B: En SQL pur
    # CREATE OR REPLACE TABLE est idéal pour ça
    CREATE OR REPLACE TABLE ma_table_permanente AS
    SELECT * FROM ... -- votre logique de transformation ici
    ```

    ➡️ **Indices clés :** `write.mode("overwrite").saveAsTable(...)` ou `CREATE OR REPLACE TABLE`.

2.  **Ajout de données (Append) :** Vous insérez de nouvelles lignes sans toucher aux anciennes.

    ```python
    # Option A: Avec un DataFrame
    nouvelles_donnees_df.write.mode("append").saveAsTable("ma_table_permanente")

    # Option B: En SQL pur
    INSERT INTO ma_table_permanente
    SELECT * FROM ... -- les nouvelles lignes à ajouter
    ```

    ➡️ **Indices clés :** `write.mode("append").saveAsTable(...)` ou `INSERT INTO`.

3.  **Mise à jour ciblée (pour les tables Delta) :** Vous modifiez, supprimez ou insérez des lignes selon des conditions.

    ```sql
    -- La commande MERGE est la plus puissante pour ça
    MERGE INTO ma_table_permanente AS cible
    USING source_des_changements AS source
    ON cible.id = source.id
    WHEN MATCHED THEN
      UPDATE SET cible.colonne = source.colonne
    WHEN NOT MATCHED THEN
      INSERT (id, colonne) VALUES (source.id, source.colonne)
    ```

    ➡️ **Indices clés :** `MERGE INTO`, `UPDATE`, `DELETE FROM`.

-----

### \#\# ✅ Comment vérifier ?

Si vous avez un doute sur un nom (`mon_objet`), vous pouvez inspecter sa nature avec cette commande SQL :

```sql
DESCRIBE EXTENDED mon_objet;
```

Regardez la ligne **Type**.

  * Si elle indique **VIEW**, c'est une vue (si elle n'apparaît pas dans `SHOW TABLES`, c'est une vue temporaire).
  * Si elle indique **MANAGED** ou **EXTERNAL**, c'est une table permanente.
### \#\# La différence clé : Tables vs Vues Temporaires

#### 🧊 Tables Permanentes

Une table permanente dans Databricks est une métadonnée enregistrée dans un catalogue (comme le Hive Metastore ou Unity Catalog) qui pointe vers des fichiers de données (par exemple, au format Parquet ou Delta Lake) dans votre cloud storage.

  * **Persistance :** Elle existe même après le redémarrage du cluster ou la fin de votre session.
  * **Visibilité :** Elle est visible et interrogeable par d'autres utilisateurs et d'autres notebooks (si les permissions le permettent).
  * **Listée par :** `SHOW TABLES`.

C'est ce que vous créez généralement avec une commande comme `CREATE TABLE nom_de_table AS SELECT ...` ou en utilisant `df.write.saveAsTable("nom_de_table")`.

#### 💨 Vues Temporaires (Temporary Views)

Une vue temporaire est simplement un alias ou un pointeur vers un DataFrame qui n'existe que **pendant la durée de votre session Spark**. Elle n'est pas enregistrée dans le catalogue.

  * **Persistance :** Elle est détruite dès que vous détachez votre notebook du cluster ou que le cluster s'arrête.
  * **Visibilité :** Elle n'est visible et utilisable **que dans le notebook où elle a été créée**.
  * **Listée par :** `SHOW VIEWS` ou `spark.catalog.listTables()` en PySpark, mais **pas** par `SHOW TABLES`.

C'est ce que vous créez typiquement en Python ou Scala avec une commande comme `votre_dataframe.createOrReplaceTempView("nom_de_la_vue")`.

-----

### \#\# L'indice : `_sqldf`

Le nom `_sqldf` est un très fort indicateur. Il est souvent généré automatiquement par des bibliothèques ou des fonctions qui permettent d'exécuter des requêtes SQL sur des DataFrames. Par exemple, lorsque vous utilisez `spark.sql()` dans une cellule Python, Spark peut créer une vue temporaire en arrière-plan pour exécuter la requête.

Le résultat que vous voyez `_sqldf | true` est probablement la manière dont l'interface de Databricks vous montre qu'une vue temporaire de ce nom existe et est... une vue temporaire (la colonne `isTemporary` est à `true`).

-----

### \#\# Comment vérifier et solutionner ?

#### 1\. Confirmez que c'est une vue

Pour lister les vues temporaires actives dans votre session, exécutez cette commande dans une cellule SQL :

```sql
SHOW VIEWS;
```

Vous devriez y voir apparaître votre `_sqldf` ou un nom similaire.

#### 2\. Comment rendre votre table permanente ?

Si vous souhaitez que cette "table" soit visible avec `SHOW TABLES` et accessible depuis d'autres notebooks, vous devez la matérialiser en tant que table permanente.

La solution la plus simple est de créer une nouvelle table à partir du contenu de votre vue temporaire :

```sql
-- Assurez-vous d'être dans la bonne base de données (USE DATABASE ma_base;)
CREATE TABLE ma_nouvelle_table_permanente
AS SELECT * FROM _sqldf; -- Remplacez _sqldf par le nom de votre vue
```

Après avoir exécuté cette commande :

  * Si vous faites `SHOW TABLES`, vous verrez maintenant `ma_nouvelle_table_permanente`.
  * Vous pourrez faire `SELECT COUNT(*) FROM ma_nouvelle_table_permanente` et obtenir le même résultat.
  * Cette table persistera après la fin de votre session.


#### Comment savoir si vous modifiez une **table permanente** ou une **vue temporaire** dans Databricks \?
C'est un point crucial pour ne pas perdre son travail ou modifier des données par erreur. On le sait **uniquement grâce aux commandes que l'on exécute**.

En résumé :

  * Les transformations sur un DataFrame en mémoire ne remplissent **rien** par défaut. Elles préparent juste un nouveau DataFrame.
  * Pour "remplir" une **vue temporaire**, on la remplace par un nouveau DataFrame (`createOrReplaceTempView`).
  * Pour "remplir" une **table permanente**, on utilise des commandes d'écriture explicites qui modifient le stockage (`saveAsTable`, `INSERT INTO`, `MERGE INTO`).

Voici les scénarios détaillés pour bien faire la différence.

-----

### \#\# Scénario 1 : Vous travaillez avec une Vue Temporaire

Quand vous travaillez avec des vues temporaires, le processus est un cycle de **"lecture -\> transformation -\> remplacement"**. La vue n'est qu'un alias pour le résultat d'une série de transformations.

**Comment ça se passe dans le code ?**

1.  **Création initiale :** Vous partez d'une table ou d'un fichier et vous créez une vue temporaire.

    ```python
    # Étape 1: On lit une table permanente et on crée une vue temporaire
    df_initial = spark.table("ma_table_source_permanente")
    df_initial.createOrReplaceTempView("ma_vue_de_travail")
    ```

2.  **Transformation :** Vous lisez depuis votre vue, appliquez des transformations, ce qui crée un **nouveau** DataFrame en mémoire. À ce stade, ni la table source, ni la vue initiale n'ont changé.

    ```python
    # Étape 2: On applique des transformations
    df_transforme = spark.sql("""
      SELECT *, YEAR(date_commande) AS annee
      FROM ma_vue_de_travail
      WHERE montant > 100
    """)
    ```

3.  **"Remplissage" (Remplacement) :** Pour que `ma_vue_de_travail` reflète vos changements, vous devez explicitement la remplacer avec votre nouveau DataFrame.

    ```python
    # Étape 3: On écrase la vue temporaire avec le nouveau résultat
    df_transforme.createOrReplaceTempView("ma_vue_de_travail")
    ```

➡️ **L'indice clé :** Si votre code se termine par `createOrReplaceTempView("nom_de_la_vue")`, vous mettez à jour une vue temporaire. La table permanente d'origine (`ma_table_source_permanente`) est **intacte**.

-----

### \#\# Scénario 2 : Vous remplissez une Table Permanente

Pour modifier une table permanente, vous devez utiliser des commandes qui **écrivent physiquement les données** dans le stockage cloud (Data Lake).

**Comment ça se passe dans le code ?**

Les commandes sont beaucoup plus directes et ressemblent à des opérations de base de données classiques.

1.  **Remplissage complet (Écrasement) :** Vous remplacez tout le contenu de la table.

    ```python
    # Option A: Avec un DataFrame
    df_transforme.write.mode("overwrite").saveAsTable("ma_table_permanente")

    # Option B: En SQL pur
    # CREATE OR REPLACE TABLE est idéal pour ça
    CREATE OR REPLACE TABLE ma_table_permanente AS
    SELECT * FROM ... -- votre logique de transformation ici
    ```

    ➡️ **Indices clés :** `write.mode("overwrite").saveAsTable(...)` ou `CREATE OR REPLACE TABLE`.

2.  **Ajout de données (Append) :** Vous insérez de nouvelles lignes sans toucher aux anciennes.

    ```python
    # Option A: Avec un DataFrame
    nouvelles_donnees_df.write.mode("append").saveAsTable("ma_table_permanente")

    # Option B: En SQL pur
    INSERT INTO ma_table_permanente
    SELECT * FROM ... -- les nouvelles lignes à ajouter
    ```

    ➡️ **Indices clés :** `write.mode("append").saveAsTable(...)` ou `INSERT INTO`.

3.  **Mise à jour ciblée (pour les tables Delta) :** Vous modifiez, supprimez ou insérez des lignes selon des conditions.

    ```sql
    -- La commande MERGE est la plus puissante pour ça
    MERGE INTO ma_table_permanente AS cible
    USING source_des_changements AS source
    ON cible.id = source.id
    WHEN MATCHED THEN
      UPDATE SET cible.colonne = source.colonne
    WHEN NOT MATCHED THEN
      INSERT (id, colonne) VALUES (source.id, source.colonne)
    ```

    ➡️ **Indices clés :** `MERGE INTO`, `UPDATE`, `DELETE FROM`.

-----

### \#\# ✅ Comment vérifier ?

Si vous avez un doute sur un nom (`mon_objet`), vous pouvez inspecter sa nature avec cette commande SQL :

```sql
DESCRIBE EXTENDED mon_objet;
```

Regardez la ligne **Type**.

  * Si elle indique **VIEW**, c'est une vue (si elle n'apparaît pas dans `SHOW TABLES`, c'est une vue temporaire).
  * Si elle indique **MANAGED** ou **EXTERNAL**, c'est une table permanente.