# Carnet d'apprentissage des vidéos NovaSTEM

Demandé par Maxime le 07/12/2026 : « à chaque fois que tu progresses dans la réalisation de vidéo, tu le notes pour
mieux l'utiliser ensuite ». À relire AVANT chaque nouvelle vidéo, avec `CONSIGNES.md`. Le plus récent en haut.

## 07/12 — Nouveau style cible : 2D simple (référence « Why you can't break the speed of light »)
- **Ce que Maxime veut** : des images simples où l'on comprend tout de suite. La référence est en 2D « à plat » :
  - **une mascotte** (petit personnage à grosse tête ronde et grands yeux) qui fait l'action ;
  - un **décor nocturne** (dégradé bleu nuit, étoiles, ville en silhouette, Lune lumineuse) ;
  - **des objets du quotidien** pour expliquer : panneau « SPEED LIMIT 300,000 km/s », mur de briques, stade ;
  - **une analogie forte** (la ola dans un stade : personne ne court, la vague avance) ;
  - **sous-titres très courts** (2 à 4 mots, minuscules, blanc, UN mot clé en orange), au centre bas ;
  - **petites étiquettes** dans la scène (« Moon », « building », « wall ») et **compteurs** (« LIGHT 0.008 s ») ;
  - **cercles et flèches orange** pour montrer où regarder ; 39 s, pas d'écran surchargé.
- **Notre mascotte** : « Nova », tête ronde bleue NovaSTEM (#3D7BFF) avec un petit atome, sweat rose (#FF5A8A).
  Ne jamais copier le personnage d'une autre chaîne.
- **Méthode d'aperçu qui marche** : dessiner chaque vignette en SVG avec Python (`apercu/dessin.py` : fonds,
  mascotte, sous-titre, étiquette, compteur, flèche, cercle), rendu avec `rsvg-convert` (installé), planche 4 × 2.
  Rapide (quelques secondes) : idéal pour valider un scénario avant de produire.
- Piège : dans un `<text>` SVG fait de plusieurs `<tspan>`, les espaces disparaissent → `xml:space="preserve"`.
- Les pages YouTube ne sont pas lisibles par l'outil web : demander le fichier vidéo (ou des captures).

## 04/12 — Leçons de la vidéo tardigrade (3D Blender)
- **Flou de mouvement + metaballs = clignotement** (images fantômes, taches sombres) : jamais de flou de mouvement
  dans les plans avec un corps en metaballs. Contrôle : comparer chaque image à ses voisines (écart isolé > 2,5 fois).
- **Plus de 100 morceaux rendus** : `actions/download-artifact` s'arrête à 100 → récupérer avec `gh run download`.
- **ffmpeg 8 (Ubuntu récent)** gère mal les raccords de nombreux petits morceaux : ré-encoder chaque plan avec
  `setpts=N/30/TB` et vérifier la longueur à chaque étape (le montage s'arrête s'il manque des images).
- `apt-get install ffmpeg` peut bloquer 30 min : limiter le temps (timeout) et prévoir un ffmpeg autonome.
- **Reflets de lampes sur le verre** = grosses taches blanches : exclure les lampes de la bille (light linking).
- **Sous-titres karaoké** (`\kf`) calés sur les temps Whisper de chaque mot : jaune = déjà dit.
- **Transitions** : rendre 9 images de plus par plan et enchaîner par fondu (`xfade`) au moment exact de la coupe :
  la voix reste calée.
- **Bruitages synthétisés en code** (`effets.py`) : gratuits, ils changent beaucoup l'impression de qualité.
- **Légendes** façon documentaire, texte fixe et bout de trait lissé : beaucoup plus lisibles que des étiquettes qui bougent.
- **Brouillon puis finale** : brouillon ≈ 1 h 15 (540 × 960) ; finale 1080 × 1920, 40 passes ≈ 5-6 h ; la finale
  seulement après l'accord de Maxime.
- Les intérieurs de cellule sombres ou les chaînes de protéines raides passent mal : couleurs franches, formes souples.
