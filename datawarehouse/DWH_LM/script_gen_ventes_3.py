import pandas as pd
import numpy as np
import io
import datetime
import time
import random

# --- PARAMÈTRES ---
DATE_DEBUT = "2024-09-01"
DATE_FIN = "2025-09-30"
FICHIER_CONDITIONS_METEO = "data_sources/conditions_meteo.csv"
FICHIER_SORTIE = "ventes_simulees_144_magasins_reels.csv"

# --- 1. DONNÉES PRODUITS ---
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

# --- 2. DONNÉES MAGASINS (Utilisation des apostrophes triples pour gérer les guillemets internes) ---
raw_data_magasins = r'''adresse|code_postal|ville|telephone|url|id_magasin
460 rue Auguste Biblocq, Route de Berck|62155|Merlimont|+33 3 21 89 66 00|https://www.leroymerlin.fr/magasins/merlimont-le-touquet-paris-plage.html|1
avenue De L'Ancien Village, Zone Commerciale Auchan-Route Nationale 1|59760|Grande Synthe|+33 3 28 58 75 58|https://www.leroymerlin.fr/magasins/grande-synthe-dunkerque.html|2
Leroy Merlin, Avenue des Anciens Combattants d'AFN, Centre Commercial La Madeleine|28000|Chartres|+33 2 37 28 48 00|https://www.leroymerlin.fr/magasins/chartres.html|3
Avenue des 40 Journaux, Centre Commercial Le Lac|33300|Bordeaux|+33 5 56 69 23 45|https://www.leroymerlin.fr/magasins/bordeaux.html|4
31 Rue Paulin Richier, Centre Commercial La Croisette|08000|Charleville Mézières|+33 3 24 33 69 00|https://www.leroymerlin.fr/magasins/charleville-mezieres.html|5
51 Rue de Douai|59810|Lesquin|+33 3 20 60 00 01|https://www.leroymerlin.fr/magasins/lesquin-lille.html|6
LEROY MERLIN, Rue Charles Péguy|67200|Strasbourg|+33 3 88 10 47 47|https://www.leroymerlin.fr/magasins/strasbourg.html|7
Boulevard de l'Aviation Bizanos|64004|Pau|+33 5 59 90 34 00|https://www.leroymerlin.fr/magasins/pau.html|8
Route De Saint-Omer - Route Nationale 42, centre commercial Auchan Côte D'Opale|62280|Saint-Martin-Boulogne|+33 3 21 10 21 10|https://www.leroymerlin.fr/magasins/saint-martin-boulogne-boulogne-sur-mer.html|9
2 Rue Aulnaye Dracourt, ZI de la bonde|91300|Massy|+33 1 69 53 59 59|https://www.leroymerlin.fr/magasins/massy.html|10
rue Freyssinet, Espace commercial - Z.A.C. du Douvenant|22360|Langueux|+33 2 96 52 42 10|https://www.leroymerlin.fr/magasins/saint-brieuc.html|11
rue Des Commandos D'Afrique, Z.A. des Espaluns|83160|La Valette-du-Var|+33 4 94 08 69 08|https://www.leroymerlin.fr/magasins/valette-du-var-toulon.html|12
Rue Léon Foucault, Route de St-Pol|62000|Arras|+33 3 21 21 28 28|https://www.leroymerlin.fr/magasins/arras.html|13
90 Avenue Henri Vigneau, CS10022|33693|Mérignac|+33 5 56 34 39 02|https://www.leroymerlin.fr/magasins/merignac-bordeaux.html|14
Leroy Merlin Hautmont Maubeuge, Rue de l'espérance, Centre Commercial Auchan|59330|Hautmont|+33 3 27 64 02 02|https://www.leroymerlin.fr/magasins/hautmont-maubeuge.html|15
LEROY MERLIN, 2, allée du Haut Poitou - RN 10, Espace commercial Les Portes du Futur|86360|Chasseneuil-du-Poitou|+33 5 49 62 81 81|https://www.leroymerlin.fr/magasins/chasseneuil-du-poitou-poitiers.html|16
Leroy Merlin Hauconcourt, Zone Industrielle d'Hauconcourt, Zi Talange Hauconcourt|57280|Hauconcourt|+33 3 87 51 55 56|https://www.leroymerlin.fr/magasins/hauconcourt-metz.html|17
5 rue Ordronneau, CP 2512|44406|Rezé|+33 2 51 70 77 77|https://www.leroymerlin.fr/magasins/nantes-reze.html|18
191 route d'Angers, Espace Commercial le Pressoir Franc, 'Anjou|49124|St-Barthélemy-d|+33 2 41 27 21 30|https://www.leroymerlin.fr/magasins/saint-barthelemy-d-anjou-angers.html|19
52, rue Rambuteau|75003|Paris|+33 1 44 54 66 66|https://www.leroymerlin.fr/magasins/paris-beaubourg.html|20
Leroy Merlin, 35, Route de Frouard|54250|Champigneulles|+33 3 83 31 20 67|https://www.leroymerlin.fr/magasins/nancy-nord-champigneulles.html|21
rue Louis Blériot, Espace commercial la Petite Arche|37100|Tours|+33 2 47 49 10 10|https://www.leroymerlin.fr/magasins/tours-nord.html|22
32 rue Henri Spriet|14120|Mondeville|+33 2 31 82 40 33|https://www.leroymerlin.fr/magasins/caen-mondeville.html|23
Chemin de Barboussade, Centre Commercial Auchan Canto Perdrix|13500|Martigues|+33 4 42 42 11 11|https://www.leroymerlin.fr/magasins/martigues-marseille.html|24
7, rue de Lisbonne, ZAC de Nanteuil|93110|Rosny-sous-bois|+33 1 48 94 76 76|https://www.leroymerlin.fr/magasins/rosny-sous-bois.html|25
Leroy merlin, Centre Commercial Carrefour, Le Clos aux Antes|76410|Tourville-la-Rivière|+33 2 35 77 56 56|https://www.leroymerlin.fr/magasins/tourville-la-riviere-rouen.html|26
LEROY MERLIN, rue Honoré Martin, Centre Commercial Plan De Campagne|13480|Cabriès|+33 4 42 10 61 10|https://www.leroymerlin.fr/magasins/cabries-marseille.html|27
Leroy Merlin, ZA de la Ronce|76230|Isneauville|+33 2 35 59 66 00|https://www.leroymerlin.fr/magasins/isneauville-rouen.html|28
8 Rue le Gréco, Centre Commercial Carrefour|80085|Amiens|+33 3 22 66 23 00|https://www.leroymerlin.fr/magasins/amiens.html|29
Leroy Merlin Bayonne, 95 Avenue du 8 Mai 1945|64100|Bayonne|+33 5 59 31 47 60|https://www.leroymerlin.fr/magasins/bayonne.html|30
121, avenue du Vieux Chemin St-Denis|92230|Gennevilliers|+33 1 41 47 71 00|https://www.leroymerlin.fr/magasins/gennevilliers.html|31
Leroy Merlin, Allée jean coulon, Route nationale 3|93190|Livry Gargan|+33 1 41 52 50 50|https://www.leroymerlin.fr/magasins/livry-gargan.html|32
LEROY MERLIN FORBACH, Zone industrielle carrefour de l'Europe, Centre Commercial Europe|57600|Forbach|+33 3 87 84 67 67|https://www.leroymerlin.fr/magasins/forbach.html|33
04 rue des prés, Zac Des Prés|90400|Andelnans|+33 3 84 54 57 57|https://www.leroymerlin.fr/magasins/andelnans-belfort.html|34
LEROY MERLIN, Centre commercial Grand Littoral, Zac De Saint-André|13464|Marseille|+33 4 95 06 36 00|https://www.leroymerlin.fr/magasins/grand-littoral-marseille.html|35
Rue de la Butte aux Bergers, ZAC du Tuboeuf|77170|Brie-Comte-Robert|+33 1 60 62 63 00|https://www.leroymerlin.fr/magasins/brie-comte-robert.html|36
154, rue des Métiers, ZAC des Jaux|60880|Jaux|+33 3 44 90 01 90|https://www.leroymerlin.fr/magasins/jaux-compiegne.html|37
Leroy Merlin Nîmes, 230 Avenue Jean Prouvé, BP 68214|30942|Nîmes|+33 4 66 04 39 39|https://www.leroymerlin.fr/magasins/nimes.html|38
463 avenue de Limoges|79000|NIORT|+33 5 49 25 47 47|https://www.leroymerlin.fr/magasins/niort.html|39
Leroy Merlin, 1 rue du KestlerHof, Service Retrait Marchandise|67500|HAGUENAU|+33 3 88 73 54 54|https://www.leroymerlin.fr/magasins/haguenau.html|40
Centre Commercial Auchan, Zone petit Menin|59960|Neuville-en-Ferrain|+33 3 20 69 02 70|https://www.leroymerlin.fr/magasins/neuville-en-ferrain-lille.html|41
Avenue de Saint Juéry|81000|Albi|+33 5 81 40 22 00|https://www.leroymerlin.fr/magasins/albi.html|42
Leroy Merlin Saint ouen, 9 rue Ardoin|93400|Saint-Ouen|+33 1 49 21 40 40|https://www.leroymerlin.fr/magasins/saint-ouen-paris.html|43
1 avenue Jean-René Lagasse|31130|Balma|+33 5 62 16 47 47|https://www.leroymerlin.fr/magasins/balma-toulouse.html|44
LEROY MERLIN, 2 rue Marie Curie, ZAC du perget|31770|Colomiers|+33 5 34 36 13 00|https://www.leroymerlin.fr/magasins/toulouse-colomiers.html|45
"Avenue de la Châtre, Zone commerciale ""le forum"""|36000|Le Poinçonnet|+33 2 54 61 37 10|https://www.leroymerlin.fr/magasins/poinconnet-chateauroux.html|46
Rue Henri Delaunay, ZAC Cornillon Nord|93216|St Denis-la-Plaine|+33 1 55 93 99 50|https://www.leroymerlin.fr/magasins/saint-denis-la-plaine.html|47
Rue du Général de Gaulle, Centre Commercial Régional BAY 2|77090|Collegien|+33 1 60 33 30 30|https://www.leroymerlin.fr/magasins/collegien-marne-la-vallee.html|48
LEROY MERLIN TASSIN, 12, avenue Victor Hugo|69160|Tassin la Demi Lune|+33 4 72 32 58 58|https://www.leroymerlin.fr/magasins/tassin-la-demi-lune-lyon.html|49
Avenue François Chardigny|13396|Marseille|+33 4 91 19 56 00|https://www.leroymerlin.fr/magasins/valentine-marseille.html|50
rue Antoine De Saint-Exupéry, ZAC de Frocourt|54180|Houdemont|+33 3 83 57 46 46|https://www.leroymerlin.fr/magasins/houdemont-nancy-sud.html|51
Boulevard St Jean, Angle rue Chappe|63100|Clermont-Ferrand|+33 4 73 91 28 26|https://www.leroymerlin.fr/magasins/clermont-ferrand.html|52
Leroy Merlin Mâcon, 448 rue Jacquard RN 6, 03 85 29 23 76|71000|Mâcon|+33 3 85 29 23 76|https://www.leroymerlin.fr/magasins/macon.html|53
Chemin des Fuguières|06220|Vallauris|+33 4 97 21 82 00|https://www.leroymerlin.fr/magasins/vallauris-antibes.html|54
1 rue de Belgique, ZI de Beaulieu 2|17138|Puilboreau|+33 5 46 68 32 32|https://www.leroymerlin.fr/magasins/puilboreau-rochelle.html|55
Avenue de la Baumone, ZAC Pastre II|13400|Aubagne|+33 4 42 84 60 00|https://www.leroymerlin.fr/magasins/aubagne-marseille.html|56
2-12 rue François Mitterrand|94200|Ivry-sur-Seine|+33 1 56 20 86 00|https://www.leroymerlin.fr/magasins/ivry-sur-seine.html|57
avenue Fritz Lang, ZAC de la croix Bonnet, 'Arcy|78390|Bois d|+33 1 30 14 28 28|https://www.leroymerlin.fr/magasins/bois-d-arcy-versailles.html|58
Rue du Docteur Creusat, Actipôle la Neuvillette|51160|Reims|+33 3 26 77 82 82|https://www.leroymerlin.fr/magasins/neuvillette-reims.html|59
LEROY MERLIN, 92 Boulevard Solidarité|57070|Metz|+33 3 87 37 00 00|https://www.leroymerlin.fr/magasins/technopole-metz.html|60
Leroy Merlin, rue De La Bourdonnais, Z.A. Atlantheix|56450|Theix-Noyalo|+33 2 97 54 55 55|https://www.leroymerlin.fr/magasins/theix-vannes.html|61
Zone d'activité économique Du Pluvignon, Rocade Nord - Village De La Forme|35830|Betton|+33 2 23 27 40 40|https://www.leroymerlin.fr/magasins/rennes-nord-betton.html|62
"Allée de Fraixinet ""Les carreaux"""|31120|Roques-sur-Garonne|+33 5 61 41 42 43|https://www.leroymerlin.fr/magasins/roques-sur-garonne-toulouse.html|63
18 rue De La Gabarre, Centre Commercial Auchan|33270|Bouliac|+33 5 56 21 84 00|https://www.leroymerlin.fr/magasins/bouliac-bordeaux.html|64
Avenue de la Saladelle, ECOPARC Départemental St Aunès|34130|St-Aunes|+33 4 67 40 95 00|https://www.leroymerlin.fr/magasins/saint-aunes-montpellier.html|65
Leroy Merlin Annemasse, Rue de Montréal, ZA Ville-la-Grand|74100|Ville-la-Grand|+33 4 50 84 63 00|https://www.leroymerlin.fr/magasins/ville-la-grand-annemasse.html|66
"chemin Du Prêtre, ZI ""Les Gabares"" - Centre Commercial Auchan"|24650|Chancelade|+33 5 53 02 29 20|https://www.leroymerlin.fr/magasins/chancelade-perigueux.html|67
7 avenue de l'hippodrome|33170|Gradignan|+33 5 56 84 36 00|https://www.leroymerlin.fr/magasins/gradignan-bordeaux.html|68
35 rue Tachard, Cité Hofer|68790|Morschwiller Le Bas|+33 3 89 35 97 00|https://www.leroymerlin.fr/magasins/morschwiller-le-bas-mulhouse.html|69
Rue Henri Chrétien, Centre Commercial Cap Roussillon|66600|Rivesaltes|+33 4 68 29 38 00|https://www.leroymerlin.fr/magasins/rivesaltes.html|70
avenue Roger Salengro, Centre Commercial Auchan Calais|62100|Calais|+33 3 21 96 50 50|https://www.leroymerlin.fr/magasins/calais.html|71
Rond point de Tournefou, ZAC La Roche Sud|85000|La Roche sur Yon|+33 2 51 08 02 10|https://www.leroymerlin.fr/magasins/roche-sur-yon.html|72
Leroy Merlin, 58 avenue de fouilleuse BP 40211, proche hippodrome de Saint-Cloud, Centre commercial Les Hauts de Rueil, 92502 Rueil Malmaison|40211|proche hippodrome de Saint-Cloud Centre commercial Les Hauts de Rueil|+33 1 41 29 35 35|https://www.leroymerlin.fr/magasins/rueil-malmaison.html|73
Rue Guillaume Apollinaire, ZAC Chateaufarine|25000|Besançon|+33 3 81 41 71 00|https://www.leroymerlin.fr/magasins/besancon.html|74
rue Du Bois Des Saints-Pères, ZAC de la Plaine du Moulin a vent|77240|Cesson|+33 1 64 10 66 40|https://www.leroymerlin.fr/magasins/melun-cesson.html|75
leroy merlin, Rue Jean Jaures|62131|Verquin|+33 3 21 63 01 30|https://www.leroymerlin.fr/magasins/verquin-bethune.html|76
avenue Du Général De Gaulle, Zac Les Effamiers - Rd 939 - Bois De Montboulard|16800|Soyaux|+33 5 45 20 01 50|https://www.leroymerlin.fr/magasins/soyaux-angouleme-cognac.html|77
avenue De La Condamine, Quartier de la Motte Mauboule|26000|Valence|+33 4 75 78 57 00|https://www.leroymerlin.fr/magasins/valence.html|78
Chemin du Pré Jacquet, Centre Commercial du Val Thoiry|01710|Thoiry|+33 4 50 99 49 99|https://www.leroymerlin.fr/magasins/thoiry-grand-geneve.html|79
LEROY MERLIN, 3 avenue Pierre Mendès France, RN82|42270|St Priest en Jarez|+33 4 77 92 14 14|https://www.leroymerlin.fr/magasins/saint-priest-en-jarez-saint-etienne.html|80
13 Avenue du Général Brosset, Les 7 chemins|69390|Vourles|+33 4 72 15 55 55|https://www.leroymerlin.fr/magasins/lyon-vourles.html|81
Leroy Merlin Perpignan, Route d'Espagne, Le Mas Galté Centre Commercial Auchan|66000|Perpignan|+33 4 68 98 47 47|https://www.leroymerlin.fr/magasins/perpignan.html|82
1 Rond-point de la Croix St. Benoît|95500|Gonesse|+33 1 34 29 62 62|https://www.leroymerlin.fr/magasins/gonesse.html|83
"Lieu-dit ""Le moulin de la Cassadotte"""|33380|BIGANOS|+33 5 57 17 08 80|https://www.leroymerlin.fr/magasins/biganos-bassin-arcachon.html|84
Boulevard Jacques CASSINI, ZAC du Cormiers|49300|CHOLET|+33 2 41 71 53 53|https://www.leroymerlin.fr/magasins/cholet.html|85
LEROY MERLIN BRIVE/MALEMORT, Avenue Léonce Bourliaguet, ZAC du Moulin|19360|MALEMORT-SUR-CORREZE|+33 5 55 17 42 00|https://www.leroymerlin.fr/magasins/malemort-sur-correze-brive.html|86
7 allée Lacapelette, Zone Lamothe Magnac|47550|Boé|+33 5 53 69 81 40|https://www.leroymerlin.fr/magasins/boe-agen.html|87
358, route de Closon, Accès route de Rumilly, Poisy|74330|Epagny|+33 4 50 24 67 67|https://www.leroymerlin.fr/magasins/epagny-annecy.html|88
5 rue Cap Horn, Centre Commercial Cap Emeraude|35730|PLEURTUIT|+33 2 23 15 01 30|https://www.leroymerlin.fr/magasins/pleurtuit-dinard.html|89
LEROY MERLIN, 19 zone d'activité commerciale Claude Chappe|50470|Tollevast|+33 2 33 92 73 73|https://www.leroymerlin.fr/magasins/tollevast-cherbourg.html|90
LEROY MERLIN NANTERRE, 140 rue de Sartrouville|92000|NANTERRE|+33 1 41 32 42 42|https://www.leroymerlin.fr/magasins/nanterre.html|91
Leroy Merlin, 1 rue Thomas Edison, Zone D'Activité De Kervouyec|29000|Quimper|+33 2 98 76 93 30|https://www.leroymerlin.fr/magasins/quimper.html|92
139 avenue DAUMESNIL|75012|PARIS|+33 1 44 87 58 58|https://www.leroymerlin.fr/magasins/daumesnil-paris-12.html|93
Avenue De Commerce Et De L'Artisanat, Zac Du Bas, Allée H Cité du Haut Terroir, D917|59119|WAZIERS|+33 3 27 08 93 33|https://www.leroymerlin.fr/magasins/waziers-douai.html|94
5, rue des Ginkgo Biloba, Z.A EPAVILLE|76290|MONTIVILLIERS|+33 2 32 79 55 55|https://www.leroymerlin.fr/magasins/montivilliers-havre.html|95
3 rue Roland Moreno|77124|CHAUCONIN NEUFMONTIERS|+33 1 64 35 19 50|https://www.leroymerlin.fr/magasins/meaux.html|96
Avenue des Goisses, ZAC des blancs monts|51350|CORMONTREUIL|+33 3 26 09 82 60|https://www.leroymerlin.fr/magasins/cormontreuil-reims.html|97
22 rue du Bout des Haies, ZAC du Bout des Haies|41000|BLOIS|+33 2 54 70 51 10|https://www.leroymerlin.fr/magasins/blois.html|98
232 avenue du Béarn, Les Docks de Buchelay|78200|Buchelay|+33 1 30 63 09 09|https://www.leroymerlin.fr/magasins/buchelay-mantes.html|99
LEROY MERLIN, 400 Boulevard d'Occitanie, Boulevard Urbain Ouest|82000|MONTAUBAN|+33 5 63 03 95 50|https://www.leroymerlin.fr/magasins/montauban.html|100
159 boulevard Macdonald|75019|PARIS|+33 1 40 05 25 25|https://www.leroymerlin.fr/magasins/paris-19-rosa-parks.html|101
Rue Jean-Baptiste Godin, PAE du Haut-Villé|60000|BEAUVAIS|+33 3 44 89 05 50|https://www.leroymerlin.fr/magasins/beauvais.html|102
Centre commercial la Rocade, RN 193|20600|Furiani|+33 4 95 30 90 70|https://www.leroymerlin.fr/magasins/furiani-bastia.html|103
2 passage du rayon vert, Pôle Jules Verne|80330|Longueau|+33 3 22 50 31 31|https://www.leroymerlin.fr/magasins/longueau-amiens-sud.html|104
Rue de Versailles, Z.A.C de Valmy, 'Ascq|59650|Villeneuve d|+33 3 20 43 88 88|https://www.leroymerlin.fr/magasins/villeneuve-d-ascq-lille.html|105
LEROY MERLIN, 642 boulevard Du Mercantour, Quartier Lingostière - Route départementale 6202|06200|Nice|+33 6 44 60 83 83|https://www.leroymerlin.fr/magasins/nice.html|106
Centre commercial Lens 2|62880|Vendin-le-Vieil|+33 3 21 74 77 00|https://www.leroymerlin.fr/magasins/vendin-le-vieil-lens.html|107
18 allée De Guerlédan, Parc D'Activités Rocade Sud|35135|Chantepie|+33 2 99 41 66 90|https://www.leroymerlin.fr/magasins/chantepie-rennes-sud.html|108
LEROY MERLIN, Zone industrielle Du Belloy, Route Nationale 1|95560|Montsoult|+33 1 34 08 33 66|https://www.leroymerlin.fr/magasins/montsoult.html|109
Boulevard du Segrais, Rond point Sean Mac Bride|77185|Lognes|+33 1 64 11 79 00|https://www.leroymerlin.fr/magasins/lognes.html|110
LEROY MERLIN, ZAC DE LA CONDAMINE, Centre Cial CARREFOUR|34430|St-Jean-de-Védas|+33 4 67 69 24 25|https://www.leroymerlin.fr/magasins/saint-jean-de-vedas-montpellier.html|111
10 avenue Georges Pompidou|45140|Ingré|+33 2 38 70 54 54|https://www.leroymerlin.fr/magasins/ingre-orleans.html|112
Avenue des Hurepoix, ZAC de la Croix Blanche|91700|Ste Geneviève des Bois|+33 1 69 25 50 00|https://www.leroymerlin.fr/magasins/sainte-genevieve-des-bois-croix-blanche.html|113
276, avenue du Grand Sud, BP 439|37174|Chambray-les-Tours|+33 2 47 80 60 60|https://www.leroymerlin.fr/magasins/chambray-les-tours-tours-sud.html|114
chemin Du Poirier Charles Guérin, Centre Commercial de l'Oseraie|95520|Osny|+33 1 34 35 11 35|https://www.leroymerlin.fr/magasins/osny.html|115
1 avenue Guy Rabourdin|77500|Chelles|+33 1 64 21 88 88|https://www.leroymerlin.fr/magasins/chelles.html|116
Leroy Merlin Le Mans Mulsanne, Route de Tours, Zone d'activité du Cormier L'Arche|72230|Mulsanne|+33 2 43 50 18 50|https://www.leroymerlin.fr/magasins/mulsanne-mans.html|117
52 Boulevard de Stalingrad|94408|Vitry-sur-Seine|+33 1 49 87 09 09|https://www.leroymerlin.fr/magasins/vitry-sur-seine.html|118
Avenue Jean Jaurès RN 30|59174|La Sentinelle|+33 3 27 21 56 00|https://www.leroymerlin.fr/magasins/sentinelle-valenciennes-st-quentin-cambrai.html|119
Leroy Merlin, 20 Boulevard du Grand Marché, Z.A.C des Charrières|21800|Quetigny|+33 3 80 48 36 00|https://www.leroymerlin.fr/magasins/dijon-quetigny.html|120
1, avenue du Bicentenaire|94380|Bonneuil-sur-Marne|+33 1 49 56 23 23|https://www.leroymerlin.fr/magasins/bonneuil-sur-marne-creteil.html|121
route d'Orléans, Route Nationale 76|18230|Saint-Doulchard|+33 2 48 27 53 60|https://www.leroymerlin.fr/magasins/saint-doulchard-bourges.html|122
Zone d'Activité Le Mourillon|56530|Queven|+33 2 97 80 10 50|https://www.leroymerlin.fr/magasins/queven-lorient.html|123
Leroy Merlin St-Etienne Steel, rue Ferrer, Centre commercial Steel|42000|Saint-Etienne|+33 4 77 29 39 00|https://www.leroymerlin.fr/magasins/saint-etienne-steel.html|124
4 rue Faraday, CC Jumbo, +262 262 32 15 15|97420|Le Port||https://www.leroymerlin.fr/magasins/port-reunion.html|125
Leroy Merlin, Boulevard des Enseignes, Zone commerciale Portes Nord de Strasbourg|67450|Mundolsheim|+33 3 88 20 29 51|https://www.leroymerlin.fr/magasins/mundolsheim.html|126
avenue Jean Monnet, ZAC de la méridienne|34420|Villeneuve-lès-Béziers|+33 4 30 41 04 40|https://www.leroymerlin.fr/magasins/villeneuve-les-beziers-beziers.html|127
1 Rue Simone Veil|69200|Venissieux|+33 4 26 70 70 69|https://www.leroymerlin.fr/magasins/lyon-grand-parilly.html|128
Leroy Merlin Dreux - Vernouillet, 16 Rue de Rome, Centre Commercial Plein Sud|28500|Vernouillet|+33 2 37 64 83 20|https://www.leroymerlin.fr/magasins/vernouillet-dreux.html|129
45, Boulevard Victor Bordier|95370|Montigny-les-Cormeilles|+33 1 39 31 36 00|https://www.leroymerlin.fr/magasins/montigny-les-cormeilles.html|130
route de clisson|44115|Basse Goulaine|+33 2 28 00 28 00|https://www.leroymerlin.fr/magasins/basse-goulaine.html|131
327 Boulevard Jean Moulin|83480|Puget-sur-Argens|+33 4 94 52 48 58|https://www.leroymerlin.fr/magasins/puget-sur-argens-frejus.html|132
35 rue de Keradrien, Zone du Froutven|29490|Guipavas|+33 2 29 00 64 64|https://www.leroymerlin.fr/magasins/guipavas-brest.html|133
14 rue Louis Besançon|38120|SAINT-EGREVE|+33 4 57 93 93 38|https://www.leroymerlin.fr/magasins/saint-egreve-grenoble.html|134
193 Avenue Isaac Newton, Centre Commercial Avignon Nord|84130|Le Pontet|+33 4 32 73 02 00|https://www.leroymerlin.fr/magasins/pontet-avignon-nord.html|135
25-27 Place de la Madeleine|75008|PARIS|+33 1 40 08 42 42|https://www.leroymerlin.fr/magasins/madeleine-paris-8.html|136
Boulevard des Loges, Ex Parc des Expositions|53940|Saint-Berthevin|+33 2 43 98 18 60|https://www.leroymerlin.fr/magasins/saint-berthevin-laval.html|137
2 rue Alfred Kastler|67540|OSTWALD|+33 3 88 55 12 55|https://www.leroymerlin.fr/magasins/vigie-ostwald.html|138
39 Avenue de Toulouse, ZI Bel Air, +262 262 38 15 15|97450|Saint-Louis||https://www.leroymerlin.fr/magasins/saint-louis-reunion.html|139
Route de Mezzavia, CS 60006|20167|Ajaccio|+33 4 95 24 62 24|https://www.leroymerlin.fr/magasins/ajaccio.html|140
Leroy Merlin Limoges, 18 rue Amédée Gordini, Centre commercial Family Village, Zone Nord|87280|Limoges|+33 5 55 37 59 21|https://www.leroymerlin.fr/magasins/limoges.html|141
LEROY MERLIN, 43 rue Michel Ange, Centre Commercial Duparc, +262 262 93 15 15|97438|Sainte-Marie||https://www.leroymerlin.fr/magasins/sainte-marie-la-reunion-saint-denis.html|142
Leroy Merlin, 31 rue Rue De La Héronnière, Z.A.C. De La Fontaine Au Brun|44570|Trignac|+33 2 40 45 80 80|https://www.leroymerlin.fr/magasins/trignac-saint-nazaire.html|143
3694 Route de la Baule, ZAC des Salines|44350|Guérande|+33 2 40 11 18 18|https://www.leroymerlin.fr/magasins/guerande.html|144'''

