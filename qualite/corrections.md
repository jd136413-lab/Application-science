# Corrections appliquées (et leur effet)

## 25/11/2026 (faites à la main avec Maxime, avant le suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Notes d'équipe affichées (« à vérifier avant publication ») | Filtre programme `NOTE_REDACTEUR` + règle courte dans les consignes | 26/11 matin : aucune (+) |
| Limites sur une étape passée | Filtre `date_passee` + règle courte | à mesurer |
| Résumés écrits pour des événements déjà passés | Plus de résumé si la date est passée ou si le lancement est parti | à mesurer |
| « En chiffres » absent (1 fiche sur 4) | Alerte au relecteur si les sources ont ≥ 4 chiffres + consigne « 2 à 4 lignes dès que… » | 26/11 matin : 4 fiches sur 4, critère 0,25 → 0,875 (+) |
| Unités anglo-saxonnes, mois sans année | Alerte au relecteur `UNITES_US` + règle UNITÉS | à mesurer |
| Fiche vide renvoyée par le tri (Shenzhou-24 perdu) | Un nouvel essai | pas de fiche vide ce matin (=) |
| Répétitions « En pratique » / « En bref » (À venir) | Le rédacteur réécrit « En pratique » (0 à 3 lignes utiles) | à mesurer |

## 26/11/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Fusée dite « en développement » alors qu'elle a déjà volé (Longue Marche 12 le 25/11, Ariane 6 le 26/11) | `a_venir_blocs.py` : la fiche du lancement donne au rédacteur le nombre de vols de la fusée ; si le texte dit « en développement » alors qu'elle a volé, alerte au relecteur. Aucune ligne ajoutée aux consignes. | 26/11 soir : pas encore mesurable (la carte Longue Marche 12 n'a pas été réécrite) |

## 26/11/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Limite passe-partout ajoutée par le programme alors que la fiche a déjà de vraies limites (planeur 25/11, scanner IA 26/11 matin, main bionique et rein de porc 26/11 soir) | `fiche_blocs.py` (`pour_la_base`) : avec 2 vraies limites ou plus, plus de phrase « cause ou lien » ni « durée de vie / commercialisation » en plus. Les phrases « effets indésirables », « nombre de personnes », « disponibilité » restent. | 27/11 matin : fiche Lune à 2 limites sans phrase ajoutée (+) ; la phrase reste sur les fiches à 1 limite (corrigé ce jour) |
| Même information dans le chapô et un paragraphe des cartes À venir (Gravity-2, Jupiter, Bourget, KAIROS…) | `a_venir_blocs.py` (`_nettoyer`) : alerte « répétition » au relecteur quand deux textes de la carte partagent 6 mots de suite (même test que pour les fiches). Essai sur les 38 cartes en base : 6 signalées, toutes à raison. Aucune ligne ajoutée aux consignes. | 27/11 matin : 0 répétition de 6 mots dans les 4 cartes réécrites (Économie cartes 0,56, à confirmer) |

## 27/11/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Limite « Ni durée de vie ni date de commercialisation » ajoutée alors qu'elle fait double emploi (micropuce UV : « aucun produit n'est annoncé » ; BN-800 : paragraphe « à quoi servirait » déjà écrit) — 4 passages sur 4 | `fiche_blocs.py` (`pour_la_base`) : pas de phrase « non précisé » si la fiche a déjà le paragraphe correspondant, ni de phrase « commercialisation » si une limite parle déjà de produit, de commercialisation ou de durée de vie. Aucune ligne de consigne. | 27/11 soir : = (la phrase revient : PVC, « production à grande échelle » non reconnu ; cyclones, logiciel) — complété le 27/11 soir |

## 27/11/2026 (demande de Maxime : corrections de texte en autonomie)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Carte Terran R : « entièrement réutilisable », « imprimée en 3D » (dépassé) | 3 remplacements de texte en base via `corrections_texte.json` | appliqué (3/3) |

## 27/11/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Limite « Ni durée de vie ni date de commercialisation » encore ajoutée (PVC : « production à grande échelle » déjà dite ; cyclones : modèle d'IA, « durée de vie » sans objet) — 5 passages sur 5 | `fiche_blocs.py` (`pour_la_base`) : « production », « industri », « grande échelle » comptent comme une limite produit ; pas de phrase pour un modèle d'IA ou un logiciel (repéré dans le chapô). Aucune ligne de consigne. | 28/11 matin : aucune phrase ajoutée sur 4 fiches (+ ; Limites 0,25 → 0,69, la baisse restante vient d'une remarque pour l'équipe, corrigée ce jour) |
| Paragraphe « avant » répété dans « decouverte » (texte en double dans le résumé anglais et la vidéo de la semaine) | `fiche_blocs.py` (`pour_la_base`) : « decouverte » = chapô + 1er paragraphe différent de « avant ». Format inchangé. | 28/11 matin : plus de double sur les 2 fiches qui ont un « avant » (+) |

## 28/11/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Remarque sur l'accès à la source publiée comme limite (« l'article complet n'est pas accessible dans l'extrait fourni », fiche SO2) | `fiche_blocs.py` (`limites_finales`) : nouveau motif `EXTRAIT_FOURNI` ; le bout de phrase est coupé et la vraie limite gardée (« Les résultats reposent sur des traces de pollution et des modèles. »). Essai sur les 95 limites en base : 1 seule touchée, la bonne. Aucune ligne de consigne. | 28/11 soir : aucune remarque pour l'équipe publiée sur 3 fiches (+) |
| Même remarque déjà publiée (fiche SO2) | Correction de texte en base via `corrections_texte.json` (+ traduction anglaise à refaire au prochain passage) | appliqué (1/1) |

## 28/11/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Badge « En vente » pour un essai ou un essai de labo (batterie à -50 °C ce soir, main bionique le 26/11) : 2 fiches « en_vente » sur 2 en base étaient fausses | `redaction_blocs.py` (`finaliser`) : si le rédacteur dit `en_vente` mais que le chapô ou les limites parlent de laboratoire, de prototype ou d'essai, le type devient `prototype`. Essai sur les 2 fiches en base : les 2 corrigées. Aucune ligne de consigne. | 29/11 matin : la fiche ADN (prototype) a le bon badge (+) ; les 2 fiches déjà publiées gardent leur badge (voir propositions) |
| Fausse alerte « doublon dans le calendrier » (Géminides 2026 et 2027) — et risque de retirer une vraie carte d'un événement annuel | `a_venir.py` (`verifier_doublons`) : un groupe de cartes à plus de 180 jours d'écart n'est jamais un doublon. Aucune ligne de consigne. | 29/11 matin : aucune fausse alerte (+, à confirmer) |
| Carte Shenzhou-23 : « trois astronautes de Shenzhou-23, dont un Pakistanais » | 3 remplacements de texte en base via `corrections_texte.json` | appliqué (3/3) |

## 29/11/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Chiffre creux dans l'encadré : un ordre de grandeur sans nombre (« Millions » le 28/11 matin, « Des milliers de roches » ce matin) | `fiche_blocs.py` (`chiffres_clairs`, utilisé aussi pour les cartes À venir) : nouveau motif `CHIFFRE_VAGUE` ; une valeur comme « Millions », « Des milliers… », « plusieurs centaines » est retirée (« seize fractures », « 2 millions » restent). Essai sur les 116 chiffres en base : 2 retirés, les 2 bons. Aucune ligne de consigne. | 29/11 soir : aucun ordre de grandeur vague (+) ; d'autres chiffres creux restent (« 2 types », « 2026 ») |

## 29/11/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Phrase « Ni durée de vie ni date de commercialisation » ajoutée à des travaux qui ne sont pas des produits (ailes d'avion : calculs ; module EDM : réseau de neurones ; avant : cyclones, BN-800) — récurrent depuis le 26/11 | `fiche_blocs.py` (`pour_la_base`) : pas de phrase « durée de vie » quand le chapô parle de calculs, de simulation ou de réseau de neurones. Essai sur les 33 fiches en base : la phrase serait retirée de 2 fiches (les 2 de ce soir), gardée sur les 7 autres. Aucune ligne de consigne. | 30/11 matin : aucune phrase ajoutée sur 4 fiches (+) |
| Remarque sur ce que l'agent a lu, publiée dans une limite (« … ne sont pas donnés dans la source » ce soir ; « extrait fourni » le 28/11) | `fiche_blocs.py` (`limites_finales`) : nouveau motif `DANS_LA_SOURCE` ; seuls les mots « dans la source » en fin de phrase sont retirés, la limite reste (« Les chiffres exacts … ne sont pas donnés. »). Essai sur les limites en base : 2 touchées, les 2 bonnes. Aucune ligne de consigne. | 30/11 matin : aucune remarque « dans la source » (+) |

