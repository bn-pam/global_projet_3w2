from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import undetected_chromedriver as uc
import time
import json
import os
import csv
import random

from .utils import dateheurefinscraping
from .config import csv_maglist, json_maglist, user_agent_list
import subprocess


user_agents = [] # Liste globale pour stocker les User-Agents

def load_user_agents(file_path=user_agent_list): # Charger les User-Agents depuis un fichier CSV
    """Charge les User-Agents depuis un fichier CSV et stocke la liste en mémoire."""
    global user_agents # Utiliser la liste globale
    try: # Essayer de charger les User-Agents
        with open(file_path, mode='r', encoding='utf-8') as file: # Ouvrir le fichier CSV
            reader = csv.reader(file) # Lire le fichier CSV
            next(reader, None)  # Ignorer l'en-tête s'il existe
            user_agents = [row[0] for row in reader if row]  # Filtrer les lignes vides
    except FileNotFoundError: # Gérer l'erreur fichier introuvable
        print(f"Erreur : Le fichier {file_path} est introuvable.") # Afficher un message d'erreur
    except Exception as e: # Gérer les autres erreurs
        print(f"Erreur lors du chargement des User-Agents : {e}") # Afficher l'erreur

def get_random_user_agent(): # Récupérer un User-Agent aléatoire
    """Retourne un User-Agent aléatoire depuis la liste chargée."""
    load_user_agents() # Charger les User-Agents si ce n'est pas déjà fait
    if not user_agents: # Si la liste est vide
        print("Aucun User-Agent chargé. Exécute `load_user_agents()` d'abord.") # Afficher un message d'erreur
        return None # Retourner None
    return random.choice(user_agents) # Retourner un User-Agent aléatoire

def configure_driver(): # Configurer le driver Selenium
    user_agent = get_random_user_agent() # Récupérer un User-Agent aléatoire
    options = uc.ChromeOptions() # Options du navigateur
    options.add_argument(f'user-agent={user_agent}') # Utiliser un user-agent aléatoire
    options.add_argument('--disable-gpu') # Désactiver le GPU
    options.add_argument('--no-sandbox') # Désactive le sandboxing, nécessaire pour exécuter Chrome dans certains environnements comme Docker.
    options.add_argument('--disable-dev-shm-usage') # # Empêche l'utilisation de la mémoire partagée, indispensable pour éviter des erreurs en mode headless sur Docker et certains environnements Linux.
    options.add_argument('--window-size=1920,1080') # Taille de la fenêtre
    options.add_argument('--start-maximized') # Démarrer en mode maximisé
    options.add_argument('--enable-profiling') # Activer le profilage
    #options.add_argument("--disable-blink-features=AutomationControlled")  # Désactiver les fonctionnalités de contrôle d'automatisation de Blink
    # options.add_argument('--disable-collect-profiler-timeline-data') # Désactiver la collecte de données de profilage
    # options.add_argument("--headless")  # Exécuter en mode sans tête (optionnel, à commenter si vous voulez voir le navigateur)
    # options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-extensions") # Désactive les extensions Chrome, peut améliorer les performances et la stabilité.
    # options.add_argument("--disable-infobars") # Désactive la barre d'info "Chrome est contrôlé par un logiciel de test automatisé".

    try:
        driver = uc.Chrome(options=options, use_subprocess=True, # Utiliser Chrome avec les options spécifiées
                           version_main=144) # Spécifier la version principale de Chrome pour éviter les problèmes de compatibilité
        print(f"Utilisation de l'user-agent: {user_agent}") # Afficher l'user-agent utilisé
        # attendre que le navigateur soit prêt
        print(f"Attendez... le navigateur se prépare")  # Afficher l'user-agent utilisé
        driver.implicitly_wait(12)  # Attendre jusqu'à 10 secondes pour que le navigateur soit prêt
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})") # Masquer Selenium
        #driver.get("https://www.whatismybrowser.com/") # Ouvrir le site pour vérifier l'user-agent
        time.sleep(5)  # Attendre pour voir ce qui s'affiche
        return driver
    except Exception as e: # Gérer les erreurs
        print(f"Erreur lors de l'initialisation du driver: {str(e)}") # Afficher l'erreur
        raise # Lever une exception pour arrêter le programme

def random_sleep(min_time=5, max_time=13): # Fonction pour simuler un comportement humain
    time.sleep(random.uniform(min_time, max_time)) # Attendre un temps aléatoire entre min_time et max_time

def mouse_move(driver, a, b):  # Fonction pour faire défiler la page vers le bas
    # Déplacer la souris aléatoirement
    action = ActionChains(driver)  # Créer une action
    action.move_by_offset(random.randint(a, b),
                          random.randint(a, b)).perform()  # Déplacer la souris entre 10 et 50 pixels à la fois pour x et y

def scroll_down(driver, a, b):  # Fonction pour faire défiler la page vers le bas
    driver.execute_script("window.scrollBy(0, arguments[0]);", random.randint(a, b)) # Faire défiler la page entre 10 et 30 pixels

