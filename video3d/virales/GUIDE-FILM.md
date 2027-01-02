# Fabriquer un film de la série (guide du sous-agent, 01/01/2027)

Un film = une vidéo verticale 3D d'environ 55 s, en français, qui fait tout pour être regardée jusqu'au bout (TikTok, Instagram, puis anglais).
Tu t'occupes d'UN film, `<film>`. Travaille dans `/home/claude/application-science/video3d/virales`. Tu n'écris QUE tes fichiers :
`../projets/<film>-fr/script.json`, `<film>.py`, `<film>.json`, `<film>.voix.json`, `<film>_son.py`, `habillage/<film>.js`, et dans `/tmp/w`, `/tmp/v` des
fichiers à ton nom. **Interdit** : modifier un fichier partagé (base, decor, perso, terre, outil_son, son, commun.js, en.js…), faire `git`, lancer un
workflow GitHub, publier, écrire à quelqu'un, arrêter le programme d'un autre, lancer d'autres agents. D'autres films se font en même temps.
Un manque dans un fichier partagé : écris la fonction dans TON fichier.

## Étape 1 : le texte (`script.json`)
Modèle : `../projets/larme-fr/script.json` (même `consigne_voix`, mêmes champs ; `dit` = nombres, sigles et unités en toutes lettres).
- 15 à 20 phrases courtes, **150 à 190 mots en tout** (Puck lit environ 3,5 mots par seconde : 43 à 55 s). On tutoie. Mots simples, niveau collège.
- **Phrase 1** (2,5 s au plus) : l'image ou le fait le plus fou, immédiatement compréhensible, sans « saviez-vous ». Une promesse ou une énigme.
- Recette « mais… donc… » : chaque phrase est causée par la précédente ou la contredit. Jamais « et puis ». Un retournement toutes les 5 à 8 s,
  une vraie tension au milieu, une question que se pose le spectateur (« Attends, donc… ? »), une fin qui surprend, fait sourire ou donne des frissons.
- Comparaisons concrètes (fusil, voiture, crayon, tour Eiffel). Un seul chiffre à la fois, 6 chiffres au plus.
- **Tout est vrai** : chaque fait et chaque chiffre vérifié sur le web, 2 sources sérieuses pour les affirmations fortes ; « environ », « plus de » quand
  c'est approché ; pas de mythe répété comme vrai (le démonter est une très bonne fin). `sources` = liste des adresses, `verif` = liste courte
  « affirmation : ce que dit la source ». Un chiffre non confirmé est retiré.
- Aucun nom de personne vivante, aucune marque, aucune compagnie ; les morts se disent sobrement, sans image choquante ; rien qui donne envie
  d'imiter un geste dangereux. Pas de pub, pas de « abonne-toi » : la fin Google Play est ajoutée toute seule.
- Pense aux images en écrivant : chaque phrase doit être montrable par une image 3D forte et différente.

## Étape 2 : la voix et le découpage
La voix est enregistrée par le coordinateur : `/tmp/w/voix/<film>.wav` et `.mots.json`.
1. `python3 caler.py <film> /tmp/w` → `<film>.voix.json` et l'heure de chaque phrase.
2. `<film>.py` contient `ORDRE = dict(scene=n° de phrase ou (n°, décalage en s), …)` puis une ligne vide ; `python3 decoupe.py <film>` → `<film>.json`
   (durée de chaque scène). 14 à 18 scènes de 1,2 à 5 s. Noms de scènes : lettres minuscules sans accent.
   Vérifie l'heure de chaque phrase (la transcription invente parfois des mots à la fin, ou se trompe sur un nombre) ; corrige `<film>.voix.json` à la main si besoin.
3. `python3 voix.py <film> /tmp/w` → mots avec leur heure (`/tmp/w/voix/<film>.json`) : l'action tombe SUR le mot.

## Étape 3 : les scènes (`<film>.py`)
À lire d'abord : `base.py`, `decor.py`, `perso.py`, `README.md`, puis un film réussi proche du tien : `larme.py` (objets, verre, studio), `ascenseur.py`
(espace, Terre, ciel), `kola.py` (terrain, coupe du sol, feu), `avion.py` (véhicule), `jupiter.py` (nuages, chute), `pilote.py` (personnages, intérieur),
`terre.py`, `vide.py`, `nyos.py`, `lituya_mer.py` (mer). Tu peux importer leurs fonctions. `SCENES = dict(nom=fonction, …)`, fonction(durée) construit le décor et renvoie
`image(t)`, qui pose TOUT pour l'instant t sans rien garder de l'image d'avant (les images sont calculées dans le désordre ; hasard toujours avec graine) et
renvoie les repères `{nom: point 3D}` pour les étiquettes.
**Référence de qualité : le film `arret`** (regarde /tmp/v/hab_arret_1.jpg à _3.jpg et `arret.py`) : couleurs pleines, objets jouets détaillés, un **fil rouge visuel**
(le même personnage et un objet absurde qui revient, ici un canapé rouge, puis une pieuvre) qui fait sourire et relie tous les plans. Trouve le fil rouge de TON film,
différent (pas de canapé ni de pieuvre), et un univers de couleurs à lui. Sur les sujets graves, le fil rouge reste sobre.
Exigences d'image (c'est ce qui fait la différence, prends le temps) :
- **Première image** lisible en une demi-seconde, sujet énorme, contraste fort, action déjà commencée avant 0,5 s. C'est aussi la vignette.
- Un sujet clair par plan, grand dans le cadre vertical, détaché du fond ; lumière principale + contre-jour ; couleurs franches et différentes d'un plan à l'autre ;
  du détail (matières de decor.py, petits objets, poussière, fumée), jamais un cube nu sur un fond vide. Pas d'image grise, sombre ou brûlée.
