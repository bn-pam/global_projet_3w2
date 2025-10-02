# Fichier : check.py
import dagster
import sys

print("--- DIAGNOSTIC DÉFINITIF DE L'ENVIRONNEMENT ---")
print("-" * 50)

print(f"🐍 Version de Python utilisée par cet interpréteur :\n   {sys.executable}")
print("-" * 50)

print(f"📚 Version de Dagster réellement importée : {dagster.__version__}")
print(f"   Emplacement du code Dagster exécuté :\n   {dagster.__file__}")
print("-" * 50)

print("🧪 Tentative d'importation des fonctionnalités modernes...")
try:
    from dagster import AlertPolicy, AssetExecutionContext
    print("\n✅ SUCCÈS : 'AlertPolicy' et 'AssetExecutionContext' ont été importés.")
    print("   Cela signifie que la version de Dagster est moderne.")

except ImportError as e:
    print(f"\n❌ ÉCHEC : L'importation a échoué.")
    print(f"   Erreur exacte : {e}")
    print("   Cela prouve que la version de Dagster utilisée est obsolète.")

print("-" * 50)
print("--- FIN DU RAPPORT ---")