# --- BARÈME DE VENTE ---
bareme_vente_base = {
    "Chauffage Et Ventilation": 25, "Cuisine": 8, "Droguerie": 40, "Décoration": 18,
    "Electricité Et Domotique": 25, "Luminaire": 20, "Matériau De Construction": 12,
    "Menuiserie": 10, "Meuble Et Rangement": 15, "Plomberie": 15, "Quincaillerie": 50,
    "Revêtement Sols Et Murs": 15, "Salle De Bains": 10, "Terrasse Et Jardin": 5,
    "Thématique Inondation": 2, "Thématique Relooking Meuble": 10, "default": 10
}

# 3. CHARGEMENT ET TRAITEMENT DES DONNÉES

# A. CHARGEMENT PRODUITS
print("Chargement des produits...")
df_produits = pd.read_csv(io.StringIO(raw_data_produits), sep='\t')


def assigner_vente_base(row):
    return bareme_vente_base.get(row['UNIVERS'], bareme_vente_base['default'])


df_produits['vente_base'] = df_produits.apply(assigner_vente_base, axis=1)

# B. CHARGEMENT MAGASINS
print("Chargement et analyse des magasins...")
# On utilise quotechar='"' pour gérer les adresses compliquées qui contiennent des pipes ou des guillemets
df_magasins = pd.read_csv(io.StringIO(raw_data_magasins), sep='|', quotechar='"')