def simulate_human_behavior(driver): # Simuler un comportement humain avec la souris et le défilement de page
    try:
        mouse_move(driver, 10, 30) # Déplacer la souris
        scroll_down(driver, 100, 300) # Faire défiler la page
    except: # Gérer les erreurs
        pass # Ne rien faire en cas d'erreur

def load_urls(filename=csv_maglist): # Charger les URLs depuis un fichier CSV
    store_urls = [] # Liste pour stocker les URLs du fichier CSV magasins.csv
    try: # Essayer de charger les URLs
        with open(filename, mode='r', encoding='utf-8') as file: # Ouvrir le fichier CSV
            reader = csv.reader(file) # Lire le fichier CSV
            next(reader)  # Ignorer l'en-tête
            for row in reader: # Parcourir les lignes du fichier
                store_urls.append(row[1])  # Deuxième colonne pour l'URL
        return store_urls # Retourner la liste des URLs
    except FileNotFoundError: # Gérer l'erreur fichier introuvable
        print(f"Le fichier {filename} n'a pas été trouvé.") # Afficher un message d'erreur
        return [] # Retourner une liste vide


def save_data(data, filename=json_maglist):
    """ Sauvegarde les données dans un fichier JSON en remplaçant les anciennes entrées """
    try:
        # Charger les données existantes
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)  # Charger les données existantes
        else:
            existing_data = []

        # Mettre à jour les données existantes
        for entry in data:
            # Vérifier si l'URL existe déjà dans les données existantes
            for existing_entry in existing_data:
                if existing_entry["url"] == entry["url"]:
                    # Remplacer l'entrée existante par la nouvelle
                    existing_entry.update(entry)
                    break
            else:
                # Si l'URL n'existe pas encore, ajouter la nouvelle entrée
                existing_data.append(entry)

        # Sauvegarder les données mises à jour dans le fichier JSON
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=4)

        print(f"✔ Données sauvegardées dans {filename}")  # Afficher un message de succès

    except Exception as e:  # Gérer les erreurs
        print(f"❌ Erreur lors de la sauvegarde des données : {str(e)}")


def load_existing_data(filename=json_maglist): # Charger les données déjà extraites pour éviter les doublons
    """ Charge les données déjà extraites pour éviter les doublons """
    if os.path.exists(filename): # Si le fichier existe
        try: # Essayer de charger les données
            with open(filename, 'r', encoding='utf-8') as f: # Ouvrir le fichier JSON
                json_data = json.load(f) # Charger les données JSON
            return json_data  # Retourner la liste des URLs
        except json.JSONDecodeError: # Gérer les erreurs de décodage JSON
            return [] # Retourner une liste vide
    return [] # Retourner une liste vide si le fichier n'existe pas


def scrape_page(driver, url): # Fonction pour extraire les adresses postales brutes des magasins LRM depuis chaque url de magasin
    """ Cette fonction extrait les adresses brutes des magasins LRM en parcourant la liste des urls (une pour chaque magasin) """
    try: # Essayer de scraper les adresses
        random_sleep(5, 10) # Pause aléatoire pour simuler un comportement humain, entre 3 et 7 secondes
        driver.get(url) # Ouvrir l'URL
        simulate_human_behavior(driver) # Simuler un comportement humain **************  ############## ajout
        wait = WebDriverWait(driver, 6) # Attendre jusqu'à 5 secondes

        address_element = wait.until( # Attendre jusqu'à ce que l'élément soit présent
            EC.presence_of_element_located( # vérifier la présence de l'élément
                (By.XPATH, "//*[@id='item-0-tab']/div/div[2]/div/address[contains(@class, 'm-store-address--detail')]")
            ) # XPath pour l'adresse
        )
        mag_name = address_element.text # Récupérer le texte de l'élément

        print(f"✔ Magasin trouvé : {mag_name}") # Afficher le nom du magasin
        random_sleep(10, 30)  # Pause aléatoire pour simuler un comportement humain, entre 10 et 30 secondes
        #kill_driver(driver)
        return {"nom": mag_name, "url": url} # Retourner le nom du magasin et l'URL

    except Exception as e: # Gérer les erreurs
        print(f"❌ Erreur lors du scraping de {url} : {str(e)}") # Afficher l'erreur
        #kill_driver(driver)
        return None # Retourner None en cas d'erreur

