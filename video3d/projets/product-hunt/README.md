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