- Caméra qui bouge toujours un peu (approche, orbite, suivi), mouvements amortis, anticipation et rebond. Pas de coupe sur une image immobile.
- Échelle : toujours quelque chose qui la donne (bonhomme, voiture, main). Coupes en écorché pour montrer l'intérieur.
- Personnages : `Bonhomme` de perso.py (jouets anonymes, expressifs), jamais le visage d'une vraie personne. Pas de sang ni de cadavre.
- Zone lisible : rien d'important au-dessus de 12 % ni au-dessous de 70 % de la hauteur (sous-titres à 75 %), ni tout à droite.
- Pas de texte en 3D dans les scènes (les légendes sont dessinées après, et seront traduites).
- **Calcul léger** : `python3 decoupe.py <film> 100 12` (12 passes suffisent) ; en final (1080 × 1920, 4 cœurs) une image doit prendre 40 s au plus. Donc moins d'environ 1,5 million de faces, peu de transparences
  empilées (fumée < 250 bouffées), verre seulement s'il est utile, peu de lampes. Durée d'un essai (`essai.sh`, 24 %, un seul cœur) : vise moins de 6 s ; essai.sh signale les images lentes.
- Le calcul final se fait sur des serveurs GitHub qui n'ont que bpy, numpy, scipy, pillow et les fichiers du dossier `virales` : rien d'autre (ni `/tmp`, ni fichier caché, ni soundfile).
- La dernière scène dure au moins 1,3 s et supporte d'être floutée (l'appli passe devant).

**Essais** : toujours par `./essai.sh <film> <scène>:0.2,1.5 <scène>:… ` (la machine n'a que 4 cœurs, partagés : ce script fait la queue tout seul ; n'appelle
jamais rendre.py directement). Planche dans `/tmp/v/es_<film>.jpg` : regarde-la avec Read, corrige, recommence. Regarde chaque scène au moins au début, au milieu et à la
fin, critique-toi comme un spectateur pressé (« est-ce que je comprends sans le son ? est-ce beau ? »), et refais les scènes moyennes. Commence par la première scène.
Un seul essai de plusieurs scènes vaut mieux que dix petits ; 2 ou 3 instants par scène, pas plus. Plus de 20 films partagent la machine : si une commande dépasse 10 min, relance-la avec moins de scènes. Commande longue : découpe (limite 10 min par commande, délai à mettre à 600000).

## Étape 4 : légendes (`habillage/<film>.js`)
Modèles : `larme.js`, `jupiter.js`, `pilote.js`. Une seule étiquette à la fois, 4 à 9 dans le film, jamais sur un visage, jamais en double de la voix mot pour mot sauf
un chiffre clé (`cp` compteur) ; liste finale = mots mis en couleur dans les sous-titres. Les repères viennent de `image(t)`. `./ancres.sh <film>` calcule les repères,
puis `bash essai_hab.sh <film> scene:t1,t2 …` montre les légendes : planche `/tmp/v/hab_<film>.jpg`.

## Étape 5 : bruitages et musique (`<film>_son.py`)
Modèles : `larme_son.py`, `jupiter_son.py`, `pilote_son.py` ; fonctions dans `outil_son.py` et `son.py`. Un bruitage précis sur chaque action visible.
Musique : **2 ou 3 titres différents au maximum**, pris dans `/tmp/w/musiques/` (voir `CHOIX.txt` dans ce dossier : ambiance, niveau, moments forts), choisis
pour aller avec le moment ; ne pas prendre toujours les mêmes : ceux que le coordinateur te conseille d'abord. Tableau `plan` : ambiance −14 à −16 dB, action −9 à −13,
gag −2 à −7, fin Google Play −5 à −8 ; coupure nette (.03) sur un choc ; silence quand c'est grave.
`timeout 100 python3 -W ignore <film>_son.py /tmp/w` doit finir sans erreur et `PY=python3 bash monter.sh <film> /tmp/w son` donner un son final.

## Étape 6 : contrôle final
`./controle.sh <film>` (3 images par scène avec légendes + temps de calcul + erreurs) doit passer ; regarde les planches `/tmp/v/hab_<film>_N.jpg` en entier, corrige ce qui cloche.
Écris `/tmp/v/<film>.texte.md` : titre, description de publication de 2 phrases + une question, 5 mots-dièse, crédits musique (« Titre » Kevin MacLeod, incompetech.com, CC BY 4.0).
Réponds au coordinateur en moins de 150 mots : ce qui est fini, temps d'essai moyen par image, scènes dont tu n'es pas sûr, rien d'autre.
