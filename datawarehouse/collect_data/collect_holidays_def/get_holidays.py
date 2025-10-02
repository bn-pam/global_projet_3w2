# ce programe pour trouver dans une plage de dates les jours fériés

from datetime import date
import pandas as pd
import holidays

# ce programme pour trouver dans une plage de dates les jours fériés et les week-ends en France
# et les exporter vers un fichier CSV
# on spécifie la zone de vacances ou France quand c'est national


def get_oneday_holidays(date):
    # cette fonction renvoie le nom du jour férié pour une date donnée
    france_holidays = holidays.country_holidays('France')  # Créer un objet holidays pour la France
    oneday_holiday = france_holidays.get(date)
    print(oneday_holiday)

def list_dates(start_date, end_date):
    # cette fonction permet de lister toutes les dates entre start_date et end_date
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    return pd.date_range(start, end).tolist()

def get_holidays(start_date, end_date):
    # cette fonction pour trouver les jours fériés dans une plage de dates
    france_holidays = holidays.country_holidays('France')  # Créer un objet holidays pour la France
    dates = list_dates(start_date, end_date) # lister toutes les dates entre start_date et end_date
    holidays_in_list = [] # créer une liste vide pour stocker les jours fériés
    for d in dates: # pour chaque date dans la liste de dates
        if d in france_holidays: #si la date est dans les jours fériés
            holidays_in_list.append((d, france_holidays[d])) # l'ajouter à la liste des jours fériés
    print(holidays_in_list) # une fois la liste remplie, l'afficher


def get_weekend_oneday(date):
    # cette fonction pour trouver si une date donnée est un week-end (samedi ou dimanche)
    d = pd.to_datetime(date) # convertir la date donnée en datetime
    if d.weekday() == 5 or d.weekday() == 6:  # 5 = samedi, 6 = dimanche
        return True
    return False

def get_weekend_days_from_list(start_date, end_date):
    # cette fonction pour trouver les week-ends (samedi ou dimanche) dans une plage de dates
    list_dates(start_date, end_date)
    france_weekends = []  # créer une liste vide pour stocker les week-ends
    for d in list_dates(start_date, end_date): # pour chaque date de la liste de dates
        if get_weekend_oneday(d):
            france_weekends.append(d) # ajouter la date à la liste des week-ends

def get_weekend_dayname(date):
    # cette fonction pour trouver si une date donnée est un week-end (samedi ou dimanche)
    d = pd.to_datetime(date) # convertir la date donnée en datetime
    if d.weekday() == 5 :
        return 'samedi'
    if d.weekday() == 6:  # 5 = samedi, 6 = dimanche
        return 'dimanche'

def get_weekend_day_and_names_from_list(start_date, end_date):
    # cette fonction pour trouver les week-ends (samedi ou dimanche) dans une plage de dates
    list_dates(start_date, end_date)
    france_weekends = []  # créer une liste vide pour stocker les week-ends
    for d in list_dates(start_date, end_date): # pour chaque date de la liste de dates

        if get_weekend_dayname(d)== 'samedi' or get_weekend_dayname(d) == 'dimanche':
            row = [d, get_weekend_dayname(d), "France"]  # créer une liste vide pour stocker la date et le nom du jour et la zone (toute la france)
            france_weekends.append(row) # ajouter la date à la liste des week-ends

    print(france_weekends)  # une fois la liste remplie, l'afficher
    return france_weekends


def export_to_csv(list, filename='liste.csv'):
    # cette fonction pour exporter la liste des jours fériés vers un fichier CSV
    header = ['date', 'jour', 'zone']  # définir les en-têtes du fichier CSV
    pd.DataFrame(list, columns=header).to_csv(filename, index=False)  # exporter le DataFrame vers un fichier CSV sans index