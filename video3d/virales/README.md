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

## Musique avec de vrais instruments (depuis le 23/12 au soir)

Maxime a trouvé la première musique de la crevette bizarre et trop forte. `orchestre.py` joue une partition écrite en Python avec les sons
enregistrés FluidR3 (`apt install fluidsynth fluid-soundfont-gm`, `pip install mido`). `<film>_musique.py` contient la partition, avec un nombre
entier de mesures pour que la boucle tombe juste. `<film>_son.py` ajoute les bruitages puis `s.piste(...)` et `s.finir(..., musique=-15)`
(musique 15 dB sous la voix, un peu plus bas quand elle parle). Lituya garde pour l'instant l'ancienne musique calculée.