def scrape_url_page(): # Fonction principale pour extraire les adresses des magasins grâce à chaque URL
    urls = load_urls() # Charger les URLs depuis le fichier CSV
    if not urls: # Si aucune URL n'est trouvée
        print("❌ Aucune URL trouvée dans le fichier CSV") # Afficher un message d'erreur
        return # Sortir de la fonction

    # Charger les données déjà extraites
    existing_data = load_existing_data() # Charger les données depuis le fichier JSON (dont les url), et les URLs mal traitées
    count_data = len(existing_data) # Compter le nombre de données déjà extraites
    data_still_to_extract = count_data - len(urls) # Compter le nombre de données à extraire
    remaining_time = data_still_to_extract * (1,17) # Temps restant estimé en minutes (70 sec par URL)
    dh_fin = dateheurefinscraping(remaining_time)
    print(f"fin vers {dh_fin} ") # Afficher la date et l'heure de fin du scraping estimées
    print(f"⏳ Temps restant estimé : {remaining_time} minutes") # Afficher le temps restant estimé
    processed_urls = {entry["url"] for entry in existing_data if "url" in entry and entry.get("nom") != ""} # Filtrer les URLs déjà traitées avec un nom de magasin non vide

    # Filtrer les URLs déjà traitées
    urls_to_process = [url for url in urls if url not in processed_urls] # vérifier que les url du csv à traiter ne sont pas déjà dans les urls traitées

    if not urls_to_process: # Si aucune URL à traiter
        print("✔ Toutes les URLs ont déjà été traitées !") # Afficher un message de succès
        return # Sortir de la fonction

    print(f"🔍 Début du scraping pour {len(urls_to_process)} nouvelles URLs...") # Afficher le nombre d'URL à traiter
    driver = None # Initialiser le driver à None
    try: # Essayer de traiter les URLs
        for index, url in enumerate(urls_to_process, start=1): # Parcourir les URLs à traiter
            print(f"\n➡ Traitement de l'URL {index}/{len(urls_to_process)} : {url}") # Afficher l'URL en cours de traitement
            success = False  # Variable pour suivre le succès de la tentative de scraping

            ###### pause de 3 minutes toutes les 15 URLs pour éviter d'être suspecté par le site
            if index % 15 == 0:
                print(f"--- PAUSE CAFÉ : Attente de 3 minutes pour ne pas être suspect ---")
                time.sleep(180)  # Pause de 3 minutes

            for attempt in range(3): # 3 tentatives maximum
                print(f"Tentative {attempt + 1}/3...") # Afficher le numéro de tentative
                #############
                try :
                    driver = configure_driver()  # Configurer le driver Selenium avec un User-Agent aléatoire pour chaque tentative
                    random_sleep(4, 7)  # Attendre pour simuler un comportement humain
                    scraped_data = scrape_page(driver, url) # Appeler la fonction de scraping
                    simulate_human_behavior(driver)  # Simuler un comportement humain


                    if scraped_data: # Si les données sont extraites avec succès
                        existing_data.append(scraped_data) # Ajouter les données au fichier JSON
                        save_data(existing_data)  # Sauvegarde après chaque URL traitée dans le fichier JSON
                        kill_driver(driver)  # Fermer le navigateur quand la tentative est un succès
                        break  # Sortir de la boucle si la tentative est un succès
                    else:  # Si les données ne sont pas extraites
                        print(f"❌ Aucune donnée extraite pour {url}.") # Afficher un message d'erreur
                        kill_driver(driver)
                    random_sleep(3, 6)  # Pause avant de réessayer si une erreur s'est produite entre 3 et 6 secondes

                except Exception as e: # Gérer les erreurs
                    print(f"❌ Erreur lors du scraping de {url} : {str(e)}") # Afficher l'erreur
                    if attempt < 2:  # Si ce n'est pas la dernière tentative
                        print("🔄 Nouvelle tentative...") # Afficher un message de nouvelle tentative
                        random_sleep(3, 6)  # Pause avant de réessayer entre 3 et 6 secondes
                        kill_driver(driver)

                    else:  # Si c'est la dernière tentative
                        print("❌ Échec après 3 tentatives. Passer à l'URL suivante.") # Afficher un message d'échec
                        kill_driver(driver)

                finally:
                    if driver:
                        print("🧹 Nettoyage forcé des processus chromedriver (macOS/Linux)...")
                        kill_driver(driver)

            random_sleep(3, 6)  # Pause entre chaque requête entre 3 et 6 secondes

    finally: # Enfin
        kill_driver(driver)
        print(f"✔ Scraping terminé, total pages : {len(existing_data)} !") # Afficher un message de succès

def kill_driver(driver=None): # Tuer le driver Selenium, utiliser None par défaut
    """ Fonction pour tuer le driver Selenium """
    try :
        if driver:  # Si le driver est défini
            driver.quit()  # Fermer le navigateur
            print("🧹 Nettoyage forcé des processus chromedriver (macOS/Linux)...")
            subprocess.run(["pkill", "-f", "chromedriver"], capture_output=True, text=True)  # Fermer les processus chromedriver
        else:
            print("Aucun driver à fermer.")
            #print("🧹 Nettoyage forcé des processus chromedriver (macOS/Linux)...")
            #subprocess.run(["pkill", "-f", "chromedriver"], capture_output=True, text=True)
    except Exception as e:
        print(f"Erreur lors de la fermeture du driver : {str(e)}")  # Afficher l'erreur


if __name__ == "__main__":
    scrape_url_page() # Récupérer les adresses des magasins grâce à chaque URL