import pandas as pd
import numpy as np
import datetime
import time
import io

# --- PARAMÈTRES ---
DATE_DEBUT = "2024-09-01"
DATE_FIN = "2025-09-30"
FICHIER_PRODUITS_ENTREE = "data_sources/cat_produits.csv"
FICHIER_REGLES = "data_sources/regles_commerciales.csv"
FICHIER_CONDITIONS_METEO = "data_sources/conditions_meteo.csv"
FICHIER_MAGASINS = "data_sources/magasins.csv"
FICHIER_SORTIE = "data_sources/ventes_simulees.csv"

# --- 1. DONNÉES PRODUITS (Ton référentiel complet de 308 produits) ---
# J'ai nettoyé et formaté tes données pour qu'elles soient lues comme un CSV interne
raw_data_produits = """ID_PRODUIT\tSOUSCATEGORIE\tID_CATEGORIE\tCATEGORIE\tID_UNIVERS\tUNIVERS\tTYPECONDITION
1\tChaudière\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
2\tChauffage Central\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
3\tChauffage D'appoint\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
4\tChauffage Électrique\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
5\tChauffe-eau Et Ballon D'eau Chaude\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
6\tRadiateur\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
7\tSèche-serviettes\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
8\tThermostat\t1\tChauffage\t1\tChauffage Et Ventilation\tFROID
9\tAccessoires Poêle Et Cheminée\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
10\tAllumage Du Foyer\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
11\tBois De Chauffage\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
12\tFumisterie\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
13\tGranulés De Bois\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
14\tPompe À Chaleur Air-air\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
15\tPompe À Chaleur Air-eau\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
16\tPoêle Et Cheminée\t2\tChauffage Bois Et Énergie Renouvelable\t1\tChauffage Et Ventilation\tFROID
17\tAérateur, Extracteur D'air\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tHUMIDE
18\tClimatisation\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tCHAUD
19\tDéshumidificateur, Purificateur Et Humidificateur D'air\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tHUMIDE
20\tGaine Vmc\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tHUMIDE
21\tVentilateur\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tCHAUD
22\tVmc Et Extracteur D'air\t3\tVentiler Et Rafraichir\t1\tChauffage Et Ventilation\tHUMIDE
23\tGros Électroménager\t4\tElectroménager\t2\tCuisine\tNEUTRE
24\tPetit Électroménager\t4\tElectroménager\t2\tCuisine\tNEUTRE
25\tPièces Détachées Électroménager\t4\tElectroménager\t2\tCuisine\tNEUTRE
26\tAccessoires De Cuisine\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
27\tCarrelage Cuisine\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
28\tLuminaire Cuisine\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
29\tPeinture Cuisine\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
30\tPoubelle De Cuisine\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
31\tTabouret De Bar\t5\tJ'équipe Et Accessoirise Ma Cuisine\t2\tCuisine\tNEUTRE
32\tCrédence Cuisine Et Fond De Hotte\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
33\tEnsemble Robinets Et Éviers De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
34\tEvier De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
35\tMeuble De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
36\tNos Modèles De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
37\tPack De Cuisine Complète\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
38\tPlan De Travail De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
39\tRobinet De Cuisine\t6\tJe Crée Ou Rénove Ma Cuisine\t2\tCuisine\tNEUTRE
40\tColle (fixation, Néoprène, Bois...)\t7\tColle, Adhésif Et Mastic\t3\tDroguerie\tNEUTRE
41\tPâte À Fixer, Pâte À Modeler\t7\tColle, Adhésif Et Mastic\t3\tDroguerie\tNEUTRE
42\tPâte, Résine Et Mastic De Réparation\t7\tColle, Adhésif Et Mastic\t3\tDroguerie\tNEUTRE
43\tRuban Adhésif\t7\tColle, Adhésif Et Mastic\t3\tDroguerie\tNEUTRE
44\tSilicone Et Mastic D'étanchéité\t7\tColle, Adhésif Et Mastic\t3\tDroguerie\tNEUTRE
45\tInsecticide\t8\tInsecticide\t3\tDroguerie\tHUMIDITÉ
46\tAccessoires De Ménage\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
47\tEntretien Et Restauration Du Bois\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
48\tEntretien Textile Et Moquette\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
49\tFaire Ses Produits Ménagers\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
50\tGraisse, Lubrifiant, Dégrippant\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
51\tNettoyer La Cuisine\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
52\tNettoyer La Salle De Bains Et Les Wc\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
53\tNettoyer Le Sol\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
54\tNettoyer Les Extérieurs\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
55\tNettoyer Les Surfaces Spécifiques\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
56\tNettoyer Les Vitres Et Les Miroirs\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
57\tNettoyer Un Chantier\t9\tNettoyage Et Entretien\t3\tDroguerie\tNEUTRE
58\tLinge De Lit Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
59\tLiterie Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
60\tLuminaire Chambre Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
61\tMeuble Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
62\tTapis Chambre Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
63\tToute La Décoration Enfant\t10\tDécoration Chambre Enfant\t4\tDécoration\tNEUTRE
64\tAdhésif Décoratif\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
65\tAffiche Et Poster\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
66\tCadre Photo\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
67\tDalle, Rosace Et Moulure\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
68\tMiroir\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
69\tPapier Peint Panoramique\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
70\tPapier Peint, Frise Et Fibre De Verre\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
71\tToute La Décoration Murale\t11\tDécoration Murale\t4\tDécoration\tNEUTRE
72\tRideau, Voilage Et Vitrage\t12\tHabiller Sa Fenêtre\t4\tDécoration\tNEUTRE
73\tStore, Panneau Japonais Et Store Californien\t12\tHabiller Sa Fenêtre\t4\tDécoration\tNEUTRE
74\tTringle À Rideaux, Barre, Rail Et Câble\t12\tHabiller Sa Fenêtre\t4\tDécoration\tNEUTRE
75\tCoussin, Plaid Et Pouf\t13\tLinge De Maison\t4\tDécoration\tPIC DE FROID
76\tLinge De Bain\t13\tLinge De Maison\t4\tDécoration\tNEUTRE
77\tLinge De Lit\t13\tLinge De Maison\t4\tDécoration\tNEUTRE
78\tLiterie\t13\tLinge De Maison\t4\tDécoration\tPIC DE FROID
79\tTapis\t13\tLinge De Maison\t4\tDécoration\tPIC DE FROID
80\tObjet Déco À Poser\t14\tObjet Décoratif\t4\tDécoration\tNEUTRE
81\tObjet Décoratif Mural\t14\tObjet Décoratif\t4\tDécoration\tNEUTRE
82\tPlante Artificielle\t14\tObjet Décoratif\t4\tDécoration\tNEUTRE
83\tTous Les Objets Décoratifs\t14\tObjet Décoratif\t4\tDécoration\tNEUTRE
84\tVase\t14\tObjet Décoratif\t4\tDécoration\tNEUTRE
85\tEquipement Tv\t15\tElectricité Au Quotidien\t5\tElectricité Et Domotique\tTEMPÉRÉ
86\tLampe Torche, Pile Et Accessoire Luminaire\t15\tElectricité Au Quotidien\t5\tElectricité Et Domotique\tTEMPÉRÉ
87\tRallonge, Multiprise, Enrouleur\t15\tElectricité Au Quotidien\t5\tElectricité Et Domotique\tTEMPÉRÉ
88\tRéseau Informatique Et Téléphonie\t15\tElectricité Au Quotidien\t5\tElectricité Et Domotique\tTEMPÉRÉ
89\tFil, Câble Et Gaine Électrique\t16\tInstallation Électrique\t5\tElectricité Et Domotique\tTEMPÉRÉ
90\tInterrupteur Et Prise\t16\tInstallation Électrique\t5\tElectricité Et Domotique\tTEMPÉRÉ
91\tPanneau Solaire\t16\tInstallation Électrique\t5\tElectricité Et Domotique\tTEMPÉRÉ
92\tRecharge Voiture Électrique\t16\tInstallation Électrique\t5\tElectricité Et Domotique\tTEMPÉRÉ
93\tTableau Électrique Et Disjoncteur\t16\tInstallation Électrique\t5\tElectricité Et Domotique\tTEMPÉRÉ
94\tAlarme, Télésurveillance\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
95\tCaméra De Surveillance\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
96\tDétecteur De Fumée, De Monoxyde De Carbone Et De Gaz\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
97\tInterphone Et Visiophone\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
98\tMaison Connectée Et Domotique\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
99\tMotorisation De Garage, Portail Et Volet\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
100\tSonnette Et Carillon\t17\tSécurité De La Maison\t5\tElectricité Et Domotique\tTEMPÉRÉ
101\tAmpoule\t18\tAmpoule Et Led\t6\tLuminaire\tNEUTRE
102\tAmpoule Basse Consommation\t18\tAmpoule Et Led\t6\tLuminaire\tNEUTRE
103\tAmpoule Filament Décorative\t18\tAmpoule Et Led\t6\tLuminaire\tNEUTRE
104\tAmpoule Led\t18\tAmpoule Et Led\t6\tLuminaire\tNEUTRE
105\tEclairage Connecté\t19\tEclairage Connecté Et Professionnel\t6\tLuminaire\tNEUTRE
106\tLuminaire Professionnel\t19\tEclairage Connecté Et Professionnel\t6\tLuminaire\tNEUTRE
107\tApplique Extérieure\t20\tEclairage Extérieur\t6\tLuminaire\tNEUTRE
108\tBorne Et Potelet Extérieur\t20\tEclairage Extérieur\t6\tLuminaire\tNEUTRE
109\tTout L'éclairage Extérieur\t20\tEclairage Extérieur\t6\tLuminaire\tNEUTRE
110\tÉclairage Solaire\t20\tEclairage Extérieur\t6\tLuminaire\tNEUTRE
111\tAbat-jour\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
112\tApplique Murale\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
113\tLampe\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
114\tLuminaire Diy\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
115\tLustre\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
116\tPlafonnier\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
117\tSpot Encastrable\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
118\tSpot Sur Rail Et Câble\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
119\tSuspension\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
120\tVentilateur De Plafond\t21\tLuminaire Intérieur\t6\tLuminaire\tNEUTRE
121\tLuminaire Bois\t22\tLuminaire Par Matière\t6\tLuminaire\tNEUTRE
122\tLuminaire Métal\t22\tLuminaire Par Matière\t6\tLuminaire\tNEUTRE
123\tLuminaire Rotin Et Osier\t22\tLuminaire Par Matière\t6\tLuminaire\tNEUTRE
124\tLuminaire Verre\t22\tLuminaire Par Matière\t6\tLuminaire\tNEUTRE
125\tTous Les Luminaires Par Matière\t22\tLuminaire Par Matière\t6\tLuminaire\tNEUTRE
126\tEclairage Garage, Cave Et Grenier\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
127\tLuminaire Chambre Adulte\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
128\tLuminaire Chambre Enfant\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
129\tLuminaire Cuisine\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
130\tLuminaire De Salle De Bains\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
131\tLuminaire Salon\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
132\tTous Les Luminaires Par Pièce\t23\tLuminaire Par Pièce\t6\tLuminaire\tNEUTRE
133\tAllumage Du Foyer\t24\tBois De Chauffage Et Granulés\t7\tMatériau De Construction\tPIC DE FROID
134\tBois De Chauffage\t24\tBois De Chauffage Et Granulés\t7\tMatériau De Construction\tPIC DE FROID
135\tGranulés De Bois\t24\tBois De Chauffage Et Granulés\t7\tMatériau De Construction\tPIC DE FROID
136\tEvacuation Et Traitement Des Eaux\t25\tEvacuation Et Traitement Des Eaux\t7\tMatériau De Construction\tTEMPÉRÉ
137\tRécupérateur D'eau De Pluie\t25\tEvacuation Et Traitement Des Eaux\t7\tMatériau De Construction\tTEMPÉRÉ
138\tBois De Construction\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
139\tBéton, Ciment, Mortier Et Poudre\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
140\tPanneau, Planche Et Matériaux Bois\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
141\tParpaing, Brique Et Éléments De Construction\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
142\tSable, Gravier Et Sel De Déneigement\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
143\tTreillis Soudés, Fer À Béton, Ronds Et Armatures (ipe & Ipn)\t26\tGros Œuvre Et Maçonnerie\t7\tMatériau De Construction\tTEMPÉRÉ
144\tCloison Et Plafond\t27\tIsolation Et Cloison\t7\tMatériau De Construction\tTEMPÉRÉ
145\tEtanchéité Des Murs Et Sols\t27\tIsolation Et Cloison\t7\tMatériau De Construction\tTEMPÉRÉ
146\tIsolation\t27\tIsolation Et Cloison\t7\tMatériau De Construction\tTEMPÉRÉ
147\tBrouette\t28\tMatériel De Chantier\t7\tMatériau De Construction\tTEMPÉRÉ
148\tBétonnière\t28\tMatériel De Chantier\t7\tMatériau De Construction\tTEMPÉRÉ
149\tEchelle, Échafaudage\t28\tMatériel De Chantier\t7\tMatériau De Construction\tTEMPÉRÉ
150\tLève-plaque\t28\tMatériel De Chantier\t7\tMatériau De Construction\tTEMPÉRÉ
151\tMatériel De Chantier (seau, Étai, Epi,...)\t28\tMatériel De Chantier\t7\tMatériau De Construction\tTEMPÉRÉ
152\tBardage Et Façade\t29\tToiture Et Façade\t7\tMatériau De Construction\tTEMPÉRÉ
153\tToiture\t29\tToiture Et Façade\t7\tMatériau De Construction\tTEMPÉRÉ
154\tEtagère\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
155\tLambris Et Plaquette De Parement\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
156\tMoulure, Plinthe Et Finition\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
157\tPanneau Tasseau Bois\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
158\tPanneau, Planche Et Matériaux Bois\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
159\tVerre Et Verre Synthétique\t30\tMatériaux Bois Et Verre\t8\tMenuiserie\tTEMPÉRÉ
160\tBaie Vitrée\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
161\tFenêtre De Toit\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
162\tFenêtre Et Porte-fenêtre\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
163\tMoustiquaire\t31\tMenuiserie Extérieure\t8\tMenuiserie\tHUMIDE
164\tPorte D'entrée\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
165\tPorte De Garage\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
166\tStore Banne Et Store Extérieur\t31\tMenuiserie Extérieure\t8\tMenuiserie\tPIC DE CHALEUR
167\tVolet\t31\tMenuiserie Extérieure\t8\tMenuiserie\tTEMPÉRÉ
168\tEscalier Et Rambarde\t32\tMenuiserie Intérieure\t8\tMenuiserie\tTEMPÉRÉ
169\tPorte Intérieure\t32\tMenuiserie Intérieure\t8\tMenuiserie\tTEMPÉRÉ
170\tVerrière Et Cloison De Séparation\t32\tMenuiserie Intérieure\t8\tMenuiserie\tTEMPÉRÉ
171\tCube De Rangement - Spaceo Kub\t33\tConcept D’aménagement Et De Rangement\t9\tMeuble Et Rangement\tNEUTRE
172\tMeuble De Rangement Spaceo Evo'm\t33\tConcept D’aménagement Et De Rangement\t9\tMeuble Et Rangement\tNEUTRE
173\tArmoire\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
174\tBureau\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
175\tCanapé\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
176\tChaise\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
177\tDressing\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
178\tLit\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
179\tTable\t34\tMeubler La Maison\t9\tMeuble Et Rangement\tNEUTRE
180\tBuanderie\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
181\tBureau\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
182\tChambre\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
183\tCuisine Et Salle À Manger\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
184\tEnfant\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
185\tEntrée\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
186\tGarage Et Cellier\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
187\tSalon\t35\tPar Pièce\t9\tMeuble Et Rangement\tNEUTRE
188\tAccessoires Bureau\t36\tRanger La Maison\t9\tMeuble Et Rangement\tNEUTRE
189\tBibliothèque Et Étagère\t36\tRanger La Maison\t9\tMeuble Et Rangement\tNEUTRE
190\tBoîte De Rangement\t36\tRanger La Maison\t9\tMeuble Et Rangement\tNEUTRE
191\tPanier De Rangement\t36\tRanger La Maison\t9\tMeuble Et Rangement\tNEUTRE
192\tRangement Vêtements\t36\tRanger La Maison\t9\tMeuble Et Rangement\tNEUTRE
193\tCollier De Serrage, Patte À Vis, Rosace\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
194\tFlexible Robinetterie\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
195\tJoint D'étanchéité\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
196\tNourrice Plomberie\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
197\tPlatine De Douche\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
198\tRaccord D'alimentation\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
199\tRobinet D'arrêt\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
200\tTous Les Tubes Et Raccords\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
201\tTuyau Et Raccord Cuivre\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
202\tTuyau Et Raccord Fer\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
203\tTuyau Et Raccord Multicouche\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
204\tTuyau Et Raccord Pehd\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
205\tTuyau Et Raccord Per\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
206\tVanne D'arrêt\t37\tAlimentation En Eau\t10\tPlomberie\tPIC DE FROID
207\tChasse D'eau Complète\t38\tEquipement Wc\t10\tPlomberie\tNEUTRE
208\tFixation Pour Wc\t38\tEquipement Wc\t10\tPlomberie\tNEUTRE
209\tJoint Pour Wc\t38\tEquipement Wc\t10\tPlomberie\tNEUTRE
210\tPipe D'évacuation De Wc\t38\tEquipement Wc\t10\tPlomberie\tNEUTRE
211\tRobinet D'arrêt Wc\t38\tEquipement Wc\t10\tPlomberie\tNEUTRE
212\tBonde Et Siphon\t39\tEvacuation En Eau\t10\tPlomberie\tNEUTRE
213\tNouveau ! Récupérateur De Chaleur Pour Douche\t39\tEvacuation En Eau\t10\tPlomberie\tPIC DE FROID
214\tRaccord Pvc\t39\tEvacuation En Eau\t10\tPlomberie\tNEUTRE
215\tTube D'évacuation Pvc\t39\tEvacuation En Eau\t10\tPlomberie\tNEUTRE
216\tFiltre À Eau Pour Robinet\t40\tTraitement De L'eau De Boisson\t10\tPlomberie\tPIC DE CHALEUR
217\tOsmoseur\t40\tTraitement De L'eau De Boisson\t10\tPlomberie\tPIC DE CHALEUR
218\tAdoucisseur D'eau\t41\tTraitement De L'eau Pour La Maison\t10\tPlomberie\tPIC DE CHALEUR
219\tChauffe-eau Et Ballon D'eau Chaude\t41\tTraitement De L'eau Pour La Maison\t10\tPlomberie\tPIC DE FROID
220\tFiltre À Eau\t41\tTraitement De L'eau Pour La Maison\t10\tPlomberie\tPIC DE CHALEUR
221\tRégulation De La Pression De L'eau\t41\tTraitement De L'eau Pour La Maison\t10\tPlomberie\tNEUTRE
222\tSel Adoucisseur D'eau\t41\tTraitement De L'eau Pour La Maison\t10\tPlomberie\tPIC DE CHALEUR
223\tBoîte Aux Lettres, Signalétique\t42\tEntretien Et Reparation De La Maison\t11\tQuincaillerie\tNEUTRE
224\tQuincaillerie De La Fenêtre Et Du Volet\t42\tEntretien Et Reparation De La Maison\t11\tQuincaillerie\tNEUTRE
225\tQuincaillerie De La Porte\t42\tEntretien Et Reparation De La Maison\t11\tQuincaillerie\tNEUTRE
226\tQuincaillerie Du Garage, Du Portail Et Du Parking\t42\tEntretien Et Reparation De La Maison\t11\tQuincaillerie\tNEUTRE
227\tQuincaillerie Du Meuble\t42\tEntretien Et Reparation De La Maison\t11\tQuincaillerie\tNEUTRE
228\tAccès Et Travail En Hauteur\t43\tEquipement Utilitaire\t11\tQuincaillerie\tNEUTRE
229\tDéménagement\t43\tEquipement Utilitaire\t11\tQuincaillerie\tNEUTRE
230\tTransport Et Manutention\t43\tEquipement Utilitaire\t11\tQuincaillerie\tNEUTRE
231\tCheville, Vis, Clou Et Boulon\t44\tQuincaillerie De Bricolage\t11\tQuincaillerie\tNEUTRE
232\tCorde, Sangle, Sandow, Chaîne, Câble\t44\tQuincaillerie De Bricolage\t11\tQuincaillerie\tNEUTRE
233\tCornière, Tube, Tôle Et Profilé\t44\tQuincaillerie De Bricolage\t11\tQuincaillerie\tNEUTRE
234\tArmoire Utilitaire\t45\tRangement\t11\tQuincaillerie\tNEUTRE
235\tEtagère Utilitaire\t45\tRangement\t11\tQuincaillerie\tNEUTRE
236\tPorte-manteau Et Patère\t45\tRangement\t11\tQuincaillerie\tNEUTRE
237\tRangement Par Pièce\t45\tRangement\t11\tQuincaillerie\tNEUTRE
238\tCadenas, Coffre-fort Et Sécurité Des Biens\t46\tSécurité\t11\tQuincaillerie\tNEUTRE
239\tBarre De Seuil\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
240\tCarrelage Sol Et Mur\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
241\tMoquette, Jonc De Mer, Sisal Et Gazon Synthétique\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
242\tParquet\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
243\tPeinture Sol Et Escalier\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
244\tPlaque, Isolant Et Sol En Liège\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
245\tPlinthe\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
246\tSol Pvc, Dalles, Lames Et Lino\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
247\tSol Stratifié\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
248\tSous-couche Sol\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
249\tÉchantillons Sol\t47\tRevêtement De Sol\t12\tRevêtement Sols Et Murs\tNEUTRE
250\tLasure Et Vernis Bois Extérieur\t48\tRevêtement Extérieur\t12\tRevêtement Sols Et Murs\tNEUTRE
251\tPeinture Extérieure, Lasure Et Traitement Bois\t48\tRevêtement Extérieur\t12\tRevêtement Sols Et Murs\tNEUTRE
252\tPeinture Façade\t48\tRevêtement Extérieur\t12\tRevêtement Sols Et Murs\tNEUTRE
253\tPeinture Pour Bois Extérieur\t48\tRevêtement Extérieur\t12\tRevêtement Sols Et Murs\tNEUTRE
254\tTerrasse\t48\tRevêtement Extérieur\t12\tRevêtement Sols Et Murs\tNEUTRE
255\tAdhésif Décoratif\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
256\tCarrelage Mural\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
257\tEnduit Intérieur\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
258\tMosaïque\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
259\tPanneau Tasseau Bois\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
260\tPapier Peint, Frise Et Fibre De Verre\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
261\tPeinture Et Traitement D'étanchéité\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
262\tPeinture Intérieure\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
263\tPlaquette De Parement Et Brique De Verre\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
264\tSous-couche Peinture\t49\tRevêtement Mural\t12\tRevêtement Sols Et Murs\tNEUTRE
265\tAccessoires De Douche\t50\tAccessoires De Salle De Bains\t13\tSalle De Bains\tNEUTRE
266\tAccessoires De Meuble\t50\tAccessoires De Salle De Bains\t13\tSalle De Bains\tNEUTRE
267\tAccessoires Pour Baignoire\t50\tAccessoires De Salle De Bains\t13\tSalle De Bains\tNEUTRE
268\tAccessoires Wc\t50\tAccessoires De Salle De Bains\t13\tSalle De Bains\tNEUTRE
269\tLinge De Bain\t50\tAccessoires De Salle De Bains\t13\tSalle De Bains\tNEUTRE
270\tAccessoires De Salle De Bains\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
271\tAménager Sa Salle De Bain Pmr\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
272\tCarrelage Salle De Bains\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
273\tLuminaire De Salle De Bains\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
274\tPeinture Salle De Bains\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
275\tSèche-serviettes\t51\tAménagement De Salle De Bains\t13\tSalle De Bains\tNEUTRE
276\tBaignoire\t52\tDouche Et Baignoire\t13\tSalle De Bains\tNEUTRE
277\tDouche\t52\tDouche Et Baignoire\t13\tSalle De Bains\tNEUTRE
278\tSpa Et Sauna\t52\tDouche Et Baignoire\t13\tSalle De Bains\tNEUTRE
279\tMeuble De Salle De Bains\t53\tMeuble De Salle De Bains\t13\tSalle De Bains\tNEUTRE
280\tMiroir Salle De Bains\t53\tMeuble De Salle De Bains\t13\tSalle De Bains\tNEUTRE
281\tRobinet\t53\tMeuble De Salle De Bains\t13\tSalle De Bains\tNEUTRE
282\tVasque Et Lavabo\t53\tMeuble De Salle De Bains\t13\tSalle De Bains\tNEUTRE
283\tMeuble Wc\t54\tWc\t13\tSalle De Bains\tNEUTRE
284\tWc\t54\tWc\t13\tSalle De Bains\tNEUTRE
285\tWc Japonais Lavant\t54\tWc\t13\tSalle De Bains\tNEUTRE
286\tAbri, Garage Et Rangement\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
287\tAllées De Jardin\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
288\tBassin Et Décoration De Jardin\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
289\tClôture, Grillage, Occultation\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
290\tPortail Et Portillon\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
291\tTerrasse\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
292\tTout L'éclairage Extérieur\t55\tAménager Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
293\tArrosage, Pompe Et Récupérateur D'eau De Pluie\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
294\tComposteur Et Accessoires De Compost\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
295\tGazon, Terreau, Potager Et Plante\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
296\tNettoyeur Haute Pression, Détergent Et Accessoire\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
297\tNouveau ! Animalerie\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
298\tOutillage Motorisé De Jardin\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
299\tOutillage À Main De Jardin\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
300\tSerre De Jardin, Carré Potager Et Jardinière\t56\tJardiner Et Entretenir Le Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
301\tBarbecue Et Plancha\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
302\tJeux De Plein Air\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
303\tPergola, Parasol, Voile D'ombrage Et Store Banne\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
304\tPiscine\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
305\tSalon Et Mobilier De Jardin\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
306\tSpa\t57\tProfiter Du Jardin\t14\tTerrasse Et Jardin\tTEMPÉRÉ
307\tInondation : Protéger Sa Maison Et Son Jardin En Cas De Fortes Pluies\t58\tJardiner Et Entretenir Le Jardin\t15\tThématique Inondation\tGÉOGRAPHIQUE
308\tRelooker Les Meubles Et Les Pièces\t59\tHabitons Plus Durable\t16\tThématique Relooking Meuble\tNEUTRE
"""

