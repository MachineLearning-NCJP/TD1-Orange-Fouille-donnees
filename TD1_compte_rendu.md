# TD 1 — Explorer et comprendre (SmartCity + projet fil rouge CO₂)

| | |
|---|---|
| **Membres du groupe** | ABRANT Julien, BALEYDIER Paul, DESGOUTTE Clément, VAZILLE Nathan |
| **Classe** | EISI 2e année — Atelier fouille de données |
| **Date** | 01/12/2026 |

**Mission** : conseiller une ville sur ses services à partir de `smartcity_residents_90.csv` (90 habitants fictifs).
**Outil d'analyse** : Orange 3.41 — workflow [TD1_SmartCity.ows](TD1_SmartCity.ows).
**Figures** : exports d'image des widgets Orange du workflow (dossier [figures](figures/)).
**Contrôle** : un script Python ([scripts/controle_td1.py](scripts/controle_td1.py)) a servi **uniquement d'outil de contrôle** pour revérifier les chiffres recopiés depuis les widgets. Toute l'analyse est faite dans Orange.

Le fichier brut n'est jamais modifié : tous les traitements (rôle de `ID`, imputation, filtres) sont faits dans le workflow.

### Le workflow

| Widget (titre dans le workflow) | Entrée | Réglage enregistré | Figure |
|---|---|---|---|
| File (ID en Meta) | `smartcity_residents_90.csv` (chemin relatif) | `ID` : type *text*, rôle *meta* | 00 |
| Data Table | File → Data | — | 01 |
| Column Statistics | File → Data | — | 02 |
| Distribution Age / Quartier / Satisfaction / Conso_energie | File → Data | variable ; largeur de classe 5 / – / 1 / 10 | 03a-d |
| Box Plot Revenu x Transport | File → Data | Variable Revenu, Subgroups Transport | 04a |
| Box Plot Distance x Quartier | File → Data | Variable Distance_travail_km, Subgroups Quartier | 04b |
| Correlations (Pearson) | File → Data | Pearson, *Impute missing values* décoché | 05 |
| Scatter Usage_app x Eco_score | File → Data | X Usage_app_ville, Y Eco_score, Color Transport | 06a |
| Scatter Distance x Conso | File → Data | X Distance_travail_km, Y Conso_energie, Color Transport | 06b |
| Desabonnement par Quartier | File → Data | Distributions : Quartier, Split by Desabonnement_service, Stack + Show probabilities | 07 |
| *Bonus* Select Rows → Correlations Voiture | File → Data | Transport is Voiture (48 lignes) | 08a-b |
| *Bonus* Impute → Column Statistics après Impute | File → Data | Average/Most frequent | 09a-b |
| Distribution Age par Quartier | File → Data | Age, largeur 5, Split by Quartier, Stack | 03e |
| Groupe Central + Velo / Sud + Bus / Est + Voiture → Médiane groupe… | File → Data | Select Rows (Quartier is … **et** Transport is …) → Column Statistics | 10a-f |

---

## 1. File et Data Table

![File](figures/00_file_id_meta.png)

- Import du CSV (séparateur point-virgule reconnu automatiquement) → **90 instances, 11 colonnes**, 0,4 % de valeurs manquantes (panneau *Info* du widget File, et Data Table : 90 lignes).
- **`ID` est passé en Meta** dans le tableau *Columns* du widget File (double-clic → Role = meta). Je l'ai aussi mis en **type *text*** : dans Orange 3.41, le widget Correlations prend en compte les métas **numériques**. Avec `ID` en méta numérique, il calculait encore 28 paires au lieu de 21, dont des corrélations sans aucun sens comme ID / Distance. En type texte, `ID` reste visible dans Data Table mais n'entre plus dans aucun calcul.
- *Remarque* : le panneau *Info* de File affiche « 0 meta attributes » parce qu'il décrit le fichier tel qu'il est lu, avant les modifications de la colonne *Role*. La sortie du widget contient bien `ID` en méta (Data Table : 10 variables + 1 méta).
- Tous les widgets d'analyse sont reliés à **File → Data** (jeu complet) et non à *Data Table → Selected Data*. Sans sélection dans Data Table, cette dernière sortie serait vide ou partielle.

![Data Table](figures/01_data_table.png)

## 2. Column Statistics

![Column Statistics](figures/02_column_statistics.png)

Valeurs lues dans **Column Statistics** (la colonne *Dispersion* d'Orange est le **coefficient de variation** pour les variables numériques et l'**entropie** pour les variables catégorielles) :

