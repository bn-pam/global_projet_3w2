pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/\s                           # Prénoms (lettres et espaces) excluant Délimiteur / et espace
    (?P<sexe>[12])                                      # Sexe (1 ou 2)
    (?P<date_naissance> \d{8})                          # Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>\d{5})                             # Code postal naissance (5 chiffres)
    (?P<commune_naissance>[A-ZÉÈÀÇa-z- ',/]{1,125})     # Commune de naissance (peut contenir des virgules et des barres obliques)
    (?:\s{1,}(?P<pays_naissance>[A-ZÉÈÀÇa-z- ']+))?     # Pays de naissance, optionnel, après un espace ou une virgule
    """,
    re.VERBOSE
)


## LAST BEST :
pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/\s                                           # Prénoms (lettres et espaces) excluant Délimiteur / et espace
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>19\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))# Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>\d{5})                                             # Code postal naissance (5 chiffres)
    (?P<commune_naissance>[A-ZÉÈÀÇa-z- ',/]{1,125})                 # Commune de naissance (peut contenir des virgules et des barres obliques)
    (?:\s{1,}(?P<pays_naissance>[A-ZÉÈÀÇa-z- ']+))?                     # Pays de naissance, optionnel, après un espace ou une virgule
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    """,
    re.VERBOSE
)

## LAST BEST avec arrondissements donne communes et pays
donne pays dans commune si commune est null

résultats :

✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 59751
Nombre de lignes non prises en charge : 1034
nombre de lignes avec une valeur null : 47


pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/\s                                           # Prénoms (lettres et espaces) excluant Délimiteur / et espace
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>19\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))# Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>(\d{5}))                                             # Code postal naissance (5 chiffres)
    (?P<pays_naissance>(?=\s*99\d{3}\s)[A-ZÉÈÀÇa-z- ']+)?               # Pays de naissance, optionnel, après un espace ou une virgule
    (?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{5}]+))?                     # Commune de naissance (peut contenir des virgules et des barres obliques)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    """,
    re.VERBOSE
)


# TODO
#(?P<date_deces> \d{8}) ?                            # Date de décès (AAAAMMJJ)
#(?P < CP_deces > \d{5})                             # Code postal décès (5 chiffres)
#(?P < acte_deces >[A-Za-z0-9]{9})                   # Numéro d'acte de décès (9 caractères)
#(?P<pays_naissance>[A-Za-z- ']{1,30}\s *)           # Pays de naissance (30 caractères max)
#(?:\s{1,}(?P<pays_naissance>[A-ZÉÈÀÇa-z- ']+))?     # Pays de naissance (30 caractères max)
#(?:\s{1,}(?P<pays_naissance>[A-ZÉÈÀÇa-z- ']+))?     # Pays de naissance (capturé à partir du caractère 126
#\s*                                                 # Autoriser plusieurs espaces avant la date de décès
#(?P<date_deces> \d{8})                              # Date de décès (AAAAMMJJ) capturée comme deuxième date
#(?P<commune_naissance>[A-ZÉÈÀÇa-z- ',/]{1,125})     # Commune de naissance (peut contenir des virgules et des barres obliques)


## LAST RUNNING/TRYING :

pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/\s                                           # Prénoms (lettres et espaces) excluant Délimiteur / et espace
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>19\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))# Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>\d{5})                                             # Code postal naissance (5 chiffres)
    (?P<commune_naissance>(?<=\d{5})[A-ZÉÈÀÇa-z- ',/]+)?                           # Commune de naissance (peut contenir des virgules et des barres obliques), capturé seulement après 14 chiffres
    (?P<pays_naissance>(?=\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ']+))?                     # Pays de naissance, optionnel, capturé si le code postal commence par 99
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    """,
    re.VERBOSE
)


(?P<commune_naissance>[A-ZÉÈÀÇa-z- ',/\d{2}]+)?
(?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',]+?))(?=\s\d{8})
(?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+))?


## LAST EDIT 6/02/25 17h53 : 
    > fonctionne avec tout, communes, arrondissements, pays, et remplit uniquement pays si commune est null

pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/\s                                           # Prénoms (lettres et espaces) excluant Délimiteur / et espace
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>19\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))# Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>(\d{5}))                                             # Code postal naissance (5 chiffres)
    ((?P<pays_naissance>(?=\s*99\d{3}\s)[A-ZÉÈÀÇa-z- ']+)?)               # Pays de naissance, optionnel, après un espace ou une virgule
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})                     # Commune de naissance (peut contenir des virgules et des barres obliques)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    """,
    re.VERBOSE
)



## LAST EDIT 6/02/25 à 18h21 :\
    > fonctionne avec tout, communes, arrondissements, pays, et remplit uniquement pays si commune est null
    > avec code postal deces et acte deces

✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 59440
Nombre de lignes non prises en charge : 1345
nombre de lignes avec une valeur null : 51
(mon_env_deces) pamelabonneau@VLZ-MBA-PAMELA data_deces %

pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/                                           # Prénoms (lettres et espaces) excluant Délimiteur / et incluant espace et tirets
    \s*                                                                # Autoriser plusieurs espaces avant le sexe
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>19\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))# Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>(\d{5}))                                             # Code postal naissance (5 chiffres)
    ((?P<pays_naissance>(?=\s*99\d{3}\s)[A-ZÉÈÀÇa-z- ']+)?)               # Pays de naissance, optionnel, après un espace ou une virgule
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})     # Commune de naissance (peut contenir des virgules et des barres obliques), précédé de la date de naissance
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    (?P<CP_deces>(\d{5}))                                    # Code postal de décès (5 chiffres), précéde de la date de décès
    (?P<acte_deces>(\d{1,5}))                                  # Numéro d'acte de décès (1 à 5 chiffres), précédé du code postal de décès
    """,
    re.VERBOSE
)


### LAST EDIT 6/02/25 à 18h30 :
    > fonctionne avec tout, communes, arrondissements, pays, et remplit uniquement pays si commune est null
    > avec code postal deces et acte deces
    > avec des dates de naissance après les années 2000

✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60008
Nombre de lignes non prises en charge : 777
nombre de lignes avec une valeur null : 53

`````pattern = re.compile(
    r"""
    (?P<nom>[A-Z- ']+)\*                                                # Nom, excluant l'astérisque 
    (?P<prenoms>[A-Z- ']+)/                                           # Prénoms (lettres et espaces) excluant Délimiteur / et incluant espace et tirets
    \s*                                                                # Autoriser plusieurs espaces avant le sexe
    (?P<sexe>[12])                                                      # Sexe (1 ou 2)
    \s*                                                                 # Autoriser plusieurs espaces avant la date de naissance
    (?P<date_naissance>(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])) # Date de naissance (AAAAMMJJ)
    (?P<CP_naissance>(\d{5}))                                             # Code postal naissance (5 chiffres)
    ((?P<pays_naissance>(?=\s*99\d{3}\s)[A-ZÉÈÀÇa-z- ']+)?)               # Pays de naissance, optionnel, après un espace ou une virgule
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})     # Commune de naissance (peut contenir des virgules et des barres obliques), précédé de la date de naissance
    \s*                                                                 # Autoriser plusieurs espaces avant la date de décès
    (?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))    # Date de décès (AAAA-MM-JJ)
    (?P<CP_deces>(\d{5}))                                    # Code postal de décès (5 chiffres), précéde de la date de décès
    (?P<acte_deces>(\d{1,5}))                                  # Numéro d'acte de décès (1 à 5 chiffres), précédé du code postal de décès
    """,
    re.VERBOSE
)
`````

### Analyse des 777 lignes non prises en charge :
⚠️ Donner des exemples pour pouvoir tester la prochaine version

### PAYS ETRANGER
- Dans les derniers résultats non pris en charge, ils sont tous avec un code 99
- par exemple il y a des pays étrangers avec des slashs et des parenthèses
(OUNGOPONO*KATIZA/ 21956092199323BAMBARI CENTRAFRICAINE (REPUBLIQUE) 2024121377237853)

### COMMUNE ETRANGER
communes avec pays étranger :
`````(BARBOSA*MARIA DAS NEVES/ 21932102799139BOURO (SANTA MARIA) / AMARES PORTUGAL 2024112876561687)`````
regex actuelle : 
`````(?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})`````
regex proposée : 
`````(?P<commune_naissance>(?!\s*99\d{3}\s)([()A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})`````

- par exemple il y a des communes avec des virgules et des parenthèses
`````(HAKEM*MALIKA/ 21961000099352EL GOR, TLEMCEN ALGERIE 20241224751181692)`````

### COMMUNE FRANCE
- par exemple il y a des villes FR avec des parenthèses --> les villes FR (qui ne commencent pas par 99) ont toujours des communes et jamais de pays
`````(GUYOT*JACQUES PHILIPPE AUGUSTE/ 11939051258062CHATEAU-CHINON (VILLE) 2024122671014355)`````
- peut-être que l'ordre de priorité est d'abord la commune, puis le pays

### DATE DE NAISSANCE
- il y a des dates de naissance avec des années mais des mois et jours à 00 :
`````(JILALI*RADIA/ 21935000099350IRHZRANE SEFROU MAROC 2024112651108718)`````

- Date de naissance (AAAAMMJJ) excluant les dates avec mois et jour à 00
modèle de regex posant problème : `````(?P<date_naissance>(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])) `````

> Date de naissance (AAAAMMJJ) acceptant les dates avec mois et jour à 00
proposition de regex : `````(?P<date_naissance>(19|20)\d{2}(0[1-9]|[01][0-2])(0[0-9]|[12][0-9]|3[01])) `````

### DATE DE DECES
- il y a des dates de décès avec des années commençant par 19
````BONNEL*ANDREE GHISLAINE MARIE/ 21949071342186RIVE-DE-GIER 19991230991314432````

- Date de décès (AAAA-MM-JJ) excluant les dates avec année commençant par 19 : 
````(?P<date_deces>20\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))````

> Proposition de date de décès (AAAA-MM-JJ) acceptant les dates avec année commençant par 19 :
````(?P<date_deces>(19|20)\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))````

- il y a également des dates de décès avec mois et jour inconnus (mois 00 jour 00): 
````GRONDIN*FRED/ 11973012697422LE TAMPON 2024000097422358````
- regex actuelle : 
````(?P<date_deces>(19|20)\d{2}?(0[1-9]|1[0-2])?(0[1-9]|[12][0-9]|3[01]))````

> proposition de regex : 
````(?P<date_deces>(19|20)\d{2}?(0[0-9]|1[0-2])(0[0-9]|[0-2][0-9]|3[01]))````

### -----> LAST EDIT 7/02/25 à 10h40 :
- Date de naissance (AAAAMMJJ) acceptant les dates avec mois et jour à 00 OK:
✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60307
Nombre de lignes non prises en charge : 478
nombre de lignes avec une valeur null : 53
pourcentage non pris en charge: 0.79%


### -----> LAST EDIT 7/02/25 à 11h30 :
- Accepte les communes avec parenthèses
✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60392
Nombre de lignes non prises en charge : 393
nombre de lignes avec une valeur null : 53
pourcentage non pris en charge: 0.65%

### -----> LAST EDIT 7/02/25 à 11h36 :
- accepte les années de décès commencant par 19 :
✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60397
Nombre de lignes non prises en charge : 388
nombre de lignes avec une valeur null : 53
pourcentage non pris en charge: 0.64%

### -----> LAST EDIT 7/02/25 à 11h48 :
- Accepte les dates de décès avec mois et jour inconnus (mois 00 jour 00)

### -----> LAST EDIT 7/02/25 à 13h20 : 
accepte les entrées sans prénom :
> proposition de regex : 
````((?P<prenoms>[A-Z- ']+)?)/````

✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60414
Nombre de lignes non prises en charge : 371
nombre de lignes avec une valeur null : 53
pourcentage non pris en charge: 0.61%

### -----> LAST EDIT 7/02/25 à 13h25 : 
accepte les entrées aec des points dans la ville de naissance :
> proposition de regex : 
````(?P<commune_naissance>(?!\s*99\d{3}\s)([()A-ZÉÈÀÇa-z- ',./\d{2}]+?))(?=\s\d{8})````
✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60424
Nombre de lignes non prises en charge : 361
nombre de lignes avec une valeur null : 53
pourcentage non pris en charge: 0.59%

### -----> LAST EDIT 7/02/25 à 13h25 : 
accepte les entrées aec des parenthèses dans le pays de naissance :
> proposition de regex : 
```((?P<pays_naissance>(?=\s*99\d{3}\s)[()A-ZÉÈÀÇa-z- ']+)?)```


accepte les codes postaux de deces avec une lettre suivi directement de 4 chiffres:
> proposition de regex : 
```(?P<CP_deces>\d{5}|[A-Z]{1}\d{4})```

### -----> LAST EDIT 7/02/25 à 14h50 : 
> proposition de regex avec lookahead sur la date de décès : 
> ```(?P<CP_deces>(?<=((19|20)\d{2})(0[0-9]|1[0-2])(0[0-9]|[12][0-9]|3[01]))(([A-Z\d]){5}))```

✅ Téléchargé : downloaded_files/deces-2024-m12.json
Nombre de lignes dans le fichier source downloaded_files/deces-2024-m12.txt : 60785
Nombre de lignes traitées : 60722
Nombre de lignes non prises en charge : 63
nombre de lignes avec une valeur null : 55
pourcentage non pris en charge: 0.10%

### -----> LAST EDIT 7/02/25 à  15H00:
accepte les CP avec des lettres dans le cp naissance :
> ancien regex :
> ```(?P<CP_naissance>(\d{5}))```
> proposition de regex : 
```(?P<CP_naissance>(([A-Z\d]){5}))```

> faire précéder la commune naissance par le code postal naissance :
> - ancien regex (précédé de 8 chiffres) :
```(?P<commune_naissance>(?!\s*99\d{3}\s)([A-ZÉÈÀÇa-z- ',/\d{2}]+?))(?=\s\d{8})```
> - proposition de regex :
```(?P<commune_naissance>(?!\s*99\d{3}\s)([()A-ZÉÈÀÇa-z- ',./\d{2}]+?)(?=([A-Z\d]){5}))```

> accepter les dates commençant par 18 :
> - ancienne regex : 
```(?P<date_naissance>((19|20)\d{2})(0[0-9]|1[0-2])(0[0-9]|[12][0-9]|3[01]))```
> - proposition de regex : 
```(?P<date_naissance>((18|19|20)\d{2})(0[0-9]|1[0-2])(0[0-9]|[12][0-9]|3[01]))```

remplacer CONGO par RDC CONGO 
```
    if cp_naissance == "99312" :  # Cas particulier pour le code 99312
    match_congo = re.compile(r"""
    (?P<commune_naissance>(?!\s*99\d{3}\s)([()A-ZÉÈÀÇa-z- ',.°"/\d{2}]+?)(?=\W*CONGO\W*))
    """,re.VERBOSE).match(commune_naissance)  # Chercher le mot CONGO dans la commune
    pays_naissance = "RDC CONGO"  # Le pays est la RDC CONGO
    commune_naissance = match_congo.group('commune_naissance')  # Extraire la commune sans le mot CONGO
   ```
 
donner une longueur max pour les communes de naissance
```
    ((?P<commune_naissance>([() A-ZÉÈÀÇa-z-',.)\/\d{1,2}])){30})+?(?=([A-Z\d]){5}))
```

## NOTES MEMO REGEX : 
> - positive lookbehind : 
> - format : ```(?<=)```
> - exemple : ```(?<=\d{5})([A-ZÉÈÀÇa-z- ',/\d{2}]+?)```
dans l'exemple on capture ce qui suit les 5 chiffres
(capture ce qui est spécifié après le lookbehind)

> - positive lookahead : ```(?=)```
> - exemple : ```([A-ZÉÈÀÇa-z- ',/\d{2}]+?)(?=\d{5})```
> - dans l'exemple on capture ce qui précède les 8 chiffres
(capture ce qui est spécifié avant le lookahead)
> 
> 

### -----> LAST EDIT 12/02/25 à 18H00:
retire les espace en fin de ville française :
```````` 
else : # autre cas : Si le CP ne commence pas par 99
 if not cp_naissance.startswith("99" or "97"):  # Si le CP ne commence par 99
    pays_naissance = "FRANCE" # Par défaut, le pays est la France (pour tous les CP ne commençant pas par 99)
    commune_naissance = commune_naissance.strip()  # Retirer les espaces en début et fin de la commune française
````````

considère les DOM TOM comme pays france
````````
if cp_naissance.startswith("99" or "97"):  # Si le CP commence par 97
    pays_naissance = "FRANCE"  # Le pays est la France
````````
garde un espace pour les villes étrangères
``````commune_naissance = " ".join(commune_split[:-1]) ``````