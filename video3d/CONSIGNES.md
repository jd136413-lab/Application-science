# Consignes permanentes des vidéos NovaSTEM (format court vertical)

Ces règles valent pour **toutes** les vidéos, présentes et futures. Modèle visé : les vidéos de Zack D. Films
(« Your fingers never actually touch », « How far could your DNA stretch », « What if you dug through the Earth »,
« Never run from a fallen power line ») : on comprend le sujet du premier coup, chaque phrase a son image.

## Style visuel (décision de Maxime du 07/12)
- **Le style change selon le sujet** (6 styles : 3D cinématique, 2D mascotte, flat coloré, comparaison d'échelle,
  infographie, tableau blanc). Tableau de choix et règle dans `APPRENTISSAGES.md` (étude du 07/12). Style de base
  pour les idées abstraites : **2D simple** comme « Why you can't break the speed of light » (mascotte Nova, décor
  nocturne, objets du quotidien, une analogie forte, sous-titres de 2 à 4 mots avec mot clé en orange).
  Dans tous les cas : on comprend le sujet du premier coup.
- Toujours un **aperçu en vignettes** (planche 4 × 2) avant de produire.
- **Carnet d'apprentissage** : chaque progrès ou piège est noté dans `APPRENTISSAGES.md`, relu avant chaque vidéo.

## Production
- Tout est fait par Claude, gratuitement : Blender en code (`video3d/blender`), voix Chatterbox, montage ffmpeg,
  rendu sur GitHub Actions (workflow `video3d.yml`). Aucun outil payant, aucune commande sur le PC de Maxime.
- Langue : **anglais**, le plus naturel possible. Voix : **Chatterbox, voix 1** (`chatterbox:0.55`).
- Durée : 35 à 55 s. Format 1080 × 1920, 30 images/s.
- Musique libre Kevin MacLeod (incompetech, CC BY 4.0), crédit dans la description. Carton de fin NovaSTEM
  « Free app on Google Play ».
- Claude prend les initiatives de mise en scène, mais **ne choisit plus seul les sujets** (voir ci-dessous).

## Validation par Maxime à chaque étape (décision de Maxime du 15/12/2026, remplace l'autonomie)
1. **Sujets** : Claude propose plusieurs sujets (accroche, phrase de fin « waouh », style, date de publication
   visée). Maxime choisit.
2. **Fabrication** : seulement pour les sujets choisis, en FR et en EN.
3. **Vérification** : Claude envoie les vidéos finies à Maxime (liens vers les fichiers de la branche `rendus-video`
   et textes de description prévus pour chaque réseau).
4. **Publication** : Claude ne programme rien dans Metricool avant que Maxime ait dit qu'on peut publier.

## Raconter clairement (le plus important)
1. **Accroche en 2 s** : une image surprenante + une phrase choc + un **titre en haut de l'écran** pendant
   l'accroche (2-3 lignes, mots clés en jaune).
2. **Une idée par phrase, une image par idée** : ce qu'on entend doit se voir au même moment.
3. **Montrer l'échelle** avec un objet connu (grain de sel, cheveu, terrain de foot…) et une barre de mesure.
4. **Expliquer le mécanisme** étape par étape (« avant → pendant → après »), avec une **comparaison du quotidien**
   (comme un insecte dans l'ambre, comme du verre…).
5. **Infographies dans l'image** : jauges, compteurs, flèches, étiquettes qui suivent l'objet (« WATER »,
   « PROTEINS »), comme les zones de tension ou le compteur de profondeur des vidéos modèles.
6. **Fin en boucle** : on revient à l'image du début (l'animal repart), puis le carton.

## Expliquer et mesurer à l'écran (consigne de Maxime du 18/12/2026, pour TOUTES les vidéos)
Maxime a demandé « plus d'explication, un meilleur angle de caméra, des légendes, des mesures écrites, innove » et
veut que ce soit la règle pour toutes les vidéos à venir. Modèle : les vidéos de mars v2 (billes, pendules,
bouchon, portes).
- **Plus d'explication** : le texte dit le *pourquoi* (le mécanisme), pas seulement le *quoi*, avec des chiffres
  concrets (0,59 s, 9 km/h, 2 fois sur 3…).
- **Le meilleur angle de caméra** pour comprendre : vue de profil pour une course, vue de dessus pour une rangée,
  plan large puis rapproché ; rien ne doit cacher le sujet.
