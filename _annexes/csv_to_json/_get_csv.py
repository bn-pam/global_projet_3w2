from pyspark.sql import SparkSession

# Connexion au cluster Databricks
spark = SparkSession.builder \
    .appName("DownloadCSV") \
    .getOrCreate()

# Charger la table en DataFrame
df = spark.sql("SELECT * FROM `system`.`billing`.`usage`")

# Sauvegarder en CSV local
df.write.csv("my_table.csv", header=True)

print("Fichier CSV enregistré avec succès !")