| Variable | Moyenne | Médiane | Dispersion (CV) | Min | Max | Manquants |
|---|---|---|---|---|---|---|
| Age | 43,72 | 42 | 0,27 | 24 | 67 | 0 |
| Revenu | 3 122,95 | 3 150 | 0,11 | 2 350 | 3 800 | **2 (2 %)** |
| Distance_travail_km | 12,34 | 11 | 0,51 | 3 | 31 | 0 |
| Conso_energie | 125,43 | 133 | 0,24 | 71 | 182 | 0 |
| Usage_app_ville | 14,49 | 13 | 0,63 | 2 | 36 | 0 |
| Eco_score | 65,07 | 62 | 0,22 | 40 | 93 | **1 (1 %)** |

**Satisfaction** est une **note ordinale** : je ne calcule pas de CV dessus, et la moyenne (6,56) n'est donnée qu'à titre indicatif. Je retiens la **médiane = 6**, **Q1 = 6, Q3 = 7** (à lire dans Box Plot en choisissant la variable Satisfaction ; revérifiés par le script de contrôle), le minimum 4, le maximum 9 et **1 valeur manquante**. L'échelle n'est pas documentée ; une note sur 10 est probable mais pas certaine.

Variables catégorielles (Column Statistics, colonne *Mode*, et Distribution Quartier) : Quartier = 20 / 20 / 20 / 20 et **Ouest = 10** ; Transport majoritaire = **Voiture (48)** ; Desabonnement_service : **22 « Oui » sur 90 (24 %)**.

Lecture :
- **Dispersion** : Revenu est homogène (CV 0,11). Usage_app_ville (0,63) et Distance (0,51) sont les plus dispersées : les comportements diffèrent fortement d'un habitant à l'autre.
- **Mode** : pour une variable continue avec n = 90, le mode n'a pas grand sens. Orange affiche une seule valeur (ex. 4 pour Usage_app_ville), alors que plusieurs valeurs sont aussi fréquentes : c'est du **hasard d'échantillonnage**, pas un indice de multimodalité. La multimodalité se lit sur les **histogrammes** (partie 3).
- Asymétrie : pour Age, la moyenne est supérieure à la médiane (43,7 > 42), donc légère asymétrie à droite. Pour Conso_energie, la moyenne est inférieure à la médiane (125 < 133).

### Valeurs manquantes (4 cellules sur 990 = 0,4 % ; 4 lignes)

| ID | Quartier | Transport | Variable manquante |
|---|---|---|---|
| 9 | Central | Vélo | Revenu |
| 30 | Sud | Bus | Revenu |
| 86 | Est | Voiture | Satisfaction |
| 90 | Est | Voiture | Eco_score |

**Traitement discuté (sans toucher au fichier brut)** :
1. **Pour l'exploration : les conserver.** Correlations (avec *Impute missing values* décoché), Box Plot et Scatter Plot ignorent simplement la ligne concernée ; l'impact est négligeable (n = 88 ou 89).
2. **Supprimer les 4 lignes** : on perdrait 4,4 % des habitants, dont **2 des 22 désabonnés** (ID 86 et 90). Ce groupe est central pour l'analyse, donc je déconseille cette option.
3. **Imputer**, si un modèle l'exige. Je retiens **une seule règle : la médiane du groupe Quartier × Transport** de la personne. Le widget Impute ne propose pas de médiane par groupe ; je l'obtiens donc dans Orange avec une branche par groupe : *Select Rows* (Quartier is … **et** Transport is …) → *Column Statistics*, colonne *Median* (figures 10a à 10f) :

| ID | Groupe (Select Rows) | Lignes du groupe | Individus connus | Valeur proposée (Column Statistics) | Fiabilité |
|---|---|---|---|---|---|
| 9 | Central / Vélo | 5 | **4** | Revenu 2 525 € | fragile (groupe de 4) |
| 30 | Sud / Bus | 12 | 11 | Revenu 2 950 € | correcte |
| 86 | Est / Voiture | 20 | 19 | Satisfaction 5 | correcte |
| 90 | Est / Voiture | 20 | 19 | Eco_score 52 | correcte |

| Groupe Central + Vélo | Médiane du groupe |
|---|---|
| ![Select Rows Central Velo](figures/10a_select_rows_central_velo.png) | ![Médiane Central Velo](figures/10b_mediane_central_velo.png) |

| Groupe Sud + Bus | Médiane du groupe |
|---|---|
| ![Select Rows Sud Bus](figures/10c_select_rows_sud_bus.png) | ![Médiane Sud Bus](figures/10d_mediane_sud_bus.png) |

| Groupe Est + Voiture | Médiane du groupe |
|---|---|
| ![Select Rows Est Voiture](figures/10e_select_rows_est_voiture.png) | ![Médiane Est Voiture](figures/10f_mediane_est_voiture.png) |

