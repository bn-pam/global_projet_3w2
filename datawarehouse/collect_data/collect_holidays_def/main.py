from get_holidays import (get_holidays, get_weekend_days_from_list, get_weekend_day_and_names_from_list,
                          get_oneday_holidays, get_weekend_oneday, get_weekend_dayname, export_to_csv)

if __name__ == "__main__":
    #get_oneday_holidays('2023-01-01')
    #get_holidays(date(2024, 1, 1), date(2024, 12, 31))

    # on peut générer une liste de jours fériés pour une plage de dates et l'exporter ensuite vers un fichier CSV
    france_weekends=get_weekend_day_and_names_from_list('2025-01-01', '2025-12-31')
    export_to_csv(france_weekends, 'weekends_2025.csv')

    # ou bien on peut faire les deux en une seule ligne
    #export_to_csv(get_weekend_days_from_list('2021-06-01', '2021-07-01'))