# C. LOGIQUE CLIMATIQUE (Basée sur le Code Postal)
def determiner_zone_climatique(code_postal):
    cp_str = str(code_postal).zfill(5)  # ex: 06000
    dept = cp_str[:2]

    # Zone Méditerranéenne (Chaud, Sec)
    if dept in ['06', '13', '83', '30', '34', '66', '2A', '2B', '20']:
        return "SUD_EST"

    # Zone Ouest / Océanique (Doux, Humide, Vent)
    elif dept in ['29', '35', '56', '22', '44', '50', '85', '17', '33', '40', '64']:
        return "OUEST"

    # Zone Nord / Est (Froid l'hiver)
    elif dept in ['59', '62', '80', '08', '51', '54', '55', '57', '67', '68', '25', '90', '70', '88']:
        return "NORD_EST"

    # Zone Montagne (Très froid l'hiver)
    elif dept in ['73', '74', '38', '05']:
        return "MONTAGNE"

    # Zone Outre-Mer (Inversion des saisons)
    elif dept.startswith('97'):
        return "OUTRE_MER"

    # Le reste (Paris, Centre, etc.) = Standard Continental
    else:
        return "STANDARD"


df_magasins['ZONE_CLIMATIQUE'] = df_magasins['code_postal'].apply(determiner_zone_climatique)
print("Répartition climatique des magasins :")
print(df_magasins['ZONE_CLIMATIQUE'].value_counts())