# --- BARÈME DE VENTE MIS À JOUR (Basé sur tes Univers exacts) ---
bareme_vente_base = {
    "Chauffage Et Ventilation": 25,
    "Cuisine": 8,
    "Droguerie": 40,
    "Décoration": 18,
    "Electricité Et Domotique": 25,
    "Luminaire": 20,
    "Matériau De Construction": 12,
    "Menuiserie": 10,
    "Meuble Et Rangement": 15,
    "Plomberie": 15,
    "Quincaillerie": 50,
    "Revêtement Sols Et Murs": 15,
    "Salle De Bains": 10,
    "Terrasse Et Jardin": 5,
    "Thématique Inondation": 2,
    "Thématique Relooking Meuble": 10,
    "default": 10
}

# 2. CHARGEMENT ET PRÉPARATION
print("Chargement des 308 produits depuis le script...")
# On lit la variable string comme un fichier CSV (séparateur tabulation)
df_produits = pd.read_csv(io.StringIO(raw_data_produits), sep='\t')

try:
    df_magasins = pd.read_csv(FICHIER_MAGASINS, sep='|')
    df_conditions = pd.read_csv(FICHIER_CONDITIONS_METEO)

    # On gère le cas où le fichier règles n'existe pas encore
    try:
        df_regles = pd.read_csv(FICHIER_REGLES)
    except FileNotFoundError:
        df_regles = pd.DataFrame(columns=['type_condition', 'evenement', 'multiplicateur'])
        print("Info: 'regles_commerciales.csv' non trouvé, utilisation du multiplicateur par défaut (1.0).")