## 30/11/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Encadré creux : un « chiffre » qui ne fait que compter ce que la description énumère (« 2 types de lésions » / « Moelle épinière et nerfs périphériques », « 2 protéines » / « AHR … et HIF-1α » ce matin ; « 2 » / « statiques et neuromorphiques » et « 2026 » / « année de publication » hier soir) | `fiche_blocs.py` (`chiffres_clairs`, aussi pour les cartes À venir) : nouvelle fonction `chiffre_creux` ; une valeur de 2 à 4 sans unité est retirée quand la description énumère exactement ce nombre d'éléments ; une année seule est retirée quand la description parle de publication. « 2 milliards d'étoiles », « 3 astronautes », « 2 CubeSats » restent. Essai sur les 133 chiffres en base : 4 retirés, les 4 visés. Aucune ligne de consigne. | 30/11 soir : aucun décompte creux dans les 4 encadrés (+ ; Chiffres 0,75 contre 0,56 ce matin) |


## 30/11/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Phrase « Ni durée de vie ni date de commercialisation » ajoutée à une démonstration en conditions réelles (véhicule UARX déjà en orbite et sous contrat ce soir ; réacteur BN-800 le 27/11) — récurrent (29/11 soir, 30/11 soir) | `fiche_blocs.py` (`pour_la_base`) : pas de phrase « commercialisation » quand le type d'étude est « demonstration ». Essai : la phrase serait retirée de 3 fiches en base (UARX, BN-800, planeur marin), gardée sur les prototypes. Aucune ligne de consigne. | 01/12 matin : pas de démonstration ce matin ; phrase gardée sur le prototype de Princeton comme prévu (= , à suivre) |
| Date de publication dans le futur (fiche SLAC : 20h45 UTC pour un article lu à 17h36) : la fiche passe devant les autres dans « Plus récent » | `main.py` (`date_article`) : une date du flux jusqu'à 12 h dans le futur est ramenée à maintenant (au-delà, c'était déjà « maintenant »). 1 seul cas en base. | 01/12 matin : aucune date future (+) |

