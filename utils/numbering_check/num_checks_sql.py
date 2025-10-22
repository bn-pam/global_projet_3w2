def numeroter_evolution_contenu(nom_fichier_entree, nom_fichier_sortie):
    """
    Lit un fichier d'entrée, trouve les lignes contenant "name: Evolution",
    numérote chaque occurrence et écrit le résultat dans un fichier de sortie.

    Args:
        nom_fichier_entree (str): Le chemin vers le fichier à lire.
        nom_fichier_sortie (str): Le chemin vers le fichier où écrire le résultat.
    """
    try:
        with open(nom_fichier_entree, 'r', encoding='utf-8') as f_entree, \
             open(nom_fichier_sortie, 'w', encoding='utf-8') as f_sortie:

            compteur = 1  # Initialise le compteur

            for ligne in f_entree:
                # La nouvelle condition : vérifier si la chaîne est DANS la ligne
                if "name: " in ligne:
                    # Remplacer l'ancienne chaîne par la nouvelle, numérotée
                    nouvelle_ligne = ligne.replace("name: ", f"name: {compteur} - ")
                    f_sortie.write(nouvelle_ligne)
                    compteur += 1  # Incrémente le compteur
                else:
                    # Si la chaîne n'est pas trouvée, on recopie la ligne telle quelle
                    f_sortie.write(ligne)

        print(f"Le fichier '{nom_fichier_sortie}' a été créé avec succès !")

    except FileNotFoundError:
        print(f"Erreur : Le fichier '{nom_fichier_entree}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur est survenue : {e}")

# --- UTILISATION DU SCRIPT ---
# 1. Remplacez "votre_fichier.txt" par le nom de votre fichier d'origine.
# 2. Remplacez "fichier_modifie.txt" par le nom que vous voulez donner au nouveau fichier.
numeroter_evolution_contenu("dedup.yaml", "dedup_num.yaml")