except FileNotFoundError as e:
    print(f"Erreur : Le fichier {e.filename} est manquant.")
    exit()


# Assigner vente de base
def assigner_vente_base(row):
    univers = row['UNIVERS']
    return bareme_vente_base.get(univers, bareme_vente_base['default'])


df_produits['vente_base'] = df_produits.apply(assigner_vente_base, axis=1)

print(f"Données prêtes : {len(df_produits)} produits chargés.")

# --- OPTIMISATION CRITIQUE : CRÉATION DU DICTIONNAIRE DE RÈGLES ---
# On crée un dictionnaire {(type_condition, evenement): multiplicateur}
# Cela rend la recherche instantanée (O(1)) au lieu de scanner le tableau à chaque fois.
dict_regles = {}
if not df_regles.empty:
    # On itère une seule fois sur les règles pour remplir le dictionnaire
    for _, row in df_regles.iterrows():
        cle = (row['type_condition'], row['evenement'])
        dict_regles[cle] = row['multiplicateur']
print("Règles optimisées chargées en mémoire.")

# 3. FONCTIONS MÉTÉO (Inchangées)
def simuler_meteo_brute(date):
    jour_annee = date.timetuple().tm_yday
    temp_base = 15 * -np.cos(2 * np.pi * jour_annee / 365) + 10
    temperature = temp_base + np.random.uniform(-3, 3)
    pop = np.random.randint(0, 101) if np.random.rand() < 0.2 else 0
    humidity = np.random.randint(40, 100)
    return {"temperature": temperature, "pop": pop, "humidity": humidity}