try:
    df_conditions = pd.read_csv(FICHIER_CONDITIONS_METEO)
    try:
        df_regles = pd.read_csv("regles_commerciales.csv")
    except FileNotFoundError:
        df_regles = pd.DataFrame(columns=['type_condition', 'evenement', 'multiplicateur'])
except FileNotFoundError as e:
    print(f"Erreur fichier manquant: {e.filename}");
    exit()

# Optimisation Règles
dict_regles = {}
if not df_regles.empty:
    for _, row in df_regles.iterrows():
        cle = (row['type_condition'], row['evenement'])
        dict_regles[cle] = row['multiplicateur']


# 4. FONCTION MÉTÉO AVANCÉE (Par Zone)
def simuler_meteo_zone(date, zone):
    jour_annee = date.timetuple().tm_yday

    # Logique Saisonnier (Hémisphère Nord par défaut)
    if zone == "OUTRE_MER":
        # Inversion des saisons pour la Réunion
        # Décalage de 180 jours approx dans la courbe cosinus
        saisonnalite = 15 * -np.cos(2 * np.pi * (jour_annee + 180) / 365) + 25
    else:
        saisonnalite = 15 * -np.cos(2 * np.pi * jour_annee / 365) + 12

    # Ajustements par Zone
    offset_temp = 0
    prob_pluie = 0.2

    if zone == "SUD_EST":
        offset_temp = 5  # Plus chaud
        prob_pluie = 0.1  # Moins de pluie
    elif zone == "NORD_EST":
        offset_temp = -2  # Plus froid
        prob_pluie = 0.3  # Plus humide
    elif zone == "MONTAGNE":
        offset_temp = -5  # Beaucoup plus froid
        prob_pluie = 0.3
    elif zone == "OUEST":
        offset_temp = 0  # Doux
        prob_pluie = 0.4  # Beaucoup de pluie (Bretagne/Normandie)

    # Calcul final
    temperature = saisonnalite + offset_temp + np.random.uniform(-4, 4)

    # Pluie (simplifié)
    pop = np.random.randint(0, 101) if np.random.rand() < prob_pluie else 0

    humidity = np.random.randint(40, 100)

    return {"temperature": temperature, "pop": pop, "humidity": humidity}