- **Légendes** sur les objets (nom, rôle, couleur de l'objet).
- **Mesures écrites** : cotes (hauteurs, longueurs), chronos, compteurs, vitesses, pourcentages, calculés avec la
  vraie physique et affichés en direct (`video3d/incrust.py` + `projets/<sujet>/incrustations.py`).
- **Graphiques et tableaux** quand ils aident : courbe de vitesse en direct, tableau des cas possibles, barres.
- **Innover** à chaque vidéo : au moins une idée visuelle nouvelle (ralenti avec flèches de vitesse, compteur qui
  s'allume, image fantôme du trajet…).
- Lisibilité : sous-titres jamais posés sur le sujet ni sur une légende (`sous_titres.marge_bas`), rien coupé au
  bord, pas de fondu sur un dessin refait à chaque image (sinon il clignote). Contrôle image par image avant envoi.

## Vidéos liées à une date (décision de Maxime du 13/12)
- **Jamais « aujourd'hui », « demain », « cette nuit »** : on écrit la date (« le 22 janvier », « la nuit du 3 au
  4 janvier », « début janvier »), dans le texte lu ET dans le titre d'accroche.
- La vidéo doit rester **intéressante à n'importe quelle date**, même après l'événement : l'événement sert
  d'accroche, mais le cœur de la vidéo est une explication qui ne se périme pas (ex. l'illusion de la Lune,
  l'inclinaison de la Terre).
- Publier **avant** l'événement, assez tôt pour que les gens puissent en profiter (la veille ou l'avant-veille).

## Image
- Sujet **grand dans le cadre** (au moins un tiers de la hauteur), caméra qui bouge toujours un peu.
- Couleurs **vives et contrastées**, formes simples et lisibles sur un téléphone. Pas de scène sombre ou
  « fumeuse ». Fonds sombres seulement s'ils font ressortir des objets brillants et colorés.
- Molécules et objets microscopiques : formes **reconnaissables** (H₂O = une boule rouge + deux blanches),
  matières brillantes, mouvements souples. **Jamais de chaînes raides et droites** : les protéines ondulent.
- Continuité entre les plans (une même scène qui évolue plutôt que des scènes sans rapport).

## Sous-titres
- **Phrases de 3 à 6 mots** affichées ensemble (2 lignes au maximum), jamais un mot isolé.
- **Karaoké exact** : les mots sont blancs et **deviennent jaunes au moment précis où ils sont prononcés**
  (remplissage de gauche à droite calé sur l'horodatage Whisper de chaque mot). Jaune = déjà dit.
- Police Montserrat Black, contour noir, petite animation d'apparition, placés sous le sujet.

## Légendes, infographies, transitions, son
- **Légendes façon documentaire** (comme les cotes des vidéos modèles) : titre en gras + sous-titre coloré
  qui explique (« WATER / H2O molecules »), soulignement qui se déroule, trait fin qui pousse jusqu'à
  l'objet, anneau sur l'objet. Le texte reste **fixe** ; seul le bout du trait suit l'objet, avec un
  **lissage** (pas de tremblement). Apparition et disparition en fondu.
- **Transitions fluides** : fondus enchaînés courts entre les plans (chaque plan est rendu 9 images de plus,
  la voix reste calée), zoom quand on plonge dans quelque chose, coupe invisible quand la caméra continue.
- **Flou de mouvement** seulement dans les plans sans metaballs (cellule, molécules). **Jamais avec un corps en metaballs** (le tardigrade) : images fantômes et taches sombres qui clignotent.
- **Bruitages** synthétisés en code (gratuits) : souffle à chaque transition, « pop » quand une légende ou
  le titre apparaît, scintillement cristallin pour le verre, goutte, craquements, tic d'horloge sur les
  compteurs. Musique en fond qui baisse sous la voix.
- Léger vignettage et couleurs un peu plus franches au montage.

## Méthode brouillon → finale (validée par Maxime)
1. **Brouillon** (`qualite = brouillon`, ≈ 1 h 15) : Claude l'envoie à Maxime, qui le valide ou demande des retouches.
2. **Finale** (`qualite = finale`, ≈ 4-6 h, 1080 × 1920 natif, moins de grain) : lancée **seulement après
   l'accord explicite de Maxime sur le brouillon**, de préférence le soir. Même contenu, meilleure image.

## Vérification avant envoi
- Aperçu de chaque plan avant le rendu complet, puis planche d'images de la vidéo finale.
- Faits scientifiques vérifiés (pas d'exagération), ton enthousiaste mais exact.
