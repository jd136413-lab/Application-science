# Vidéos « virales » : la chaîne de fabrication (23/12/2026)

But de Maxime : qu'une vidéo NovaSTEM fasse des millions de vues. Quatre films, français d'abord :
`lituya` (la vague de 1958), `oklo` (le réacteur nucléaire naturel), `bugorski` (la tête dans l'accélérateur),
`crevette` (la crevette-pistolet). Scénarios et sources : `../projets/<film>-fr/script.json`.

Tout est fait en code et tout est gratuit : aucune image, aucun son, aucun modèle 3D venu d'ailleurs.

| Fichier | Rôle |
|---|---|
| `base.py` | boîte à outils 3D (Blender « bpy ») : matières, lumières, caméra, volumes, nuages de points |
| `<film>.py` | les scènes : `prepare(durée)` renvoie `image(t)`, qui pose tout pour l'instant t (chaque image est indépendante) |
| `<film>.json` | le découpage : scène, début, nombre d'images (30 par seconde), poids de calcul |
| `rendre.py` | calcule des images d'essai, une série d'images ou la position des repères à l'écran (`--ancres`) |
| `morceaux.py` | partage le film entre les serveurs GitHub |
| `<film>.voix.json`, `voix.py` | coupe la prise de voix et place les phrases dans le temps |
| `son.py`, `<film>_son.py` | instruments et bruitages synthétiques, partition du film |
| `habillage/`, `filmer.js` | titres, sous-titres, mesures, recherche Google Play, dessinés par-dessus les images |

## Nouveau format (24/12/2026) : `terre`, `vide`, `nyos`
Environ 60 s, « mais… donc… » toutes les 5 à 8 s, action dès la première image, une seule étiquette à la fois, pas de pub dans la voix.
- `perso.py` : le personnage jouet articulé (`Bonhomme`, `pose`, `POSES`), réutilisable, styles aventurier, astronaute, technicien, scaphandre.
- `plans.py <film> <images>` et `place.py <film> <vitesse> <pause>` : fabriquent `<film>.json` et `<film>.voix.json`.
- `habillage/commun.js` : `sous` (petites légendes), `logo`, `compteur`, `chrono`, `petit` ; option `teinte` de `fond` pour les couleurs.
- `son.py` : `Son.fond` = fond musical discret ; `SM=1` fabrique la version sans musique (`son_<film>_sm.wav`).

- **L'appli à la fin, toujours** (Maxime, 24/12) : bloc `montage` de `<film>.json` = images ajoutées juste avant la boucle, sans nouveau calcul 3D
  (la scène va et vient, floue, derrière `H.appli`) ; dans `<film>_son.py`, `Son(durée, coupe, trou)` et `pause_appli`.
- Anglais : `python serrer.py <film>-en .` raccourcit les silences de la prise avant `placer_en.py <film> . 1.35`. Seuil de silence −56 dB :
  plus haut, la fin douce des phrases est coupée.

## Étapes
1. Voix : workflow « Banc d'essai des voix FR » (Gemini « Puck », gratuit). Ne jamais citer une phrase du texte dans
   `consigne_voix` : la voix la lit.
2. Essais d'images : `rendre.py --film F --scene S --duree D --t 0,1,2 --res 30 --ech 8 --sortie dossier`.
3. Images finales : workflow « Vidéo 3D et 2D », `projet=F`, `etape=virale` (`scenes=a,b` pour n'en refaire que quelques-unes).
   Résultat sur la branche `rendus-video`, dossier `video3d/F/images-<numéro>/<scène>.mp4`. Environ 1 à 2 h, gratuit.
4. Extraire les images, repères (`--ancres`), `voix.py`, `<film>_son.py`, `filmer.js`, puis montage ffmpeg à −14 LUFS.

## Leçons
- La dernière scène est `accroche(t - durée)` : la fin rejoint exactement la première image, la vidéo tourne en boucle.
- L'action commence avant 0,5 s (tir, éclat, faisceau, vague) et le titre énorme est lisible dès la première image.
- Une mesure à l'écran par scène (règle, compteur, jauge), et une image « jamais vue » toutes les 2 à 5 secondes.
- Rapidité : pas de « light tree », matières lumineuses non comptées comme lampes, textures calculées d'avance, bouffées
  invisibles de rayon nul, objets répétés fusionnés en un seul maillage.
- Blanc cramé : baisser la force d'émission avant de changer la couleur (la couleur revient).
- Vraie personne vivante (Bugorski) : buste de verre anonyme, aucune ressemblance.

## Musique (état au 23/12 au soir)

- Lituya : musique calculée (`lituya_son.py`), gardée par Maxime. Crevette : **sans musique** à sa demande (`crevette_son.py`).
- Oklo et Bugorski : deux versions envoyées, sans musique (`<film>_son.py`) et avec la musique calculée, plus basse (`<film>_son_musique.py`).
- `orchestre.py` et `<film>_musique.py` jouent une partition avec de vrais instruments (FluidR3, licence MIT ; `apt install fluidsynth
  fluid-soundfont-gm`, `pip install mido`). Refusé pour la crevette, pas utilisé pour l'instant.
- Contrôle : chercher les images isolées avant l'habillage (l'image 1 de la scène `jet` de la crevette est à remplacer par l'image 0).

## Version anglaise d'un film

1. Texte : `projets/<film>-en/script.json`, **même nombre de phrases** que le français ; viser plus court (l'anglais de Puck est plus lent).
2. Voix : workflow « banc-voix », projet `<film>-en` → `voix/<film>-en.wav` et `.mots.json`.
3. `python placer_en.py <film> .` (pose les phrases aux heures du français), puis `python voix.py <film>-en .`
4. Textes à l'écran : `habillage/en.js` ; les titres dépendent de la position des mots (`EN?…:…` dans `habillage/<film>.js`).
5. `LG=en python <film>_son….py .`, puis `monter.sh <film>-en . habiller`, `son`, `video`.
