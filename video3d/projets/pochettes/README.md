# Vidéo « Il y a un vrai dragon dans cette pochette » (22/12/2026)

32,6 s, 1080 × 1920, 30 images/s. L'appli y est vraiment filmée : une copie de l'appli Flutter est compilée pour le
navigateur avec un écran de plus (`film.dart.txt`), et son horloge est avancée image par image. Rien ici ne va dans l'appli.

| Plan (s) | Ce qu'on voit | Fabriqué par |
|---|---|---|
| 0 – 3,8 | la pochette, le dragon brille au travers | `film.dart.txt` (scène `pack`) |
| 3,8 – 16,2 | la vraie ouverture : déchirure, 5 cartes | scène `ouvrir`, `outils/ouvrir.sh`, gestes dans `act.json` |
| 16,2 – 19,1 | le dragon sort de sa carte (3 cm, venin) | `montage.html` (photo détourée sur une grille souple) |
| 19,1 – 21,8 | un million de cartes, jusqu'à la galaxie | `troisd/galaxie.html`, `outils/galaxie.sh` |
| 21,8 – 26,3 | les 11 raretés | scène `raretes` |
| 26,3 – 29 | le téléphone et la collection | `troisd/telephone.html`, `outils/tel.sh` |
| 29 – 30,8 | « NovaSTEM » tapé dans Google Play | `montage.html` |
| 30,8 – 32,6 | retour à la première image (boucle) | scène `pack` avec `fin=1` |

Refaire : copie de l'appli au commit `c785743` + `appli-pour-filmer.patch`, `film.dart.txt` → `lib/film.dart`,
`outils/prep_cartes.py` (choisit les cartes, écrit `lib/film_cartes.dart`), `construire.sh`, `ouvrir.sh`, `reste.sh`,
`galaxie.sh`, `tel.sh`, `voix.py`, `son.py`, puis `monter.sh fr`. Les chemins `/home/claude/v` sont ceux du dossier de travail.
Voix : Gemini « Puck », prise 1 (`../pochettes-fr/voix/prise1.mp3`), découpée et replacée par `voix.py`.
Musique et bruitages : calculés par `son.py`, aucun droit d'auteur (133,33 battements/min, calés sur 14,6 s).
Dragon : photo iNaturalist 12393388 de Sylke Rohrlach, CC BY-SA (à créditer).