4. **Test dans Orange (bonus 8)** : une branche séparée *File → Impute (Average/Most frequent) → Column Statistics*. Après imputation, il n'y a plus aucune valeur manquante. Les moyennes ne changent pas, puisqu'on ajoute la moyenne elle-même. Les médianes bougent un peu : Revenu passe de 3 150 à 3 136,48 et Eco_score de 62 à 62,5. Or la moyenne globale (3 123 €) attribuée au cycliste ID 9 est très éloignée de son groupe (≈ 2 525 €). C'est pourquoi la médiane par groupe est préférable.

![Impute](figures/09a_impute.png)
![Column Statistics après Impute](figures/09b_column_statistics_apres_impute.png)

## 3. Distributions et Box Plot

| Age (largeur 5) | Quartier |
|---|---|
| ![Age](figures/03a_distrib_age.png) | ![Quartier](figures/03b_distrib_quartier.png) |
| **Satisfaction (largeur 1)** | **Conso_energie (largeur 10)** |
| ![Satisfaction](figures/03c_distrib_satisfaction.png) | ![Conso](figures/03d_distrib_conso.png) |

- **Age** : de 24 à 67 ans, pic de 15 personnes entre 35 et 40 ans. Au-delà, l'histogramme global montre un **plateau de seniors** plutôt qu'un vrai second pic (8, 8 puis 10 personnes par tranche de 5 ans entre 50 et 65 ans), puis une traîne. Découpé par Quartier (figure 03e), il montre que ce plateau correspond presque entièrement à l'**Est** : ses habitants ont tous entre 56 et 67 ans.

![Age par Quartier](figures/03e_distrib_age_par_quartier.png)
- **Quartier** : 4 quartiers à 20 habitants, **Ouest sous-représenté (10)**. Les comparaisons avec l'Ouest sont donc à prendre avec prudence.
- **Satisfaction** : très concentrée sur 6-7, extrêmes 4 et 9.
- **Conso_energie** : l'histogramme montre **plusieurs paliers**, avec un pic à 70-80 (télétravail/vélo) et un pic plus haut à 140-150 (voiture). Cette forme **multimodale** suggère des sous-populations, ce que confirment les box plots et les scatter plots.

![Box Plot Revenu x Transport](figures/04a_boxplot_revenu_transport.png)
![Box Plot Distance x Quartier](figures/04b_boxplot_distance_quartier.png)

Valeurs lues dans **Box Plot** (moyenne ± écart-type au-dessus de chaque boîte ; Q1, médiane, Q3 en dessous) :

| Revenu par Transport | Q1 | Médiane | Q3 | Moyenne |
|---|---|---|---|---|
| Vélo (n = 4) | 2 400 | 2 525 | 2 650 | 2 525 |
| Télétravail (10) | 2 825 | 3 150 | 3 275 | 3 050 |
| Bus (26) | 2 890 | 3 000 | 3 555 | 3 150 |
| Voiture (48) | 3 050 | 3 190 | 3 320 | 3 173 |

*Les effectifs sont ceux des revenus connus : Box Plot ignore les deux revenus manquants, donc Vélo compte 4 valeurs au lieu de 5 (ID 9) et Bus 26 au lieu de 27 (ID 30).*

| Distance par Quartier | Q1 | Médiane | Q3 | Moyenne |
|---|---|---|---|---|
| Ouest | 5,5 | 6 | 6,5 | 6,1 |
| Central | 5,5 | 7 | 8 | 6,6 |
| Est | 9 | 10 | 11 | 9,9 |
| Sud | 12,5 | 14 | 15,5 | 13,95 |
| Nord | 18,5 | **21,5** | 24,5 | 22,05 |

