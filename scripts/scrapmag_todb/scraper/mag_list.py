import csv, os
import datetime
from .mag_url_scrap import random_sleep, scroll_down, kill_driver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from .config import url_maglist, csv_maglist
from .utils import dateheurefinscraping

#fonction améliorée en fermant dans un cas ou un autre la popup
def close_popup(driver):  # Fermer la popup (cookies ou magasin)
    popups_xpaths = [
        '//*[@id="js-modal-avec_ou_sans_cookies-999"]/div/div[1]/button/span',  # Popup cookies
        '//*[@id="js-layer-choisir_mon_magasin-999"]/div/div[1]/button/span'  # Popup magasin
    ]
    for xpath in popups_xpaths: # Parcourir les XPaths des popups
        try:
            wait = WebDriverWait(driver, 5)  # Attente max de 5 secondes par popup
            popup_close_button = wait.until(EC.element_to_be_clickable((By.XPATH, xpath))) # Attendre que le bouton de fermeture soit cliquable

            # Essayer un clic normal
            try:
                popup_close_button.click()  # Clic sur le bouton de fermeture
            except Exception:
                # Si le clic échoue, utiliser JavaScript pour forcer le clic
                driver.execute_script("arguments[0].click();", popup_close_button)

            print(f"✅ Popup fermée : {xpath}") # Afficher le XPath de la popup fermée
            return  # Sortir dès qu'une popup est fermée
        except Exception: # Gérer les erreurs
            pass  # Continuer si la popup n'est pas trouvée
    print("⚠️ Aucune popup détectée ou fermeture impossible.")


def get_url_list(driver, url=url_maglist): # Fonction pour récupérer la liste des magasins
    # Télécharger le fichier XML depuis l'URL
    try:
        random_sleep(4, 13)  # Pause aléatoire pour simuler un comportement humain, entre 10 et 30 secondes
        driver.set_window_size(1920, 1080)  # Définit une résolution large pour éviter les problèmes de responsive design
        driver.get(url)  # Ouvrir l'URL
        wait = WebDriverWait(driver, 30)  # Attendre jusqu'à 30 secondes

        elements = wait.until(  # Attendre jusqu'à ce que l'élément soit présent
            EC.presence_of_all_elements_located(  # vérifier la présence de l'élément
                (By.XPATH, '//*[@id="component-sitemap"]/ul/li/a')
            )  # XPath pour l'adresse
        )
        data = [] # Initialiser la liste des données
        for element in elements : # Parcourir les éléments
            nom_mag = element.text  # Récupérer le texte de l'élément
            url_mag = element.get_attribute('href')  # Récupérer l'URL du magasin
            data.append({ # Ajouter les données à la liste
                'nom': nom_mag, # Nom du magasin
                'url': url_mag # URL du magasin
            })

            #### debug ####
            dateheure = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Récupérer la date et l'heure actuelles
            # Afficher la date et l'heure de fin du scraping
            print(f"✔ magasin trouvé : {nom_mag}, dateheure : {dateheure}")  # Afficher le nom du magasin
            #### debug ####

            random_sleep(3, 8)  # Pause aléatoire pour simuler un comportement humain, entre 3 et 8 secondes
            #mouse_move(driver, 10, 30)  # Déplacer la souris
            scroll_down(driver, 38, 43)  # Faire défiler la page (38 à 43 pixels, ce qui correspond à une ligne de haut)
            #close_popup(driver)  # Fermer la popup si elle existe
        return data # Retourner les données

    except Exception as e:  # Gérer les erreurs
        print(f"❌ Erreur lors du scraping de {url} : {str(e)}")  # Afficher l'erreur
        return None # Retourner None en cas d'erreur

def write_csv_file(data, filename=csv_maglist): # Écrire les données dans un fichier CSV
    try :
        with open(filename, mode='w', newline='', encoding='utf-8') as file: # Ouvrir le fichier en écriture
            writer = csv.DictWriter(file, fieldnames=['nom', 'url']) # Créer un écrivain CSV
            writer.writeheader() # Écrire l'en-tête
            writer.writerows(data) # Écrire les données
    except Exception as e:
        print(f"❌ Erreur {e} lors de l'écriture du fichier CSV '{filename}'.") # Gérer les erreurs d'écriture

    print(f"✅ CSV '{filename}' créé avec succès.") # Afficher un message de succès
    return filename  # Retourner le path du fichier CSV créé


def count_csv_rows(file_path=csv_maglist): # Compter le nombre de lignes dans un fichier CSV
    try:
        with open(file_path, mode='r', encoding='utf-8') as file: # Ouvrir le fichier en lecture
            reader = csv.reader(file) # Créer un lecteur CSV
            row_count = sum(1 for row in reader) - 1  # créer un compteur de lignes, -1 pour exclure l'en-tête
        print(f"📊 Nombre de lignes (hors header) dans {file_path} : {row_count}") # Afficher le nombre de lignes
        return row_count # Retourner le nombre de lignes
    except Exception as e: # Gérer les erreurs
        print(f"❌ Erreur lors du comptage des lignes : {e}") # Afficher l'erreur
        return 0 # Retourner 0 en cas d'erreur

def scrape_mag_list(driver, url=url_maglist): # Fonction pour récupérer la liste complète des magasins dans un csv
    dateheurefinscraping(14) # Afficher la date et l'heure de fin du scraping estimés
    data = get_url_list(driver, url=url_maglist) # Récupérer la liste des magasins
    if not data:  # Vérifier si les données sont vides
        print("❌ Aucune donnée récupérée. Le scraping a échoué.")  # Afficher un message d'erreur
        return None  # Retourner None si aucune donnée n'a été récupérée
    print(f"✅ {len(data)} magasins trouvés.")  # Afficher le nombre de magasins trouvés

    #### debug ####
    current_working_directory = os.getcwd()

    # Afficher le répertoire de travail
    print(f"Le répertoire de travail actuel est : {current_working_directory}")
    #### debug ####

    path_csv_maglist = write_csv_file(data, filename=csv_maglist) # Écrire les données dans un fichier CSV
    count_csv_rows(file_path=csv_maglist) # Compter le nombre de lignes dans le fichier CSV
    kill_driver(driver) # s'assurer que le driver Selenium est fermé
    return path_csv_maglist  # Retourner le chemin du fichier CSV créé