## 01/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Carte À venir qui dit « en développement » une fusée qui a déjà volé (Longue Marche 12 le 25/11, Ariane 6 le 26/11, Ariane 62 ce matin) : l'alerte du 26/11 est transmise au relecteur, qui laisse parfois la phrase | `a_venir_blocs.py` (`_nettoyer`) : quand la source dit « Rocket flights so far » ≥ 1, la phrase contenant « en (cours de) développement » est retirée des paragraphes et des limites (un paragraphe vidé disparaît) ; l'alerte ne reste que pour le chapô. Essai sur la carte Ariane 62 : la phrase fautive est retirée, « Cette version est destinée aux missions gouvernementales… » reste ; aucune suppression si la fusée n'a jamais volé. Aucune ligne de consigne. | 01/12 soir : aucune carte réécrite ne dit « en développement » ; la carte Ariane 62 météo a été retirée par le programme (= , à suivre) |
| Ariane 62 (GPS européen) : « en cours de développement » ; carte Anthropic : titre « repousse la sortie » (le texte parle de l'entraînement) et « Nous n'y sommes pas encore » | 3 remplacements de texte en base via `corrections_texte.json` + `corriger-cartes.yml` | appliqué (3/3, vérifié en base) |

## 01/12/2026 · soir (suivi automatique)

Aucune correction appliquée. Le doublon publié (algorithme d'Anthropic, 2 fiches) est un premier cas : correction
proposée dans propositions.md. 3 corrections de texte préparées (limite OpenAI de la fiche Nature ; phrase publicitaire
Falcon 9 de la carte IM-3 ; phrase circulaire de la carte New Glenn) non appliquées : lancement de `corriger-cartes.yml`
refusé à la tâche ce soir (voir propositions).

## 02/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Phrase « Ni durée de vie ni date de commercialisation ne sont annoncées » ajoutée à un produit déjà en vente (SUV Lucid Gravity, record de 1 002 km) — 10e cas de cette phrase hors sujet depuis le 26/11 | `fiche_blocs.py` (`pour_la_base`) : la phrase « commercialisation » n'est plus ajoutée quand le type d'étude est « en_vente » (comme « demonstration » depuis le 30/11). 1 ligne modifiée, vérification verte, aucune ligne de consigne. | à mesurer sur les 4 prochains passages |
| Fautes et erreur publiées : « cela ne en fait pas » (Ergo), « du tumeur » (puce), Epsilon S « prend la suite de M-V » (carte) ; + 2 d'hier soir (fiche Nature/OpenAI, carte New Glenn) | 5 entrées ajoutées à `corrections_texte.json` (`fait: false`) | **non appliquées** : lancement de `corriger-cartes.yml` refusé à la tâche (2e passage de suite) |

## 02/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Limites des cartes À venir qui disent « fondée sur des sources (jugées) peu fiables (ou interprétées) » : statut interne du calendrier des lancements, inquiétant et inutile pour le lecteur (6 cartes sur 50, dont Nebula-1 ce soir) | `fiche_blocs.py` (`limites_finales`) : ce bout de phrase est coupé, la limite reste. 4 lignes, aucune ligne de consigne. Vérification verte. Les 6 cartes en base nettoyées par `corriger-cartes.yml`. | immédiat : 6 cartes corrigées (+) ; à confirmer sur les 4 passages suivants |
| Corrections de texte (fiches et cartes déjà publiées) | `corriger-cartes.yml` enfin lancé (refusé les 2 passages précédents) : 8 corrections appliquées — Ergo, puce multi-organes, Epsilon S, fiche Nature, New Glenn (préparées avant) ; atomoxétine « non stimulant » (fiche apnée), date du 31 janvier → « avant fin mars 2027 » (Astra), « premier test d'une fusée chinoise privée de cette taille » → phrase exacte sur la Nebula-1 | appliqué (8/8) |

## 03/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Encadré creux : une constante ou un décompte de catégories pris pour un résultat (« 0 K \| Zéro absolu… » et « 2 voies » ce matin, « 2 tissus » le 02/12 matin) — récurrent | `fiche_blocs.py` (`chiffre_creux`, aussi pour les cartes À venir) : une valeur dont la description parle du « zéro absolu », ou « 2 à 4 voies / types / sortes / formes / catégories / tissus / familles », est retirée. Essai sur les chiffres en base (fiches et cartes) : 3 retirés, les 3 visés. Aucune ligne de consigne. | à mesurer (prochains passages) |
| Fiche photonique : « silicium nitrure » (anglicisme), « 25 mdB », chapô « fourchette très large » | 3 remplacements de texte en base via `corrections_texte.json` + `corriger-cartes.yml` | appliqué (3/3) |


## 03/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Carte À venir « complétée » à chaque passage sans recevoir de ligne « En pratique » (Latitude Zéphyr : 03/12 matin et soir ; journal « infos pratiques ajoutées » trompeur, appels payants pour rien) — 2 passages | `a_venir.py` (`completer_pratique`) : si la réponse ne donne aucune ligne « En pratique », la carte est marquée `pratique = []` (même marque que « lignes retirées exprès ») et n'est plus redemandée ; le journal ne dit plus « ajoutées » à tort. Aucune ligne de consigne. | + (04/12 matin : la carte Latitude n'apparaît plus dans le journal) |


## 04/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Chiffre « N fois » sans point de comparaison dans l'encadré (« 2,5 fois \| Score F1… » MedGemma ce matin ; « plus de 500 fois » paclitaxel le 03/12 soir) — récurrent | `fiche_blocs.py` (`chiffre_creux`) : une valeur en « fois » dont la description n'a ni « que », « par rapport », « contre », « précédent », « plus », « moins »… est retirée. Essai : « 2,5 fois » retiré ; « 3 fois \| Plus rapide que… » et « 10 fois \| Moins de déchets » gardés. Aucune ligne de consigne. | à mesurer (prochains passages) |
| Faux « doublons du passage » (drone Ghost Bat et paludisme écartés comme doublons des wallabies) — 1er cas | `main.py` : le journal affiche les indices communs qui ont déclenché le doublon (diagnostic seulement, comportement inchangé). | à observer : indices visibles au prochain cas |


## 04/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Encadré qui compte au lieu de mesurer (« 10 pays \| Pays réunis dans l'équipe », « 3 \| Familles de solutions » ce soir ; « 2 phosphoesters » ce matin) — récurrent | `fiche_blocs.py` (`chiffre_creux`) : la taille de l'équipe (pays, chercheurs, institutions… + « équipe / collaboration / auteurs ») et un petit nombre nu suivi d'un mot de catégorie (« 3 \| Familles… ») sont retirés. Le filtre « N fois » du matin est assoupli : une amplification ou un grossissement garde son chiffre (« 100 fois \| Amplification de la lumière » était retiré à tort). Essai sur les 171 chiffres en base : 2 nouveaux retirés, les 2 visés ; « 120 pays \| où le vaccin est distribué » gardé. Aucune ligne de consigne. | 05/12 matin et soir : aucun décompte creux ni taille d'équipe dans l'encadré (+) ; Chiffres 0,71 en glissante (0,69 le 04/12 soir) |

## 05/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Même phrase dans deux paragraphes (fiche mini-cerveaux en orbite : « témoins restés au sol dans un matériel identique ») | `corrections_texte.json` : phrase gardée seulement dans « Comment le sait-on ? » | appliqué (1/1) |
| Titre ambigu (« des mini-cerveaux malades changent de protéines ») | `corrections_texte.json` : « des mini-cerveaux porteurs d'Alzheimer changent en orbite » | appliqué (1/1) |

## 05/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreur de fond (fiche cristaux quantiques) : chapô « Ce résultat reste théorique » alors que les 24 ms sont mesurées | `corrections_texte.json` : « La durée a été mesurée en laboratoire ; la distance visée reste un calcul, à vérifier. » | **pas encore appliquée** (`fait: false`) : le lancement du workflow gratuit `corriger-cartes` a été refusé à la tâche programmée |
| Cause fausse (même fiche) : « les qubits perdent leur état dès que la distance augmente » | `corrections_texte.json` : « …perdent leur état avec le temps, et une liaison plus longue demande de le garder plus longtemps. » | **pas encore appliquée** (même raison) |

## 06/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreur mineure (fiche oiseaux en ivoire de Hohle Fels) : « lagopède, une sorte de gélinotte » | `corrections_texte.json` : « …un lagopède, un oiseau de la famille des tétras. » | **pas encore appliquée** (`fait: false`) : lancement du workflow `corriger-cartes` refusé à la tâche |
| Aucune correction du programme ce matin | — | Effets des corrections précédentes : répétitions entre paragraphes 0 (=) ; décomptes creux 0 (+) ; Limites 0,70 (=) |

## 06/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Titre plus affirmatif que la fiche (tombes mayas : la relecture des titres a changé « suggèrent » en « révèlent ») | `corrections_texte.json` : « …des tombes royales mayas suggèrent des liens avec une grande cité » | **pas encore appliquée** (`fait: false`) : lancement du workflow `corriger-cartes` refusé à la tâche |
| Fausse contradiction dans la seule limite (Tianwen-2 : « départ en avril 2027 » opposé à « atterrissage fin 2027 ») | `corrections_texte.json` : « Le plus délicat reste à faire : la sonde doit repartir en avril 2027 et sa capsule rapporter les échantillons sur Terre fin 2027. » | **pas encore appliquée** (même raison) |
| Aucune correction du programme ce soir | — | Effets : répétitions entre paragraphes 0 (=) ; décomptes creux 0 (+) ; Limites 0,66 en glissante (−, défaut toujours en propositions) |

## 07/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Superbilles d'or : institution fausse (KAIST), 90 % surestimé, « jamais atteint » mal attribué, chiffre ×2 flou | `corrections_texte.json` (4 entrées) : KIST et université de Corée ; « environ 89 % » ; 89 % contre 45 % | appliqué (4/4) |
| Saumons du Klamath : jeunes saumons non confirmés, « saison suivante », explication floue, une seule limite | `corrections_texte.json` (6 entrées) : sonar près d'Iron Gate, 2024 et 2025, 88 % de l'ancien territoire, limite sur le parasite de 2026 | appliqué (6/6) |
| Gaz entre les étoiles : « gaz chaud » faux, titre trop affirmatif, auteurs et critiques non nommés | `corrections_texte.json` (3 entrées) : gaz tiède, « suggère », Shelest et Bialy (Technion), McKee (Berkeley), Frank (Stanford) | appliqué (3/3) |
| Radar au poignet : chiffres sur les manches dits absents, taille du capteur, université absente, affirmation non confirmée | `corrections_texte.json` (6 entrées) | appliqué (6/6) |
| Corrections du 05/12 et du 06/12 restées `fait: false` | appliquées par le run `corriger-cartes` du 06/12 18h19 | appliqué (5/5) |
| Aucune correction du programme | — | Effets : Limites 0,55 en glissante (−, toujours en propositions) |


## 07/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Retatrutide : constipation faussement « plus fréquente », 8 % d'arrêts mal décrit, résultat principal et population absents, date de demande floue | `corrections_texte.json` (6 entrées) : diarrhées au lieu de constipation ; 7 % / 4 % et 9 % / 3 % ; « pour effets indésirables (3,9 % sous Zepbound) » ; TRIUMPH-5, 25,7 % contre 20,3 %, moitié diabétiques ; d'ici fin du 1er trimestre 2027 | appliqué (6/6) |
| Engin chenillé suédois : colis dans « deux villages », V6 « à gaz », 65 km/h, « téléphone » non sourcés | `corrections_texte.json` (3 entrées) : retrait de colis à Vindeln, partenaires du projet mené par VTI, Vattenfall Eldistribution | appliqué (3/3) |
| Frontier : record sans épreuve ni ancien premier ; « niveau le plus difficile » ; méthode incomplète | `corrections_texte.json` (3 entrées) | appliqué (3/3) |
| ERAS-0015 : doses « élevées », grade absent, congrès sans nom, limite floue | `corrections_texte.json` (4 entrées) | appliqué (4/4) |
| Aucune correction du programme | — | Effets : Limites 0,54 en glissante (−, toujours en propositions) |

## 08/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Disques durs 60 To : « sur film FePt » absent de la source, 3 Tb/in² donné comme atteint, 60 To absents du texte, « expériences nécessaires après les 60 initiales », « exigences de bruit », institution non nommée | `corrections_texte.json` (6 entrées) : potentiel au lieu d'atteint, 60 To ajoutés, NIMS nommé, encadré et limites reformulés | appliqué (6/6) |
| Cellule solaire CIGS : durée d'impulsion de 10⁻¹⁸ s inventée, titre plus affirmatif que la source, « pleine de défauts », mauvaise échelle de temps dans le chapô | `corrections_texte.json` (4 entrées) : titre réécrit sans sigle, échelle de temps corrigée, nuances rétablies | appliqué (4/4) |
| Édition de l'ADN (ADAR) : « éditeur de cytosine » et « précision cible contre dégâts voisins » incompréhensibles | `corrections_texte.json` (2 entrées) | appliqué (2/2) |
| Conférence ONU sur l'eau : nutrition présentée comme un thème de la conférence, limite fausse sur les six dialogues | `corrections_texte.json` (2 entrées) : demande attribuée aux chercheurs, chiffre officiel (2,1 milliards) ajouté, vraie limite (pas de texte négocié) | appliqué (2/2) |
| Limites passe-partout ajoutées en plus de vraies limites (récurrent, 9 passages) | Programme : `PASSE_PARTOUT` dans `fiche_blocs.limites_finales` — les limites passe-partout (durée de vie / commercialisation, date et pays de disponibilité, lien de cause, vérification indépendante) sont retirées **seulement** s'il reste au moins une autre limite | à mesurer sur les 4 prochains passages (critère Limites, 0,53 en glissante) |

## 08/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Roman : 19 000 « années-lumière » (surface), « un mois au mieux », 99,9999 %, pointes de Webb, « Il » ambigu, étoile non nommée | `corrections_texte.json` (6 entrées) : années-lumière carrées, plus d'un mois, plus de 99,9999 %, 6 + 2 pointes, Beta Carinae à 113 années-lumière | appliqué (6/6) |
| BYD : bornes au lieu de stations, chambres froides et conditions douces non sourcées, temps par modèle, limite manquante | `corrections_texte.json` (7 entrées) | appliqué (7/7) |
| Micro-levier : jargon (état comprimé, optomécanique, classique et conditionnel), MIT / 70 µm / -223 °C / 1,07 absents | `corrections_texte.json` (5 entrées) : chapô, méthode, comparaison, usages et limite réécrits | appliqué (5/5) |
| Gladiolin : mécanisme exagéré, résultat de 2024 présenté comme nouveau, phrase bancale, limite floue | `corrections_texte.json` (3 entrées) | appliqué (3/3) |
| Aucune correction du programme | — | Effets : Limites 0,51 en glissante (−, toujours en propositions) |


## 09/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Panneau à eau du MIT : étude de juin 2025 présentée comme nouvelle, humidité « sous 20 % », « encre noire », « ni filtre » | `corrections_texte.json` (3 entrées) : « publiés en juin 2025 dans Nature Water » ajouté au chapô, 21 %, gel noir | appliqué (3/3) |
| Data center Colossus 2 : date de mise en service, période de la moyenne, référence des « 19 fois », résolution, lieu de la centrale, « première fois par satellite » | `corrections_texte.json` (7 entrées), d'après la prépublication arXiv 2608.22153 | appliqué (7/7) |
| Robot Honghu-2 : chiffres de la peau électronique obscurs, 360° flou | `corrections_texte.json` (4 entrées) | appliqué (4/4) |
| Batteries au manganèse : chapô contradictoire (fiche non vérifiable) | `corrections_texte.json` (1 entrée) | appliqué (1/1) |
| Sujets anciens présentés comme des actualités (4 passages : 05/12, 07/12, 08/12 matin, 09/12 matin) | Programme : `fiche_blocs.etude_ancienne` — si la source date une étude d'une année passée (« Publication Date: … 2025 », « publiée … en 2025 ») et que la fiche ne cite pas cette année, alerte au relecteur : l'écrire dans le chapô. N'écarte aucun sujet, aucune ligne de consigne. | à mesurer sur les 4 prochains passages (part de vieux sujets sans date) |
| Effet de la correction d'hier soir (limites passe-partout) | — | 1er passage : Limites 0,63 contre 0,53 en glissante ; 3 fiches sur 4 encore à une seule limite (=, à confirmer) |


## 09/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Inflammation (UCL) : étude de janvier 2026 présentée comme nouvelle ; « des monocytes » trop large | `corrections_texte.json` (2 entrées) : « parue en janvier 2026 dans Nature Communications » dans le chapô ; « certains monocytes » | appliqué (2/2) |
| IMAP : « position du Soleil dans la Voie lactée » faux ; « la ceinture » non introduite | `corrections_texte.json` (2 entrées), d'après l'article NASA du 08/12 | appliqué (2/2) |
| Fusion Realta : 2 keV non expliqué, « rétroaction positive » | `corrections_texte.json` (2 entrées) | appliqué (2/2) |
| Module solaire : phrase confuse, unité anglo-saxonne | `corrections_texte.json` (2 entrées) | appliqué (2/2) |
| Carte Royaume-Uni : couvre-feu « voulu » au lieu d'« activé par défaut », vote du Parlement absent, ponctuation | `corrections_texte.json` (3 entrées) | appliqué (3/3) |
| Sujet ancien manqué par l'alerte de ce matin (étude de janvier de la même année) | Programme : `fiche_blocs.etude_ancienne` lit aussi l'année d'un DOI Nature (« 10.1038/s41467-025-… ») d'avril à décembre, et propose « 2025 (DOI) ou du début de 2026 » au relecteur. 8 lignes, aucune ligne de consigne. | à mesurer sur les 4 prochains passages, avec la correction de ce matin |
| Effet de la correction de ce matin (alerte « étude ancienne ») | — | 1er passage : 1 vieux sujet non signalé (même année) → complétée ce soir (=) |
| Faux doublon du passage : essai d'IA pour maladies rares (Nature Medicine) écarté comme « même sujet » que le module solaire, indices « abstract, although, here » | Programme : `doublons._COMMUNS` — 10 mots de résumé d'article anglais ignorés (Abstract, Although, Here, However…). 2 lignes. | à mesurer : plus aucun « doublon du passage » sur des mots banals |
| **10/12 matin** — Quantique (Nature Physics) : 121° présenté comme angle de polarisation (c'est l'angle sur la sphère de Bloch, idéal 180°) ; jargon ; équipe absente | `corrections_texte.json` (4 entrées), d'après la prépublication arXiv 2504.13047 | appliqué (4/4) |
| Neuralink : chapô et limite laissant croire que le bras fait partie de l'essai pivot LINK | `corrections_texte.json` (2 entrées), d'après Interesting Engineering (25/11/2026) et pharmaphorum (CONVOY) | appliqué (2/2) |
| Éléphant (Max Planck) : titre au présent, « hominines » non expliqué | `corrections_texte.json` (2 entrées) | appliqué (2/2) |
| Hyundai Nexo : limite confuse (trois voitures, BMW sans rapport) | `corrections_texte.json` (1 entrée), d'après le communiqué Hyundai du 09/12/2026 | appliqué (1/1) |
| Carte Vega-C IRIDE : ESA donnée comme lanceur (Avio), IRIDE dite européenne (programme italien), « zone Ariane », limite avec l'ancienne date | `corrections_texte.json` (5 entrées, dont le titre), d'après The Space Devs, esa.int et spacelaunchschedule.com | appliqué (5/5) |
| Effet des 2 corrections du 09/12 soir (DOI dans l'alerte « étude ancienne » ; mots de résumé ignorés par le filtre des doublons) | — | 1er passage : aucun sujet ancien publié, aucun faux doublon du passage (=, à confirmer) |

## 10/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| **Fosse des Mariannes : erreur de fond** — titre « un robot filme des éruptions explosives à plus de 10 000 m » (roches trouvées à 6 148 m sur les parois, aucune éruption filmée), « au fond de la fosse », 300 km au lieu de 550 km, mécanismes est/ouest mal rendus | `corrections_texte.json` (5 entrées, dont le titre), d'après Live Science, Interesting Engineering et Star-Advertiser (Reuters) | appliqué (5/5) |
| Lunettes Gemini : conversions en euros fausses (« 395 à 495 dollars (environ 420 €) »), question mal formée, comparaison Meta floue, pas d'écran non dit | `corrections_texte.json` (5 entrées), d'après 9to5Google, FourWeekMBA, Digital Trends, KultureGeek | appliqué (5/5) |
| AlphaFold Kinome : « à Londres » introuvable, entrées du modèle inexactes (il modélise en 3D kinase + protéine + cofacteurs), aucun chiffre, aucune limite | `corrections_texte.json` (4 entrées), d'après EMBL-EBI (10/12) et hol.org | appliqué (4/4) |
| Embryons de souris : « en Chine, puis aux États-Unis » confus, question sans rapport avec la réponse, « prépublication » non expliqué | `corrections_texte.json` (3 entrées), d'après STAT (10/12) | appliqué (3/3) |
| Carte Game Awards : limite « heure inconnue » alors que la carte la donne, phrase répétée, heure et lieu absents du chapô | `corrections_texte.json` (3 entrées), d'après Gfinity, Digital Citizen, thegameawards.com | appliqué (3/3) |
| **Fausse alerte « reporté »** : une carte sans heure (Game Awards, 10/12) reçoit 01:30 heure de Paris, donc le 11/12 → statut « reporté » et notification de report envoyée aux abonnés alors que rien n'a bougé | Programme : `a_venir._changement` — si l'ancienne carte n'avait pas d'heure et que la nouvelle date est le lendemain, ce n'est pas un report (5 lignes). Vérification verte | à mesurer : aucune notification « reporté » sans vrai report |
| **Conversion en euros d'une fourchette** : seule la borne haute était convertie (« de 395 à 495 dollars (environ 420 €) ») | Programme : `redaction.euros` — une fourchette « de X à Y » / « entre X et Y » est convertie sur ses deux bornes (« environ 340 à 420 € »). 8 lignes, aucune ligne de consigne. Vérification verte | à mesurer |
| Effet des corrections précédentes | — | aucun sujet ancien signalé à tort, aucun faux doublon (=) ; 1 sujet de 17 jours publié sans alerte (Mariannes, ScienceDaily du 08/12 sur une étude du 23/11 : la source ne date pas l'étude, l'alerte ne pouvait pas la voir) |

## 11/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Pérovskite EPFL : 98 % présenté comme « production conservée » (c'est 98 % de la production attendue sur le toit de Berlin), « ions ajoutés » non expliqués, « faible perte » au lieu de « moins de 4 % », cellules du toit protégées non dit | `corrections_texte.json` (4 entrées), d'après le communiqué EPFL du 10/12 (EurekAlert) et l'article de Science | appliqué (4/4) |
| Canakinumab : titre peu clair (« accompagne »), « critère pour juger l'essai inutile » confus, mécanisme en phrases tordues, neutropénie dite « légère » alors qu'elle a fait arrêter 2 patients, nouvel objectif vague | `corrections_texte.json` (5 entrées, dont le titre), d'après OncLive (congrès SITC 2026) | appliqué (5/5) |
| Épilepsie des bébés : titre vague, pays et congrès absents | `corrections_texte.json` (3 entrées, dont le titre), d'après MedLink et HealthDay (congrès AES, Denver, 04/12) | appliqué (3/3) |
| Peau : « dès l'arrêt du traitement » (rechute après un an), revue absente, « cellules mémoire » non expliqué | `corrections_texte.json` (3 entrées), d'après UKPulse (étude de Nature Medicine) | appliqué (3/3) |
| Carte The Duskbloods : édition collector sur carte Game-Key non confirmée (commentaires de lecteurs), « l'auteur » non nommé, répétition du chapô | `corrections_texte.json` (3 entrées), d'après Nintendo Life, Shacknews, TweakTown, Siliconera | appliqué (3/3) |
| Carte Resident Evil Veronica : « sorti » au passé dans le titre, chapô sans date ni plateformes, question sans réponse, répétitions | `corrections_texte.json` (5 entrées, dont le titre), d'après Gematsu et Nintendo Life | appliqué (5/5) |
| **Titre avec un nombre absent des sources** (10/12 soir : « à plus de 10 000 m » inventé) | Programme : `fiche_blocs.nettoyer` — l'alerte « nombres absents des sources » envoyée au relecteur regarde aussi le titre. 3 lignes, aucune ligne de consigne. Vérification : voir journal | à mesurer : plus aucun nombre de titre absent des sources |
| Effet des 2 corrections du 10/12 soir | — | report : aucune fausse notification « reporté » ce matin (la carte Game Awards mise à jour garde le statut « prévu ») (+, 1er passage) ; euros : aucun prix ce matin, pas mesurable |

## 12/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Kindosys (FDA) : « touche surtout les nourrissons », enzyme défectueuse non nommée et effet exagéré (« les cellules retrouvent leur production »), test génétique peu clair, question « pour qui a-t-il été approuvé » ambiguë, effets chez l'animal pendant la grossesse non dits | `corrections_texte.json` (6 entrées), d'après le communiqué FDA du 11/12 et NeurologyLive | appliqué (6/6) |
| CANOS (DeepMind) : « réseau de 15 interrupteurs » (grand réseau, 15 interrupteurs pilotés) ×2, « 17 milliards » sans « plus de » ni attribution | `corrections_texte.json` (3 entrées), d'après The Next Web et explainx.ai | appliqué (3/3) |
| Galaxie « morte » (ALMA) : citation tronquée de Valentino, « gaz moléculaire » au lieu de part de gaz, rayon non précisé, « décalage vers le rouge » non expliqué | `corrections_texte.json` (4 entrées), d'après l'article arXiv 2606.21361 et les communiqués ESO/DTU | appliqué (4/4) |
| Batterie lithium-soufre : « essais de charge de 60 minutes » (vitesse équivalente), perte de 20 % présentée comme mesurée (projection) ×2, double « selon » | `corrections_texte.json` (4 entrées), d'après Stanford News et Interesting Engineering | appliqué (4/4) |
| Effet de la correction du 11/12 matin (alerte sur les nombres du titre) | — | aucun titre avec un nombre absent ce matin (=, pas de cas à tester) |

## 12/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Fiches du passage (texte) | 20 corrections de texte via `corrections_texte.json` (peau électronique 7, armure de Qin 4, skyrmions 6, GPT-6.3 Astra 3), appliquées par `corriger-cartes` (run 49007427665, 20 sur 20) | — |
| Programme | Aucune correction ce soir | — |

## 13/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Fiches et cartes du passage (texte) | 14 corrections via `corrections_texte.json` (yeux bioniques 6, message par la gravité 3, moteur sans aimant 1, plastique isolant 1, cartes Themis 1, Starship 1, Géminides 1), appliquées par `corriger-cartes` (run 49084510841, 14 sur 14, aucune introuvable) | — |
| Faux doublon du passage : « Vénus, un monde d'eau perdu » écarté comme doublon du plastique isolant, avec pour indices « date, december, share, source, summary » (en-têtes de page ScienceDaily) — 3e cas après le 04/12 et le 09/12 | `doublons.py` : en-têtes de communiqués (Date, Source, Summary, Share, Story, Journal, Reference, Credit, Image…) et mois anglais ajoutés aux mots ignorés. Essai : l'en-tête ScienceDaily ne donne plus que les vrais noms (Massachusetts, Amherst). Aucune ligne de consigne. | à mesurer : « doublons du passage » des 4 prochains journaux |
| Date d'une limite qui contredit la carte À venir après un report (3e et 4e cas : Themis « 31 décembre 2026 » pour une carte fin 2027, Starship « 31 mars 2027 » pour fin 2027 ; avant : Astra, Vega-C) | `a_venir.py` (`_date_dans_blocs`, appelé par `_changement`) : quand la date d'une carte change, l'ancienne date écrite en toutes lettres dans le résumé à blocs est remplacée par la nouvelle. Gratuit, jamais bloquant. Aucune ligne de consigne. | à mesurer au prochain report |

## 13/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Fiches et cartes du passage (texte) | 25 corrections via `corrections_texte.json` (record BYD 4, paire de trous noirs 7, interface cérébrale 4, PRIMS Parkinson 2, carte Shenzhou-24 4 (erreur de fond : lancement déjà parti le 25/11), carte TSIS-2 4), appliquées par `corriger-cartes` (run 49143753064, 25 sur 25, aucune introuvable) | — |
| Limite passe-partout « L'étude ne dit pas si le lien observé est une cause. » ajoutée à une fiche qui ne parle d'aucun lien statistique (interface cérébrale ce soir ; « cause ou lien » déjà visé le 26/11) | `fiche_blocs.py` (`pour_la_base`) : la phrase « cause ou lien » n'est ajoutée que si le chapô ou un paragraphe parle d'un lien (« lié à », « associé », « corrélé », « risque », « lien »). Essai : fiche sans lien → pas de phrase ; « associé à moins de cancers » → phrase gardée. Aucune ligne de consigne. Vérification verte (« 2 issues found »), fusion squash. | à mesurer : limites des fiches santé des 4 prochains passages |

## 14/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous dans les 4 fiches du passage (titre faux « plantes voisines », banc d'essai du canon présenté comme modèle à embarquer, 40 % sans scénario, chapô des vagues trop affirmatif, limites passe-partout ou répétées) | 24 corrections de texte via `corrections_texte.json`, appliquées par `corriger-cartes` (run 49240182527, 24 sur 24) | appliquées en base (+) |
| Programme | aucune correction ce matin | — |

## 16/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous dans les 4 fiches et la carte du passage (titre faux « petite souris » pour une musaraigne, « sur la lune Titan » et « méthanimine » au masculin, planète naine non dite « candidate » et découverte simultanée du MIT omise, « molécule lue » au lieu de son spin, « En chiffres » tronqué, chiffre du ministère non attribué) | 23 corrections de texte via `corrections_texte.json`, appliquées par `corriger-cartes` (run 49748600006, 23 sur 23, aucune introuvable) | — |
| Titre « simplifié » à la relecture qui change le sens alors que seul un nom propre justifiait la relecture (« musaraigne » → « petite souris », faux ; « dans l'atmosphère de Titan » → « sur la lune Titan » ; « la chambre » → « une chambre » de Sahure le 15/12) — défaut récurrent : titres faux ou plus affirmatifs depuis le 12/12 | `titres.py` (`passage_agent`) : si le titre réécrit garde tous les noms propres et sigles inconnus qui ont déclenché la relecture, on garde le titre d'origine (nouvelle fonction `_inconnus`, ~12 lignes, aucune ligne de consigne). Essai sur les 11 titres simplifiés des 14 derniers passages : 3 refusés (les 3 cas ci-dessus), 8 gardés (tous utiles : « tokamak WEST » → « machine à fusion », « AlphaFold Kinome » → « une IA de Google »…). | à mesurer sur les 4 prochains passages (critère Titre et ★, 0,39 en moyenne glissante) |

## 16/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte du passage (Galleri : « aucun pays de disponibilité » et « les essais ne disent pas » faux, échec de NHS-Galleri omis ; supraconductivité : vraie température et record précédent absents ; transistor : « En chiffres » vide de sens ; gallium : 95 % absent ; Squadron 42 : studio mal nommé) | 21 corrections de texte via `corrections_texte.json`, appliquées par `corriger-cartes` (run 49866190959, 21 sur 21, aucune introuvable) | appliqué (21/21) |
| Phrase identique dans plusieurs fiches impossible à corriger dans une seule (« Aucune date ni aucun pays de disponibilité n'est annoncé. » : 6 fiches, fausse seulement pour Galleri) | `corriger_cartes.py` : champ `id` facultatif dans `corrections_texte.json` → seule la fiche ou carte visée est corrigée | ce soir : seule la fiche Galleri corrigée (+) |
| Titre simplifié qui change le sens (correction `titres.py` de ce matin) | — | 1er passage : 0 titre simplifié, aucun titre faux (=, à suivre 3 passages) |

## 17/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte The Duskbloods (TDP-43 : limite « pas chez des patients » fausse ; CGRP : phrase illogique, limites répétées, titre sans « souris » ; benzonitrile : « première fois » absente ; tempête : « arbres découverts en 2023 » faux, réponse sans réponse ; Duskbloods : date, statut et « Sur PC » d'un autre jeu) | 22 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50005692788, 22 sur 22) | appliqué (22/22) |
| Carte À venir modifiée par l'article d'un **autre** événement (Squadron 42 → The Duskbloods : date, statut, fausse alerte « reporté ») — 1er cas, mais erreur de fond envoyée aux téléphones | `a_venir.py` : garde-fou gratuit `_meme_sujet` — au moins un nom propre du titre de la carte (5 premières lettres, sans accent ; noms français traduits ignorés) doit figurer dans l'article, sinon carte inchangée. Essai sur les 76 cartes : aucun blocage à tort repéré. Aucune ligne de consigne. | à mesurer : lignes « ⚠ À venir : … ne nomme pas » et reports des 4 prochains journaux |
| Champs d'une carte (date, statut, infos pratiques, sources) impossibles à réparer par `corrections_texte.json` | `corriger_cartes.py` : entrée `{"table": "upcoming_events", "id", "champs": {…}}`, liste fermée de champs | ce matin : 2 cartes réparées (+) |
| Faux doublons du passage (effet de la correction du 13/12) | — | ce matin : 1 faux doublon dû à d'autres mots d'habillage (Bluesky, Facebook, Internet Explorer…) : correction du 13/12 insuffisante (−), voir propositions |


## 17/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches (Denza : temps du tour absent, « 1 582 ch » au lieu de 1 604 ch, yuans mal convertis ; Rivian : « Mercedes, constructeur américain », « conduit seule » ; ADN : étude de juin 2026 non datée, phrases vides, question sans réponse ; GJ 725A : « 30 étoiles » pris pour un rang, 2 phrases incompréhensibles, détection unique non dite) | 30 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50120605654, 30 sur 30) | appliqué (30/30) |
| Faux « doublon du passage » sur l'habillage des pages nature.com (4e cas : antibiotique tuberculose ≠ peptide CGRP, indices « bluesky, explorer, facebook, internet, javascript, linkedin ») | `doublons.py` : 19 mots d'habillage (réseaux sociaux, « Internet Explorer », « JavaScript », « Cookies »…) ajoutés à `_COMMUNS`. Aucune ligne de consigne. | à mesurer (faux doublons des 4 prochains passages) |
| « Limite » qui est un projet (« Rivian prévoit de l'ouvrir… d'ici mi-2027 », « L'équipe veut encore augmenter… » le 29/11) : récurrent | `fiche_blocs.py` (`alertes_limites`) : alerte au relecteur quand une limite commence par « X prévoit / veut / compte / envisage / souhaite / vise de… ». Essai sur les 260 limites en base : 3 signalées, dont 2 vrais projets et 1 limite mixte. Aucune ligne de consigne. | à mesurer (critère Limites, 0,51 en glissante) |

## 18/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 3 fiches et de 2 cartes (bille : résultats de l'automne non datés, réponse hors sujet, limites ; Velociraptor : « quatre crânes », « son équipe s'est trompée », titre « au lieu d'une » ; bactérie : étude de septembre non datée, « CO2 de l'air », phrase incompréhensible ; Starliner : date du 19/01 absente du texte ; voitures : 19,67 % sans Mercedes-Benz) | 24 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50252909715) | appliqué (24/24, aucune introuvable) |
| Fausse alerte « avance » quand une échéance « d'ici fin 2026 » passe à « d'ici fin 2027 » (Nebula-1, Hyperbola-3 ce matin) : le sens du changement n'était calculé que pour deux dates au jour près | `a_venir.py` (`_changement`) : pour une date moins précise qui change (sans devenir un jour exact), report = nouvelle date plus tardive → alerte « reporté ». 3 lignes, aucune ligne de consigne. | à mesurer (lignes « 🔔 avance / reporte » des 4 prochains journaux) |
| Faux « doublon du passage » sur des noms d'institutions (5e cas : semi-conducteur inspiré du téflon ≠ Velociraptor, indices « academy, national, natural ») | `doublons.py` : 9 mots d'institutions (Academy, National, Natural, Sciences, Proceedings, Foundation, Museum, Society, Council) ajoutés à `_COMMUNS`. Aucune ligne de consigne. | à mesurer (faux doublons des 4 prochains passages) |
| Mots d'habillage nature.com (correction du 17/12 soir) | — | 1er passage : plus de faux doublon dû à ces mots (+), mais un autre sur des noms d'institutions (complété ci-dessus) |
| Alerte « limite qui est un projet » (17/12 soir) | — | 1er passage : aucune limite qui commence par un projet (+) ; 1 limite mixte (« Le capteur ne voit… ; l'équipe veut… ») non vue (=) |

## 18/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte Zelda (galaxie : « plus d'un milliard », GHOST et Bosman non présentés, contradiction, chiffre clé absent ; plasma : « atomes arrachés », réponse vide, essai précédent ambigu ; vitamine B3 : étude de juillet non datée, institut non nommé ; sélénium : « 55 µg = maximum » faux, noix du Brésil 60 µg au lieu de 68 à 91, « biomarqueur pour traiter » ; Zelda : « premières images » alors que des photos sont sorties en novembre 2025, Ganondorf non officiel) | 39 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50357098930, 39 sur 39) | appliqué (39/39, aucune introuvable) |
| Faux doublons sur des noms d'institutions (correction de ce matin) | — | 1er passage : 0 faux doublon (+) |
| Sens du changement des échéances « d'ici fin … » (correction de ce matin) | — | 1er passage : aucune carte mise à jour, pas encore mesurable (=) |

## 19/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches (outils d'Arabie : datation par luminescence fausse, reprise de Nature, dates ambiguës, questions décalées ; collision quantique : réponse vide, « première » non attribuée, modèle simplifié caché ; orages : mécanisme de nuit incomplet, aucun chiffre, étude non située ; spins : prépublication non signalée, « contre 31 MHz ») | 27 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50485230007, 27 sur 27) | appliqué (27/27, aucune introuvable) |
| Faux doublons sur noms d'institutions et habillage nature.com (17/12 soir, 18/12 matin) | — | 2e passage : 0 faux doublon (+) |
| Alerte « limite qui est un projet » (17/12 soir) | — | 2e passage : aucune limite-projet (+) |
| Sens du changement des échéances « d'ici fin … » (18/12 matin) | — | aucune carte mise à jour, pas encore mesurable (=) |

## 19/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte Foundayo (chien robot : « les neurones apprennent » faux, chiffres d'une autre expérience (Honda), Brett Kagan non présenté ; cosmologie : chapô faux (DES seul reste compatible), titre trop affirmatif, 3 sigma absent, limite passe-partout ; phages : limite fausse, capsules non expliquées ; réacteur : sens de chiffre incomplet, limite d'échelle ; Foundayo : comparaison vague et trop favorable, limite-prédiction) | 28 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50520633520, 28 sur 28) | appliqué (28/28, aucune introuvable) |
| Cartes À venir supprimées à tort (faux doublon entre deux lancements différents ; carte « incohérente » avec raison « rien de contradictoire ») | `a_venir.py` : deux lancements de la base aux adresses différentes ne sont jamais un doublon ; raison « rien de contradictoire / aucune contradiction » ignorée (et ces refus ne bloquent plus la carte) | à mesurer |
| Fiche sans bloc limites alors que la réserve est écrite ailleurs (récurrent : 19/12 matin et soir) | `redaction_blocs.py` : `limite_deplacee` déplace dans les limites la phrase de réserve (non relue, prépublication, modèle simplifié, chez la souris) quand le bloc manque ; aucune ligne de consigne | à mesurer |
| Faux doublons sur noms d'institutions et habillage nature.com | — | 3e passage : 0 faux doublon (+) |
| Sens du changement des échéances « d'ici fin … » | — | aucune échéance changée, pas encore mesurable (=) |

## 20/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte Epsilon S (Meta : titre et chapô faux, « c'est le porteur qui voit l'avatar », affirmation de Meta non attribuée, jargon, limite unique ; clinker : réacteur « qui traite déjà 100 kg » faux, chapô sans les 20 secondes, « mix électrique » ; Beal : preuve informatique différente du manuscrit non signalée, manuscrit non relu, conjecture sans exemple ; boucliers : ablation non expliquée, chapô flou, limite qui décrivait la méthode ; Epsilon S : « succède à la M-V » faux, réponse hors sujet, limite = horaire) | 26 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50599339567, 26 sur 26) | appliqué (26/26, aucune introuvable) |
| Cartes À venir supprimées à tort (19/12 soir) | — | 1er passage : Epsilon S recréée, aucune carte supprimée (+) |
| Fiche sans bloc limites (19/12 soir, `limite_deplacee`) | — | 1er passage : 4 fiches sur 4 avec un bloc limites (+) |
| Faux doublons sur noms d'institutions et habillage nature.com | — | 4e passage : 0 faux doublon (+) |

## 20/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 2 fiches et de la carte Ariane 6 (modèle d'IA : sujet de 2024 présenté comme neuf, 2,5 W et 100 mots/s introuvables, précision attribuée aux mauvaises puces, 96 % présenté comme mesure, jargon ; pastille : taille non confirmée, équipes et revue absentes, « Kim » non présenté, fausse limite ; Ariane 6 : chapô ambigu, 1er report oublié) | 19 corrections de texte dans `corrections_texte.json` (workflow gratuit corriger-cartes) | 23 sur 23 appliquées (run 50661039648) |
| Badge « En vente » donné à des travaux de recherche (modèle d'IA ce soir ; sonde échographique du rein le 02/12 ; main bionique et électrolyte déjà signalés en propositions) | `corriger_cartes.py` : le champ `type_etude` d'une fiche devient réparable par une entrée `{"table": "advances", "id", "champs": {"type_etude": …}}` (1 ligne) ; `redaction_blocs.py` : le filtre « En vente → Prototype » reconnaît aussi « chercheurs » et « université » (essai sur les 12 fiches « En vente » en base : 2 de plus corrigées, toutes deux à raison, 0 fausse alerte). Branche verif/, vérification verte, aucune ligne de consigne. 4 badges corrigés. | à mesurer sur les 4 prochains passages |
| Carte Starship : date du 21/12 (base) contre 20/12 (médias), notée ce matin | — | l'agent a ramené la carte au 20/12 à 22h01 (+) |

## 21/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et des 2 cartes Starship (rat-taupe : limite « nombre de personnes non précisé » fausse, équipe et revue absentes, nuance oubliée ; Erra : titre trop fort, Erra, Babylone et le musée jamais présentés, « son conseiller » ambigu ; satellite : China Mobile absent, jargon, phrase de 41 mots ; drone : SolaNika et 12 h absents du chapô, encadré « 30 invités » ; Starship : limite météo fausse, Starlink « futur réseau », limite « date non confirmée » dépassée) | 37 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50756158415) | appliqué (37/37, aucune introuvable) |
| Carte À venir créée en double (Starship vol 16 : nouvelle carte Space.com à côté de la carte de la base, même jour ; contrôle des doublons « aucun doublon ») | `a_venir.py` (`_jumelle`, appelé avant `_inserer`) : nouvelle carte du même type, datée au jour près à un jour d'écart d'une carte existante et partageant un nom propre de son titre (hors noms trop courants : NASA, Space…) = même événement ; pas de nouvelle carte, la source est ajoutée à la carte existante. Gratuit, aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Badge « En vente » pour de la recherche (20/12 soir) | — | 1er passage : 0 badge « En vente », 4 badges justes (+) |

## 21/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte réseaux sociaux (diabète : sujet d'avril 2026 sans date ; pouce : limite « nombre de personnes non précisé » fausse, chapô inexact, objet jamais décrit ; Hebe : titre trop affirmatif, masses absentes ; plastique : Riken et air ambiant absents, réponse vide ; carte : titre incomplet « moins de 13 ans ») | 27 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 50864156325) | appliqué (27/27, aucune introuvable) |
| Limite automatique « Le nombre de personnes ou d'échantillons étudiés n'est pas précisé » fausse (phages 19/12 soir, rat-taupe 21/12 matin, pouce robotique 21/12 soir : 3e cas) | `fiche_blocs.py` (`pour_la_base`, nouvelle expression `EFFECTIF`) : la phrase n'est plus ajoutée quand le chapô, un paragraphe ou un chiffre de l'encadré donne un effectif (« 100 participants », « 72 rats », « un seul patient »…) ni pour une étude animale. Gratuit, aucune ligne de consigne, aucune modification de l'appli. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Sujet ancien non repéré quand la source ne le date que par son DOI (diabète néonatal : DOI 10.1016/j.ajhg.2026.02.017, étude d'avril 2026 reprise le 21/12) | `fiche_blocs.py` (`etude_ancienne`, nouvelle expression `DOI_ELSEVIER`) : un DOI Elsevier daté de plus de 4 mois déclenche l'alerte existante au relecteur (« écris la date dans le chapô »). Gratuit, aucune ligne de consigne. Même branche, même fusion. | à mesurer sur les 4 prochains passages |
| Carte À venir créée en double (21/12 matin) | — | 1er passage : la carte en double retirée, aucune nouvelle (+) |

## 22/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et des cartes Ariane 6, Vega-C et Starship (IA géante : « 16 milliards d'experts » au lieu de 16 milliards de paramètres, DeepSeek jamais nommé, jargon, chiffres du développeur non signalés ; Starship : lien faux entre ravitaillement et réutilisation, limite répétée, captures précédentes absentes ; stalagmite : équipe, revue et vraie limite absentes ; ver : cause inconnue et nature de l'ADN jeté absentes ; Ariane 6 : ancienne nuit dans le chapô ; Vega-C : « premier lot » d'IRIDE faux ; Starship : limites dépassées) | 46 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51005573845) | appliqué (46/46, aucune introuvable) |
| Carte À venir retirée à tort comme « incohérente » (Hyperbola-3 : « annoncée sans nom de lancement officiel » ; même famille que les 2 cas du 19/12 soir) | `a_venir.py` (`verifier_doublons`) : une carte dont le nom officiel n'a pas été fourni au juge ne peut plus être retirée pour incohérence ; ce refus ne bloque plus la carte. Gratuit, aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Ancienne date gardée dans le chapô après un report quand elle est écrite « dans la nuit du 21 au 22 décembre » (Ariane 6 ; la correction du 13/12 ne remplaçait que « 22 décembre 2026 ») | `a_venir.py` (`_date_dans_blocs`) : la forme « nuit du X au Y mois » suit aussi la nouvelle date. Gratuit, aucune ligne de consigne. Même branche. | à mesurer sur les 4 prochains reports |
| Limite « nombre de personnes non précisé » fausse (21/12 soir) | — | 1er passage : 0 cas (+) |
| Sujet ancien daté par son DOI (21/12 soir) | — | 1er passage : aucun sujet ancien, pas mesurable (=) |
| Carte À venir créée en double (21/12 matin) | — | 2e passage : aucune (+) |
| Badge « En vente » pour de la recherche (20/12 soir) | — | 3e passage : 4 badges justes (+) |

## 22/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 2 fiches et des cartes Vega-C et Zelda (Lune : étude de septembre 2025 sans date, soufre 33 jamais cité, chercheur non présenté ; Haumea : « 1 250 miles », équipe et revue absentes, « forme figée » ; Vega-C : report sans nouvelle date ; Zelda : bande-annonce déjà diffusée) | 24 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51129672491) | appliqué (24/24, aucune introuvable) |
| Sujet ancien non repéré quand la source ne le date que par sa référence de revue (« Journal of Geophysical Research: Planets, 2025; 130 (9) » en bas des pages ScienceDaily) | `fiche_blocs.py` (`etude_ancienne`, nouvelle expression `REFERENCE_REVUE`) : une référence d'une année passée déclenche l'alerte existante au relecteur. Essai sur les 113 textes sources gardés : 10 références lues, 1 seule alerte (la Lune, à raison), 0 fausse. Gratuit, aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Carte À venir retirée à tort (22/12 matin) | — | 1er passage : aucune carte retirée (+) |
| « Nuit du X au Y » après un report (22/12 matin) | — | aucun report de ce type, pas mesurable (=) |
| Limite « nombre de personnes non précisé » fausse (21/12 soir) | — | 2e passage : 0 cas (+) |
| Carte À venir créée en double (21/12 matin) | — | 3e passage : aucune (+) |
| Badge « En vente » pour de la recherche (20/12 soir) | — | 4e passage : 2 badges justes (+, mesure terminée) |

## 23/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et des cartes Artemis III, LOXSAT, Ariane 6 et Vega-C (cristaux du temps : « parue en 2024 » faux ; Alzheimer : groupe placebo nié, délai compté depuis la mauvaise injection ; solaire : deux méthodes confondues, sigles, chimie, prix non converti ; hydrogène : chapô trop affirmatif ; Artemis III : « vers la Lune » faux ; Ariane 6 : report à janvier) | 48 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51282640465) | appliqué (48/48, aucune introuvable) |
| Fiche neuve datée d'une ancienne année : l'alerte « étude ancienne » lisait la date d'une autre étude citée par la source (« In a separate study published in 2024 ») | `fiche_blocs.py` (`etude_ancienne`, nouvelle expression `AUTRE_ETUDE`) : une date précédée dans la même phrase de « separate », « previous », « earlier », « since », « années »… ne compte plus. Essai sur les 109 textes sources gardés : 3 fausses alertes de moins, les vrais cas anciens (dont la Lune du 22/12) toujours vus. Gratuit, aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Heure exacte impossible à effacer après un report sans date (Ariane 6 : l'appli aurait gardé « 23 décembre, 1 h 36 ») | `corriger_cartes.py` (`CHAMPS_REPARABLES`) : `event_utc` et `event_time` ajoutés aux champs réparables. Gratuit. Même branche. | utilisé ce matin sur la carte Ariane 6 (+) |
| Référence de revue ScienceDaily (22/12 soir) | — | 1er passage : aucun cas, pas mesurable (=) |
| Carte À venir retirée à tort (22/12 matin) | — | 2e passage : aucune (+) |
| « Nuit du X au Y » après un report (22/12 matin) | — | le report d'Ariane 6 n'a pas été vu par l'agent, pas mesurable (=) |
| Limite « nombre de personnes non précisé » fausse (21/12 soir) | — | 3e passage : 0 cas (+) |
| Carte À venir créée en double (21/12 matin) | — | 4e passage : aucune (+, mesure terminée) |

## 23/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et des cartes Vega-C, Starship en Floride et Longue Marche 12A (lasers : commentaire de lecteur cité, « 365 » ambigu ; Starship : date du premier étage, Artemis 3 ; atome : principe et fiabilité absents ; ondes gravitationnelles : sept et non huit, prépublications ; Floride : hauteur doublée ; fiche et carte Starship du 21-22/12 dépassées par le retour du vaisseau) | 44 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51400958428) | appliqué (44/44, aucune introuvable) |
| Commentaire d'un lecteur pris pour une source (lasers, page de Clubic : « Commentaires (2) … ») | `main.py` (`sans_commentaires`, appelée par `lire_page`) : le texte de l'article est coupé au titre « Commentaires (N) » ou « Comments (N) » situé dans sa seconde moitié. Essai sur les 113 textes sources gardés : 1 seul coupé, le bon, article entier gardé. Gratuit, aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Phrase « Ni durée de vie ni date de commercialisation » hors sujet pour une IA (électrolyseurs du MIT le 23/12 matin, scanner IA) | `fiche_blocs.py` (`pour_la_base`) : plus ajoutée quand le chapô parle d'« une IA » ou d'« une intelligence artificielle » ; apostrophe « ’ » reconnue aussi. Gratuit. Même branche. | à mesurer sur les 4 prochains passages |
| Date d'une autre étude ignorée (23/12 matin) | — | 1er passage : 0 cas (+) |
| Référence de revue ScienceDaily (22/12 soir) | — | 2e passage : aucun cas, pas mesurable (=) |
| Carte À venir retirée à tort (22/12 matin) | — | 3e passage : aucune (+) |
| Limite « nombre de personnes non précisé » fausse (21/12 soir) | — | 4e passage : 0 cas (+, mesure terminée) |

## 24/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches (quantique : atomes « dans » la fibre, durée record d'un autre montage ; IA et molécules : prépublication non signalée, jargon, aucun chiffre de comparaison ; vaccin : « 5 à 6 milliards » de porteurs contredit par la source, groupe de comparaison absent ; bois : résistance valable seulement dans le sens des fibres) | 39 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51540883138) | appliqué (39/39, aucune introuvable) |
| Fiche qui parle de « la source » au lieu de l'étude (« la source ne décrit ni réseau… », « les sources ne précisent pas… ») : 16 cas sur les 220 fiches en base, récurrent | `fiche_blocs.py` (`nettoyer`, nouvelle expression `LA_SOURCE_NE`) : simple alerte au relecteur, qui passe déjà sur chaque fiche. Essai sur la base : 16 signalés, tous à raison. Aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Chiffre creux : le nombre de pays de l'équipe (« Près de 15 pays : pays ayant collaboré… » ; le filtre du 04/12 ne connaissait que « équipe » et « collaboration ») | `fiche_blocs.py` (`chiffre_creux`) : « collaboré » reconnu aussi. Essai sur les 528 chiffres en base : 1 retiré en plus, le bon. Même branche. | à mesurer sur les 4 prochains passages |
| Commentaire de lecteur pris pour une source (23/12 soir) | — | 1er passage : 0 cas (+) |
| Phrase « Ni durée de vie… » pour une IA (23/12 soir) | — | 1er passage : 0 cas, avec une fiche sur une IA (+) |
| Date d'une autre étude ignorée (23/12 matin) | — | 2e passage : 0 cas (+) |
| Référence de revue ScienceDaily (22/12 soir) | — | 3e passage : une fiche ScienceDaily datée de 2026, aucune fausse alerte (+) |
| Carte À venir retirée à tort (22/12 matin) | — | 4e passage : aucune (+, mesure terminée) |

## 24/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches (Mach 5 : prochaine étape à l'envers ; endomètre : fausse absence de date, effets indésirables sévères absents ; sursaut radio : comparaison au Soleil ambiguë ; prostate : chapô trop affirmatif, groupe de comparaison mal décrit) | 35 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51639203670) | appliqué (35/35, aucune introuvable) |
| Bloc coupé faute de place, puis annoncé comme une information absente (« Aucune date ni aucun pays de disponibilité n'est annoncé » alors que le bloc « disponible » venait d'être retiré) ; effets indésirables d'un traitement perdus de la même façon | `fiche_blocs.py` (`nettoyer`) : une clé coupée sort de la liste des « absents » ; le texte des effets indésirables coupés est donné au relecteur pour en garder une phrase. Essai sur une fiche fictive : phrase fausse disparue, phrase vraie conservée. Aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Étude de l'année en cours vieille de plusieurs mois, non datée (récurrent ; l'alerte ne connaissait que les années passées) | `fiche_blocs.py` (`etude_ancienne`) : « publiée en octobre 2026 » lue au moins 2 mois plus tard → alerte au relecteur, qui date la fiche. Essai sur les 113 textes gardés dans le repo privé : 1 signalé, à raison (prostate) ; portée limitée, car beaucoup de médias ne datent pas l'étude. Même branche. | à mesurer sur les 4 prochains passages |
| Fiche qui parle de « la source » ; nombre de pays de l'équipe (24/12 matin) | — | 1er passage : 0 cas pour les deux (+) |
| Commentaire de lecteur ; phrase « Ni durée de vie… » (23/12 soir) | — | 2e passage : 0 cas pour les deux (+) |
| Date d'une autre étude ignorée (23/12 matin) | — | 3e passage : 0 cas (+) |
| Référence de revue ScienceDaily (22/12 soir) | — | 4e passage : pas de fiche ScienceDaily ce soir (=, mesure terminée) |

## 25/12/2026 · matin (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 2 fiches (pile comestible : 96 % mesurés dans un estomac simulé et non chez l'animal, souris et non rats, implants du tube digestif seulement ; planète : cause déduite de simulations, phénomène vu en 2022 et 2023) | 21 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51751347869) | appliqué (21/21, aucune introuvable) |
| Aucune correction du programme ce matin (agent laissé tel quel avant le test comparatif du 25/12 au soir) | — | — |
| Bloc coupé annoncé comme absent (24/12 soir) | — | 1er passage : 0 cas (+) |
| Étude de l'année vieille de plusieurs mois (24/12 soir) | — | 1er passage : aucun cas, pas mesurable (=) |
| Fiche qui parle de « la source » ; nombre de pays de l'équipe (24/12 matin) | — | 2e passage : 0 cas pour les deux (+) |
| Commentaire de lecteur ; phrase « Ni durée de vie… » (23/12 soir) | — | 3e passage : 0 cas pour les deux (+) |
| Date d'une autre étude ignorée (23/12 matin) | — | 4e passage : 0 cas (+, mesure terminée) |

## 25/12/2026 · soir (suivi automatique)

| Défaut visé | Correction | Effet mesuré |
|---|---|---|
| Erreurs et passages flous des 4 fiches et de la carte ASUS (souris : étude de mars 2026 et non de décembre, fausse limite ; drone : 100 à 130 arbres par heure et non une centaine en tout ; exercice : phrase automatique hors sujet ; QR code : réponses à côté de la question) | 44 corrections via `corrections_texte.json`, appliquées par `corriger-cartes` (run 51825592977) | appliqué (44/44) |
| Carte À venir retirée à tort (loi française sur les réseaux sociaux, 3★, prise pour un doublon de l'interdiction britannique ; 4e cas depuis le 19/12) | `a_venir.py` (`pays_differents`) : des cartes dont les lieux nomment des pays différents ne sont jamais un doublon. Aucune ligne de consigne. Branche verif/, vérification verte, fusion squash. | à mesurer sur les 4 prochains passages |
| Vraie limite supprimée (« … doit encore être vérifié chez l'humain » pris pour une note destinée à l'équipe) | `fiche_blocs.py` (`NOTE_REDACTEUR`) : « à vérifier » ou « doit être vérifié » suivi de « chez », « sur des… », « par d'autres » n'est plus retiré. Aucune ligne de consigne. Même branche. | à mesurer sur les 4 prochains passages |
| Bloc coupé annoncé comme absent (24/12 soir) | — | 2e passage : 0 cas (+) |
| Étude de l'année vieille de plusieurs mois (24/12 soir) | — | 2e passage : 1 cas non vu (souris : aucune date d'étude dans le texte lu) (−) |
| Fiche qui parle de « la source » ; nombre de pays de l'équipe (24/12 matin) | — | 3e passage : 0 cas pour les deux (+) |
| Commentaire de lecteur ; phrase « Ni durée de vie… » (23/12 soir) | — | 4e passage : 0 cas pour les deux (+, mesure terminée) |
| Carte française sur les réseaux sociaux absente depuis son retrait à tort | `corriger_cartes.py` (`remettre_cartes`, oui de Maxime le 25/12) : carte reprise dans la sauvegarde du 24/12, refus effacé, date d'examen ajoutée. Aucune ligne de consigne. | appliqué (carte revue dans la base à 23h03, à côté de celle du Royaume-Uni) |
