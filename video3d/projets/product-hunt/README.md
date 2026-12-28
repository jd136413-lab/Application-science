# Images et vidéo du lancement Product Hunt (28/12/2026)

Six images (2540 × 1520) et une vidéo de 45 s (1920 × 1080, 30 images/s), en anglais, sans voix. L'appli y est vraiment
filmée : version web compilée d'une copie de l'appli, avec un écran de plus (`film.dart.txt`), horloge avancée image par image.

- `serveur.py [port] [date limite]` : faux Supabase local, lit une sauvegarde du repo privé (rien n'en est copié ici).
- `filmer.js`, `photographier.js` : ouvrent l'appli en anglais, font les gestes, prennent les images.
- `galerie.html` + `g.js` : les 6 images et l'image de partage `site/assets/partage-en.jpg`.
- `film.html` + `monter.js` : la vidéo, image par image. `son45.py` : musique calculée (aucun droit d'auteur).
- Les chemins `/tmp/…` sont ceux du dossier de travail. Photos : iNaturalist seulement, à créditer (CC BY, CC BY-SA).
- Les images de Wikimedia et de YouTube sont bloquées dans les sessions : histoires filmées sans leur photo.
- Chiffres affichés : 237 histoires du 25/11 au 27/12 (0 à cinq étoiles, 1 à quatre, 21 à trois, 134 à deux, 81 à une), 183 sources.

## Version 2 de la vidéo (28/12, demandée par Maxime : plus fluide, plus dynamique, avec SpaceX)

36 s, 1920 × 1080, 60 images/s, flou de mouvement (4 sous-images par image), sans voix, tout se comprend sans le son.
Public visé (recherche du 28/12) : surtout États-Unis, fondateurs et développeurs, vidéo lue sans le son, 5 premières secondes décisives.

- Ouverture : Starship rattrapée par sa tour, scène 3D faite ici avec Blender (`pip install bpy`, Python 3.13), pas une image de SpaceX :
  ses photos sont en licence non commerciale et l'appli a des pubs. La mention « 3D animation » reste à l'écran.
- `fusee.py DOSSIER de à pas largeur échantillons` : la scène (1280 px, 10 échantillons, 5 à 10 s par image sur 4 cœurs, 331 images).
  `fusee-point.py` (à coller à la fin de `fusee.py`) puis `fusee-nettoyer.py` : effacent un point lumineux perdu dans le ciel. `fusee-eclat.sh` : halo.
- `film-v2.html` + `monter-v2.js DOSSIER de à 4` : le montage ; un seul téléphone en 3D traverse tout le film. `son36.py` : la musique.
- Textes : `K` dans `film-v2.html` ; chemin du téléphone : `F` ; vitesse des prises : `E1`, `J`, `HK`.
- Prise de l'histoire Starship : `filmer.js` avec `"fps":60`, serveur limité au 2026-12-23T18:00:00 et image de la fiche retirée.
