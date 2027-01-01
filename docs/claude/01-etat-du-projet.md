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

- **Chaîne « Sonnet + Opus »** (depuis le 25/12, remplace l'agent) : tâche programmée Claude, **8 h 11 et 18 h 11 (Paris)**, sur
  l'abonnement de Maxime, 0 $ d'API. 4 fiches au plus par jour (depuis le 01/01/2027), plus « À venir », images, vidéos, traductions. Mode d'emploi : `qualite/CHAINE.md`.
- **Agent de collecte : EN PAUSE depuis le 25/12** (`agent.yml`, case `reprendre`), prêt à repartir jusqu'au 08/01/2027. Avant : 2 passages par jour, **8 h 20 et 18 h 20 (Paris)**, déclenchés par **cron-job.org**
  (tâche « Agent Novum », requête vers l'API GitHub). ≈ 4 fiches par passage, ≈ 0,05 $ par passage (Haiku 5.5).
  Le dimanche soir il fait aussi le « contrôle de la semaine ».
- **Contenu** : deux fils, **Sciences** et **Technologies**, + onglet **À venir** (lancements, éclipses, salons…),
  onglet Jouer (Le Juste Chiffre, Ce jour-là, collection de cartes, musée ; il remplace l'onglet
  Vocabulaire depuis le 20/12), Favoris, onglet Soumettre (mode administrateur), notifications Firebase, 20 langues.
- **Résumé « à blocs »** (depuis le 25/11) : chapô, « En chiffres », questions-réponses, limites.
- **Pubs AdMob** (scénario D, format B) et achat « Retirer les annonces » : code en place.
- **Suivi qualité** : **en pause depuis le 25/12** (la chaîne vérifie ses fiches avant de publier). Avant : une tâche programmée Claude vérifie chaque passage sur ses sources et corrige les fiches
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
- 01/01/2027 (18h57), « compile » de Maxime : **version 1.0.104 en test interne** Google Play (verte à 19h10) : rappel d'un événement retiré annulé sur le téléphone, « Résumé en préparation »
  10 jours au plus. Plus rien n'attend « compile » ; mise en production à faire par Maxime.
- 01/01/2027 (18h46), demande de Maxime : **des sujets qui parlent au monde entier, pas à un seul pays**. Une loi, un service ou un chantier limité à un pays (France comprise) est écarté, ou
  raconté avec un angle mondial prouvé par 2 sources. Découvertes, exploits et règles de toute l'Union européenne restent acceptés, **et les vols d'Ariane aussi** (très visibles).
  Appliqué le soir même : fiche sur la Grèce réorientée (« de plus en plus de pays… »), cartes France (réseaux sociaux), tabac et BYD retitrées, carte Ariane/Galileo remise ; retirées :
  Royaume-Uni (réseaux sociaux, même sujet que la France), IA de l'Assurance Maladie, réacteur turc, et le comptage français des oiseaux du calendrier (le comptage mondial reste).
  Les cartes retirées sont désormais copiées dans `qualite/cartes_retirees.json` (une 2e sauvegarde le même jour écrase la première).
- 01/01/2027 (18h01), demande de Maxime : **même changement pour « À venir »**. Constat : 23 fusées et satellites sur 56 cartes, 2 cartes de santé, aucun animal, car les
  cartes ★★★ (55 sur 86) passaient tous les plafonds. Désormais une carte doit donner envie à un non-passionné de noter la date ; 10 fusées au plus ; seuls les très
  grands événements passent quand l'onglet est plein (remplace sa règle du 04/11 « les ★★★ passent toujours »). **14 grands événements ajoutés** du 2 au 5 janvier (pleine Lune, comptage d'oiseaux,
  batteries à changer soi-même, vaccin contre le cancer, taxis volants, astéroïde, COP32…), dates vérifiées sur 2 sites. Détail : `qualite/CHAINE.md`.
  **Choix de Maxime (18h23)** : les 14 cartes de petites fusées et satellites peu connus sont retirées (`retirer` dans `qualite/corrections_texte.json`). Pour en
  ramener une : `{"table": "upcoming_events", "remettre": "<id>"}` dans le même fichier (copie dans `qualite/cartes_retirees.json`).
  Cohérence vérifiée avec « Passé » (aucune des 14 n'y figure, aucun résumé n'en parle). Deux petits défauts de l'appli corrigés (dans la 1.0.104) :
  le rappel d'une carte retirée est bien annulé sur le téléphone, et « Résumé en préparation » disparaît après 10 jours.
- 01/01/2027 (17h41), choix de Maxime : **actualités plus grand public, adoptées tout de suite** (il les trouvait « trop niche, trop précises, pas assez importantes »).
  Une vraie avancée doit aussi passer par une « porte » (me concerne, m'émerveille, change le monde, tout le monde en parle) ; 4 fiches par jour au plus, dont une
  spécialisée ; titres qui commencent par la surprise ou la conséquence. Chaque fiche garde sa note `public` dans le repo privé (`public.json`) pour la comparer un jour aux lectures.
  Détail : `qualite/CHAINE.md`. L'ancien agent, en pause, garde son pré-tri d'avant.
- 29/12 (0h40), demande de Maxime : **mêmes pubs dans « Passé » que dans « À venir »** (une toutes les 8 cartes ; le bandeau en bas de la page d'un événement
  existait déjà) et **recherche dans Événements** (loupe en haut : à venir et passés, par mot ou par domaine). **Compilé (« compile » à 0h45) : version 1.0.103 en test interne**, verte à 1h05.
  Plus rien n'attend « compile » ; mise en production à faire par Maxime.
- 29/12 (0h08), « compile » de Maxime : **version 1.0.102 en test interne** (verte à 0h29) avec l'onglet « Passé », la nouvelle disposition et les événements en
  favoris. La mise en production reste à faire par Maxime. Le site ne change pas : ses pages (`site/`) sont à part, sans « Passé ».
- 29/12 (0h03), demande de Maxime : **événements en favoris**. Codé : marque-page en haut de la page de chaque événement (à venir ou passé), ou appui long sur
  sa carte. L'écran Favoris a deux onglets, Actualités et Événements, et s'ouvre aussi depuis Événements. Gardé sur le téléphone seulement (`evenements_favoris`
  dans `etat.dart`), la date et le résumé suivent la base. Compilé dans la 1.0.102.
- 29/12 (nuit), **nouvelle disposition codée** (choix de Maxime à 23h54 : version A, « Événements », « ne pas surcharger ») : en bas Actualités, **Événements**,
  Jouer, Réglages. Événements réunit À venir et Passé, avec un seul bouton de filtre (Tout, Sciences, Technologies). Favoris s'ouvre par le marque-page en haut des
  Actualités. En haut des Actualités : logo, flamme, marque-page, recherche ; en haut des Événements : logo, flamme, marque-page. « Personnaliser l'accueil » est passé en bas du fil et dans les Réglages.
  Code : `app/lib/onglets.dart`, `app/lib/evenements.dart`. Compilé dans la 1.0.102. Maquettes : https://claude.ai/artifact/3mzo5vUGvLsAFYVW2aocrJ
- 28/12 (23h30), demande de Maxime : **à chaque fin d'événement, le résumé s'écrit tout seul dans « Passé »**, complet mais avec peu d'abonnement. Une seule
  recherche par événement (sous-agent Sonnet, page testée avant d'être rendue), relecture Opus sur les preuves sans refaire la recherche. Coût réel à mesurer
  sur les premiers passages (journal de la chaîne).
- 28/12 (nuit), **onglet « Passé » codé** (pages approuvées par Maxime à 22h50, avec la consigne « ça doit s'adapter à absolument tous les cas ») : 4e onglet de
  l'accueil, grandes cartes, puis une page par événement assemblée à partir de 17 formes (déroulé, vote, palmarès, comparaison, carte des lieux…) et de 77 dessins
  (`app/lib/passe/`). Textes écrits par la chaîne, 4 par passage, avec preuves (`agent/bilans.py`) ; les 28 événements déjà passés sont remplis, 5 doublons cachés.
  Le mot « Reporté » devient « Nouvelle date », et « La date a peut-être changé » disparaît. **L'onglet n'apparaîtra dans l'appli qu'après « compile »**
  (attention au lancement Product Hunt du 6 janvier).
- 28/12 (22h), demande de Maxime : **toutes les dates d'« À venir » vérifiées sur le web**, 15 cartes corrigées (`qualite/corrections_texte.json`). Le programme
  affichait ou envoyait « Reporté » pour un simple changement d'heure ou de fuseau (GTA 6) : corrigé. Un report doit maintenant être retrouvé sur 2 sites
  avant d'être affiché, et la chaîne revérifie jusqu'à 6 cartes par passage. Suite : onglet « Passé », ci-dessus.
- 28/12 (1h), **lancement Product Hunt** préparé pour le **mercredi 6 janvier 2027 à 9 h 01** (jour choisi par Maxime) : site en anglais
  (`site/en/`, même code, bouton FR / EN, choix automatique selon la langue du navigateur), 6 images et textes en anglais
  (`store/producthunt/janvier-2027/`), vidéo refaite dans la nuit (36 s à 60 images/s, ouverture SpaceX en 3D, `video3d/projets/product-hunt/`). Accord de Maxime à 0h52 : **site anglais en ligne et date
  réservée** (déplaçable). Reste à lui : la vidéo sur YouTube. Condition : la 1.0.101 en production sur Google Play avant le 6 janvier (examen de Google : jusqu'à 7 jours, parfois plus).
- 27/12 (18h), **pubs corrigées dans l'appli** (« oui, corrige » de Maxime) : aucune pub sur les téléphones-robots de Google, une annonce demandée
  seulement quand sa place approche (avant : 8 à chaque ouverture), place des bandeaux toujours gardée pour qu'une annonce en retard s'affiche.
  Compte AdMob vérifié avec lui : appli « Prêt », app-ads.txt validé, aucun problème de règles. **Compilé en 1.0.101, en test
  interne Google Play** (18h28) ; à passer en production par Maxime.
- 27/12 (17h45), **plus de « vidéo de la semaine »** (décision de Maxime) : la chaîne n'en fabrique plus le samedi, `video.yml` est désactivé et
  l'agent en pause ne peut plus la lancer. Celle du 26/12 (Starship) n'est pas publiée. Les vidéos courtes déjà programmées ne changent pas.
- 26/12 (13h50), **compilé : 20 langues + corrections de la 1.0.99 + 30 secondes + heure protégée** réunis sur `main`. Plus rien n'attend
  « compile ». Liste des corrections : https://claude.ai/artifact/6nJouqFK1C41AZkJsHQTdm. Les fiches anciennes continuent d'être
  traduites par le robot (`langues.yml`), sans nouvelle compilation à faire.
- 26/12 (1h18), « une fois que tout est terminé tu peux tout compiler » : **une seule version** réunit les 20 langues (branche
  `claude/project-thread-1lbrkz`, `09-langues.md`), les 30 secondes par question, l'heure protégée et les corrections de la 1.0.99. Compilée quand les
  questions des jeux sont traduites et relues.
- 25/12 (minuit), **les 8 problèmes de la vérification de la 1.0.99 sont corrigés** (« corrige tout » de Maxime), branche
  `claude/project-thread-o4pp1q`, attend « compile ». Les raretés relues (`.github/cartes/legendaires.txt`) seront en ligne à la
  prochaine publication des cartes (vers le 27/12). Détail : fin de 08-fidelisation.md.
- 25/12 (23h30), **30 secondes par question** dans les deux jeux et **heure du téléphone sans effet** (pochettes, musée, questions,
  série) ; l'enregistrement de la collection ne peut plus se mélanger (perte rare trouvée par la vérification). Codé, attend « compile »
  avec les corrections de la vérification générale (branche `claude/project-thread-o4pp1q`). Détail : fin de 08-fidelisation.md.

- 26/12, 8h26 : **première vraie publication de la chaîne « Sonnet + Opus » réussie** : 3 fiches, 1 carte « À venir » (Chang'e 7), 0 écriture refusée,
  traductions et notifications parties. L'agent payant est bien resté en pause à 8h20 (0 $).
- 25/12, 22h57 : **Maxime choisit « Remplacer l'agent »** après le dernier test comparatif (agent 6,7/10 à la publication, Sonnet + Opus 8,4 du
  premier coup, agent corrigé 8,6 ; https://claude.ai/artifact/XyvvmSBxw6ud6sR2gmaKcG). La chaîne publie matin et soir, avec un choix de sujets
  plus strict (filtre « vraie avancée », étoiles sévères). Agent payant et suivi qualité en pause. À faire avec lui : mesurer l'abonnement
  le 03/01/2027 (fin des limites doublées), puis décider le 08/01 de garder ou de retirer l'agent. Retour en arrière : fin de `qualite/CHAINE.md`.
- 25/12, 23h : le suivi qualité peut **remettre une carte « À venir » retirée à tort** (oui de Maxime, gratuit ; mode d'emploi :
  `qualite/PROTOCOLE.md`). La carte sur la loi française des réseaux sociaux est remise.
- 24/12, 21h : la **chaîne « Sonnet + Opus » fait maintenant tout ce que fait l'agent** (demande de Maxime) : titres, vidéos, images vérifiées,
  onglet « À venir » (cartes, lancements, résumés, doublons, « C'est arrivé »), traductions, contrôle du dimanche, texte de la vidéo du samedi,
  propositions des lecteurs. Les programmes de l'agent tournent tels quels et posent leurs questions à la session Claude au lieu de l'API
  payante (`agent/relais.py`). En plus : 2e source pour les affirmations fortes, et phrase « équipe, revue, date ». **Toujours en essai, rien
  n'est publié.** Dernier test comparatif le 25/12 au soir, puis Maxime décide de remplacer l'agent ou non (étapes : fin de `qualite/CHAINE.md`).
- 24/12, 10h20 : l'alerte « Tes pochettes sont prêtes » sonnait trop tôt (recalculée au retour dans l'appli, pas à l'ouverture depuis zéro).
  Corrigé, et elle annonce le vrai nombre (3 + pochettes de la série). « Compile » du 24/12 à 10h29 (1.0.99), avec le nettoyage des cartes déjà gagnées.
- 23/12, 22h30 : **robot qui vérifie l'image de chaque carte** (règle absolue de Maxime : la vraie image du sujet, sinon aucune). Premier
  passage fait sur le million (fiches des photos), publication lancée ; deuxième passage (ouvrir les photos une par une) en arrière-plan
  pendant plusieurs jours, puis nouvelle publication. Côté appli (« compile » du 24/12 à 10h29, 1.0.99) : les cartes déjà
  gagnées perdent elles aussi leurs mauvaises images (avant, une photo retirée par le robot restait sur la carte gagnée). Détail : fin de `08-fidelisation.md`.
- 23/12 soir : **chaîne « Sonnet + Opus » construite** pour remplacer l'agent payant (collecte, contrôles et publication gratuits : `chaine.yml` ; consignes :
  `qualite/CHAINE.md`). **En essai, rien n'est publié** ; l'agent payant continue. Pas encore repris : vidéos, photos vérifiées, résumés et traductions des
  cartes « À venir », lancements de fusées, contrôle du dimanche, vidéo de la semaine, propositions des lecteurs.
- 23/12, « compile » à 16h55 (version 1.0.97) : « En bref » des fiches de cartes refait, l'essentiel en grand sur la couleur de la catégorie, la suite
  dessous sans répéter (détail : fin de `08-fidelisation.md`).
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