*(Orange calcule les quartiles avec une interpolation légèrement différente de celle d'Excel ou pandas : écart de quelques unités sur Q1/Q3.)*

Lecture :
- Le **Nord** est nettement le quartier le plus éloigné du travail (ANOVA affichée par Box Plot : p < 0,001). Les cyclistes ont un revenu plus faible (ce sont des jeunes du Central) ; pour les autres modes, les revenus sont proches.
- **Valeurs atypiques** (règle 1,5 × IQR), justifiées une par une :
  - Distance **29 km (ID 14)** et **31 km (ID 17)** : atypiques **sur l'ensemble des 90 habitants** (Q1 = 8, Q3 = 16, borne haute 28 km), mais **pas dans leur quartier**. Dans le Nord, Q1 = 18,5 et Q3 = 24,5 (figure 04b), soit une borne haute de 24,5 + 1,5 × 6 = 33,5 km : la moustache du Nord va jusqu'à 31 km sans point isolé. Ces distances sont donc normales pour un habitant du Nord, et je les garde.
  - Revenu **3 800 € (ID 17)** parmi les automobilistes : 53 ans, or le revenu augmente avec l'âge (r = +0,70). Valeur plausible, je la garde.
  - Revenu **2 620 € (ID 69)** parmi les automobilistes : c'est au contraire **le plus jeune automobiliste (27 ans)** du Nord. Un revenu bas est cohérent avec son âge, pas avec un âge élevé. Valeur plausible, je la garde.
  - Aucune de ces valeurs n'est une erreur de saisie. Le groupe de référence change tout : les **distances** ne sont atypiques qu'**en absolu** et redeviennent normales dans leur quartier, alors que les **revenus** ne sont atypiques qu'**à l'intérieur du groupe Voiture** (ils restent dans la plage habituelle sur l'ensemble des habitants).
- Pour Satisfaction, l'IQR vaut 1 (Q1 = 6, Q3 = 7). La règle signalerait alors 14 « atypiques » (toutes les notes 4 et 9), qui sont simplement les extrêmes d'une échelle courte : c'est un **artefact de la méthode**.

## 4. Correlations (Pearson)

![Correlations](figures/05_correlations_pearson.png)

Widget **Correlations**, type *Pearson correlation*, *Impute missing values* **décoché** (lignes incomplètes ignorées), 21 paires (7 variables numériques) :

| Paire | Pearson (Correlations) | Spearman (contrôle) | n |
|---|---|---|---|
| Conso_energie / Eco_score | **−0,973** | −0,956 | 89 |
| Usage_app_ville / Eco_score | **+0,957** | +0,948 | 89 |
| Usage_app_ville / Satisfaction | **+0,916** | +0,916 | 89 |

*Spearman : chiffres du script de contrôle ; on peut les retrouver en passant le widget sur « Spearman correlation »* : les valeurs sont très proches de Pearson. Les relations sont donc **monotones** et ne tiennent pas à quelques points extrêmes.

Autres relations du widget : Conso / Usage_app −0,920 ; Satisfaction / Eco_score +0,910 ; Distance / Conso +0,818 ; Age / Satisfaction −0,787 ; Age / Usage_app −0,702 ; Age / Revenu +0,697.

⚠️ **Une corrélation ne prouve pas une causalité.** Le **mode de transport et le quartier** jouent ici le rôle de **facteur confondant** : les automobilistes (Nord, Est) consomment plus, utilisent peu l'appli, ont un éco-score et une satisfaction faibles, et les télétravailleurs et cyclistes l'inverse. L'appli ne rend pas forcément « écolo » : il se peut aussi que les habitants déjà écolos l'utilisent davantage.

**Bonus 7 : corrélation globale et corrélation dans un groupe** (*Select Rows* Transport = Voiture → Correlations) :

![Select Rows](figures/08a_select_rows_voiture.png)
![Correlations Voiture](figures/08b_correlations_voiture.png)

Chez les 48 automobilistes, Usage_app / Eco_score ne vaut plus que **+0,679** (contre +0,957 sur tout le jeu), et Conso / Eco_score −0,810 (contre −0,973). Une grande partie de la corrélation globale vient donc de **l'écart entre les groupes de transport**, et non de la relation à l'intérieur de chaque groupe. C'est le mécanisme du **paradoxe de Simpson** : un regroupement peut renforcer, affaiblir, voire inverser une corrélation.

## 5. Scatter Plot

![Scatter Usage x Eco](figures/06a_scatter_usage_eco.png)

**X = Usage_app_ville, Y = Eco_score, Color = Transport** :
- Les quatre profils forment des **nuages séparés** le long d'une diagonale : Voiture en bas à gauche (usage 2-14, éco-score 40-64), puis Bus (usage 14-25, éco-score 65-86), puis Vélo et Télétravail en haut à droite (usage 26-36, éco-score 83-93).
- **Recouvrements** : Vélo et Télétravail se chevauchent (usage 28-30) ; Bus et Voiture se touchent vers usage 14 / éco-score 63-65 (habitants du Sud).
- Dans le groupe **Télétravail**, les points sont **parfaitement alignés (r = 1,00)**. Une relation parfaite n'existe pas dans des données réelles : c'est le signe que le jeu est **synthétique** (voir Limites). Chez les automobilistes, la relation est bien plus lâche (r = 0,68), avec deux sous-groupes, Nord et Est.
- **Points absents** : Orange l'indique en bas du widget (*« Points with missing 'Usage_app_ville' or 'Eco_score' are not displayed »*). Ici, 1 point manque : l'ID 90, dont l'Eco_score est manquant.

![Scatter Distance x Conso](figures/06b_scatter_distance_conso.png)

**X = Distance_travail_km, Y = Conso_energie, Color = Transport** (r = +0,818) :
- La relation est croissante, mais **à distance égale, la consommation dépend du transport** : vers 9-10 km, un automobiliste de l'Est consomme environ 145, contre environ 105 pour un usager du bus.
- Bus et Voiture se recouvrent en distance (8-15 km) mais se séparent nettement en consommation.
- Aucun point absent : ces deux variables n'ont pas de valeur manquante.

## 6. Application au projet fil rouge

### Projet : émissions de CO₂ des véhicules (catalogue de mars 2015)

*Rendu d'origine du groupe : [fil_rouge/Rendu TD1 - Analyse exploratoire CO2.pdf](fil_rouge/Rendu%20TD1%20-%20Analyse%20exploratoire%20CO2.pdf). Il a été complété lors de l'agrégation : workflow, captures, licence, dictionnaire des colonnes, bilan qualité. Les compléments apportés aux constats sont signalés par ➕.*

Après la prise en main d'Orange sur SmartCity, nous avons appliqué la même démarche à notre projet dans un workflow dédié, [fil_rouge/TD1_CO2.ows](fil_rouge/TD1_CO2.ows). Le CSV est placé à côté et référencé en chemin relatif. Les figures sont des exports des widgets de ce workflow ([fil_rouge/figures](fil_rouge/figures/)).

**Question** : comment les émissions déclarées de CO₂ varient-elles selon l'énergie, la puissance et la masse des véhicules du catalogue de mars 2015 ?

#### Sources

| | |
|---|---|
| Source | Catalogue ADEME/UTAC, « Émissions de CO₂ et de polluants des véhicules commercialisés en France » — [data.gouv.fr](https://www.data.gouv.fr/datasets/emissions-de-co2-et-de-polluants-des-vehicules-commercialises-en-france) |
| Producteur | ADEME |
| Licence | **Licence Ouverte / Open Licence (Etalab)** — code `fr-lo` indiqué sur la page data.gouv.fr |
| Date | Édition de **mars 2015** (fichier `fic_etiq_edition_40-mars-2015.csv`) |
| Préparation | CSV nettoyé lors du TP précédent — [notebook et documentation du nettoyage](https://github.com/MachineLearning-NCJP/Atelier-01#données-thème-et-questions) |
| Unité statistique | une **variante** de véhicule (une ligne = une variante du catalogue, pas une vente) |
| Dimensions | 20 880 lignes × 26 colonnes brutes → **20 824 variantes × 12 colonnes** analysées (`vehicules_analyse_conso_co2.csv`) |

**Les 12 colonnes** (type dans Orange, lu dans le widget File) :

| Colonne | Type / rôle Orange | Signification | Unité |
|---|---|---|---|
| `cnit` | texte, méta | Code national d'identification du type. **Pas un identifiant unique** : 20 763 codes pour 20 824 lignes (voir bilan qualité) | — |
| `lib_mrq_doss` | catégorielle (45 valeurs) | Marque | — |
| `lib_mod_doss` | texte, méta (434 valeurs) | Modèle commercial | — |
| `energ` | catégorielle (12 valeurs) | Code énergie (nomenclature ADEME) : GO gazole, ES essence, EH hybride essence non rechargeable, GH hybride gazole non rechargeable, EE hybride rechargeable essence, GN gaz naturel, ES/GN et GN/ES bicarburation essence-GNV, ES/GP et GP/ES bicarburation essence-GPL, FE superéthanol E85, GL hybride rechargeable gazole | — |
| `hybride` | catégorielle (oui / non) | Motorisation hybride | — |
| `typ_boite_nb_rapp` | catégorielle (15 valeurs) | Type de boîte (A automatique, M manuelle, V variation continue, D : code non documenté dans nos sources) et nombre de rapports ; quelques codes à vérifier (voir bilan qualité) | — |
| `puiss_admin` | numérique | Puissance administrative (fiscale) | CV |
| `puiss_max` | numérique | Puissance maximale du moteur | kW |
| `masse_ordma_min` | numérique | Masse en ordre de marche, minimale | kg |
| `masse_ordma_max` | numérique | Masse en ordre de marche, maximale (selon équipements) | kg |
| `conso_mixte` | numérique | Consommation de carburant en cycle mixte d'homologation | l/100 km |
| `co2_mixte` | numérique | Émissions de CO₂ en cycle mixte d'homologation | g/km |

#### Bilan qualité

![File CO2](fil_rouge/figures/co2_00_file.png)
![Data Table CO2](fil_rouge/figures/co2_01_data_table.png)
![Column Statistics CO2](fil_rouge/figures/co2_02_column_statistics.png)

- **Valeurs manquantes** *(Column Statistics, colonne Missing)* : **0 % sur les 10 variables**, et les deux métas texte sont renseignées. C'est voulu : le nettoyage a retiré les **56 variantes électriques (EL)**, dont la consommation et le CO₂ manquaient, au lieu de leur inventer une valeur. Le sous-ensemble ne représente donc pas les véhicules électriques.
- **Doublons** *(widget Unique, regroupement sur toutes les colonnes)* : **20 824 → 20 821 lignes, soit 3 doublons exacts**. Ce sont trois paires de **Lexus RC F**, identiques sur les 12 colonnes retenues. D'après la documentation du nettoyage, le fichier complet à 26 colonnes ne contient aucun doublon exact : ces lignes diffèrent donc par des colonnes non retenues. Nous les gardons, car il s'agit bien de variantes distinctes du catalogue.

  ![Unique](fil_rouge/figures/co2_08_unique_doublons.png)
- **Identifiant `cnit` non unique** *(Column Statistics ne le montre pas, car c'est une méta texte ; comptage vérifié par le script de contrôle)* : **20 763 codes distincts pour 20 824 lignes**. **122 lignes** partagent leur code avec au moins une autre, soit 61 lignes « en trop ». Plusieurs variantes peuvent donc avoir le même type homologué : `cnit` ne sert pas de clé pour identifier une ligne.
- **Codes de boîte à vérifier** *(Distributions ou Column Statistics sur `typ_boite_nb_rapp`)* : en plus de **D** (non documenté), on trouve **`V .`** (24 lignes), qui ressemble à une saisie incomplète, ainsi que **`V 0`** (468) et **`A 0`** (36). Ces deux derniers sont probablement une convention : une boîte à variation continue n'a pas de nombre fixe de rapports. Nous les gardons tels quels, car la variable ne sert à aucun de nos constats ; il faudrait les documenter avant de l'utiliser.
- **Valeurs atypiques de `co2_mixte`** *(Box Plot global → règle 1,5 × IQR → Select Rows « co2_mixte is outside 35 – 267 »)* : Q1 = 122 et Q3 = 180 (Box Plot), donc IQR = 58 et des bornes de 35 et 267 g/km. **433 variantes (2,1 %)** sont hors de ces bornes :
  - **2 en bas** (13 et 27 g/km) : des hybrides rechargeables essence (EE), la BMW i3 et l'Opel Ampera ;
  - **431 en haut**, surtout en **essence (407)** : des sportives et des véhicules haut de gamme (Mercedes-Benz, Ferrari, Lexus, Lamborghini…), d'une puissance médiane de 405 kW.

  Ce sont des valeurs **réelles du catalogue, pas des erreurs** : nous les conservons. *(Répartition par énergie lue dans Distributions ; marques et puissance médiane revérifiées par le script de contrôle.)*
- **Déséquilibre des classes** *(Distributions `energ`, tri par fréquence)* : **GO 12 675 (60,9 %)**, **ES 6 934 (33,3 %)**. Les 10 autres énergies réunies font 5,8 % (EH 546, GH 386, EE 90, GN 61, ES/GN 52, GN/ES 36, ES/GP 21, GP/ES 21, FE 1, GL 1). Les comparaisons sur les petites énergies, en particulier FE et GL qui n'ont qu'une variante, ne sont pas interprétables.

| Box Plot global (quartiles) | Atypiques par énergie |
|---|---|
| ![Box Plot global](fil_rouge/figures/co2_05b_boxplot_co2_global.png) | ![Atypiques par énergie](fil_rouge/figures/co2_10_atypiques_par_energie.png) |

![Select Rows atypiques](fil_rouge/figures/co2_09_select_rows_atypiques.png)

*Select Rows « co2_mixte is outside 35 – 267 » : la barre d'état indique 433 lignes en sortie sur 20,8 k en entrée.*

![Effectifs par énergie](fil_rouge/figures/co2_04_effectifs_energie.png)

#### Trois constats chiffrés

1. **Émissions dans le catalogue** *(Distributions `co2_mixte`, largeur de classe 10 g/km — figure 1 ; Column Statistics)*. La médiane est de **147 g CO₂/km** et la moyenne de **154,58 g/km**. Les valeurs vont de 13 à 398 g/km. La tranche la plus fréquente est **120 à moins de 130 g/km**.
   ➕ La moyenne dépasse la médiane : la distribution est **asymétrique à droite**, avec une traîne de variantes très émettrices au-delà de 267 g/km (les 431 atypiques hautes).
2. **Essence et gazole** *(Box Plot `co2_mixte` × `energ` — figure 2)*. La médiane est de **153 g/km pour l'essence (ES)** et de **148 g/km pour le gazole (GO)**. Les 50 % centraux se recouvrent de **130 à 176 g/km** (GO : Q1 = 119, Q3 = 176 ; ES : Q1 = 130, Q3 = 207).
   ➕ Les **moyennes** s'écartent davantage (ES 170,96 ± 54,22 contre GO 148,42 ± 34,35) : l'essence est plus dispersée, et c'est elle qui concentre les variantes très émettrices (407 des 431 atypiques hautes). Les hybrides non rechargeables (EH 139, GH 109 g/km de médiane) et surtout rechargeables (EE : 50 % centraux entre 53 et 65 g/km) se situent nettement plus bas.
3. **Puissance et masse** *(Correlations, Pearson, 15 paires — figure 3)*. Le CO₂ déclaré est positivement corrélé à la **puissance maximale (r = 0,647)** et à la **masse minimale en ordre de marche (r = 0,625)**. Sa corrélation avec la **consommation mixte** vaut **0,976**.
   ➕ Ce dernier chiffre est presque **une relation de définition** : le CO₂ d'homologation se calcule à partir du carburant consommé sur le même cycle. Il confirme la cohérence des données mais n'apprend rien. La puissance fiscale (r = 0,708) a historiquement intégré le CO₂ dans son calcul ; ce n'est donc pas non plus un facteur indépendant.

#### Visualisations Orange

![Figure 1 — Distribution du CO₂](fil_rouge/figures/co2_03_distribution_co2.png)

*Figure 1. Distribution du CO₂ déclaré pour 20 824 variantes, par tranches de 10 g/km (widget Distributions).* **Pourquoi ce choix** : l'histogramme montre en une seule image où se concentre le catalogue (100-200 g/km) et la traîne des variantes très émettrices.

![Figure 2 — Box Plot par énergie](fil_rouge/figures/co2_05_boxplot_co2_energie.png)

*Figure 2. Box Plot de `co2_mixte` par énergie, toutes énergies (widget Box Plot, Subgroups = energ).* **Pourquoi ce choix** : il compare les énergies sur leur médiane, leurs quartiles et leur dispersion. On y voit à la fois le fort recouvrement entre essence et gazole et le décalage des hybrides. *Le widget n'affiche pas de test ANOVA, car deux énergies (FE, GL) n'ont qu'une seule variante.*

![Figure 3 — Correlations](fil_rouge/figures/co2_06_correlations.png)

*Figure 3 (appui du constat 3). Liste Pearson du widget Correlations : 6 variables numériques, 15 paires.*

![Scatter puissance x CO2](fil_rouge/figures/co2_07_scatter_puissance_co2.png)

*Complément au constat 3 (Scatter Plot, X = puiss_max, Y = co2_mixte, couleur = energ). La relation est croissante mais très dispersée : à puissance égale, le CO₂ varie fortement selon l'énergie et le modèle, ce qui est cohérent avec un r de 0,647 seulement. Le gazole (GO) reste presque entièrement sous 300 kW, tandis que les variantes plus puissantes et les plus émettrices sont surtout à essence (ES). Les hybrides rechargeables (EE) restent sous 100 g/km quelle que soit leur puissance.*

#### Deux pistes d'action

1. **Comparer des variantes à usage comparable.**
   *Observé* : le CO₂ augmente avec la puissance et la masse (r ≈ 0,63-0,65), et l'énergie seule départage peu essence et gazole.
   *Proposé* : pour choisir un véhicule, comparer les émissions déclarées au sein d'une même famille, ou entre variantes de masse et de puissance proches.
2. **Documenter l'usage réel du parc.**
   *Observé* : le catalogue donne des émissions **par kilomètre**, et chaque variante y compte autant, quels que soient ses ventes ou son usage.
   *Supposé* : pour prioriser des actions, il faut connaître la composition du parc et le kilométrage annuel, afin d'estimer les émissions sur une année.

#### Limites

- Le catalogue date de **mars 2015** ; les véhicules plus récents n'y figurent pas.
- Chaque variante a **le même poids**, indépendamment de ses ventes ou de son usage : ce n'est pas une image du parc roulant.
- Ce sont des **valeurs d'homologation**, pas des émissions mesurées en conditions réelles.
- Les corrélations décrivent des **associations dans ce catalogue**, sans en établir la cause. ➕ Une corrélation simple ne regarde que deux variables à la fois : elle ne tient compte ni de l'énergie ni des autres caractéristiques du véhicule. Par exemple, une partie du lien entre puissance et CO₂ peut venir de ce que les variantes puissantes sont plus souvent à essence. Puissance et masse, en revanche, sont peu liées entre elles dans ce catalogue (r = 0,214, widget Correlations) : ce sont deux tendances distinctes, et non un même effet compté deux fois.
- ➕ Les **56 variantes électriques (EL)** ont été retirées, et les rares hybrides rechargeables (EE, GL) sont très peu nombreux : l'analyse décrit surtout les véhicules thermiques. Plusieurs énergies ont des effectifs trop faibles pour être comparées.

## Annexe — Synthèse SmartCity (même démarche appliquée au jeu d'entraînement)

**Sources et qualité** : un CSV, 90 individus fictifs, 11 variables ; 4 valeurs manquantes (0,4 %) ; pas de doublon d'ID ; valeurs atypiques plausibles ; Ouest et Vélo sous-représentés (10 et 5 individus) ; aucune unité documentée pour Conso_energie, Usage_app_ville et Eco_score, ni échelle pour Satisfaction.

**Constats chiffrés**
1. *(Distributions Quartier × Desabonnement)* **80 % des habitants de l'Est se désabonnent** (16 sur 20), contre 25 % au Nord, 5 % au Sud et 0 % au Central et à l'Ouest.
2. *(Correlations)* L'usage de l'appli va de pair avec la satisfaction (r = +0,916) et l'éco-score (r = +0,957), mais la relation est bien plus faible à l'intérieur du groupe Voiture (r = +0,679, Select Rows).
3. *(Box Plot / Scatter)* La consommation dépend surtout du transport et de la distance : r(Distance, Conso) = +0,818, et le Nord a une distance médiane de 21,5 km.

![Désabonnement par quartier](figures/07_desabonnement_par_quartier.png)

**Visualisations retenues** : le scatter Usage_app × Eco_score coloré par Transport, parce qu'il montre en un seul graphique les profils et le facteur confondant ; le désabonnement par quartier (Distributions empilées en probabilités), parce qu'il localise immédiatement le problème.

**Recommandations / hypothèses**
1. *Observé* : les désabonnés sont tous automobilistes, âgés (58 ans en moyenne) et utilisent peu l'appli. *Supposé* : un accompagnement à l'appli à l'Est (ateliers, interface simplifiée) réduirait le désabonnement. Il faudrait le tester par un pilote avec groupe témoin.
2. *Observé* : le Nord fait les plus longs trajets et n'y circule qu'en voiture. *Supposé* : une offre parkings-relais + bus express ou du covoiturage via l'appli ferait baisser la consommation. Indicateur à suivre : la Conso_energie moyenne du Nord.

**Limites** : les données sont **synthétiques** (r = 1,00 exactement dans le groupe Télétravail, des nuages presque parfaitement alignés) ; l'échantillon est petit (90) et déséquilibré (Vélo n = 5) ; quartier, transport et âge sont confondus (tout l'Est = seniors en voiture) ; l'étude est transversale (un seul instant) ; une corrélation ne prouve pas une causalité.

---

### Fichiers du rendu
- `TD1_SmartCity.ows` — workflow Orange ; le CSV est référencé en **chemin relatif** (il doit rester dans le même dossier que le `.ows`).
- `smartcity_residents_90.csv` — copie non modifiée du fichier brut fourni pour le TD.
- `SHA256SUMS` — empreintes SHA-256 des deux CSV, pour vérifier qu'ils n'ont pas été modifiés. Celle de `smartcity_residents_90.csv` est identique à celle du fichier distribué en cours. Celle de `fil_rouge/vehicules_analyse_conso_co2.csv` est identique à celle de `donnees_nettoyees/vehicules_analyse_conso_co2.csv` dans le dépôt [Atelier-01](https://github.com/MachineLearning-NCJP/Atelier-01). Vérification sous Windows : `Get-FileHash <fichier>` ; sous Linux ou macOS : `sha256sum -c SHA256SUMS`.
- `figures/` — exports d'image des widgets du workflow.
- `fil_rouge/TD1_CO2.ows` — workflow Orange du projet CO₂, avec `fil_rouge/vehicules_analyse_conso_co2.csv` à côté (chemin relatif).
- `fil_rouge/figures/` — exports des widgets du workflow CO₂.
- `fil_rouge/Rendu TD1 - Analyse exploratoire CO2.pdf` — rendu d'origine du groupe sur le projet CO₂.
- `scripts/controle_td1.py` — outil de contrôle des chiffres, pour SmartCity et pour le projet CO₂ (facultatif, ne fait pas partie de l'analyse). Lancement depuis `scripts/` : `python controle_td1.py ../smartcity_residents_90.csv ../fil_rouge/vehicules_analyse_conso_co2.csv`.