def detecter_evenement(meteo_brute, conditions):
    for _, regle in conditions.iterrows():
        champ = regle['champ_meteo']
        if champ in meteo_brute:
            valeur_meteo = meteo_brute[champ]
            if regle['seuil_min'] <= valeur_meteo <= regle['seuil_max']:
                return regle['type_condition']
    return "tempéré"


# 4. GÉNÉRATION
print("Démarrage de la génération (Mode Rapide)...")
start_time = time.time()
liste_ventes = []
dates = pd.date_range(start=DATE_DEBUT, end=DATE_FIN)

# On prépare les listes magasins et produits pour éviter les iterrows() lents
magasins_list = df_magasins['ville'].tolist()
# Convertir le DataFrame produits en dictionnaire de dictionnaires pour aller plus vite
produits_dict = df_produits.to_dict('records')

count = 0
total_iter = len(dates) * len(magasins_list) * len(produits_dict)

for date in dates:
    str_date = date.strftime('%Y-%m-%d')
    meteo_jour_brute = simuler_meteo_brute(date)
    evenement_du_jour = detecter_evenement(meteo_jour_brute, df_conditions)

    for id_magasin in magasins_list:
        for produit in produits_dict:

            # --- C'EST ICI QUE LA MAGIE OPÈRE (Recherche instantanée) ---
            type_cond = produit['TYPECONDITION']

            # On cherche dans le dictionnaire créé au début.
            # Si pas trouvé, on renvoie 1.0 par défaut.
            multiplicateur = dict_regles.get((type_cond, evenement_du_jour), 1.0)

            vente_base = produit['vente_base'] * np.random.uniform(0.9, 1.1)
            quantite_vendue = int(max(0, round(vente_base * multiplicateur)))

            if quantite_vendue > 0:
                liste_ventes.append({
                    "Date": str_date,
                    "Magasin_Ville": id_magasin,
                    "ID_Produit": produit['ID_PRODUIT'],
                    "Produit": produit['SOUSCATEGORIE'],
                    "Quantite_Vendue": quantite_vendue
                })

# 5. EXPORT
df_ventes = pd.DataFrame(liste_ventes)
df_ventes.to_csv(FICHIER_SORTIE, index=False, sep=';')
end_time = time.time()

print(f"Terminé en {round(end_time - start_time, 2)} secondes !")
print(f"{len(df_ventes)} lignes générées dans '{FICHIER_SORTIE}'.")