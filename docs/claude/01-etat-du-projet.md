# 01 — État du projet NovaSTEM (mis à jour le 15/12/2026)

> Fichier à tenir à jour par Claude après chaque changement important (voir `CLAUDE.md`).

## Liens utiles

| Quoi | Où |
|---|---|
| App Android (Google Play) | **en production** (publique) ; identifiant `fr.novum.novum`, nom « NovaSTEM » ; compte Play Console personnel de Maxime, profil marchand « Jupiter Dynamics » |
| APK de test (dernière compilation) | https://github.com/jd136413-lab/Application-science/releases/download/apercu/novum.apk |
| Version web | https://jd136413-lab.github.io/Application-science/ (site vitrine `site/` + app web) |
| Page de lien des vidéos | `https://jd136413-lab.github.io/Application-science/app.html?s=<réseau>&v=<vidéo>` (Android → Google Play, iPhone → web, visite comptée) |
| Statistiques anonymes | https://jd136413-lab.github.io/Application-science/stats.html |
| Base de données | Supabase, projet `seqpmcovknfgppdolhns` (https://seqpmcovknfgppdolhns.supabase.co) |
| Maquettes (Design) | « Maquettes NovaSTEM 2 » : https://claude.ai/artifact/7YYM3i5pZ339DEbG8kpHG2 (l'ancien « Maquettes Application science » ne s'ouvre plus chez Maxime) |
| Stratégie 2027 (Docs) | https://claude.ai/artifact/XPyyFiQwxrAE24ajjQpEXe |
| Modèle vues → installations → revenus (Sheets) | https://claude.ai/artifact/JUM4sKA4LSWsPr7QK1djbz |
| Plan « de la vidéo à l'installation » (Docs) | https://claude.ai/artifact/JcghcFY1m6UrsG8p8NV78V |
| Messages aux testeurs (Docs) | https://claude.ai/artifact/4fNwkqdmNQTvJJ8BdqgLQi |
| Carte des sources | https://claude.ai/artifact/HmV9GQztG8Eh8qkmc2kXwi |

Ces pages claude.ai ne s'ouvrent que pour Maxime (privées).

## Ce qui tourne aujourd'hui

- **Agent de collecte** : 2 passages par jour, **8 h 20 et 18 h 20 (Paris)**, déclenchés par **cron-job.org**
  (tâche « Agent Novum », requête vers l'API GitHub). ≈ 4 fiches par passage, ≈ 0,05 $ par passage (Haiku 5.5).
  Le dimanche soir il fait aussi le « contrôle de la semaine », le samedi soir il lance la « vidéo de la semaine ».
- **Contenu** : deux fils, **Sciences** et **Technologies**, + onglet **À venir** (lancements, éclipses, salons…),
  onglet Jouer (Le Juste Chiffre, Ce jour-là, collection de cartes, musée ; il remplace l'onglet
  Vocabulaire depuis le 20/12), Favoris, onglet Soumettre (mode administrateur), notifications Firebase, 20 langues.
- **Résumé « à blocs »** (depuis le 25/11) : chapô, « En chiffres », questions-réponses, limites.
- **Pubs AdMob** (scénario D, format B) et achat « Retirer les annonces » : code en place.
- **Suivi qualité** : une tâche programmée Claude vérifie chaque passage sur ses sources et corrige les fiches
  (`qualite/PROTOCOLE.md`). Tâches arrêtées le 14/12 (projet Claude perdu), **recréées le 15/12** : voir
  `docs/TACHES_PROGRAMMEES.md`.
- **Vidéos courtes** verticales (FR + EN) fabriquées par Claude dans GitHub Actions et **publiées via Metricool** : voir `04-videos.md`.
- **Sauvegarde de la base** chaque dimanche (workflow « Sauvegarde de la base », vers le repo privé).

## Budget et comptes

- Anthropic : budget agent **2,30 $ par mois** visé (≈ 2 €), arrêt automatique à **3,50 $**. Décembre 2026 : 1,51 $
  dépensés au 14/12 (au-dessus du rythme visé, suivi dans `qualite/propositions.md`).
- Comptes de Maxime : GitHub `jd136413-lab`, Supabase, console Anthropic, Firebase, Google Play Console, AdMob,
  cron-job.org, Metricool (marque NovaSTEM, id 8527929 : TikTok, Instagram, Facebook, YouTube).

## Dernières nouvelles

- 01/01/2027 (22h59), demande de Maxime : **25 autres vidéos, fabriquées par des sous-agents** (sujets et mode d'emploi : `video3d/virales/GUIDE-FILM.md`, textes dans
  `video3d/projets/<film>-fr/`). 2 ou 3 musiques par vidéo, variées : 64 titres libres récupérés. État au 02/01 8 h : 25 textes prêts, 7 films fabriqués, images calculées un film après l'autre.
- 01/01/2027 (17h24), demande de Maxime : **beaucoup de nouvelles vidéos de haute qualité**. Série de 6 en fabrication (larme de verre, ascenseur spatial, trou de Kola,
  SR-71 qui fuit, chute dans Jupiter, pilote aspiré) : tout est prêt sauf le calcul final des images ; accord de Maxime à obtenir sur chacune, sorties après le 11/02.
- 01/01/2027 (17h21), règle de Maxime : **Claude publie lui-même chaque vidéo validée sur tous les réseaux** : TikTok avec Metricool, Instagram et Facebook
  avec Buffer, YouTube avec le robot. Contrôle des sorties par tâche programmée, mercredi et dimanche à 19 h 11 (fil de la vidéo des pochettes).
- 01/01/2027 (17h), recherche demandée par Maxime sur les Shorts : Buffer a **coupé la publication automatique YouTube des comptes gratuits le
  29/12** (plafond de Google partagé par tous ses clients, aucune date de retour). Les deux messages d'erreur ont cette même cause. Vénus (31/12) a échoué aussi.
  Solution conseillée : **robot à nous** (`video3d/publier_youtube.py`, `.github/workflows/youtube.yml`, `video3d/calendrier-youtube.json`), possible
  car YouTube ne bloque plus en privé les envois des projets non vérifiés depuis le 02/11/2026, et que Google propose un « Personal mode » sans
  vérification ni accès qui expire au bout de 7 jours. 
  **Maxime a choisi le robot le 01/01 à 17h07, et il marche** : essai privé réussi, puis 17 Shorts déposés et programmés par YouTube à 22 h, du 05/01
  au 11/02 (Vénus le 08/01), dates relues sur la chaîne. Copies YouTube de Buffer et de Metricool (ADN, bouchon) passées en brouillon : ne pas les réactiver.
  **Pour de nouveaux Shorts** : les ajouter à `video3d/calendrier-youtube.json`, mettre « mode » sur « programmer », augmenter « passage », pousser sur la
  branche `claude/project-thread-yxl4zo` SANS [skip ci]. Une vidéo déjà sur la chaîne (même titre) n'est pas redéposée. « verifier » relit l'état des vidéos.
  Restent dans Metricool pour YouTube : cartes 01/01, périhélie 02/01, verre d'eau 14/01, Mercure 13/02, arbres 16/02. Janvier = 20/20.
- 31/12 (13h) : **le Short YouTube des cartes n'est pas sorti le 29/12** (Instagram et Facebook, oui). Buffer refuse désormais la publication
  automatique des Shorts sur son plan gratuit (seulement une notification pour publier à la main). Reprogrammé le 01/01 à 22 h dans Metricool.
  Vénus (31/12) et tous les Shorts suivants encore dans Buffer échoueront aussi. Le verre d'eau du 14/01 (Instagram, Facebook) est passé dans Buffer
  pour libérer des places : Metricool est à 19 sur 20 en janvier, la dernière place est gardée pour le périhélie YouTube du 02/01.
  **Décision en attente de Maxime** : échanger (TikTok dans Buffer, YouTube dans Metricool, conseillé), publier à la main, ou quelques Shorts seulement.
- 28/12 (11h04), demande de Maxime : **la vidéo des cartes à collectionner devient la prochaine vidéo sur tous les réseaux**, les
  autres sont décalées. Programmée le 29/12 : Instagram (français) 10 h, Facebook (anglais) 15 h, YouTube (anglais) 22 h dans
  Buffer ; TikTok (français) le 01/01 à 18 h dans Metricool (les 20 publications de décembre sont utilisées). Tout le reste glisse
  d'un créneau, sauf 02/01 (périhélie) et 21/01 (super Lune) : 31/12 Vénus, 05/01 trois portes, 07 feuille, 09 Cléopâtre, 12 billes,
  14 verre d'eau, 16 paquet de cartes, 19 anniversaires, 23 ADN, 26 bouchon, 28 Lituya, 30 crevette, 02/02 Oklo, 04 Bugorski,
  06 trou à travers la Terre, 09 vide, 11 lac Nyos, 13 Mercure et 16 arbres (Facebook et YouTube). Places à remplir dans Buffer :
  01/01 (ADN, bouchon), 08/01 (Lituya, crevette, Oklo), 20/01 (Bugorski, trou, vide, Nyos).
  Page Google Play mise à jour le 28/12.
- 22/12 (22h45), demande de Maxime : **vidéo de présentation des pochettes et de la collection** (« Il y a un vrai dragon dans
  cette pochette », 32 s, français). Version française **approuvée** le 22/12 à 22h53, version anglaise (34,4 s) envoyée à 23h25. Publication : voir la ligne du 28/12.
  À corriger dans l'appli en anglais : « Epic ! » avec une espace (`ouverture_paquet.dart`). Les chances affichées dans la vidéo (Supernova 0,02 %) suivent le réglage du 23/12 (1.0.94) : les revoir si elles changent. L'écran « Mes cartes » filmé (3 s, dans le téléphone) date d'avant la 1.0.93. Fabrication : `video3d/projets/pochettes/README.md`.
- 31/12 : **Buffer gratuit ne publie plus les Shorts YouTube** (celui des cartes a échoué le 29/12). Buffer garde Instagram et Facebook ;
  pour YouTube, Maxime a choisi le 01/01 un robot à nous : il marche, 17 Shorts programmés du 05/01 au 11/02. Plan des recharges : `video3d/PUBLICATION.md`.
- 28/12, demande de Maxime : la **vidéo des cartes à collectionner** sort en premier (29/12 sur Instagram, Facebook et YouTube, 01/01 sur
  TikTok) et les autres sont décalées d'un créneau, sauf 02/01 et 21/01. Nouvelle fin du stock : 11/02 (TikTok, Instagram) et 16/02
  (Facebook, YouTube). Les dates plus anciennes ci-dessous sont dépassées ; calendrier : `video3d/PUBLICATION.md`.
- 24/12 (11h50) : Maxime a choisi **les sujets 1, 2 et 3** : `terre` (trou à travers la Terre), `vide` (14 secondes dans le vide),
  `nyos` (lac Nyos). Français d'abord, à lui envoyer avant toute publication ; anglais ensuite. Textes, voix, personnage 3D, 48 scènes,
  légendes, sons et montage faits : les 3 vidéos FR sont envoyées à Maxime le 24/12 après-midi.
  Sa réponse (17h37) : « très bien », mais **remettre l'animation Google Play à la fin** (le but reste le téléchargement de l'appli), puis faire
  l'anglais. Fait : les 6 vidéos (FR et EN) sont envoyées le soir.
  **« programme » à 17h59** : sorties les 04, 06 et 09/02 sur les 4 réseaux (Mercure et arbres EN décalées aux 11 et 13/02).
  TikTok programmé ; le reste en brouillon daté dans Buffer, à activer le 17/01. Notice : `video3d/virales/README.md`.
- 24/12 : **recette des vidéos à 1 million de vues** (34 vidéos étudiées), voir `video3d/APPRENTISSAGES.md`, section 24/12, et
  https://claude.ai/artifact/KF5tcjxSnZGGAh8UWHBxDe. Proposés à Maxime (acceptés le 24/12) : « trou à travers la Terre »,
  « 14 secondes dans le vide » et « lac Nyos » au nouveau format (60 s, « mais… donc… », sans pub dans la voix).
- 23/12 (17h31 à 20h) : Maxime a choisi **4 vidéos « virales »** (vague de Lituya, réacteur d'Oklo, Bugorski, crevette-pistolet), au niveau
  graphique supérieur. Français d'abord, à lui envoyer avant toute publication ; anglais ensuite. Code et notice : `video3d/virales/README.md`.
  **Accord de Maxime à 22h21** (crevette sans musique, les 3 autres avec). Versions anglaises faites. Sorties : 26, 28, 30/01 et 02/02
  sur les 4 réseaux ; TikTok programmé, le reste prêt en brouillon dans Buffer (plein), à activer les 01/01 et 08/01.
  Langues confirmées à 17h44 : anglais sur YouTube et Facebook, français sur TikTok et Instagram.
- 23/12 (17h15), demande de Maxime : **3 vidéos par semaine sur chaque réseau** (mardi, jeudi, samedi). Buffer démarre le 24/12,
  TikTok (Metricool) reprend le 02/01 et rattrape les autres le 11/01. **Il faudra de nouvelles vidéos validées avant le 09/02**
  (fin du stock TikTok et Instagram ; 13/02 pour Facebook et YouTube). Calendrier : `video3d/PUBLICATION.md`.
- 23/12 (16h40), demande de Maxime : **publications Metricool réparties régulièrement** en janvier et février (28 dates changées,
  rien de supprimé). Remplacé à 17h15 par le calendrier ci-dessus.
- 23/12 (17h) : **Buffer ajouté** (compte gratuit de Maxime, relié à Claude) pour Instagram, Facebook et YouTube ; Metricool
  garde TikTok et les statistiques. Vidéo d'essai « rayon de soleil » en brouillon pour le 28/12, en attente de son accord.
- 23/12, « compile » à 12h39 (version 1.0.96) : **sons à l'ouverture des pochettes** (chœur qui suit le doigt à l'ouverture, puis harpe et petit orchestre selon la rareté ; gratuits, haut-parleur pour couper) et
  **alerte « Me prévenir quand tout est prêt »** (cloche dans Jouer, réglage dans Notifications). Détail : fin de `08-fidelisation.md`.
- 23/12, compilé à 3h20 (version 1.0.95) : jeu de vocabulaire « Mots en vrac » **supprimé**, onglet Jouer sur une seule page avec la pub fixe en bas,
  **bug des pubs en « Erreur d'affichage » corrigé** (même annonce affichée à deux endroits). Détail : fin de `08-fidelisation.md`.
- 23/12, compilé à 2h (version 1.0.94) : 8 retouches (Mes cartes sur un écran, Supernova 0,02 %, bas du musée, questions propres à
  chaque joueur, écran de chargement avec le logo, « En bref »). Détail : fin de `08-fidelisation.md`.
- 23/12 (1h), compilé à 1h (version 1.0.93) : « Mon musée », achat de cartes (lots par catégorie, à l'unité, Supernova comprises) avec
  la poussière, doubles changés tout seuls, animation des gros lots, poussière plus lente à gagner. Détail : `08-fidelisation.md`.
- 22/12 (minuit), compilé le 23/12 à 1h (version 1.0.93) : interface « Grandes tuiles » dans les 3 jeux (sans défilement), pochettes bonus selon la
  série (3 jours : 1 par jour, jusqu'à 5 à 365 jours), Mon parcours et Jouer allégés. Détail : fin de 08-fidelisation.md.
- 22/12 (22h46), « compile » : **pochette, collection, probabilités et widget simplifiés, cartes sans anglais**, Supernova plus
  rare que Légendaire (version 1.0.92). Pubs en bandeaux fins, visibles sans descendre (son choix). Détail : fin de 08-fidelisation.md.
- 22/12 (17h), demande de Maxime : **plus de pubs discrètes dans la partie Jouer** (6 écrans de cartes), avec les blocs AdMob
  existants. Compilé le 22/12 à 22h46 (1.0.92). Détail : 08-fidelisation.md, « Pubs dans Jouer ».
- 22/12 (15h35), « c'est bien, compile » : **la nouvelle ouverture de pochette** (sachet métallisé à déchirer, cartes en grand,
  montée en puissance des cartes rares) remplace l'ancienne dans l'appli Android (1.0.91) et sur le site, en 20 langues, avec une
  version calme si le téléphone réduit les animations. Détail : fin de 08-fidelisation.md.
- 22/12 (3h30), demande de Maxime : **vérification complète des jeux et des cartes** (textes, images, dates, cohérence). Site
  d'abord, puis dans l'appli Android avec la version 1.0.90 (« compile » du 22/12, 9h54). Détail et règles : fin de 08-fidelisation.md.
- 22/12 (0h30), choix de Maxime : **carte « Affiche »** (planche 10 : photo entière en haut, fondue dans sa couleur, nom et
  deux infos) avec **reflets dynamiques** (lumière qui suit l'inclinaison du téléphone, le doigt ou la souris), aucun sur les
  trois premières raretés, spectaculaires sur les trois dernières. Sur le site
  d'abord ; dans l'appli Android depuis la 1.0.90. Page d'essai :
  https://jd136413-lab.github.io/Application-science/jouer/index.html?demo=reflets . Détail : 08-fidelisation.md.
- 21/12 (minuit), demande de Maxime : **les jeux et les cartes aussi sur le site**. Page « Jouer » (`site/jouer.html`) :
  l'écran Jouer de l'appli compilé pour le web, dans un cadre ; cartes copiées dans `cartes/` du site (un navigateur n'a pas
  le droit de lire une Release GitHub). La collection du site est gardée dans le navigateur, séparée de celle du téléphone.
  L'appli Android lira aussi cette copie (Release en secours) à partir de la 1.0.90.
- 21/12 (23h), demande de Maxime : **le plus d'images possible sur les cartes**, gratuitement. Robot « Images des cartes »
  (`images-cartes.yml`, branches `images/especes` et `images/wiki`) lancé ; dans l'appli, codé [skip ci] (attendre
  « compile ») : molécules, objets du ciel et initiales des savants **dessinés** quand il n'y a pas de photo, images liées
  annoncées sur la carte (« Espèce proche : … »). Détail : 08-fidelisation.md.
- 21/12 (22h30), demandes de Maxime après la 1.0.88, **compilées en 1.0.89, en test interne Google Play** (`c12850e`) :
  écran **« Toutes les cartes »** (le million, triable et filtrable), « Voir ma collection » réparé, **pubs dans Jouer**,
  infos des fiches alignées en colonnes (B choisi par Maxime),
  **vocabulaire plus difficile** (6 mots proches, domaine caché, mot à écrire), **nouvel écran Jouer** (maquette 9). Détail : 08-fidelisation.md.
- 21/12 (21h45) : « compile » : cartes **Supernova** (118 éléments), infos choisies sur chaque fiche, « À savoir », « En bref »
  complet, ancien système du tableau retiré, fusionnés sur main (`4e25f28`) → **version 1.0.88 envoyée en test interne
  Google Play** (verte au 2e essai : le 1er avait échoué sur un téléchargement coupé du NDK Android, sans rapport avec le code).
  Les infos venant du robot « infos » (branche cartes/infos) arriveront dans la nuit, sans nouvelle compilation.
- 21/12 (18h50) : Maxime choisit le nom **Supernova** pour les cartes des éléments et les infos de chaque carte
  (V1 V3 V4 + population, S1-S5, E1-E4 E6, C1-C4 C7 C8 C11, M1-M5, D1-D5) + « À savoir » + « En bref » plus complet.
  Codé [skip ci], robot « infos » (branche cartes/infos) en file derrière le robot des images. Compilé en 1.0.88.
- 21/12 (17h50) : à la demande de Maxime, le tableau périodique devient la **6e catégorie de cartes** (éléments =
  cartes « Méga spéciale », une pochette sur 400 depuis le 22/12 ; pochettes, défis et poussière du tableau
  retirés ; départ à zéro), fiche sans « Mettre en vitrine » ni « Grandes Wikipédias », noms et résumés dans la
  langue choisie. Compilé en 1.0.88. Robot gratuit « enrichir » lancé (plus de photos). Titres d'infos :
  doc https://claude.ai/artifact/NjX8fKsoschcZyTmPqQgTS (choix faits à 18h50).

- 21/12 (17h30) : « compile » : **cartes à collectionner (1 million) dans l'onglet Jouer**, à la place du tableau
  périodique devenu 6e album de la Collection (`1761c56`) → **version 1.0.87 envoyée en test interne Google Play**
  (compilation verte). Les cartes marchent sur Android seulement (la version web ne peut pas les télécharger).

- 20/12 (18h20) : Maxime choisit l'option F (production mondiale + cube) pour remplacer « Dans 1 tonne de roche » et dit
  « compile » : tableau v4 + rendez-vous retiré + production mondiale fusionnés sur main (`51af779`) → **version 1.0.86 envoyée en test interne Google Play** (compilation verte).

- 20/12 (soir) : **tableau v4** sur la branche de travail (`[skip ci]`) : progression linéaire (au plus 1 nouvel
  élément par pochette, garanti à la 10e ; 8 éléments au bout d'1 mois, 47 au bout d'1 an, ≈ 3 ans au total),
  17 grands défis et ≈ 160 paliers, **rendez-vous quotidien retiré** (notifications normales seulement).
  Maquettes 144 (remplacer « 1 tonne de roche ») et 145 (clarté et ergonomie) en attente des choix de Maxime.

- 20/12 (matin, demande de Maxime sur la maquette D) : **tableau périodique v3 « pochettes et défis »** codé sur la
  branche de travail (`[skip ci]`) : 6 raretés réelles, fiche éducative par élément, une pochette par semaine pour
  tous + pochettes gagnées par 3 défis de la semaine et 14 grands défis (80 paliers), doubles → poussière d'étoile
  pour fabriquer. ≈ 3 ans pour tout compléter en venant chaque jour. Détails : `08-fidelisation.md`.
  **Compilé le 20/12 vers 11h45 (« compile ») : version 1.0.85 envoyée en test interne Google Play (commit `d52fb49`).**
- 20/12 (nuit, demande de Maxime) : jeu de vocabulaire **une partie par jour**, 1 question pour 10 mots appris
  (5 au maximum dès 50 mots), un mot vu la veille ne revient pas, un mot raté revient 2 parties plus tard. Durée de
  complétion du tableau **retirée de l'appli**. Branche de travail, `[skip ci]`. Maquettes à choisir sur le canevas :
  planches 134 à 140 (6 façons de faire le tableau périodique, A à F) et 141 (notifications : rendez-vous + découvertes
  en un seul réglage, la personne choisit ses moments). **Attendre les choix de Maxime avant de coder.**
- 20/12 : **onglet « Jouer »** à la place de Vocabulaire (jeux du jour avec point rose, jeu de vocabulaire
  « Mots en vrac », tableau périodique v2 : atomes + 17 légendaires gagnés par des exploits, ≈ 4 ans et demi pour
  tout compléter). Sur la branche de travail, pas encore compilé (attendre « compile »). Détail : `08-fidelisation.md`.
- 19/12 (23 h 30) : **fidélisation** (choix de Maxime du 18/12 : planches 116, 118, 121, 122, 123, 124, 126, 129, 132)
  fusionnée sur `main` et compilée à sa demande : Les 3 du jour, série + Nova + Mon parcours, tableau périodique
  au long cours, jeux du jour (Juste Chiffre 200 questions, quiz « Ce jour-là » 366 jours), partage en image,
  rendez-vous quotidien, réactions discrètes, 3 widgets Android réglables. Détail : `08-fidelisation.md`.
  Ancienne version : branche `sauvegarde/avant-fidelisation-18-12`. À vérifier sur téléphone : notification du
  rendez-vous, widgets posés, partage vers WhatsApp/Instagram.
- 16/12 (matin) : suivi qualité : 4 fiches vérifiées, 23 corrections (dont un titre faux « petite souris » pour une
  musaraigne) ; la relecture des titres garde désormais le titre d'origine si sa version « simplifiée » garde les mêmes
  noms propres (`agent/titres.py`). La base Supabase est bloquée par le réseau de la session de suivi : lecture via le
  workflow gratuit « Sauvegarde de la base ». Décision en attente : sujet 4★ (test sanguin multi-cancers) bloqué par le
  plafond Santé (`qualite/propositions.md`).
- 15/12 (soir) : **6 nouvelles vidéos fabriquées en FR + EN** (feuille pliée 42 fois, Cléopâtre, paradoxe des
  anniversaires, paquet de cartes 52!, Vénus jour > année, requins plus vieux que les arbres), envoyées à Maxime pour
  vérification. Fichiers sur la branche `rendus-video` (`video3d/<projet>/final/`). Rien n'est programmé : janvier
  reste tel quel (choix de Maxime), proposition de février = feuille, cartes, Cléopâtre, anniversaires, Vénus ; mars =
  requins. **Accord de Maxime le 15/12 : programmé dans Metricool** (février complet, requins le 03/03),
  descriptions avec appel à télécharger l'appli + question pour les commentaires.
- 15/12 (soir) : **tâches programmées recréées** (suivi qualité 8 h 52 et 18 h 52, seuils de monétisation le lundi,
  rappels du 18/12 et du 08/01) ; repo `novastem-suivi` ajouté au projet Claude. Écrit `docs/TACHES_PROGRAMMEES.md`
  et `video3d/PUBLICATION.md`.
- 15/12 (soir) : **nouvelle règle vidéos** (Maxime) : Claude propose les sujets → Maxime choisit → Claude fabrique →
  Maxime vérifie → publication seulement après son accord. Fin de l'autonomie complète.
- 15/12 : agent à 1,70 $ sur 2,30 $ pour décembre ; à ce rythme (≈ 0,11 $ par jour), l'arrêt de sécurité de 3,50 $
  pourrait être atteint vers le 31/12.

- 15/12 : précisé par Maxime : l'app est **en production** sur Google Play, et les vidéos sont publiées **via Metricool**.

- 15/12 : projet Claude perdu → toute la mémoire du projet est maintenant dans le repo (`CLAUDE.md` + `docs/claude/`).
- 14/12 : dernier passage vérifié par le suivi qualité (24 corrections de texte appliquées).
- 13/12 : vidéos en « 2,5D » (moteur 3D maison + effets), 6 vidéos de janvier préparées en FR et EN (voix Gemini Puck).
  Règle : jamais « aujourd'hui / demain » dans une vidéo, toujours la date.
- 11-12/12 : test de 3 formats de vidéo (Mercure, arbres, Géminides) ; signature « NovaSTEM · gratuit sur Google Play ».
- 11/12 : option B choisie pour le statut de **commerçant** Google Play (garder pubs et achat) : à déclarer dans la
  Play Console avant le 01/02/2027 (conseillé avant le 15/01).

## Décisions et actions en attente

0. **Tableau périodique et notifications** (Maxime) : choisir parmi les planches 134 à 141 du canevas « Maquettes
   NovaSTEM 2 » (lettre A à F ou mélange ; réglage des notifications). Rien n'est codé avant son choix.
1. **Statut commerçant Google Play** (Maxime) : déclarer avant le 15/01/2027 (Play Console → Gérer le compte →
   Détails du compte → À propos de vous, puis Contenu de l'appli). Coordonnées publiques dès le 01/03/2027.
2. **Jeton GitHub de cron-job.org** : lui mettre une date d'expiration (jeton fine-grained limité au repo, droit
   Actions lecture/écriture), remplacer dans cron-job.org, supprimer l'ancien.
3. **Vidéos** : trou dans le calendrier du 17/12 au 01/01 ; sujets proposés à Maxime le 15/12, en attente de son
   choix. Points de publication à confirmer : `video3d/PUBLICATION.md`.
4. **Sujets anciens présentés comme des actualités** (récurrent) : écarter (« none ») ou dater ? Décision de Maxime.
5. Mise à jour « rétention et mesure » de l'app (notifications à l'heure locale, Partager, fils allégés, mesure
   J1/J7/J30…) : prévue début janvier dans la stratégie 2027 ; Maxime dira « compile ».
6. Mettre à jour la version de Flutter avant l'été 2027 (exigence annuelle de Google sur la version d'Android visée).
7. Autres propositions détaillées : `qualite/propositions.md`.
