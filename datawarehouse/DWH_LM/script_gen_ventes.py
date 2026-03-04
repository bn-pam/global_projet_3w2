import pandas as pd
import numpy as np
import datetime

# --- PARAMÈTRES ---
DATE_DEBUT = "2024-09-01"
DATE_FIN = "2025-09-30"
FICHIER_PRODUITS_ENTREE = "cat_produits.csv"
FICHIER_CONDITIONS_METEO = "conditions_meteo.csv"
FICHIER_SORTIE = "data_sources/ventes_simulees.csv"

# --- BARÈME AUTOMATIQUE POUR VENTE_BASE ---
bareme_vente_base = {
    "Droguerie": 40, "Quincaillerie": 50, "Electricité et domotique": 25,
    "Luminaire": 20, "Revêtement sols et murs": 15, "Peinture et droguerie": 30,
    "Cuisine": 8, "Salle de bains": 10, "Matériau de construction": 12,
    "Menuiserie": 10, "Terrasse et jardin": 5, "Décoration": 18,
    "Meuble et rangement": 15, "default": 10
}

# 1. CHARGER LES 4 FICHIERS DE CONFIGURATION
try:
    df_produits = pd.read_csv(FICHIER_PRODUITS_ENTREE)
    df_magasins = pd.read_csv("data_sources/magasins.csv", sep='|')
    df_regles = pd.read_csv("data_sources/regles_commerciales.csv")
    df_conditions = pd.read_csv(FICHIER_CONDITIONS_METEO)
except FileNotFoundError as e:
    print(f"Erreur : Le fichier {e.filename} est manquant.")
    exit()

# 2. PRÉPARATION DES DONNÉES PRODUIT
print("Préparation des données produits...")


def assigner_vente_base(row):
    univers = row['univers_produit']
    return bareme_vente_base.get(univers, bareme_vente_base['default'])


df_produits['vente_base'] = df_produits.apply(assigner_vente_base, axis=1)
df_produits.dropna(subset=['type_condition'], inplace=True)
print("Données produits prêtes.")


# 3. NOUVELLES FONCTIONS MÉTÉO
def simuler_meteo_brute(date):
    """Simule uniquement les valeurs météo techniques."""
    jour_annee = date.timetuple().tm_yday
    # Température avec saisonnalité
    temp_base = 15 * -np.cos(2 * np.pi * jour_annee / 365) + 10
    temperature = temp_base + np.random.uniform(-3, 3)
    # Précipitations (en mm, ici simplifié en probabilité)
    pop = np.random.randint(0, 101) if np.random.rand() < 0.2 else 0
    # Humidité
    humidity = np.random.randint(40, 100)

    return {"temperature": temperature, "pop": pop, "humidity": humidity}


def detecter_evenement(meteo_brute, conditions):
    """Détecte l'événement en comparant la météo aux règles du fichier."""
    # On parcourt les conditions dans l'ordre du fichier
    for _, regle in conditions.iterrows():
        champ = regle['champ_meteo']
        if champ in meteo_brute:
            valeur_meteo = meteo_brute[champ]
            if regle['seuil_min'] <= valeur_meteo <= regle['seuil_max']:
                return regle['type_condition']  # On retourne le premier événement qui correspond
    return "tempéré"  # Valeur par défaut si aucune condition n'est remplie


# 4. BOUCLE PRINCIPALE DE GÉNÉRATION
print("Démarrage de la génération des données de ventes...")
liste_ventes = []
dates = pd.date_range(start=DATE_DEBUT, end=DATE_FIN)

for date in dates:
    # 1. Simuler la météo brute
    meteo_jour_brute = simuler_meteo_brute(date)
    # 2. Détecter l'événement en utilisant votre fichier
    evenement_du_jour = detecter_evenement(meteo_jour_brute, df_conditions)

    for _, magasin in df_magasins.iterrows():
        id_magasin = magasin['ville']

        for _, produit in df_produits.iterrows():
            id_produit_cat = produit['sous_cat']
            type_condition_produit = produit['type_condition']

            vente_base = produit['vente_base'] * np.random.uniform(0.9, 1.1)

            # 3. Chercher le multiplicateur pour le couple (type_condition_produit, evenement)
            regle = df_regles[
                (df_regles['type_condition'] == type_condition_produit) & (df_regles['evenement'] == evenement_du_jour)]

            multiplicateur = 1.0
            if not regle.empty:
                multiplicateur = regle.iloc[0]['multiplicateur']

            quantite_vendue = max(0, round(vente_base * multiplicateur))

            if quantite_vendue > 0:
                liste_ventes.append({
                    "Date": date.strftime('%Y-%m-%d'),
                    "Magasin_Ville": id_magasin,
                    "Sous_Categorie_Produit": id_produit_cat,
                    "Quantite_Vendue": quantite_vendue
                })

# 5. EXPORTATION
df_ventes = pd.DataFrame(liste_ventes)
df_ventes.to_csv(FICHIER_SORTIE, index=False, sep=';')

print(f"Terminé ! {len(df_ventes)} lignes de ventes ont été générées dans '{FICHIER_SORTIE}'.")