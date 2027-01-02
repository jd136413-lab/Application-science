# 07 — Historique du projet (grandes étapes)

Une ligne par étape, la plus récente en bas. Détail jour par jour : `docs/JOURNAL.md` (jusqu'au 09/11) puis
`qualite/journal.md` (chaque passage depuis le 25/11) et l'historique Git. **Claude ajoute une ligne datée ici
après chaque changement important.**

## Octobre 2026 — construction et publication

- 18/10 — Phase 0 : ménage du premier essai (ancien repo archivé, ancien Supabase supprimé), repo public
  `Application-science`, projet Supabase, clé Anthropic + limite de dépense.
- 18/10 — Phase 1 : table `advances`, index, lecture publique (RLS). Phase 2 : agent Python (Haiku par défaut, anti-doublons,
  sorties JSON garanties). Phase 3 : maquettes, nom **Novum**, logo « No 102 » (case du nobélium), fils Sciences et
  Technologies, images libres seulement.
- 19/10 — Phases 4 à 8 : app Flutter compilée dans le cloud (web + APK), onglets par période, filtres, tri, favoris,
  thème sombre, 20 langues (traduction sur le téléphone par ML Kit), icône, clé de signature fixe, notifications Firebase.
- 19/10 — Agent automatique 2 fois par jour via **cron-job.org** (l'horaire de GitHub ne se déclenchait pas).
- 20/10 — Nouvelle marque **NovaSTEM** (recherche INPI/TMview), mention IA (AI Act), compte Play Console vérifié.
- 21-23/10 — Statistiques anonymes, nouveau barème d'étoiles, écran Notifications, résumé en 3 parties, onglet
  Vocabulaire, nouvelle stratégie des sources (≈ 160 puis 180 sources), contrôle de la semaine, envoi automatique
  sur Google Play (tests internes), onglet Nouveautés.
- 24/10 — **Test fermé ouvert** sur Google Play (version 1.0.40, 12 testeurs, France, Belgique, Canada).
- 31/10 — Traductions faites par l'agent, familles élargies, plusieurs sources par avancée, nouvel accueil « magazine ».

## Novembre 2026 — qualité, pubs, vidéos

- 01-03/11 — Onglet **À venir** (événements), infos pratiques, plusieurs sources.
- 03-05/11 — Rédaction en deux temps (réécriture + relecture), traitement par lot (−50 %), essais A/B des consignes,
  budget fixé à **2 € par mois** (04/11), `economie.py`.
- 07-08/11 — **Publicités AdMob** (scénario D, format B) et achat « Retirer les annonces » ; vidéos officielles à
  l'appui des fiches ; bilan qualité sur 15 jours (6,7 → 7,7 / 10).
- 09-10/11 — Statistiques sans robots ; traductions des événements À venir.
- 17-18/11 — Onglet **Soumettre** et boîte à idées (propositions des lecteurs, mode administrateur, sécurité).
- 25/11 — Résumé **« à blocs »** (chapô, En chiffres, questions, limites) pour les fiches et les cartes À venir.
- 25/11 — Lancement du **suivi qualité automatique** (tâche programmée après chaque passage, `qualite/`).

## Décembre 2026 — vérification des sources, stratégie, vidéos

- 02/12 — Fusion des doublons et corrections de texte via le workflow gratuit `corriger-cartes`.
- 04/12 — Vidéo tardigrade (3D Blender).
- 06/12 — Décision : le suivi qualité **vérifie chaque fiche sur ses sources** et corrige (priorité n° 1).
- 07/12 — Repo privé `novastem-suivi` alimenté par l'agent (secret `SUIVI_TOKEN`) ; études vidéo (styles, de la vidéo à
  l'installation) ; moteur vidéo 2D, mascotte Nova.
- 08/12 — **Stratégie 2027** (7 études) ; sauvegarde hebdomadaire de la base ; correctif de l'agent (lecture limitée à
  1 000 lignes).
- 10/12 — Vidéo quasi-lune en FR et EN ; voix FR Edge Rémy.
- 11/12 — Test de 3 formats de vidéo ; bandeau de fin « tape NovaSTEM dans Google Play » ; liens suivis `app.html` ;
  migration 027 (fidélité J1/J7/J30) ; banc d'essai des voix → **Gemini Puck** ; option B pour le statut de commerçant.
- 12/12 — Signature vidéo permanente (version B) ; Puck aussi en anglais.
- 13/12 — Vidéos en **2,5D** (moteur 3D maison en C, effets de cinéma), 6 vidéos de janvier FR + EN ; dates au lieu
  de « aujourd'hui / demain ».
- 14/12 — Le projet Claude est perdu ; les tâches programmées sont désactivées.
- 15/12 — Toute la mémoire du projet est mise dans le repo : `CLAUDE.md` + `docs/claude/`.
- 15/12 — Précisé par Maxime : app **en production** sur Google Play ; vidéos publiées **via Metricool**.
- 15/12 — Tâches programmées recréées ; nouvelle règle vidéos : sujets, puis vidéos validés par Maxime avant publication.
- 15/12 — 6 nouvelles vidéos (12 versions FR/EN) fabriquées et envoyées à Maxime pour vérification ; janvier inchangé, nouvelles vidéos à partir de février.
- 15/12 — Accord de Maxime : les 6 vidéos programmées dans Metricool (03, 08, 13, 18, 23/02 et 03/03), descriptions avec question pour les commentaires.
- 16/12 — Suivi qualité : titre simplifié refusé s'il garde les mêmes noms propres (`titres.py`) ; 23 corrections de fiches.
- 16/12 soir — Suivi qualité : `corriger_cartes.py` accepte un `id` (corriger une seule fiche quand la phrase existe ailleurs) ; 21 corrections de fiches (dont 2 erreurs de fond sur la fiche Galleri).
- 17/12 matin — Suivi qualité : carte The Duskbloods faussée par un article sur Squadron 42 (date, fausse alerte « reporté ») ; réparée et garde-fou ajouté dans `a_venir.py` (nom propre de la carte exigé dans l'article) ; `corriger_cartes.py` répare aussi les champs d'une carte ; 22 corrections de fiches.
- 17/12 soir — Suivi qualité : 30 corrections de fiches (dont « Mercedes constructeur américain », 1 604 ch, étude ADN de juin datée, signal GJ 725A capté une seule fois) ; filtre doublons : mots d'habillage nature.com ignorés ; alerte au relecteur pour une « limite » qui est un projet.
- 18/12 matin — Suivi qualité : 24 corrections de fiches et cartes (Velociraptor « quatre crânes », bactérie « CO2 de l'air » et étude de septembre datée, Starliner au 19/01) ; `a_venir.py` : une échéance « d'ici fin … » repoussée envoie « reporté » et non plus « avancé » (fausse alerte Nebula-1 / Hyperbola-3) ; filtre doublons : noms d'institutions ignorés.
- 18/12 soir — Suivi qualité : 39 corrections de fiches et carte (sélénium « 55 µg = maximum » faux, plasma « atomes arrachés », étude vitamine B3 de juillet datée, galaxie la plus pure 1,1 milliard d'années, carte Zelda : ce sont les premiers extraits vidéo, pas les premières images) ; aucune correction du programme ; piste Crossref (dater les études republiées par ScienceDaily) en propositions.
- 19/12 matin — Suivi qualité : 27 corrections sur les 4 fiches (datation par luminescence mal expliquée, erreur reprise de Nature ; réponse vide sur la collision quantique ; orages tropicaux : effet de nuit et chiffres ajoutés ; spins : prépublication signalée). Aucune correction du programme.
- 19/12 soir — Suivi qualité : 28 corrections (chien robot de Cortical Labs : « les neurones apprennent » faux et chiffres d'un autre essai ; cosmologie DES : chapô trop fort, 3 sigma ajouté ; phages : limite fausse ; carte Foundayo : comparaison chiffrée avec le Wegovy oral) ; `a_venir.py` : deux lancements différents ne sont plus retirés comme « doublon » (Epsilon S et fusée allemande supprimées à tort) ; `redaction_blocs.py` : la réserve écrite hors du bloc limites y est déplacée.
- 20/12 matin — Suivi qualité : 26 corrections (lunettes Meta : titre et chapô faux, c'est l'interlocuteur qui voit l'avatar ; clinker au micro-ondes : réacteur « qui traite déjà 100 kg » faux ; conjecture de Beal : la preuve vérifiée par ordinateur n'est pas celle du manuscrit, non relu ; boucliers thermiques : ablation expliquée ; carte Epsilon S, revenue après la correction d'hier : « succède à la M-V » faux). Aucune correction du programme.
- 21/12 matin — Suivi qualité : 37 corrections (rat-taupe nu : limite automatique « nombre de personnes non précisé » fausse, 72 animaux ; épopée d'Erra : titre adouci, personnages et musée présentés ; satellite chinois : China Mobile ajouté, jargon retiré ; drone au laser : SolaNika et distance ; carte Starship : limite météo fausse) ; `a_venir.py` : une carte À venir du même jour et au même nom qu'une carte existante n'est plus créée en double (Starship vol 16).
- 19/12 — Widgets de l'écran d'accueil Android (planche 123) : 3 widgets réglables (À la une, Les 3 du jour, Le jeu du jour), écran de réglages avec aperçu, étape ajoutée à `app.yml` (branche de travail, pas encore fusionnée).
- 19/12/2026 : test d'ensemble des 8 fonctions de fidélisation (banc web, 4 langues, 2 thèmes, 2 tailles) ; 2 corrections (carte rendez-vous, widget À la une vide).
- 19/12 (23 h 30) — Fidélisation fusionnée sur `main` (squash) et compilée après le « compile » de Maxime ; avant : `sauvegarde/avant-fidelisation-18-12`.
- 20/12 — Retouches fidélisation (demande de Maxime) : réactions et « Les 3 du jour » retirées (widget Android compris), jeux ouverts par une manette dans l’en-tête de l’accueil, une seule question par jour (fin de l’entraînement et du bonus), réglette du Juste Chiffre élargie (÷1 000 / ×1 000, zones extrêmes qui accélèrent, boutons − / +). Avant : commit `eff05f5`.
- 20/12 — Onglet « Jouer » à la place de Vocabulaire (jeux du jour, point rose), jeu de vocabulaire « Mots en vrac » (révision espacée, mots des fiches), tableau périodique v2 (atomes + 17 légendaires gagnés par des exploits, « Pile dans le mille » → l'or ; ≈ 4 ans et demi pour tout compléter ; éléments de la 1.0.83 gardés). Branche de travail, pas encore compilé. Avant : commit `66258d8`.
- 20/12 — Widgets Android plus stylés (« rend les widgets plus stylés ») : « À la une » avec la photo de la fiche en fond (voile sombre) ou le dégradé du domaine et sa grande icône, « Le jeu du jour » avec tuiles colorées, série et barre d'atomes du prochain élément ; arrondi d'Android 12 ; aperçu fidèle sur un faux fond d'écran. Avant : commit `525fc0e`. Pas encore compilé pour Android.
- 20/12 (nuit) — Vocabulaire : une partie par jour, 1 question pour 10 mots (5 max), moins de répétitions ; durée du tableau retirée de l’appli ; maquettes 134 à 141 (6 tableaux périodiques A à F, notifications mélangées) en attente du choix de Maxime.
- 20/12 (matin) — Tableau périodique v3 « pochettes et défis » (maquette D développée) : raretés réelles, fiches éducatives, pochette du lundi, défis de la semaine, 14 grands défis, fabrication avec la poussière d’étoile ; ≈ 3 ans en venant chaque jour. Branche de travail, pas encore compilé. Avant : commit `350a752`.
- 20/12 (11h45) — « compile » : tableau v3 et vocabulaire une partie par jour fusionnés sur main (`d52fb49`), version 1.0.85 envoyée en test interne Google Play.
- 20/12 (soir) — Tableau v4 : progression linéaire (1 nouvel élément max par pochette, garanti à la 10e), 17 grands défis (≈ 160 paliers), rendez-vous quotidien retiré ; maquettes 144 (« 1 tonne de roche ») et 145 (clarté, ergonomie) en attente. Branche de travail, pas compilé. Avant : commit `3064b60`.
- 20/12 (18h20) — « F, compile » : cartes des éléments avec la production mondiale par an et la taille du cube ; tableau v4 et retrait du rendez-vous quotidien compilés (1.0.86).
- 21/12 (0h20) — Maquettes 147 à 149 : 6 idées de cartes à collectionner scientifiques (millions de cartes, sources gratuites), en attente du choix de Maxime.
- 21/12 (0h30-1h15) — Choix du million de cartes (5 albums, 10 raretés façon WikiMasters, planche 152), démo des animations, robot gratuit « Fabriquer les cartes » écrit, essai réussi (10 316 cartes), vrai million lancé sur GitHub.
- 21/12 (8h50) — Le million de cartes est fabriqué (Release « cartes », 1 000 000 cartes, ≈ 40 % avec photo libre, ≈ 51 % avec article Wikipédia). Prochaine étape : écrans de l'appli.
- 21/12 (16h15) — Raretés des cartes vérifiées et refaites selon la célébrité réelle (lectures Wikipédia, QRank) sur tout le million ; intrus (présidents, patrons, drogues) retirés.
- 21/12 (16h40) — Maquettes 153-154 de l'onglet Collection (inspiré de WikiMasters) ; logique des cartes et téléchargement codés sur la branche.
- 21/12 (17h30) — Cartes à collectionner dans l'onglet Jouer (à la place du tableau, devenu 6e album) : collection, albums, fiche avec résumé Wikipédia, pochettes toutes les 3 h, doubles, fabrication, vitrine ; « compile » demandé.
- 21/12/2026 (17h20) — Compilation verte : version 1.0.87 (cartes à collectionner dans Jouer) envoyée en test interne Google Play.
- 21/12/2026 (17h50) — Demande de Maxime : tableau périodique = 6e catégorie de cartes « Méga spéciale » (ancien système retiré, départ à zéro), fiche sans vitrine ni « grandes Wikipédias », noms et résumés dans la langue, robot gratuit « enrichir » (plus de photos) lancé, doc de titres d'infos proposée.
- 21/12/2026 (18h50) — Maxime choisit « Supernova » (ex-Méga spéciale) et les infos de chaque carte ; codé [skip ci] (infos_cartes.dart, « À savoir », « En bref » = toute l'intro Wikipédia) ; robot « infos » (branche cartes/infos) lancé, en attente du robot des images.
- 21/12/2026 (21h45) — « compile » : version 1.0.88 (cartes Supernova, infos choisies, « À savoir ») envoyée en test interne Google Play ; 1er essai raté sur un téléchargement coupé du NDK, relancé sans changer le code.
- 21/12/2026 (22h30) — Demandes de Maxime : catalogue « Toutes les cartes », bouton « Voir ma collection » réparé, pubs dans Jouer, infos des fiches alignées (maquette A/B/C), vocabulaire plus difficile ; codé [skip ci], pas compilé.
- 21/12/2026 (22h20) — Maxime choisit l'alignement B des infos et garde ses blocs AdMob actuels pour les jeux ; 10 maquettes de l'écran Jouer (collection en premier) envoyées.
- 21/12/2026 (22h40) — Maxime choisit la maquette 9 de l'écran Jouer ; codée [skip ci] : collection en premier, un seul gros bouton, bonus pour les 3 jeux finis.
- 21/12/2026 (22h35) — Rythme des pochettes conseillé et codé [skip ci] : une toutes les 6 h, 3 en attente, 3 de bienvenue.
- 21/12/2026 (22h30) — « compile » : écran Jouer n° 9, catalogue, pubs dans Jouer, vocabulaire plus difficile, infos en colonnes, pochettes toutes les 6 h.
- 21/12/2026 (22h40) — Version 1.0.89 en test interne (verte). Maxime demande le plus d'images possible sur les cartes : robot « Images des cartes » créé, dessins dans l'appli codés [skip ci].
- 21/12/2026 (minuit) — Page « Jouer » sur le site (jeux, collection, cartes), à la demande de Maxime. Robots des cartes corrigés (limite de demandes de GitHub atteinte pendant une publication : 5 morceaux perdus puis remis) et rangés sur main.
- 22/12/2026 (0h30) — Images trop zoomées sur les cartes : 12 designs proposés, Maxime choisit la 10 « Affiche » avec des reflets dynamiques et réalistes ; codée, mise sur le site, [skip ci] pour Android.
- 22/12/2026 (0h45) — Reflets refaits à la demande de Maxime : aucun sur les trois premières raretés, spectaculaires sur Mythique, Légendaire et Supernova ; portraits montrés entiers. Sur le site, [skip ci] pour Android.
- 22/12/2026 (1h30) — Reflets : Maxime n'aime pas les cercles ; il choisit parmi 8 essais les faisceaux (Mythique), la foudre (Légendaire), la galaxie (Supernova). Premiers exemples d'illustrations 3D pour les éléments (12 images).
- 22/12/2026 (1h50) — Éléments : Maxime veut de vraies photos très parlantes plutôt que des scènes 3D ; page d'essai pour le mercure (10 photos libres).
- 22/12/2026 (2h10) — Éléments : photo n° 1 retenue pour le mercure ; page d'essai avec une vraie photo pour chacun des 118 éléments, Maxime juge avec « Bien » / « Moins bien ».
- 22/12/2026 (2h30) — Éléments : les 118 photos validées par Maxime sont dans les cartes de la collection ; reflets allégés au milieu de toutes les cartes pour bien voir la photo. Sur le site, [skip ci] pour Android.
- 22/12/2026 (3h30) — Grande vérification de tous les jeux et cartes demandée par Maxime (« la cohérence ») : questions relues, « tu » partout, types et métiers traduits en 20 langues, robot « Vérifier les cartes ». Détail : 08-fidelisation.md. [skip ci] pour Android.
- 22/12/2026 (6h) — Robot des images fini (92 % des cartes ont une image, 64 % une vraie photo) ; images contrôlées, puis robot « Vérifier les cartes » lancé en complet (branche verifier-cartes/complet).
- 22/12/2026 (7h30) — Le million de cartes vérifiées est en ligne sur le site (6 318 cartes hors sujet remplacées, 63 % de vraies photos, 92 % avec une image). L'appli Android attend « compile ».
- 22/12/2026 (9h55) — « Compile » de Maxime : version 1.0.90 (cartes « Affiche », reflets, 118 photos d'éléments, dessins, « tu » partout, types et métiers traduits) lancée vers le test interne Google Play.
- 22/12/2026 (12h30) — Maxime trouve les cartes trop petites à l'ouverture : 6 systèmes d'ouverture « une carte à la fois, en grand » à essayer sur le site (jouer/index.html?demo=ouvertures). Rien de changé dans l'appli tant qu'il n'a pas choisi. [skip ci]
- 22/12/2026 (13h30) — À la place des 6 essais, Maxime demande une très belle ouverture « comme TCG Pocket ». Faite et mise à l'essai sur le site (jouer/index.html?demo=paquet) : manège de pochettes métallisées, déchirure du doigt, cartes une à une ou toutes d'un coup, photo plein écran dès Épique. Pas encore dans l'appli. [skip ci]
- 22/12/2026 (14h30) — Ouverture de pochette v2 après l'avis de Maxime : plus de choix du paquet, plus de photo plein écran, un petit effet accordé à chaque carte (plumes, feuilles, étoiles filantes, formules…), scène refaite pour la fluidité, image qui clignotait supprimée. À l'essai sur le site. [skip ci]
- 22/12/2026 (15h) — Ouverture de pochette : plus de lag à la première pochette (photos et reflets préparés pendant le chargement), et montée en puissance de Rare à Supernova à la demande de Maxime. Bouton « Choisir la rareté » sur la page d'essai. [skip ci]
- 22/12/2026 (16h) — « C'est bien, compile » : la nouvelle ouverture de pochette passe dans l'appli (version 1.0.91, test interne Google Play) et sur le site, traduite en 20 langues ; page des 6 premiers essais retirée.
- 22/12/2026 (22h45) — Vidéo de 32 s sur les pochettes et la collection (vraie appli filmée image par image, dragon bleu, galaxie d'un million de cartes), envoyée à Maxime pour avis ; rien de publié.
- 22/12/2026 (23h25) — Vidéo des pochettes : Maxime approuve la version française ; version anglaise (34,4 s) fabriquée et envoyée. Rien de publié : la version avec cartes doit d'abord passer en production, et Metricool est plein jusqu'à fin mars. [skip ci]
- 23/12/2026 (2h30) — Vidéo des pochettes, français et anglais : chance de la Supernova corrigée à 0,02 % (seul chiffre changé). [skip ci]
- 28/12/2026 (11h15) — Vidéo des cartes à collectionner programmée en premier sur tous les réseaux à la demande de Maxime (29/12 ; TikTok le 01/01), toutes les autres décalées d'un créneau sauf 02/01 et 21/01. [skip ci]
- 31/12/2026 (13h) — Short YouTube des cartes refusé par Buffer le 29/12 (Shorts automatiques bloqués sur le plan gratuit) : reprogrammé le 01/01 à 22 h dans Metricool. Choix demandé à Maxime pour les Shorts suivants. [skip ci]
- 01/01/2027 (17h) — Cause du blocage des Shorts trouvée (Buffer gratuit, coupé le 29/12). Robot YouTube écrit, pas encore branché : attend le choix de Maxime. [skip ci]
- 01/01/2027 (17h15) — Maxime choisit le robot YouTube. Calendrier de 17 Shorts prêt, périhélie du 02/01 activé dans Metricool. On attend ses 3 clés Google. [skip ci]
- 01/01/2027 (17h20) — Robot YouTube branché par Maxime (3 secrets GitHub `YOUTUBE_…`) : 17 Shorts programmés du 05/01 au 11/02. [skip ci]
- 01/01/2027 (17h25) — Maxime confie à Claude la publication sur les 4 réseaux (Metricool, Buffer, robot YouTube) ; contrôle des sorties mercredi et dimanche. [skip ci]
- 22/12/2026 (17h) — Pubs discrètes ajoutées dans 6 écrans de cartes, avec les blocs AdMob existants ; petits boutons au texte coupé réparés. Attend « compile ». [skip ci]
- 22/12/2026 (22h30) — Retouches demandées par Maxime : pochette ouverte sur la coupure, écrans de cartes allégés, widget plus simple, plus aucun nom anglais sur les cartes (robot et appli), pubs en bandeaux fins (choix de Maxime : entre les blocs dans Jouer et Collection). Attend « compile ». [skip ci]
- 22/12/2026 (22h35) — Supernova devient la carte la plus rare, à la demande de Maxime : 0,05 % par carte (1 pochette sur 400), sans garantie. Attend « compile ». [skip ci]
- 22/12/2026 (22h50) — « Compile » : tout ce qui précède passe dans l'appli (version 1.0.92, test interne Google Play) et sur le site.
- 22/12/2026 (minuit) — Jeux : interface « Grandes tuiles » (choix de Maxime, la 1 sur 6), rien ne défile, pub fixe en bas. Mon parcours sans les 118 éléments, pochettes bonus chaque jour selon la série (1 à 5), bouton « Voir ma collection » retiré de Jouer. Attend « compile ». [skip ci]
- 23/12/2026 (1h) — « Mon musée » codé (cartes exposées, poussière en continu, réserve d'un jour), achat de cartes en lots par catégorie et à l'unité (Supernova : 100 000), doubles changés tout seuls en poussière, « Doubles et fabrication » supprimé, animation des 100 cartes, gains divisés par trois pour un jeu sur la durée. Attend « compile ». [skip ci]
- 23/12/2026 (1h) — « Compile » : « Grandes tuiles », pochettes de série, « Mon musée » et achat de cartes passent dans l'appli (version 1.0.93, test interne Google Play) et sur le site.
- 23/12/2026 (1h55) — 8 retouches demandées par Maxime : « Mes cartes » sans défilement, Supernova à 0,02 % et 20 par jour au musée, bas du musée centré, date de « Ce jour-là » écrite une seule fois, questions propres à chaque joueur, cartes sans texte sur la photo, écran de chargement au logo, « En bref » refait. Attend « compile ». [skip ci]
- 23/12/2026 (2h) — « Compile » : les 8 retouches passent dans l'appli (version 1.0.94, test interne Google Play) et sur le site.
- 23/12/2026 (3h) — « Compile » : jeu « Mots en vrac » supprimé, onglet Jouer sur une page avec la pub fixe en bas, pubs en « Erreur d'affichage » réparées (version 1.0.95, test interne Google Play, et site).
- 23/12/2026 (12h) — Sons à l'ouverture des pochettes (faits maison) et alerte « Me prévenir quand tout est prêt ». Attend « compile ». [skip ci]
- 23/12/2026 (12h40) — Sons choisis par Maxime : ouverture « Souffle et chœur » (n° 9) qui suit le doigt, puis harpe et petit orchestre selon la rareté, sans aucun bruit de carte. « Compile » à 12h39, avec l'alerte des pochettes.
- 23/12/2026 (16h40) — Metricool : 28 publications de janvier et février déplacées à la demande de Maxime pour un rythme régulier (une vidéo tous les 4 à 7 jours), rien de supprimé. Limite confirmée : 20 publications publiées par mois civil. [skip ci]
- 23/12/2026 (17h) — Buffer ajouté pour dépasser les 20 publications par mois. Règle permanente de Maxime : Metricool pour TikTok, Buffer pour Instagram, Facebook et YouTube, sans avoir à le redire. [skip ci]
- 23/12/2026 (17h15) — Demande de Maxime : 3 vidéos par semaine sur chaque réseau. Buffer démarre le 24/12 (30 publications), TikTok rattrape son retard du 4 au 11 janvier, puis même jour partout. Stock de vidéos épuisé fin janvier. [skip ci]
- 23/12/2026 (17h30) — But ultime fixé par Maxime : une vidéo à plusieurs millions de vues sur un réseau. Étude des petites chaînes dont une vidéo a explosé : `video3d/APPRENTISSAGES.md`. [skip ci]
- 23/12/2026 (17h31) — Maxime choisit 4 sujets pour devenir viral (Lituya, Oklo, Bugorski, crevette-pistolet), animation au niveau supérieur. Nouvelle chaîne 3D gratuite `video3d/virales/` (Blender Cycles, 39 scènes calculées en morceaux sur GitHub, étape `virale`). [skip ci]
- 23/12/2026 (21h15) — Lituya et crevette envoyées à Maxime. Crevette : musique refaite à sa demande (vrais instruments, bien plus basse) ; même méthode pour Oklo et Bugorski. [skip ci]
- 23/12/2026 (22h20) — Les 4 vidéos virales FR sont envoyées. Crevette sans musique à la demande de Maxime, musique de Lituya gardée, Oklo et Bugorski proposées avec et sans musique. Rien de programmé, avis attendu ; anglais ensuite. [skip ci]
- 23/12/2026 (22h50) — Accord de Maxime pour les 4 vidéos virales. Versions anglaises fabriquées (mêmes images, voix et textes anglais), sorties fixées aux 26, 28, 30/01 et 02/02. [skip ci]
- 24/12/2026 — Étude de 34 vidéos à environ 1 million de vues envoyées par Maxime : recette et 10 sujets proposés (`video3d/APPRENTISSAGES.md`, section 24/12). En attente de son choix. [skip ci]
- 24/12/2026 (11h50) — Maxime choisit les 3 premiers sujets au nouveau format : trou à travers la Terre, 14 secondes dans le vide, lac Nyos. Fabrication en cours, français d'abord, rien n'est publié sans son accord. [skip ci]
- 24/12/2026 (15h10) — Les 3 vidéos FR au nouveau format (trou, vide, lac Nyos) sont finies et envoyées à Maxime. Accord attendu ; anglais et programmation ensuite. [skip ci]
- 24/12/2026 (18h) — À la demande de Maxime, l'animation « Cherche NovaSTEM sur Google Play » revient à la fin de toutes les vidéos virales, même au nouveau format. Versions anglaises du trou, du vide et du lac Nyos faites. [skip ci]
- 24/12/2026 (18h) — Maxime : « programme ». Trou à travers la Terre (04/02), 14 secondes dans le vide (06/02) et lac Nyos (09/02) placés sur les 4 réseaux ; Mercure et arbres EN décalées aux 11 et 13/02. [skip ci]
- 28/12/2026 — À la demande de Maxime, la vidéo des cartes à collectionner passe en premier (29/12, TikTok le 01/01) ; toutes les autres sorties décalées d'un créneau, sauf 02/01 et 21/01. [skip ci]
- 31/12/2026 — Buffer gratuit ne publie plus les Shorts YouTube (échec du 29/12) : Buffer ne sert plus qu'à Instagram et Facebook, solution YouTube en attente du choix de Maxime ; recharges de janvier refaites. [skip ci]
- 01/01/2027 — Choix de Maxime : un robot à nous dépose les Shorts sur YouTube à la place de Buffer (il marche : 17 Shorts programmés du 05/01 au 11/02) ; ADN programmée le 23/01 sur Instagram et Facebook. [skip ci]
- 01/01/2027 : série de 6 nouvelles vidéos en 3D demandée par Maxime (larme de verre, ascenseur spatial, trou de Kola, SR-71 qui fuit, chute dans Jupiter, pilote aspiré en 1990). 100 scènes, voix, bruitages et légendes faits ; calcul des images une vidéo après l'autre (branche claude/project-thread-yxl4zo, video3d/virales/). Accord de Maxime à obtenir sur chacune avant publication.
- 01/01/2027 (22h37), règle de Maxime : ne plus composer les musiques des vidéos ; utiliser des musiques libres de droits déjà faites et connues (Kevin MacLeod, Scott Buckley, licence CC BY 4.0, auteur cité dans la description) et les lui faire écouter. 18 titres proposés.
- 01/01/2027 (22h51), demande de Maxime : montage audio avec plusieurs musiques par vidéo, selon le moment. Fait pour les 6 nouvelles vidéos ; robot « Musiques libres » ajouté avec son accord.
- 01/01/2027 (22h59), demande de Maxime : environ 25 vidéos de plus, par sous-agents, avec 2 ou 3 musiques variées par vidéo. Textes sourcés écrits dans la nuit, 48 musiques ajoutées, films fabriqués par vagues (limite d'usage de l'abonnement).
- 02/01/2027 (8h10) — Vidéos 10 à 13 et 14 (la Terre s'arrête) montées et envoyées à Maxime, accord attendu sur les 8 à 14. Sous-titres : un nombre n'est plus coupé de son unité.
- 02/01/2027 (12h29), demande de Maxime : mode économie, l'abonnement est trop consommé. Plus de sous-agents : 18 des 25 films sont en pause (textes et voix prêts, 6 commencés). 7 films fabriqués : 14 Terre, 15 trou noir, 16 lac vidé montés ; images du couvercle et du gratte-ciel de Londres en calcul ; foudre et mélasse à calculer.
