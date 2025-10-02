import datetime

def dateheurefinscraping(minutes): # Fonction pour afficher la date et l'heure de fin du scraping
    dateheure = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Récupérer la date et l'heure actuelles
    # Afficher la date et l'heure de fin du scraping
    datefinscraping = (datetime.datetime.now() + datetime.timedelta(minutes=14)).strftime(
        '%Y-%m-%d %H:%M:%S')  # Temps estimé à 14 minutes environ
    print(f"🕒 Il est {dateheure}. Fin du scraping estimée vers : {datefinscraping}")  # Afficher la date et l'heure