def detecter_evenement(meteo_brute, conditions):
    for _, regle in conditions.iterrows():
        if regle['champ_meteo'] in meteo_brute:
            val = meteo_brute[regle['champ_meteo']]
            if regle['seuil_min'] <= val <= regle['seuil_max']:
                return regle['type_condition']
    return "tempéré"


# 5. GÉNÉRATION DES VENTES
print(f"Démarrage de la génération... (Cible : {FICHIER_SORTIE})")
start_time = time.time()
dates = pd.date_range(start=DATE_DEBUT, end=DATE_FIN)

# On groupe les magasins par zone climatique pour optimiser (ne pas recalculer la météo pour chaque magasin)
# Structure : {'NORD_EST': [ {magasin1}, {magasin2} ], 'SUD_EST': ...}
magasins_par_zone = df_magasins.groupby('ZONE_CLIMATIQUE').apply(lambda x: x.to_dict('records')).to_dict()
produits_dict = df_produits.to_dict('records')

with open(FICHIER_SORTIE, 'w', encoding='utf-8') as f:
    # Header
    f.write("Date;ID_Magasin;Magasin_Ville;ID_Produit;Produit;Quantite_Vendue;Meteo_Zone;Temperature\n")

    compteur_lignes = 0

    for i, date in enumerate(dates):
        if i % 10 == 0:
            print(f"Traitement : {date.strftime('%Y-%m-%d')} ({i}/{len(dates)})")

        str_date = date.strftime('%Y-%m-%d')
        buffer_lignes = []

        # Pour chaque zone climatique, on tire UNE météo (cohérence régionale)
        for zone, liste_magasins_zone in magasins_par_zone.items():

            # Météo du jour pour toute la région
            meteo_zone = simuler_meteo_zone(date, zone)
            evenement_du_jour = detecter_evenement(meteo_zone, df_conditions)
            temp_du_jour = round(meteo_zone['temperature'], 1)

            # On applique cette météo à tous les magasins de la zone
            for magasin in liste_magasins_zone:
                id_mag = magasin['id_magasin']
                ville = magasin['ville']

                for produit in produits_dict:
                    type_cond = produit['TYPECONDITION']
                    multiplicateur = dict_regles.get((type_cond, evenement_du_jour), 1.0)

                    # Variation magasin/produit
                    vente_base = produit['vente_base'] * random.uniform(0.85, 1.15)
                    quantite = int(max(0, round(vente_base * multiplicateur)))

                    if quantite > 0:
                        # J'ajoute la colonne Meteo_Zone et Temp pour que tu puisses vérifier la cohérence plus tard
                        ligne = f"{str_date};{id_mag};{ville};{produit['ID_PRODUIT']};{produit['SOUSCATEGORIE']};{quantite};{zone};{temp_du_jour}\n"
                        buffer_lignes.append(ligne)
                        compteur_lignes += 1

        f.writelines(buffer_lignes)

end_time = time.time()
print("-" * 30)
print(f"TERMINÉ en {round(end_time - start_time, 2)} s")
print(f"Total : {compteur_lignes} lignes générées.")