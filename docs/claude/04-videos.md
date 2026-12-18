# 04 — Les vidéos courtes NovaSTEM

Les règles complètes et à jour sont dans le repo : **`video3d/CONSIGNES.md`** (consignes permanentes) et
**`video3d/APPRENTISSAGES.md`** (carnet d'apprentissage, à relire AVANT chaque vidéo et à compléter après).
Ce fichier résume et ajoute ce qui a changé depuis.

## But

Faire connaître l'app : vidéos verticales de 30 à 45 s (FR et EN), sur TikTok, Instagram, Facebook et YouTube Shorts
(comptes reliés à Metricool, marque NovaSTEM, id 8527929).
**La publication se fait par Metricool** : les vidéos finies (branche `rendus-video`) y sont programmées sur chaque
réseau, avec description, crédit musical, étiquette « contenu IA » et lien suivi. Les statistiques des vidéos se lisent
aussi dans Metricool. Le chemin vers l'app est montré dans la vidéo
(bandeau de fin : on tape « NovaSTEM » dans Google Play), car TikTok et les Shorts n'ont pas de lien cliquable.
Lien suivi : `app.html?s=<réseau>&v=<vidéo>`.

## Règle de validation (décision de Maxime du 15/12/2026)

Plus d'autonomie complète : Claude **propose les sujets**, Maxime choisit ; Claude **fabrique** les vidéos choisies,
les **envoie à Maxime** pour vérification, et ne les **programme dans Metricool qu'après son accord**. Détail dans
`video3d/CONSIGNES.md`. Règles de publication par réseau : `video3d/PUBLICATION.md`.

## Règles clés

- **Consigne du 18/12 pour toutes les vidéos** : plus d'explication (le pourquoi, avec des chiffres), meilleur angle
  de caméra, légendes, mesures écrites (cotes, chronos, compteurs, graphiques) et une idée nouvelle à chaque vidéo.
  Détail dans `video3d/CONSIGNES.md`.
- **Le fond avant la forme** : écrire d'abord la phrase de fin (le « waouh »). Sans vraie chute, sujet rejeté.
- Une question par vidéo, accroche en 2 s avec titre en haut, une image par phrase, fin qui boucle sur le début.
- Échelle avec un objet connu, mécanisme pas à pas, comparaison du quotidien, infographies dans l'image.
- **Jamais « aujourd'hui », « demain », « cette nuit »** : toujours la date. La vidéo doit rester intéressante après
  l'événement. Publier la veille ou l'avant-veille d'un événement.
- Faits revérifiés juste avant de produire (sources de la semaine), ton enthousiaste mais exact.
- Étiquette « contenu IA » cochée sur TikTok et Instagram (voix de synthèse).
- Grille avant production (0-2 par critère, produire à partir de 10/14) : accroche, nouveauté, visuel sans son,
  concision, objet du quotidien, boucle, exactitude.
- Rythme visé : 2 vidéos par semaine (1 FR + 1 EN avec lien suivi, pendant 6 semaines, puis on garde ce qui marche).
- 3 formats en test (11/12) : « actu + pépite » (Mercure), « pépite méconnue » (arbres), « rendez-vous » (Géminides).

## Style

- Le style change selon le sujet (6 styles : 3D cinématique, 2D mascotte, flat coloré, comparaison d'échelle,
  infographie, tableau blanc ; tableau de choix dans `APPRENTISSAGES.md`).
- Mascotte **Nova** (tête ronde bleue #3D7BFF avec un petit atome, sweat rose #FF5A8A). Jamais copier un personnage existant.
- Depuis le 13/12 : **« 2,5D »** = dessin 2D en SVG + moteur 3D maison en C (`video3d/d2/r3d.c`) pour Soleil, Terre,
  Lune, planètes, ADN… + effets de cinéma (`d2/postfx.py`). Outils prêts : `video3d/projets/commun/outils_v2.py`,
  fin commune `commun/fin_novastem.py`.
- Signature permanente « NovaSTEM · gratuit sur Google Play » (version B, logo rond, choisie le 12/12).
- Sous-titres karaoké courts (le mot dit change de couleur), calés sur Whisper ; zones sûres des réseaux respectées.

## Voix (dernier état, 11-13/12)

- **Gemini « Puck »** choisie par Maxime pour le français ET l'anglais (enregistrée une fois via `banc-voix.yml`,
  secret `GEMINI_API_KEY`, puis réutilisée au montage : moteur « fichier »).
- Avant : FR Edge `fr-FR-RemyMultilingualNeural@rate=-5%,pause=0.5`, EN Chatterbox `chatterbox:0.5@cfg=0.3,pause=0.4`
  (toujours disponibles). Chatterbox en français n'est pas fiable.
- Contrôle automatique de la voix (`video3d/controle_voix.py`).

## Fabrication (gratuite, dans GitHub Actions)

- Un projet par vidéo et par langue : `video3d/projets/<sujet>/` (scènes communes) + `<sujet>-fr/` et `<sujet>-en/`
  (`script.json` : textes, champ « dit » pour la prononciation, voix, `"moteur": "2d"`, fin en bandeau).
- Aperçu en vignettes (planche 4 × 2) avant de produire ; contrôle des images (sauts, images isolées) avant envoi.
- Rendu : workflow **« Vidéo 3D et 2D »** (`video3d.yml`, champs projet, étape, voix, qualité). Les rendus sont
  déposés sur la branche **`rendus-video`** (`video3d/<projet>/<nom>/`). ≈ 15-25 min par vidéo 2D/2,5D.
- 3D Blender (ancienne méthode, tardigrade) : brouillon ≈ 1 h 15, finale 4-6 h seulement après accord de Maxime.
- Musique libre Kevin MacLeod (CC BY 4.0), crédit dans la description.
- **Nouveau format (17/12, pour mars)** : options de `script.json` → `"titre_immediat": true` (titre dès l'image 0),
  `"titre_jusqua": "p2"` (titre retiré à la fin de ce plan), `"fin": "boucle"` (pas de carton, la dernière image
  rejoint la première ; `"queue"` en s, `"duree_totale"` pour forcer la durée), `"textes"` (étiquettes à l'écran :
  plan, de/a en fraction du plan ou de_s/a_s, x/y en 1080×1920, couleur, taille, boite, pop), `"musique"` (titre
  Kevin MacLeod préféré). Les scènes Blender et 2D reçoivent le calage de la voix (`commun.debut_plan()`,
  `scenes.CALAGE`, `scenes.T0`) pour animer en temps global (course, pendules) au lieu de plan par plan.
- Voix du nouveau format : Gemini Puck (gratuit) via « Banc d'essai des voix FR » (moteurs `["gemini"]`, voix Puck,
  projet `<sujet>-fr`), puis « Vidéo 3D et 2D » avec voix `fichier:<lien brut du .wav sur rendus-video>@pause=0.5`.
- Autre chaîne, plus ancienne : **« Vidéo de la semaine »** (`video.yml`, `agent/video_semaine.py`), lancée
  automatiquement le samedi soir par l'agent ; avancées déjà faites dans `agent/videos_faites.json`.

## Vidéos existantes (projets dans `video3d/projets/`)

tardigrade (3D), astéroïde quasi-lune (FR/EN), verre, ADN, lumière, étoiles à neutrons, Mercure, arbres vs étoiles,
Géminides, périhélie, super Lune. Les 6 vidéos « de janvier » ont été préparées le 13/12 en 2,5D (FR + EN, voix Puck).
Liste des vidéos publiées et résultats : à lire dans Metricool (posts programmés et statistiques), puis à noter ici.
