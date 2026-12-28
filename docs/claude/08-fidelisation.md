# 08 — Fidélisation : les 8 idées choisies par Maxime (18/12/2026)

Maxime a choisi le 18/12/2026, parmi les maquettes 115 à 133 du canevas « Maquettes NovaSTEM 2 » :

| Planche | Idée | Ce que Maxime a demandé en plus |
|---|---|---|
| 116 | Partager une découverte en image | — |
| 118 | Un rendez-vous fixé dès le premier lancement | — |
| 121 | « Les 3 du jour » et « Tu es à jour ✓ » | — |
| 122 | Une série bienveillante, avec Nova | — |
| 123 | Les widgets de l'écran d'accueil du téléphone | **personnalisation complète et claire** des widgets |
| 124 | Le Juste Chiffre | **pas sur les fiches** : des questions d'estimation générales, style du jeu « make an educated guess », recherchées et vérifiées |
| 126 | Réactions | **réactions discrètes** |
| 129 | Le tableau périodique des découvertes | **innover : quelque chose qui prend vraiment longtemps à compléter** |
| 132 | Ce jour-là en science | **sous forme de quiz, au même endroit que le Juste Chiffre** |

Exigences générales de Maxime : appli toujours **claire et ergonomique** ; **très beau rendu** ; tout tester ;
**100 % gratuit** (aucun service payant, aucun appel IA payant, aucun compte nouveau) ; garder la version d'avant.

**Version d'avant sauvegardée** : branche `sauvegarde/avant-fidelisation-18-12` (= `main` au commit `9287718`,
le 18/12/2026 vers 19 h). Pour revenir en arrière : recompiler depuis cette branche (voir « Revenir en arrière »).

## Principes communs (à respecter par toutes les parties)

- **Rien n'est envoyé ni payé** : tout est calculé sur le téléphone (`shared_preferences`), sauf les statistiques
  anonymes existantes (`stat()` dans `stats.dart`, table `stats` déjà en place : aucune migration nécessaire).
- **Journal de fidélité** `lib/fidelite/journal.dart` (`journal`) : chaque action y est notée
  (`journal.noter('lecture', avancee: a)`…). Les lectures et partages y arrivent déjà tout seuls via `stat()`.
  Série, 3 du jour, tableau périodique et jeux lisent ce journal.
- **Design** : celui de l'appli. Couleurs et polices via `palette(context)` et `police(...)` (`widgets.dart`),
  couleurs des familles déjà définies dans le code ; thème clair ET sombre ; Material Icons arrondies.
  Pas de nouvel onglet en bas : la barre reste à 4 onglets (depuis le 20/12 : Actualités · Favoris · Jouer · Réglages).
- **Où vont les nouveautés** (ergonomie) :
  - Accueil : rubrique « Les 3 du jour » (en premier), rubrique « Le jeu du jour » (Juste Chiffre + quiz
    Ce jour-là, même carte), toutes deux masquables et déplaçables dans « Personnaliser l'accueil » comme les autres.
  - En-tête de l'accueil : petite pastille de série (flamme + nombre) à côté de la loupe → écran « Mon parcours »
    (série, Nova, calendrier, tableau périodique, jeux joués).
  - Fiche : le bouton partager existant ouvre le choix « Image / Lien » ; réactions discrètes en bas de la fiche.
  - Réglages : « Rendez-vous quotidien » (heure) et « Widgets de l'écran d'accueil » (réglages + aperçu).
- **Textes** : chaque texte d'interface passe par `tr('…')` et a ses 19 traductions dans un fichier
  `app/traductions/<sujet>.txt` (même format que `interface.txt`), puis `python3 app/traductions/generer.py`.
  Les questions des jeux sont en français et en anglais (fichiers JSON dans `app/assets/jeux/`) ; les autres
  langues affichent l'anglais.

## Les fichiers de chaque partie

| Partie | Fichiers |
|---|---|
| Journal commun | `lib/fidelite/journal.dart` |
| Jeux (124, 132) | `lib/fidelite/jeux/…`, `assets/jeux/juste_chiffre.json`, `assets/jeux/ce_jour_la.json` |
| Habitude (121, 122, 129) | `lib/fidelite/trois_du_jour.dart`, `serie.dart`, `nova.dart`, `parcours.dart`, `tableau_periodique.dart` |
| Partage, rendez-vous, réactions (116, 118, 126) | `lib/fidelite/partage_image.dart`, `rendez_vous.dart`, `reactions.dart` |
| Widgets (123) | `lib/fidelite/widgets_accueil.dart`, `app/android_extra/…` (copié par `app.yml`) |

## Banc d'essai (pour Claude)

Version web compilée localement + fausse base remplie avec les vraies fiches (sauvegarde du repo privé) :
voir `docs/claude/02-compilation-et-automatisation.md` et le script de banc d'essai de la session.

## Revenir en arrière

Si Maxime veut l'ancienne version : Actions → « Compiler l'app » → Run workflow → « Use workflow from » :
choisir la branche `sauvegarde/avant-fidelisation-18-12` → Run workflow. (Ou Claude remet `main` à cet état.)

## Partie « habitude » (121, 122, 129) — écrite le 19/12/2026

Fichiers : `lib/fidelite/habitude.dart` (mémoire `fidelite_habitude` + écoute du journal + bandeaux de célébration),
`trois_du_jour.dart`, `serie.dart`, `nova.dart`, `parcours.dart`, `tableau_periodique.dart` (règles),
`ecran_tableau.dart` (écran), `elements.dart` (118 éléments : nom fr/en, usage fr/en), traductions
`traductions/fidelite_habitude.txt`, tests `test/fidelite_habitude_test.dart`.

- **Les 3 du jour** (rubrique `'trois'`, en tête de l'accueil, masquable) : les plus importantes des dernières 24 h
  dans les domaines choisis, une par famille, jamais déjà lues ; jour pauvre → 7 derniers jours. Choix figé pour la
  journée. On glisse d'une fiche à l'autre (« 2 sur 3 · Suivante »), puis écran « Tu es à jour ✓ ». À 3/3, la rubrique
  se replie en une ligne avec Nova. `troisDuJour()` sert aussi au widget Android. `ouvrirJeuDuJour` (à brancher par
  la partie jeux) ajoute le bouton « Jouer au jeu du jour » sur l'écran de fin.
- **Série** : un jour compte avec une fiche lue ou un jeu du jour joué. Un joker par semaine complète (2 au plus),
  utilisé tout seul. Jamais de message culpabilisant ; Nova « fait la sieste » tant qu'aujourd'hui ne compte pas.
  Paliers 3, 7, 30, 100, 365 jours fêtés par un petit bandeau. Pastille flamme + nombre dans l'en-tête (cachée à 0).
- **Mon parcours** : série, record, jokers, calendrier du mois, paliers, aperçu du tableau, chiffres des jeux.
- **Tableau périodique des découvertes** (l'innovation demandée) : 118 éléments × 3 niveaux (découvert, étudié,
  maîtrisé). 4 façons de découvrir : lecture (70 éléments, dans l'ordre ; une fiche qui cite « lithium » le fait
  découvrir aussitôt), fidélité (gaz nobles à 3, 7, 30, 100, 365 jours actifs, jamais perdus), éclats des fiches
  importantes (14 rares dont l'or), fusion (29 éléments artificiels : deux éléments découverts dont les numéros
  atomiques s'additionnent, vraies réactions des laboratoires, une fusion par semaine). Les 3 du jour terminées et les
  jeux font progresser les éléments déjà découverts. **Durée simulée** (3 fiches/jour, un jeu un jour sur deux) :
  30 éléments en 15 jours, tous découverts en 1 an, 50 % en 450 jours, **100 % en 910 jours (≈ 2 ans et demi)**.

## Partie « widgets de l'écran d'accueil » (123) — écrite le 19/12/2026

Fichiers : `lib/fidelite/widgets_accueil.dart` (réglages `widgets_reglages`, données envoyées en un seul JSON
`nw_donnees` via le plugin `home_widget`, ouverture depuis un widget), `lib/fidelite/ecran_widgets.dart` (écran
Réglages → « Widgets de l'écran d'accueil », aperçu en direct), `app/android_extra/` (code Kotlin
`WidgetsNovaSTEM.kt`, 9 mises en page `res/layout/nw_*`, fiches `res/xml/nw_info_*`), traductions
`traductions/fidelite_widgets.txt`, tests `test/fidelite_widgets_test.dart`.

- **3 widgets** : « À la une », « Les 3 du jour » (0/3 → 3/3), « Le jeu du jour » (Juste Chiffre + Ce jour-là, série).
  Chacun a 3 mises en page choisies selon sa taille sur le bureau (petit 2×2, moyen 4×2, grand 4×4).
- **Réglages par widget** : contenu (fil, importance minimale, domaines ; jeux montrés), apparence (thème
  auto/clair/sombre/couleur, opacité, coins, taille du texte, image/étoiles/source/série), comportement (ouvrir la
  fiche ou l'accueil). Essentiel visible, le reste dans « Plus de réglages ». « Remettre par défaut ».
- **Mise à jour** : à chaque ouverture, à chaque changement (lecture, jeu, fiches chargées, langue) et toutes les
  3 h par Android sans réseau (changement de jour montré : nouvelle sélection, jeux « à jouer »).
- **Compilation** : `app.yml` copie `android_extra/` dans le projet Android et déclare les 3 récepteurs dans le
  manifeste (étape « Compléter le projet »). Pas encore compilé pour Android dans la session Claude (serveur
  dl.google.com bloqué dans la session) : la première compilation GitHub servira de vérification.

## Test d'ensemble (19/12/2026, agent testeur)

Parcours complet sur le banc web (premier lancement → accueil → 3 du jour → jeux → Mon parcours → tableau → fiche →
Réglages → Personnaliser l'accueil), en fr/en/de/ar, clair/sombre, 412×892 et 360×640 ; 66 tests verts,
`flutter analyze` sans nouvel avertissement. Corrigé : la carte « Ton rendez-vous science » se place après
« Les 3 du jour » (au lieu de la pousser) ; le widget « À la une » réglé sur un fil sans aucun de « mes domaines »
prend tout le fil au lieu de rester vide. À vérifier sur un vrai téléphone : notifications, widgets posés, partage
d'image vers les applis, images des fiches dans les widgets. Planches pour Maxime : `fidelisation/captures-finales/`.

## Retouches du 20/12 (demande de Maxime : « Enleve les réactions, enleve les 3 du jour… »)

Version d'avant ces retouches : commit `eff05f5` de `main` (version 1.0.83 compilée le 19/12).

- **Réactions retirées** : `lib/fidelite/reactions.dart` supprimé, plus rien en bas des fiches, tests et traductions retirés.
  (Les anciennes réactions gardées sur le téléphone, clé `fidelite_reactions`, sont simplement ignorées.)
- **« Les 3 du jour » retirées** : rubrique `'trois'`, lecture enchaînée, écran « Tu es à jour », `trois_du_jour.dart`,
  widget Android « Les 3 du jour » (Kotlin `WidgetTrois`, `nw_trois_*`, `nw_info_trois`, déclaration dans `app.yml`).
  Une rubrique enregistrée qui n'existe plus (`trois`, `jeux`) disparaît toute seule au chargement (`etat.dart`).
  Rendez-vous : nouveaux textes (« À la une aujourd'hui » + titre de la fiche la plus importante, « Le jeu du jour
  t'attend »…). Mon parcours : « découvertes partagées » remplace « 3 du jour terminées ». Tableau périodique :
  **3 fiches lues dans la journée** donnent la rencontre bonus qu'apportaient les 3 du jour (`bonus('lectures')`).
- **Jeux hors du fil** : la rubrique « Le jeu du jour » quitte l'accueil ; à la place, une **manette** dans l'en-tête
  (entre la flamme et la loupe), avec un point rose tant qu'un jeu du jour reste à jouer. Widget autonome
  `BoutonJeux` (`lib/fidelite/jeux/ecran_jeux.dart`) : une ligne à déplacer pour changer d'emplacement.
  « Personnaliser l'accueil » dit où trouver les jeux. Tient sur 360 px avec logo + flamme + manette + loupe + réglages.
- **Une seule question par jour** : plus d'« Entraînement », plus de question bonus. Quand le fichier du quiz a deux
  questions pour une date (a, b), l'une sort une année, l'autre l'année suivante (`quizDuJour`, année paire/impaire).
- **Réglette élargie** (`EchelleReglette` dans `jeux_logique.dart`) : au milieu (68 % de la piste), la zone plausible
  (bornes du fichier), aussi fine qu'avant ; aux deux bouts (16 % chacun), des zones extrêmes plus pâles, avec
  chevrons, où le curseur accélère en douceur (même vitesse au raccord, très vite au bout) :
  ordres de grandeur ÷ 1 000 et × 1 000 ; quantités positives de 0 à 1 000 × la borne haute ; années jusqu'à
  1 000 ans plus tôt et jusqu'en 2030 ; pourcentages 0-100 % ; températures jusqu'au zéro absolu et 1 000 × l'étendue
  au-dessus. Boutons − / + pour régler finement (appui long = répétition), saisie exacte dans toute la plage (signe
  moins possible pour les températures). Points : écart en ordres de grandeur comme avant ; **années et températures
  désormais notées sur l'écart rapporté à la plage** (avant : toute année à ±50 ans valait ~100 points, et toute
  réponse à une question négative 0 point avec « Pile dans le mille ! »). Phrases « 12 ans trop tard », « 5 °C
  au-dessus ». Années écrites sans espace (« 1969 »). Tests : `test/jeux_test.dart` (les 200 questions vérifiées).

## Onglet Jouer, jeu de vocabulaire et tableau v2 (20/12, demandes de Maxime)

Choix de Maxime : « Remplacer l'onglet Vocabulaire » par un onglet des jeux, puis « met le vocabulaire dans les jeux
plutot et fait en sorte que ce soit un sorte de jeu » ; « rendre le tableau périodique encore plus long à compléter mais
en simplifiant sa compréhension […] tu peux aussi en faire gagner avec les jeux ». Version d'avant : commit `66258d8`.

- **Onglet « Jouer »** (`lib/fidelite/jeux/ecran_jouer.dart`, barre du bas : Actualités · Favoris · **Jouer** ·
  Réglages, icône manette) : les deux jeux du jour en tuiles (« À jouer » en rose, ou le résultat du jour et les
  moyennes), la carte du jeu de vocabulaire, la carte du tableau périodique (aperçu, prochain élément, exploit le plus
  proche). **Point rose** sur l'icône de l'onglet tant qu'un jeu du jour reste à jouer. La manette de l'en-tête de
  l'accueil (`BoutonJeux`) est retirée ; « Personnaliser l'accueil » dit que les jeux sont dans l'onglet Jouer.
  L'écran des jeux (`ecran_jeux.dart`) s'ouvre depuis les tuiles et les widgets Android (inchangé). Ancien nom
  d'onglet `vocabulaire` → `jouer` (coquille.dart).
- **Jeu de vocabulaire « Mots en vrac »** (SUPPRIMÉ le 23/12/2026, voir la fin de ce fichier) (`mots_logique.dart` : règles et mémoire `jeu_mots` ; `mots_en_vrac.dart` :
  écran) : avec les mots soulignés des fiches lues (`etat.vocabulaire`). Partie de 5 questions, en alternance
  « Quel mot correspond ? » (une définition, 4 mots) et « Que veut dire ce mot ? » (un mot, 4 définitions), le mot
  caché dans sa propre définition, les autres choix pris de préférence dans le même domaine. Série de bonnes réponses
  (flamme), barre des 5 questions, écran de fin (score, « Sans-faute ! », atomes gagnés, mots maîtrisés, détail des
  5 mots, Rejouer). **Révision espacée** comptée en parties : raté → revient à la partie suivante, en premier ;
  su → revient après 1 puis 3 parties ; su 3 fois de suite → **maîtrisé** (rangé dans « Je savais ») et ne revient
  que toutes les 15 parties. Rejouable sans limite. Moins de 4 mots : message qui explique les mots soulignés, avec
  « Voir mes mots ». L'ancienne liste (cartes à retourner, recherche) reste en sous-écran « Mes mots ».
  Journal : `journal.noter('vocabulaire', detail: '4/5')`. Les fiches disent « Ajouté à tes mots : à réviser dans Jouer ».
- **Tableau périodique v2** (`tableau_periodique.dart`, `ecran_tableau.dart`, `habitude.dart`) — la règle en une
  phrase : **« Tu gagnes des atomes en lisant et en jouant ; dès que tu en as assez, le prochain élément apparaît ;
  les 17 légendaires se gagnent chacun par un exploit. »** Trois notions : atomes, prix de chaque case, exploits.
  - Atomes : fiche lue 10 (une fois par fiche) · Juste Chiffre : points ÷ 5 (0 à 20), **« Pile dans le mille »
    (99 points ou plus) : + 100** · quiz : 20 si juste, 5 sinon · vocabulaire : 2 par bonne réponse (3 parties
    comptées par jour, on peut jouer plus pour le plaisir).
  - 101 éléments à prix, dans l'ordre du tableau : prix = 11 × Z + Z³ ÷ 1 000 arrondi (H 10, Fe 300, Pb 1 450,
    les derniers 2 900 ; 107 775 atomes en tout).
  - 17 légendaires (liseré doré), chacun son exploit écrit sur sa case : Ag 90 points au Juste Chiffre ·
    Ar un sans-faute au vocabulaire · Ne les deux jeux réussis le même jour · Rh 7 quiz justes de suite ·
    **Au « Pile dans le mille »** · Os 80 points 3 jours d'affilée · Rn 30 jours d'affilée · Kr 30 mots maîtrisés ·
    Ir moyenne de 65 points sur un mois (20 parties au moins) · Pd 100 quiz justes · W 200 Juste Chiffre ·
    Re 10 quiz justes de suite · Pt 10 « Pile dans le mille » · Xe 365 jours actifs · Ra 1 500 fiches ·
    Fr 100 jours d'affilée · Og le dernier, quand les 117 autres sont là.
  - **Durées simulées** (`test/fidelite_habitude_test.dart`, scores moyens : ~58 points, 3 % de « Pile », 65 % de
    quiz justes, 75 % au vocabulaire) : personne très régulière (3 fiches, les 2 jeux et une partie de vocabulaire
    chaque jour) : 5 éléments en 2 jours, 10 en 5 jours, 20 en 25 jours, 59 en 7 mois, **tout en 1 612 jours
    (≈ 4 ans et demi)**. Personne occasionnelle (3 jours sur 7) : les 101 éléments à prix en 3 760 jours (≈ 10 ans),
    et il lui faut au moins une fois 30 puis 100 jours d'affilée pour le radon et le francium.
  - Écran : avancement (%, « 50 éléments sur 118 »), **prochain élément** avec sa barre d'atomes, « Gagnés
    aujourd'hui » (petite apparition), grand tableau (cases à gagner en filigrane ; en zoomant : prix ou « exploit »),
    légende en 3 pastilles, « Les légendaires » (les 3 plus proches, puis les 17), détail d'une case (prix et
    « encore N atomes, environ N jours » ou exploit et avancement). « Comment ça marche ? » : 4 lignes avec icônes.
    Sous les jeux, une pastille « +20 atomes · Nouvel élément : Bore » mène au tableau ; avant le Juste Chiffre,
    « Pile dans le mille (99 points) : l'or rejoint ton tableau périodique ». Bandeau de célébration : « Élément
    légendaire : Or » + l'exploit.
  - **Migration 1.0.83 → v2** (`depuisJson`, sauvegarde `fidelite_habitude`) : tout élément découvert en version 1 reste
    gagné (même date) ; les rencontres en plus valent 10 atomes, les éclats 5, qui font aussitôt arriver les
    éléments suivants. Test : `migration de la version 1`.
- Traductions : `traductions/fidelite_jouer.txt` (92 textes) ; 51 textes du tableau v1 retirés de
  `fidelite_habitude.txt`. Tests : `test/mots_en_vrac_test.dart`, `test/fidelite_habitude_test.dart` (74 tests verts).
- Banc : scénarios `scenarios/jouer/` (onglet, mots, tableau), captures `/tmp/captures_jouer/`.


## Nouveau style des widgets (20/12, demande de Maxime : « rend les widgets plus stylés »)

Version d'avant : commit `525fc0e`. Toujours 2 widgets × 3 tailles, mêmes réglages (plus un : « Tableau périodique »).
- **Couleurs calculées une seule fois** dans l'appli (`StyleWidget` de `widgets_accueil.dart`, 3 modes : clair, sombre,
  couleur ; « auto » suit le téléphone) et envoyées dans `nw_donnees` (`style` de chaque fiche et du jeu) : le code
  Android et l'aperçu des réglages ont exactement les mêmes couleurs. Icônes des domaines et manette : dessinées en
  PNG blanc par l'appli (`widgets/symboles/`), lues par Android pour le filigrane et les pastilles.
- **« À la une »** : la photo de la fiche remplit le widget, avec un voile sombre en haut et en bas (texte blanc) ;
  sans photo, dégradé de la couleur du domaine parti du coin haut droit et grande icône du domaine en filigrane
  (pâle en clair, profond en sombre, vif en « Couleur », comme la carte de l'accueil). Pastille du domaine, titre
  en gras (14 / 16 / 18 sp), étoiles dorées, source. Grand : la fiche en haut, « Aussi à la une » en bas (2 fiches
  avec l'icône de leur domaine dans un carré de sa couleur).
- **« Le jeu du jour »** : fond dégradé violet + manette en filigrane ; tuiles teintées de la couleur de chaque jeu
  (bleu Juste Chiffre, ocre Ce jour-là, icônes dans un carré), pastille rose « À jouer » ou résultat coloré
  (« ✓ 82 points », « ✓ Bonne réponse ! », « Raté cette fois ») ; série en pastille orange (petit, moyen) ou en grand
  (« 12 jours d'affilée », record) ; moyen et grand : **prochain élément du tableau périodique** (case colorée,
  « Prochain : Bore », barre d'atomes, « encore 21 atomes »). Toucher : le fond ouvre l'onglet Jouer
  (`novastem://widget/jouer`), une tuile ouvre son jeu par-dessus l'onglet Jouer, la barre ouvre le tableau.
- **Coins** : « Arrondis » (réglage par défaut) prend sur Android 12 et plus l'arrondi des autres widgets du
  téléphone (`drawable-v31/nw_fond_systeme.xml`, et le même rayon pour les images) ; tuiles intérieures plus petites.
- Android : fonds, photos et barres dessinés en images (Bitmap, 560 px au plus de côté) dans `WidgetsNovaSTEM.kt` ;
  mises en page `nw_*` régénérées (seulement FrameLayout, LinearLayout, TextView, ImageView). Vérifié dans la session
  avec aapt2 (ressources) et kotlinc contre Android 16 (`android-all`) ; reste à faire tourner la compilation
  d'essai GitHub (job android-essai) puis à regarder sur un vrai téléphone.
- Aperçu : mêmes marges, tailles et couleurs que le widget, ombre douce, sur un faux fond d'écran (dégradé et taches
  de lumière). Tests : `test/fidelite_widgets_test.dart` (modes, style envoyé à Android, réglage du tableau).
  Banc : `scenarios/widgets/style.js` (WTHEME, ETAT=fait, photos des fiches simulées), planches
  `/tmp/captures_wstyle/planche_fr.png` et `planche_en.png`.

## Une partie de vocabulaire par jour, maquettes du tableau et des notifications (20/12, nuit)

Demande de Maxime (20/12, 2 h 15) : « une fois le jeu du vocabulaire par jour [...] un mot pour 10 mots débloqués et
quand on a 50 mots ou plus il y en a 5 au max » ; tableau « un peu comme la v1 mais pas aussi simplifié que la v2 »,
sans durée affichée, « 6 maquettes différentes » ; notifications « un mix des 2 [...] que la personne choisisse quand ».

- `mots_logique.dart` : `questionsPourMots(n) = (n ~/ 10).clamp(1, 5)` ; `joueAujourdhui` (clé du jour de la dernière
  partie, gardée dans la sauvegarde avec le dernier score) ; `SuiviMot.dernier` (numéro de la dernière partie où le mot
  est sorti) : un mot vu à la partie précédente passe après tous les autres, puis le plus ancien passe devant ; un mot
  raté revient 2 parties plus tard. Écran « Partie du jour terminée » si déjà joué ; plus de bouton « Rejouer ».
  Tests : `test/mots_en_vrac_test.dart` (9 tests).
- Écran « Comment ça marche ? » du tableau : la ligne de durée est remplacée par « Rien ne se perd jamais ».
- Maquettes (canevas « Maquettes NovaSTEM 2 », générateur `b4.py` hors repo) : 134 sommaire ; 135 A « Une case, un
  défi » ; 136 B « Chaque couleur a sa façon » ; 137 C « Le voyage des étoiles » (Big Bang, étoiles, supernovas,
  laboratoires) ; 138 D « Les pochettes » ; 139 E « Les éléments de tes lectures » ; 140 F « Découvrir, puis
  apprendre » ; 141 notifications (un seul réglage : moments choisis, au plus une notification par moment : grande
  découverte sinon rappel du rendez-vous, rien si déjà venu). Captures : `/mnt/project-files/fidelisation/maquettes-20-12/`.
- Corrections vues au banc (20/12, nuit) : les cartes « Mots en vrac » et « Tableau périodique » de l'onglet Jouer ne se
  redessinaient pas après une partie (widgets `const` dans le ListenableBuilder) ; le point rose de l'onglet Jouer
  compte aussi la partie de mots du jour (`motsEnVrac.resteAJouer`) ; « 1 mot » au singulier ; phrase de fin selon la
  part de bonnes réponses. Compilation d'essai Android (android-essai) verte le 20/12 à 4 h 25.

## Tableau périodique v3 « pochettes et défis » (20/12, demande de Maxime sur la maquette D)

Demande : « Développe le D avec plus de rareté, moins de redondance, un côté plus éducatif pour chaque élément et
mêle-le avec des défis : une pochette par semaine dans tous les cas, plus si on fait des défis ; plein de défis
progressifs ; clair ; très long à compléter ». Maquettes : planches 142 (pochettes) et 143 (défis) du canevas.

- **6 raretés** selon la vraie abondance sur Terre (`lib/fidelite/raretes.dart`) : 21 communs, 16 peu communs,
  22 rares, 24 très rares, 11 fugaces (radioactifs naturels), 24 artificiels (Z 95 à 118).
- **Fiche de chaque élément** : quantité dans 1 tonne de roche, année de découverte, à quoi il sert, pourquoi il est
  si rare (ou si commun), date d'entrée dans la collection.
- **Pochettes** de 3 cartes, jamais deux fois le même élément ; un élément manquant sort 2 fois plus souvent ;
  chances par carte : 48 / 29 / 16 / 6 / 1 % (pas d'artificiel). Pochette rare = une carte très rare (80 %) ou
  fugace (20 %) garantie ; pochette Laboratoire = un artificiel nouveau garanti.
- **Une pochette chaque lundi** pour tout le monde (elle attend, sans s'accumuler) + bienvenue à la mise à jour.
- **3 défis de la semaine** (13 modèles : lecture, jeux, visites, vocabulaire, partage), +10 poussières chacun,
  une pochette en plus si les 3 sont réussis.
- **14 grands défis, 80 paliers** (Lecteur, Grandes découvertes, Fidèle, Série, Semaines complètes, Juste Chiffre,
  Viser juste, Pile dans le mille, Historien, Mots en vrac, Mots maîtrisés, Partageur, Collectionneur, Familles) :
  chaque palier donne une pochette, les derniers des pochettes rares ou Laboratoire.
- **Doubles → poussière d'étoile** (1, 2, 3, 6, 15, 30 selon la rareté) pour **fabriquer** un élément manquant
  (20, 50, 150, 400, 1 200, 3 000).
- Équilibre (simulation avec les vraies règles, test automatique) : ≈ 3 ans en venant tous les jours, ≈ 3 ans
  et 1 mois à 5 jours sur 7, ≈ 4 ans et demi à 3 jours sur 7. La durée n'est **jamais affichée** dans l'appli.
- Migration : les éléments de la 1.0.83/1.0.84 sont gardés, les atomes deviennent de la poussière (10 = 1), les
  paliers déjà mérités donnent leurs pochettes. Le widget Android reste le même (clés JSON réutilisées).
- Fichiers : `tableau_periodique.dart` (règles), `raretes.dart`, `pochettes_ui.dart` (ouverture), `ecran_defis.dart`,
  `ecran_tableau.dart` ; traductions `app/traductions/fidelite_pochettes.txt`. Captures :
  `/mnt/project-files/fidelisation/tableau-v3-20-12/` (dossier du projet claude.ai).
- Compilé le 20/12 (« compile ») : version 1.0.85, commit `d52fb49`.

## Tableau v4 : progression linéaire, 17 grands défis, rendez-vous retiré (20/12 soir, demande de Maxime)

Demande : « on débloque les premiers trop vite, progression plus linéaire, défis progressifs encore plus longs pour
les derniers et un peu plus nombreux, enlève le rendez-vous quotidien, que les notifications normales ».

- **Pochettes** : au plus **1 nouvel élément par pochette** (10 % de chance), **garanti au plus tard à la 10e**
  (compteur `sansNouveau`, champ JSON `sn`). La rareté du nouvel élément est tirée parmi les raretés où il manque
  encore des éléments. Pochette de bienvenue : 3 nouveaux (commun ou peu commun). Pochette rare : 1 chance sur 2
  d'un très rare ou fugace. Pochette labo : un élément artificiel. L'écran d'ouverture affiche la chance et la garantie.
- **Fabrication** plus chère : 80 / 150 / 300 / 700 / 1500 / 3000 poussières ; défi de la semaine = 5 poussières.
- **17 grands défis, ≈ 160 paliers** (3 nouveaux : Semaines réussies, Ouvreur, Artisan). Derniers paliers très longs
  (ex. lecteur 3300 fiches, série 1000 jours). Récompenses : dernier palier = pochette labo, les 2 d'avant = rares.
- **Migration v3 → v4** : paliers recalculés sans redonner de pochettes (`v` = 4).
- **Simulation** (joueur quotidien) : 8 éléments à 1 mois, 18 à 3 mois, 47 à 1 an, 78 à 2 ans, complet ≈ 3 ans ;
  5 jours sur 7 ≈ 3,7 ans ; 3 jours sur 7 ≈ 5,6 ans. Ne jamais afficher la durée dans l'appli.
- **Rendez-vous quotidien retiré** (`rendezVousActif = false` dans `rendez_vous.dart`) : ligne des Réglages enlevée,
  carte et étape du premier lancement coupées, rappels déjà programmés par 1.0.83–1.0.85 annulés. Seules les
  notifications normales restent. La maquette 141 (mélange) est donc abandonnée.
- **Maquettes en attente du choix de Maxime** : 144 (remplacer « Dans 1 tonne de roche » : A roche pour 1 g,
  recommandé ; B seau de 25 kg ; C classement ; D 1 atome sur N) et 145 (6 idées de clarté : tutoiement partout,
  suivre des domaines depuis l'accueil, libellés sous les icônes, fiches lues plus visibles, « Aujourd'hui 2 sur 4 »
  dans Jouer, Réglages en 4 groupes + taille du texte).
- Commit `5b209cf` sur la branche de travail (`[skip ci]`), pas encore compilé.

## Carte d'un élément : « Produit dans le monde chaque année » (20/12 soir, choix F de la planche 146)

Maxime a trouvé la planche 144 trop enfantine ; sur la planche 146 il a choisi **F** et dit « compile ».
« Dans 1 tonne de roche » est remplacé par un bloc : production mondiale par an (≈, deux chiffres significatifs),
« Une année de production tient dans un cube de X de côté » (cube liquéfié pour les gaz), et « Pour comparer, le fer ».
Données : `app/lib/fidelite/production.dart` (≈ 65 éléments, ordres de grandeur USGS / Compound Interest / AIE ;
minerai signalé pour B, Cr, Sr, Zr, Ba ; graphite pour C). Lanthanides : total des terres rares (≈ 390 000 t).
Sans chiffre : « Très peu », « Presque rien » (fugaces), « Quelques atomes » (Z ≥ 99). L'année de découverte
passe en pastille « Découvert : … ». Captures : /mnt/project-files/fidelisation/production-20-12/.

## Cartes à collectionner « comme WikiMasters » : 6 idées (21/12, 0 h 20, en attente du choix de Maxime)

Demande : un système de cartes à collectionner avec des milliers voire des millions de cartes, scientifique, dans le style
de l'appli, en gardant ou non le tableau. Planches 147 à 149 du canevas (2 écrans par idée) :
1. Encyclopédie : chaque article de science de Wikipédia (≈ 1,3 million) = une carte ; rareté = qualité + lectures ; séries courtes.
2. Vivant : 2,2 millions d'espèces (GBIF, photos iNaturalist) ; rareté = statut UICN ; rangement dans l'arbre du vivant.
3. Ciel : Gaia (1,8 milliard d'étoiles), ≈ 6 000 exoplanètes ; carte du ciel, une étoile unique par personne.
4. Molécules (PubChem, 111 millions) fabriquées avec les doubles du tableau des éléments (garde le tableau).
5. Découvertes : chaque fiche NovaSTEM = carte du jour (édition limitée) + frise de l'histoire des sciences (Wikidata).
6. Duel des chiffres : objets Wikidata avec masse, taille, âge, vitesse ; deck de 5 cartes contre Nova.
Tout est gratuit (services publics appelés depuis le téléphone, licences libres, source écrite sur la carte).
Mon conseil : un seul jeu « Cartes NovaSTEM » qui mélange, le tableau comme premier album, le duel pour jouer, la carte du jour pour revenir.

## Le million de cartes à collectionner (21/12, 0 h 30 → 1 h 15, demande de Maxime)

- Choix de Maxime : idée « grandes découvertes » élargie à **1 million de cartes**, 5 albums (découvertes 50 000,
  savants 100 000, vivant 700 000, ciel 100 000, Terre et matière 50 000) et **10 raretés** à la courbe de WikiMasters
  (planche 152 : Commune 754 429 … Légendaire 584, chance de tirage = part des cartes). Dans chaque album, les plus
  célèbres (nombre de Wikipédias, observations iNaturalist) sont les plus rares.
- Animations d'ouverture exponentielles (0,45 s × 1,35^rareté, étincelles doublées) et cartes stylées :
  https://claude.ai/artifact/VQ7GGVKNBN8q9BM7jApURk (copie `fidelisation/cartes-a-collectionner/animations-10-raretes.html`
  dans les fichiers du projet).
- **Robot gratuit** `.github/scripts/cartes_robot.py` + workflow « Fabriquer les cartes » (`.github/workflows/cartes.yml`) :
  QLever/Wikidata + API iNaturalist, sans IA ni compte. Lancement : pousser une branche `cartes/…`
  (`cartes/essai` = petit essai → Release `cartes-essai` ; `cartes/complet` → Release `cartes`). Résultat : morceaux
  `{album}-{rareté}-{k}.json.gz` de 2 000 cartes + `index.json` + statistiques dans les notes de la Release.
- **Résumés** : pas stockés. L'appli lira le début de l'article Wikipédia dans la langue de la personne à l'ouverture
  de la carte (≈ 1 carte sur 3 en a un), sinon une phrase fabriquée avec les données (description Wikidata, année…).
- **Images** : Commons (Wikidata P18) et iNaturalist, licences libres seulement (CC0, CC BY, CC BY-SA ; pas de « NC »
  car l'appli a des pubs), crédit affiché. Sans photo libre : illustration dessinée par l'appli.
- Essai du 21/12 : 10 316 cartes OK. Corrigé : « universitaire » retiré des savants (Obama, Jésus sortaient), lieux retirés
  des découvertes (Europe). Vrai million lancé le 21/12 vers 1 h 15. Wikidata : découvertes 96 366, savants 261 264,
  ciel 142 461, **matière seulement 631** (Wikidata a changé sa façon de ranger les composés : à élargir aux minéraux et
  aux « types d'entité chimique » au prochain passage ; le vivant comble en attendant).
- Reste à faire : écrans de l'appli (albums, pochettes mélangées, animations, résumé et image à la demande, séries, frise),
  puis vérification et compilation quand Maxime dira « compile ».
- **21/12, 8 h 50 : le million est fait** (2e passage, branche `cartes/complet`, run 50738826654). Release `cartes` :
  535 fichiers, **1 000 000 cartes** = matière 40 171, ciel 100 000, savants 224 710, découvertes 16 094,
  vivant 619 025 (toutes les espèces iNaturalist observées). Il y a moins de vraies « découvertes » que prévu
  (les astéroïdes vont dans « ciel ») : les savants comblent jusqu'au million. Photo libre ≈ 40 % des cartes,
  article Wikipédia ≈ 51 %. Reste dans les savants quelques personnes célèbres qui ne sont pas des savants
  (Barack Obama, Karl Marx) : à filtrer au prochain passage. Pour refaire : pousser un commit sur `cartes/complet`
  (≈ 2 h, gratuit).
- **21/12 (10 h → 16 h 15) : raretés vérifiées à la demande de Maxime** (« vérifie le ratio de rareté et que ce soit
  cohérent avec la popularité »). Changements du robot (3 passages de plus) : la rareté se décide sur **tout le million**
  (plus album par album) selon la **célébrité = lectures Wikipédia sur un an (QRank, domaine public,
  qrank.toolforge.org)** ; une espèce sans lectures connues compte ses observations iNaturalist. Savants : il faut être
  décrit comme scientifique dans Wikidata (plus de présidents, patrons, acteurs, papes) ; matière : drogues retirées
  (opioïdes, psychédéliques, stimulants) ; nom repris du titre Wikipédia s'il manque (Marie Curie manquait).
  Résultat final (run 50808666646) : 1 000 000 cartes, raretés exactes (584 Légendaires … 754 429 Communes) ;
  matière 40 098, ciel 146 369, savants 130 642, découvertes 11 713, vivant 671 178 ; les cartes portent `lu`
  (lectures/an), `gw` (grandes Wikipédias sur 20), `wk` (Wikipédias), `obs` (observations).

## Onglet Collection (21/12, 16 h 40, demande de Maxime : « commence et inspire-toi de WikiMasters avec un onglet collection »)

- Maquettes : planche 153 (onglet Collection : compteur, pochettes, vitrine, 6 albums dont les 118 éléments, album,
  fiche avec résumé Wikipédia, recherche, mes raretés) et 154 (pochettes toutes les 3 h, 4 max ; on retourne les
  5 cartes, la plus rare en dernier ; animation par rareté ; doubles → poussière d'étoile → fabriquer une carte
  nouvelle ; vitrine partagée en image). En attente de l'accord de Maxime sur 6 choix (recos dans la planche).
- Pris de WikiMasters : pochettes de 5 qui s'accumulent, album, favoris/vitrine, doubles. Pas repris : échanges,
  enchères, guildes, abonnement (pas de compte, tout gratuit).
- Code commencé (branche, [skip ci]) : `lib/fidelite/cartes/collection.dart` (logique pure, testée dans
  `test/cartes_collection_test.dart`) et `cartes_reseau.dart` (index + morceaux .json.gz de la Release « cartes »
  mis en cache 60 jours, collection dans un fichier sur le téléphone, résumé Wikipédia dans la langue).
  Version web : la Release GitHub n'autorise pas la lecture depuis un site (CORS) → collection Android seulement
  pour l'instant.
- **21/12, 16 h 46 : Maxime « OK compile et mets à la place du tableau périodique et mets dans les jeux »** → pas de
  5e onglet : la carte « Cartes à collectionner » remplace la carte du tableau dans l'onglet Jouer ; le tableau des
  118 éléments devient le 6e album de l'écran Collection (ses pochettes et défis marchent comme avant). Les 2 jeux du
  jour joués = 1 pochette de cartes bonus par jour. Poussière d'étoile partagée avec le tableau. Fichiers :
  `lib/fidelite/cartes/etat_cartes.dart`, `ecrans_cartes.dart` ; traductions `traductions/fidelite_cartes.txt`
  (91 textes). Vérifié au banc d'essai (scénarios jouer/cartes.js et cartes_pochette.js, morceaux servis en local).

## Tableau = 6e catégorie de cartes « Méga spéciale » (renommée Supernova à 18 h 50), plus d'images, titres des infos (21/12, 17 h 50)

Demande de Maxime : garder le tableau périodique mais **seulement le tableau** (plus les 3 défis de la semaine ni
« par rareté »), en faire une catégorie de cartes à part, les éléments se gagnant avec des cartes **Méga spéciale** ;
retirer **toutes** les autres mécaniques du tableau ; **repartir de zéro** ; le plus d'images possible ; résumés
dans la langue choisie ; retirer « Mettre en vitrine » de la fiche ; retirer « Grandes Wikipédias » ; proposer des
titres d'infos par catégorie (toujours remplissables, très intéressants).

Fait (branche de travail, `[skip ci]`, pas compilé) :
- Supprimés : `tableau_periodique.dart` (pochettes, défis de la semaine, 17 grands défis, poussière du tableau),
  `ecran_defis.dart`, `pochettes_ui.dart`. `habitude.dart` ne garde que la série. Les jeux n'affichent plus de gain
  (« +1 pochette »…). L'ancienne sauvegarde du tableau est ignorée : tout le monde repart de zéro élément.
- `cartes/collection.dart` : 11e rareté **Méga spéciale** (n° 10, cadre irisé), catégorie `elements`. Une pochette
  sur 400 contient une carte d'élément (`chanceMegaParPochette`), soit 0,05 % par carte, un peu moins qu'une Légendaire
  (0,058 %) : demande de Maxime du 22/12, 22h26 (avant : une sur 25, garantie à la 40e ; garantie retirée). L'élément est pris parmi ceux qui manquent, pondéré par l'abondance (commun 32 →
  artificiel 1, `poidsElements`). Double d'un élément : 1 000 poussières. Pas de fabrication des éléments.
  Identifiant stable `el:<Z>` (le Q Wikidata du robot est gardé dans `qid`).
- Poussière d'étoile : celle de la collection de cartes (plus celle du tableau).
- `ecran_tableau.dart` réécrit : en-tête (n / 118, pastille Méga spéciale, une phrase), le grand tableau zoomable.
  Case gagnée → fiche de la carte ; case vide → « se gagne en carte Méga spéciale, dans une pochette ». Jamais de
  durée de complétion affichée.
- Fiche d'une carte : plus de « Mettre en vitrine » ni « Grandes Wikipédias ». « Ma vitrine » devient **« Mes plus
  rares »** (les 4 plus rares, automatiques). Nom et description **dans la langue choisie** (Wikidata, 50 cartes par
  requête ; iNaturalist pour les espèces, 30 par requête), lus à l'ouverture d'une pochette ou d'une fiche, puis
  gardés avec la carte (`ln`, `ld`, `lq`). Résumé : article Wikipédia de la langue, sinon résumé iNaturalist de la
  langue, sinon l'anglais avec la mention « Pas encore d'article dans ta langue ». Fiche d'un élément : numéro,
  famille, connu depuis, quantité dans 1 tonne de croûte, production mondiale + cube, usage.
- Espèces sans photo : icône de leur groupe (oiseau, insecte, plante…). Élément sans photo : sa case en grand.
- Morceaux de cartes téléchargés avec `?v=<version de l'index>` : quand le robot met à jour, les téléphones
  retéléchargent.
- Widget « Le jeu du jour » : éléments gagnés / 118 et pochettes de cartes à ouvrir.
- 14 textes traduits en 19 langues (`traductions/fidelite_cartes.txt`).

Robot gratuit « enrichir » (branche `cartes/enrichir`, `.github/scripts/cartes_enrichir.py`, jobs `enr-*` de
`cartes.yml`) : reprend la Release « cartes » et ajoute (1) la photo libre en tête de l'article Wikipédia (API
pageimages, `pilicense=free`, Commons seulement) pour les cartes sans photo, (2) une photo libre (CC0/BY/BY-SA)
parmi **toutes** les photos iNaturalist de chaque espèce sans photo, (3) le morceau `elements-10-0.json.gz` (118
éléments : nom, description, photo, articles) ; puis republie avec une nouvelle version d'index. Lancé le 21/12 vers
17 h 55 (≈ 5 h, gratuit).

Titres des infos : propositions dans la doc https://claude.ai/artifact/NjX8fKsoschcZyTmPqQgTS (V1-V14 vivant,
S1-S14 savants, E1-E12 éléments, C1-C13 ciel, M1-M12 matière, D1-D10 découvertes, X1-X5 communs ; recommandation :
5 lignes par carte, remplaçantes si une info manque). **En attente des numéros choisis par Maxime** ; le robot ira
ensuite chercher les infos « estimé » et donnera les vrais pourcentages.

## « Supernova » et infos choisies sur chaque carte (21/12, 18 h 50, choix de Maxime)

Maxime : « supernova c'est bien » (11e rareté, celle des 118 éléments, ex-« Méga spéciale ») ; « En bref » qui raconte
un peu tout pour chaque carte + infos en plus seulement si vraiment importantes (propres à chaque carte) ; infos
choisies dans le doc « Titres des infos » : V1 V3 V4 + nombre estimé sur Terre (avec l'année de l'estimation),
S1 à S5, E1 E2 E3 E4 E6, C1 C2 C3 C4 C7 C8 C11, M1 à M5, D1 à D5 (« ça dépend plus de la découverte »).
- Rareté 10 renommée **Supernova** partout (appli, 20 langues). Les noms internes (`rareteMega`) ne changent pas.
- `cartes/infos_cartes.dart` (nouveau) : lignes de chaque catégorie, seulement si l'info est connue (jamais de case vide).
  Savants : métier, sa vie (âge exact seulement si les dates sont précises), « née/né il y a… », pays (2 max),
  née/né à. Ciel : type, découvert en/par, il y a combien de temps, taille (+ « N fois la Terre » au-delà de
  25 000 km), distance, numéro officiel lu dans le nom « (433) Éros ». Matière : formule avec petits chiffres,
  « Fait de » (pastilles d'éléments à toucher : sa carte si on l'a, sinon comment l'avoir), atomes par molécule,
  masse en g par mole (calculée avec les 118 masses atomiques). Découvertes : titres selon la sorte (« Inventé
  en/par » pour une machine, « Énoncé en/par » pour un théorème, sinon « Année / Découvert par »), époque = une des
  8 de la frise (planche 150). Éléments : E5 (tonne de croûte) retiré, usage = ligne « À quoi il sert ».
- « À savoir » (encadré jaune) : prix Nobel (physique, chimie, médecine, économie), médaille Fields, prix Turing et
  Abel avec l'année ; espèce éteinte / éteinte dans la nature / en danger critique / en danger / vulnérable (liste
  rouge UICN) ; visible à l'œil nu (magnitude < 6) ; élément radioactif ou fabriqué par l'humain.
- « En bref » : toute l'introduction de l'article Wikipédia dans la langue (API `extracts`, coupée à la fin d'une
  phrase vers 1 200 caractères) au lieu du seul premier paragraphe.
- Noms de la famille, des pays et de la ville dans la langue : lus sur Wikidata à l'ouverture (gardés dans `lx`).
- Les cartes déjà gagnées reçoivent les nouvelles infos : `rafraichirCarte` relit leur morceau quand la version de
  l'index change (morceau `mk` gardé au tirage ; sinon recherche par numéro). L'index est relu chaque jour.
- Robot : étape « infos » (`cartes_enrichir.py infos`, branche **cartes/infos**, jobs `inf-*`), QLever en POST par lots
  de 15 000 : famille, population (P1082 + année), liste rouge ; sexe, dates, pays, lieu de naissance, prix ;
  diamètre/rayon, distance (unités converties), magnitude ; autres dates et auteur des découvertes. Lancée le 21/12
  vers 19 h, elle attend la fin du robot des images (même groupe « cartes ») puis republie la Release. Les vrais
  taux de remplissage sont dans les notes de la Release « cartes ». Population : sans doute peu de cartes (surtout
  des espèces célèbres ou menacées), affichée seulement quand elle est connue.
- Compilé le 21/12 vers 21 h 45 : version 1.0.88 en test interne (`4e25f28`). Captures : /mnt/project-files/fidelisation/infos-cartes-21-12/.

## Catalogue, pubs dans Jouer, vocabulaire plus difficile (21/12, 22 h 30, pas encore compilé)

- **« Toutes les cartes »** (`cartes/catalogue.dart` : ordre et position des cartes calculés depuis l'index, sans rien
  télécharger ; `cartes/ecran_catalogue.dart` : écran). Ouvert depuis Collection et depuis chaque album. Filtres catégorie
  et rareté, « Rares d'abord / Communes d'abord », seulement mes cartes. Un morceau (2 000 cartes, ≈ 70 Ko) est lu quand on
  arrive dessus. Carte manquante : pâle, fiche lisible avec « Pas encore dans ta collection ».
- **« Voir ma collection »** après une pochette : ne faisait que fermer l'écran, donc revenait à Jouer. Ouvre maintenant
  Collection, et le bouton est là même s'il reste des pochettes.
- Piège évité : `whenComplete(() => map.remove(cle))` rend le Future retiré et s'attend lui-même sans fin ; mettre des accolades.
- **Pubs dans Jouer** : bloc (250 px au plus) entre Vocabulaire et Ta collection, bloc en bas de Collection, petit bloc à la fin
  des résultats des 3 jeux, bandeau en bas des fiches de cartes. Jamais pendant une question ni pendant l'ouverture d'une
  pochette (règles AdMob : pas à côté des boutons d'un jeu). Choix de Maxime
  (22 h 05) : pas de blocs AdMob à part, les jeux utilisent ceux de l'accueil et du bandeau.
  22/12 16h24, Maxime en veut dans toute la partie Jouer, « discrètes mais qui rapportent quand même » : ajoutées avec les mêmes
  blocs, bandeau en bas de « Toutes les cartes » et des catégories, petite annonce au bas du tableau des 118 éléments, de « Mes
  raretés » et de « Doubles et fabrication », et après la 8e carte d'une recherche. Toujours rien pendant une question ni pendant
  l'ouverture d'une pochette. Les pubs n'existent pas sur le site.
- **Infos des fiches** : `TableInfos` (ecrans_cartes.dart), titres à gauche, valeurs sur une même colonne (maquette B, choisie
  par Maxime à 22 h 04).
- **Mots en vrac plus difficile** (`mots_logique.dart`) : 3 sortes de questions à tour de rôle (définition → 6 mots ; mot →
  4 définitions ; **écrire le mot**, 1re lettre et longueur données). `ressemblance` choisit les mauvaises réponses les plus
  proches, aussi parmi les mots de toutes les fiches du fil. Domaine montré après la réponse. Mots de la même famille cachés
  dans la définition. Un mot su 2 fois doit être écrit pour devenir maîtrisé ; petites fautes de frappe acceptées. Une partie
  par jour et 1 question pour 10 mots : inchangé.
- Tests : `cartes_catalogue_test.dart`, `mots_en_vrac_test.dart`. Captures : /mnt/project-files/fidelisation/jouer-21-12-soir/.

## 10 maquettes de l'écran Jouer (21/12, 22 h 20, en attente du choix de Maxime)

Demande : « plein de maquettes plus stylées, plus ergonomiques, innove » + **la collection en premier**. 1 éventail, 2 chemin du
jour, 3 affiches à glisser, 4 mosaïque, 5 jouer sur place, 6 espace, 7 anneau, 8 classeur, 9 un seul bouton « Continuer »,
10 vitrine en relief. Conseil : la 4 avec le bouton de la 9. Dans 2, 7 et 9, la pochette bonus demande les 3 jeux (2 aujourd'hui) :
à confirmer avec lui. Images et code Flutter des maquettes (`maquettes_jouer.dart`, à ne pas livrer tel quel) :
/mnt/project-files/fidelisation/maquettes-ecran-jouer/.

### Choix de Maxime (22 h 15) : la 9, codée (pas encore compilée)

- `ecran_jouer.dart` réécrit : grande carte **Ta collection** (`CarteCollectionJouer`, ses cartes les plus rares en fond, dos de
  cartes au début, bouton rose des pochettes), **Ta partie du jour** (3 lignes, résultat et coche), et **un gros bouton fixe** :
  « Commencer / Continuer : prochain jeu », puis « n pochettes à ouvrir », puis « Voir ma collection ».
- **Pochette bonus : il faut maintenant finir les 3 jeux** (Mots en vrac compris). S'il y a moins de 4 mots appris, la ligne
  Mots en vrac a un cadenas et 2 jeux suffisent.
- « Mes mots » et la pub (bloc de l'accueil) sont sous la liste. Banc : `scenarios/jouer/ecran9.js`.

### Rythme des pochettes (21/12, 22 h 35)

Maxime demande le meilleur temps entre deux pochettes pour que les gens reviennent chaque jour. Réponse : **une toutes les 6 h,
3 au maximum en attente** (avant : 3 h et 4), + la pochette bonus des 3 jeux, et 3 pochettes de bienvenue (avant : 1). Codé
[skip ci], à confirmer par lui. Raisonnement : réserve pleine en 18 h, donc une visite par jour suffit pour tout avoir ; au plus
5 pochettes (25 cartes) par jour au lieu de 9, elles gardent de la valeur. Repères : Pokémon TCG Pocket 12 h et 2 en attente.
Aucune étude ne donne un chiffre exact ; à revoir quand il y aura assez d'utilisateurs pour mesurer.

## Le plus d'images possible (21/12, 22 h 40, demande de Maxime)

Avant : 346 433 cartes sur 1 000 000 avaient une image (vivant 39 %, savants 47 %, découvertes 47 %, matière 13 %, ciel 11 %).

Robot gratuit `.github/scripts/cartes_images.py` (workflow « Images des cartes »), pour chaque carte sans image, dans l'ordre :
1. **iNaturalist Open Data** : toutes les photos libres (CC0, CC BY, CC BY-SA) du site, fichiers mensuels lus au fil de l'eau
   (≈ 20 min), pas seulement les 12 photos de l'espèce. Jamais de licence « NC » : l'appli a des pubs.
2. **Wikidata / Commons** : autres images de la fiche, fichiers Commons « montre : … », articles de 22 langues.
3. **GBIF** : photos de musées et d'herbiers sous licence libre (3 machines, 1 requête à la fois).
4. **Molécules** (champ `mol`) : positions des atomes calculées par RDKit depuis Wikidata, dessinées par l'appli.
5. **Ciel** : vraie photo à l'endroit de l'objet (Legacy Surveys et SDSS en CC BY, 2MASS domaine public ; pas DSS, dont
   l'usage commercial demande une autorisation).
6. **Images liées** (`im2`, `li`) : espèce proche, personne qui a donné son nom, université… **toujours annoncées** sur la carte.

Dans l'appli (`lib/fidelite/cartes/dessins.dart`, codé [skip ci]) : dessin fait à partir de la carte quand il n'y a rien
(astéroïde, étoile, planète, galaxie, satellite, cristal, initiales), avec la mention « Dessin de l'appli » sur la fiche.

Pièges trouvés le 21/12 : QLever a déménagé (`qlever.dev`), l'ancienne adresse fait échouer les requêtes POST ; les cartes
publiées du vivant n'ont pas leur identifiant Wikidata, il faut le retrouver par le numéro iNaturalist (P3151). Les deux
auraient laissé le robot « infos » presque vide : corrigé avant son passage.


## Sur le site (21/12/2026)

- `site/pages/jouer.html` + `site/assets/jouer.js` : cadre qui ouvre `jouer/index.html`, l'appli compilée avec `--dart-define=SITE=true`
  (seulement l'écran Jouer, `main.dart` → `_JouerSurLeSite`). Pas de pub, pas de notification ni de widget sur le site.
- Les mots des fiches lues sur le site nourrissent « Mots en vrac » (`avancee.js` → `localStorage`).
- Cartes : `cartes/` à côté de la page (`cartes_reseau.dart`). Images Commons par leur adresse directe (`adresseCommons`),
  GBIF et pages de redirection par une balise d'image ordinaire (sinon le navigateur les bloque).

## Carte « Affiche » et reflets (22/12/2026)

- Pourquoi : l'ancienne carte cachait en moyenne 38 % de la photo (7 photos sur 10 sont horizontales). 12 maquettes :
  `/mnt/project-files/fidelisation/maquettes-cartes/` ; choix de Maxime : la 10, « avec des reflets dynamiques, réalistes ».
- `visuel_carte.dart` : photo sur toute la largeur (hauteur entre 0,62 et 1,12 fois la largeur), fondue dans la couleur de
  son bas (calculée sur le téléphone), rareté, nom, une ligne, deux infos (`resumeCarte`). Toucher la grande carte = photo
  entière en plein écran, avec zoom.
- `reflets.dart` + `shaders/reflets.frag`. Échelle voulue par Maxime (22/12, 0h29) : « pour les premières pas de reflets du
  tout, et pour les dernières des reflets de fou ». Commune, Peu commune, Assez rare : RIEN. Rare : cadre en métal. Très
  rare : + vernis (reflet de fenêtre). Super rare, Épique : film holographique, de plus en plus fort. Ultra rare : deux films
  croisés. Puis (choix de Maxime du 22/12, 1h14, parmi 8 essais ; il n'aime PAS les reflets en cercles) : Mythique =
  grands faisceaux de lumière ; Légendaire = foudre d'or, avec des éclairs qui sortent du cadre ; Supernova = galaxie
  profonde (nuages sur les bords, étoiles sur plusieurs plans), rayons arc-en-ciel. Avec paillettes et éclair sur le cadre.
  La lumière hors de la carte = `PeintreAura` (dès Mythique, grande carte seulement).
- Lumière : accéléromètre (`sensors_plus`, sans autorisation), sinon doigt ou souris. Rien ne tourne quand aucune carte à
  reflets n'est à l'écran ; « réduire les animations » respecté.
- Portraits (photo plus haute que 1,12 fois la largeur) : montrés entiers au-dessus du nom, sur leur propre copie floutée.
- Petites cartes : reflets à partir de Rare, en version légère ; jamais sur une carte pas encore gagnée.
- Régler le shader sans tout recompiler : relancer `impellerc --sksl` sur le fichier et remplacer
  `assets/shaders/reflets.frag` dans la version web du banc (0,1 s au lieu de 70 s).

## Illustrations des 118 éléments (essai du 22/12/2026)

- Demande de Maxime : « de belles illustrations pour les 118 cartes élément, aussi belles que des cartes Pokémon ».
- Technique gratuite : scènes 3D écrites en Python, calculées par Blender (`pip install bpy`, moteur Cycles, 1 à 3 minutes
  par image sur 4 cœurs). Aucune image d'IA, aucun droit d'auteur à respecter. Code : `illustrations/` du repo.
- 12 exemples : 8 scènes (mercure, or, hélium, bismuth, fer, néon, uranium, carbone) et 4 créatures (mercure, carbone,
  hélium, néon). Images : `/mnt/project-files/fidelisation/illustrations-elements/`. Style à choisir par Maxime.
- Carte « pleine illustration » : l'image couvre toute la carte, le texte est posé sur le bas assombri.
- 22/12, 1h33, avis de Maxime : il préfère les scènes, mais « on a du mal à reconnaître l'élément » ; il veut plutôt de vraies
  photos trouvées sur internet, très représentatives et très graphiques. Essai avec 10 photos de mercure : il choisit la
  n° 1 (`Pouring liquid mercury bionerd.jpg`) et demande la même chose pour les 118 éléments.
- Page du site `jouer/index.html?demo=elements` (`demo_elements.dart`) : les 118 cartes numérotées, jusqu'à 4 photos libres
  de Wikimedia Commons par élément (auteur et licence lus en direct, rien sans licence libre), loupe pour en chercher
  d'autres, boutons « Bien » / « Moins bien », puis « Copier mon avis ». À partir du fermium (100), aucune photo de
  l'élément n'existe : on montre la personne ou le lieu qui lui a donné son nom, et la légende le dit.
- 22/12, 2h16 : Maxime valide les 118 photos (six changées : hydrogène, hélium, béryllium, néon, magnésium, erbium). La page
  d'essai est retirée. `photos_elements.dart` contient la liste choisie ; l'appareil lit une fois l'auteur et la licence sur
  Commons, les garde, et passe à la photo suivante si un fichier disparaît. Changer la liste : changer aussi `_cle`.
  Quand la photo montre une personne ou un lieu, la carte l'écrit (« Son nom vient de : Niels Bohr »).
- 22/12, 2h17 : « avec les reflets on ne voit quasiment plus les images » : dans `reflets.frag`, `milieu` réduit tous les
  effets au centre de la photo (film 13 à 55 %, vernis 40 %, paillettes 28 %) ; ils restent forts sur le cadre et les bords.

## Grande vérification des jeux et des cartes (22/12, 2h34, demande de Maxime : « le maître mot est la cohérence »)

- **Ton** : tout en « tu » (appli, site, traductions à la forme familière), sauf la page Confidentialité (texte légal, « vous »).
- **Jeux** : les 200 questions du Juste Chiffre et les 732 de Ce jour-là relues en français (l'anglais : par comparaison
  des réponses et sur un échantillon) ; 11 questions corrigées. Mots en vrac relu.
- **Cartes** : robot « Vérifier les cartes » (`cartes_verifier.py`, `cartes_regles.py`, listes à la main dans
  `.github/cartes/`). Il retire les intrus, corrige types, métiers, dates et auteurs, retire les mauvaises images, met les
  noms au propre, puis remplace chaque carte retirée pour garder **exactement 1 000 000** de cartes et les raretés exactes.
  Branche `verifier-cartes/…` : « essai » dans le nom = rien n'est publié.
- **Listes fermées** : types (`TYPES_DECOUVERTES`, `TYPES_CIEL`) et métiers (`METIERS`). Ajouter un type ou un métier oblige à
  le traduire dans `app/traductions/cartes_types.txt` (métiers au masculin : `accordMetier` fait le féminin).
- **Écriture** : apostrophe « ’ » partout (`apostrophes()`), « n° » selon la langue, un seul mot « catégorie » (plus « album »),
  XXIe siècle au lieu d'« Aujourd'hui », métiers sans répétition, longs mots jamais coupés sur les petites cartes.
- **Images** : robot « Images des cartes » fini le 22/12 à 5h26 : vraie photo 41 → 64 % des cartes, avec les images liées et
  les molécules 92 %. Contrôle ensuite (`image_ok`) : plus de carte de répartition à la place d'une espèce (environ 3 000), ni
  de tombe, de rue ou de plaque à la place d'un savant ; l'espèce la plus proche en photo prend le relais, annoncée.
- **Piège** : la rareté se calcule avec les lectures Wikipédia rangées par `qid` si la carte en a un, sinon par `q`.

## L'ouverture de pochette, (validée le 22/12 à 15h35, dans l'appli et sur le site)

Demandes de Maxime : 12h45, « une très belle animation comme TCG Pocket où on ouvre le paquet et après on sort toutes les cartes
ou on les retourne une à une, mets le paquet » ; 13h28, après la v1 : **pas de choix du paquet, pas de zoom sur la photo d'une
carte rare, juste un petit effet en accord avec la carte, aucune saccade, aucune image qui apparaît d'un coup**.
Déroulé : la pochette arrive, on déchire le haut du doigt (la languette s'enroule), les cartes sortent, on les retourne une à une
ou « Toutes d'un coup », bilan avec la plus rare en grand.
Petit effet (`etincelles.dart`, `themeCarte`), couleurs prises dans la photo, quantité selon la rareté (rien pour les deux
premières) : plumes (oiseaux), pétales (plantes), papillons (insectes), bulles (poissons, mollusques), spores (champignons),
feuilles (autres êtres vivants), étoiles filantes (ciel), formules (savants), étincelles (découvertes), atomes (molécules),
cristaux (éléments).
Montée en puissance (`montee.dart`, 22/12 14h27 : « plus impressionnant quand on révèle une carte de rareté élevée », sur le
modèle de sa démonstration des 11 raretés). Tout se passe avant le retournement ou autour de la carte, la photo n'est jamais
agrandie. Chaque rareté garde les effets d'avant et en ajoute un : Rare et Très rare tremblent ; Super rare, écran sombre et
onde de choc ; Épique, battements de cœur et triple retournement ; Ultra rare, énergie, éclair et nom lettre par lettre ;
Mythique, fissures de lumière ; Légendaire, faisceaux et pluie d'or ; Supernova, tableau périodique qui s'allume jusqu'à la case
de l'élément. Durée avant le retournement : 0,3 s (Rare) à 4 s (Supernova) ; toucher l'écran l'accélère.
Règles de fluidité à garder (`ouverture_paquet.dart`) :
- chaque carte devient une image fixe avant de commencer ; pendant l'animation, un seul dessin pour toute la scène ;
- pendant le chargement, `_repetition` dessine une fois chaque carte, reflet et effet sous le fond : sinon l'image se fige à la
  première apparition (Maxime, 14h23 : « gros lag pour le premier paquet »). Tout nouvel effet doit y être ajouté ;
- la pochette n'arrive que quand toutes les photos sont là (10 s au plus) ; celles d'après se chargent pendant le bilan ;
- aucun flou calculé en direct, aucun élément ajouté ou retiré en route (c'est ce qui faisait clignoter une image) ;
- une photo en retard ne remplace jamais une carte déjà retournée ; un téléphone lent attend la pochette, il ne la saute pas ;
- un même geste ne peut pas déchirer la pochette et retourner une carte.
Code : `ouverture_paquet.dart` (la scène), `pochette_brillante.dart` + `shaders/pochette.frag` (sachet métallisé),
`etincelles.dart` (effets), `demo_paquet.dart` (page d'essai). Rien n'est copié de Pokémon : dessin et effets à nous.
Dans l'appli : `EcranOuvertureCartes` ouvre directement sur la pochette ; à la fin, « Pochette suivante (n) » et « Voir ma
collection » ; toucher la grande carte ouvre sa fiche. Textes : `traductions/fidelite_ouverture.txt` (aussi ceux imprimés sur la
pochette). Site : attendre la police de secours avant de figer un texte non latin (`attendrePoliceSecours`), sinon des carrés.
Téléphone qui réduit les animations : pas de pochette ni de montée, les cartes directement (`test/ouverture_calme_test.dart`).
Les 6 premiers essais du 22/12 à midi (carte lourde, fouilles, télescope…) n'ont pas été retenus.

## Retouches du 22/12 au soir (demande de 21h23)

- **Pochette** : la photo est sur la carte dès qu'on la retourne ; aucun texte pour dire comment ouvrir ; elle ne s'ouvre que si le
  doigt part de la ligne de coupe et glisse dessus.
- **Collection** : le total seulement (plus de « sur 1 000 000 », plus de « Mes plus rares »). **Toutes les cartes** : pastilles
  de catégories et de raretés qui tiennent sur l'écran, 2 cartes par ligne. **Doubles et fabrication** : un seul bouton par
  action. **Les probabilités** (ancien « Mes raretés ») : les pourcentages, sans explication.
- **Widget du jeu du jour** : plus de « éléments 0 sur 118 ».
- **Langue des cartes** : dans l'appli, un nom, une description ou un « En bref » n'est jamais montré en anglais à quelqu'un qui
  n'est pas en anglais : à défaut, nom scientifique, traduction faite par le téléphone, ou rien (`cartes_reseau.dart`, `nom()` et
  `description()` de `collection.dart`). Les cartes déjà gagnées sont relues une fois (`relireNoms`), celles retirées du jeu
  échangées contre une carte de même rareté.
- **Robot « Vérifier les cartes »** : noms français des substances (`cartes_chimie.py`, `matieres.txt`), des découvertes
  (`decouvertes_fr.txt`, catégories relues dans `types.txt`), du ciel (`ciel_fr.txt`), des découvreurs (`decouvreurs_fr.txt`).
  2 142 découvertes retirées (hors sujet ou sans nom français), remplacées par des espèces avec photo. Après chaque publication,
  recopier les totaux par catégorie dans `totalAlbum` (`ecrans_cartes.dart`).
- **Images** : jugées par le nom du fichier seulement. Pour les voir, il faut que Maxime autorise `commons.wikimedia.org` et
  `upload.wikimedia.org` dans l'environnement cloud du projet.
- **Pubs** : Maxime les trouvait trop grosses et trop basses. Choisi sur 3 maquettes : **B, bandeau entre les blocs dans Jouer
  et dans Collection** ; fixe en bas des autres écrans de cartes. `pubs_mobile.dart` : `jeuxBande` (60 px, `BlocPubJeux`) et
  `jeuxBandeau` (`BandeauPub(jeux: true)`) ; plus de gros bloc ni de petite annonce de 116 px. Une annonce arrivée en retard est
  prise quand l'écran est caché (autre onglet, jeu ouvert par-dessus), jamais sous les yeux. Mêmes blocs AdMob.

## 6 interfaces pour répondre dans les jeux (22/12, 23h10 ; choix de Maxime à 23h18 : la 1, « Grandes tuiles »)

Demande : interfaces ergonomiques et stylées pour Le Juste Chiffre, Ce jour-là et Mots en vrac, **sans aucun défilement**, avec la
pub en bandeau en bas. Maquettes : 1 Grandes tuiles, 2 Cartes (conseillée), 3 Cadran, 4 Papier, 5 Console, 6 Voyage, dans
/mnt/project-files/fidelisation/interfaces-jeux-22-12/ (code HTML dans source/ : `m.html?n=1..6`, `&long&w=360&h=640` = textes les
plus longs sur petit écran). À coder : l'écriture rapetisse jusqu'à ce que tout tienne ; garder un espace entre la dernière
réponse et la pub (clics par erreur, règle AdMob) ; l'explication après la réponse doit tenir aussi.

**Codée le 22/12 à minuit** (version 1.0.93). `app/lib/fidelite/jeux/tuiles.dart` : `CadreJeu` (fond de couleur, titre, pub fixe en
bas), `QuestionEtTuiles` (mesure le texte, choisit 1 ou 2 colonnes et la plus grande écriture qui tient), `AjusteHauteur` (résultats :
réduit l'ensemble au lieu de défiler). `regle_graduee.dart` : la règle qui glisse sous un repère fixe. Un écran par jeu (plus
d'onglets) ; à la fin, un bouton mène au jeu qui reste. Le bandeau sous les résultats est remplacé par la pub fixe du bas. Essai
automatique `test/tuiles_test.dart` : toutes les questions, en français et en anglais, sur un écran de 360 × 640, 20 langues, très
grande écriture : rien ne défile, rien n'est coupé. À relancer si on ajoute des questions longues.

## Jouer, Mon parcours et pochettes de série (22/12, 23h24 et 23h30, demandes de Maxime ; version 1.0.93)

- Bouton « Voir ma collection » retiré du bas de l'écran Jouer (la carte du haut l'ouvre déjà).
- Mon parcours : les 118 éléments retirés.
- **Pochettes bonus chaque jour actif selon la série** : 1 dès 3 jours, 2 dès 7, 3 dès 30, 4 dès 100, 5 dès 365
  (`pochettesPourSerie`, `serie.dart` ; données par `EtatCartes.bonusSerie`, une fois par jour, quand une fiche est lue ou un jeu
  joué). Les pochettes bonus sont comptées à part (`pochettesBonus`) : aucune perdue, et elles ne bloquent pas l'arrivée des autres.
- Il demande des idées pour que les cartes servent à quelque chose (un marché n'est pas réaliste pour l'instant) : liste envoyée
  dans le fil, en attente de ses numéros.

## Mon musée, achat de cartes et doubles (nuit du 22 au 23/12) : version 1.0.93

Demandes de Maxime : musée (idée 6), réserve pleine en un jour mais poussière en continu, cartes achetées en gros par
catégorie, doubles changés tout seuls en poussière (écran « Doubles et fabrication » supprimé), n'importe quelle carte à
l'unité un peu plus chère qu'en gros, Supernova achetables mais très chères, « moins de poussière, un vrai jeu sur la durée ».

**Fichiers** (`app/lib/fidelite/cartes/`) : `musee.dart` et `lots.dart` (règles), `ecran_musee.dart`, `ecran_lots.dart`,
`avalanche.dart` (ouverture d'un gros lot) ; tests `musee_test`, `ecran_musee_test` (20 langues, 360 × 580), `lots_test`,
`avalanche_test`. Textes : `traductions/fidelite_musee.txt`.

- Collection : bascule « Mes cartes | Mon musée ». 6 salles de 4 tableaux, 3 emplacements offerts, une seule récolte, rien ne
  défile, pub fixe en bas. Ligne « Mon musée » dans Jouer (récolte directe), cachée tant qu'il n'y a aucune carte.
- Poussière par jour, de Commune à Supernova : 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20. Salle de 4 cartes de la même catégorie : +20 %.
- Prix du 4e au 24e emplacement : 20, 40, 80, 130, 190, 270, 380, 540, 760, 1 050, 1 450, 2 000, 2 800, 3 900, 5 400, 7 500,
  10 000, 13 500, 18 000, 24 000, 32 000 (124 010 en tout).
- Doubles, de Commune à Supernova : 1, 2, 3, 5, 10, 20, 40, 80, 150, 300, 600. Rendus dès l'ouverture, écrits sous la carte et
  au bilan. Ceux d'avant le 23/12 sont changés à la première lecture de la collection.
- Lots d'une catégorie : 5 cartes 100 ; 25 cartes 450 (1 Très rare au moins) ; 50 cartes 800 (1 Super rare) ; 100 cartes 1 500
  (1 Épique). Mêmes raretés que les pochettes, d'abord des cartes qu'on n'a pas. Pas de Supernova dans les lots.
- À l'unité (fiche d'une carte manquante, « Toutes les cartes », case vide du tableau périodique) : 25, 50, 100, 200, 400, 800,
  1 600, 3 200, 10 000, 27 000, et 100 000 pour une Supernova.
- Simulation sur 4 ans, sans rien acheter d'autre que des emplacements. Joueur presque quotidien : salle 1 le 3e jour, 2 à
  16 jours, 3 à 6 semaines, 4 à 3 mois, 5 à 8 mois, 6 à 21 mois ; 84 par jour à 1 mois, 231 à 1 an ; 61 000 poussières la
  première année (188 000 avec les premiers réglages). Joueur régulier : 6e salle à 26 mois.
- Ouverture d'un gros lot : pochette à la couleur de la catégorie, les cartes jaillissent, forment une mosaïque, se retournent
  du bord vers le centre (les communes d'abord), les doubles partent en poussière, puis les 5 plus belles une à une avec
  l'animation habituelle, et enfin tout le lot. Toutes les faces sont UNE image préparée au chargement (fluidité).
- Tout se paie seulement avec la poussière gagnée en jouant : aucun argent réel.

## Huit retouches du 23/12 (1h39, demandes de Maxime) : version 1.0.94

- **Mes cartes** tient sur un écran, sans glisser : total, pochettes, « Acheter des cartes » et « Toutes les cartes » côte à côte,
  6 catégories qui prennent la hauteur restante, pub fixe en bas (comme dans le musée). La phrase sur Wikipédia est passée dans
  « Les probabilités ».
- **Supernova** : 0,02 % par carte (1 pochette sur 1 000), 20 poussières par jour au musée.
- **Bas du musée** : gains et durée centrés sur une ligne, réserve dessous, bouton « Récolter » sur toute la largeur.
- **Ce jour-là** : la date n'est plus écrite en grand au-dessus ; elle est en jaune dans la question (`dateDansQuestion`).
- **Questions propres à chaque personne** : un nombre tiré au hasard (`graine`, gardé dans `jeux_resultats`) donne son ordre ;
  `prochaineQuestion` prend parmi les questions les moins vues. On n'avance que quand on joue : une fois par semaine = 7 fois plus
  long. « Ce jour-là » n'est donc plus l'anniversaire du jour, mais une date de l'histoire des sciences (732 questions).
  Le Juste Chiffre a 200 questions. Mots en vrac fonctionnait déjà ainsi. Le partage du score contient la question.
- **Cartes** : plus de texte « A travaillé ici : … », « Espèce proche : … » sur la carte ; il reste en bas de la fiche et sous
  la photo en grand (la photo n'est pas celle du sujet, il faut le dire quelque part).
- **Écran de chargement** (`chargement_cartes.dart`) : logo NovaSTEM, 5 cartes en orbite qui s'allument quand elles sont prêtes.
  Affiché 1,2 s au moins, pour ne pas clignoter.
- **En bref** et « À savoir » : titre au centre, première phrase en grand, paragraphes courts justifiés (`CadreEnBref`). Remplacé le 23/12 au soir, voir « En bref : l'essentiel en grand » à la fin.

## Jouer sur une page, « Mots en vrac » supprimé, pubs réparées (23/12, 2h40, demandes de Maxime) : version 1.0.95

- **« Mots en vrac » n'existe plus** (écran, règles, essais, 30 textes). La liste des mots appris reste : « Mes mots (n) », en haut à
  droite de Jouer (`ouvrirTousLesMots`, `vocabulaire.dart`). La pochette bonus demande donc les **2** jeux. Les jours de série gagnés
  avec ce jeu comptent toujours (`actionsActives` garde `vocabulaire`).
- **Jouer tient sur une page** (`ecran_jouer.dart`) : la carte de la collection prend la hauteur qui reste ; version serrée (`serre`)
  sous 620 px de haut ; on ne peut glisser que téléphone couché (moins de 430 px). Essai « Onglet Jouer » dans `ecran_musee_test`.
- **Pub** : `BandeauPub(jeux: true, place: true)`, fixe en bas. Sa hauteur est gardée dès le départ, l'annonce peut donc arriver à tout
  moment sans faire bouger l'écran. Le bandeau entre deux blocs (`BlocPubJeux`, `jeuxBande`) est supprimé.
- **« Erreur d'affichage » à la place d'une pub** : AdMob renouvelle seul l'annonce d'un bandeau (30 à 60 s) et rappelle `onAdLoaded` ou
  `onAdFailedToLoad`. L'annonce déjà affichée repartait dans la réserve, puis servait à un 2e endroit (« This AdWidget is already in
  the Widget tree »), ou était détruite à l'écran. Désormais, seule la première réponse compte (`repondu`, `pubs_mobile.dart`) ; un
  renouvellement met juste la taille à jour. `test/pubs_test.dart` le reproduit (à lancer avec les 3 `--dart-define` écrits en tête).

## Sons des pochettes et alerte « pochettes prêtes » (23/12, 11h42, demandes de Maxime)

- **Sons** (choix de Maxime du 23/12, 12h18 à 12h39, après une vingtaine d'essais) : fabriqués par `app/sons/fabriquer_sons.py`
  avec de vrais instruments enregistrés (FluidR3, licence MIT, gratuit), rangés dans `app/assets/sons/` (moins de 1 Mo). Tout en ré majeur.
  - **Ouverture de la pochette** : « Souffle et chœur » (n° 9). 11 morceaux `cran_N` suivent le doigt le long de la coupure, puis
    `ouvre`. Refusés : musique d'arrivée, déchirure imitée par ordinateur (pas réaliste), bruitages (glace, zip, laser…) sans rapport
    avec la révélation. L'ouverture doit être **en accord avec la révélation**.
  - **Révélation** : seulement de la musique, **aucun bruit de carte** (ni retournement, ni frottement, ni rangement). Une **montée**
    de violons dès Rare, puis une note de harpe de plus à chaque rareté, violons dès la 6e, cors dès la 8e, trois accords et chœur
    doux pour la Supernova. Deux notes de harpe pour la poussière d'un double. Volume discret, qui monte avec la rareté.
- `montee_N` dure exactement comme l'animation (`Montee._durees`) : si l'un change, refaire l'autre.
- Lecture : `sons.dart` (paquet gratuit `audioplayers`, mode « lowLatency », volume des médias, n'arrête pas la musique en cours).
  Haut-parleur à côté de la croix, choix gardé (`sons_cartes`). `Sons.temoin` sert aux essais et aux vidéos.
- **Alerte** : `alerte_pochettes.dart`. Cloche sur la carte « Ta collection » (la phrase entière, puis une cloche jaune une fois
  allumée ; cloche seule sur un petit téléphone) et interrupteur « Pochettes prêtes » en haut de Réglages → Notifications, séparé de
  « Nouvelles avancées ». Éteinte au départ. Une seule notification locale, quand les 3 pochettes sont arrivées ; entre 22 h et 8 h,
  elle attend 8 h. La toucher ouvre Jouer. Absente du site (pas de notifications).

## « En bref » : l'essentiel en grand (23/12/2026, 16h42)

Maxime choisit la proposition 1 sur 6, à condition que le texte en grand soit **toujours pertinent** et que celui du dessous le
**complète**. Code : `lib/fidelite/cartes/en_bref.dart` (sans IA, gratuit, calculé sur le téléphone), essais : `test/en_bref_test.dart`.
- **En grand** : la définition de l'article, sans parenthèses, dates de vie, autres noms ni classement (déjà dans le tableau), puis LA
  phrase la plus marquante (découverte, record, première fois, prix, ce à quoi on reconnaît l'espèce, usage). 260 lettres au plus,
  sauf si la définition seule est plus longue.
- **Dessous** : toutes les autres phrases, dans l'ordre, jamais répétées. Plus de 4 lignes : « Lire la suite » / « Voir moins ».
- **Garde-fous** : une phrase qui dépend de la précédente (« Ce symbole… », « Cependant… ») ou dont le « il/elle » peut désigner
  quelqu'un d'autre (« Sa fille… Elle… ») n'est jamais montée en grand ; dans le doute, la phrase d'origine reste entière. Page
  « X peut désigner » : pas de cadre.
- Les mots repères existent en 10 langues ; ailleurs, on garde la définition et la phrase suivante.
- Limite : dans la session, on ne peut pas lire les articles en masse. Les essais imitent de vrais débuts d'articles.

## Images des cartes : le sujet, ou rien (23/12/2026, 17h59, règle absolue de Maxime)

« L'image de la carte doit être la photo du sujet de la carte : un savant sa photo, un animal son dessin ou sa photo, un astéroïde son
dessin. Je préfère pas d'image plutôt qu'un truc qui ressemble. » → plus **aucune** image liée (champs `im2`, `cr2`, `li` : université,
ville, observatoire, parrain, auteur, espèce voisine), dans tous les robots. Avant : 265 000 cartes en avaient une.
- Robot « Voir les images des cartes » (`voir-images.yml`, `cartes_voir.py`), gratuit : les machines de GitHub regardent chaque image
  avec deux modèles libres (CLIP : que montre-t-elle ? YuNet : combien de visages ?). Branches `voir-images/…` : « essai » = petite
  partie, « publier » = remplace les cartes et garde les anciennes (`cartes-avant-verification-images.tar` dans la Release).
- **Savants** : il faut une preuve que c'est la personne (image choisie sur sa fiche Wikidata, « montre : … » sur Commons, prénom et nom
  dans le nom du fichier) ET une image où l'on voit une seule personne. Photo de groupe, bâtiment, tombe, nom de quelqu'un d'autre, photo
  de quelqu'un mort avant 1839 : refusé, l'appli dessine les initiales. Il cherche aussi des portraits pour ceux qui n'en ont pas.
- **Ciel** : ni carte de constellation, ni orbite, ni observatoire ; à la place, vraie photo du ciel à l'endroit de l'astre, sinon dessin.
- Même image sur plusieurs cartes : gardée seulement par celle dont elle porte le nom.
- `cartes_voir.py publier` décide sans tout regarder à nouveau : les passages sont repris (`.github/cartes/voir_runs.txt`).
- Premier passage (23/12 au soir), bilan : savants 52 335 avec portrait sur 127 243 ; ciel 34 601 sur 146 250 ; découvertes 4 093 sur
  7 860 ; matière 10 768 photos et 21 340 molécules sur 39 002 ; vivant 506 190 sur 679 645. Le reste montre le dessin de l'appli.
- Ce passage se fie aux fiches des photos, pas encore à leur contenu. Environ 8 800 savants attendent que leur photo soit ouverte avant
  d'être montrée : le deuxième passage commence par eux. Wikimedia ne donne qu'environ une photo par seconde : une seule machine, ne pas
  contourner. Pour republier : pousser la branche de travail sur `voir-images/publier` (sans `[skip ci]`).
- Les anciens robots d'images de `main` (`images-cartes.yml`, `verifier-cartes.yml`) remettent des images liées tant que cette branche
  n'est pas fusionnée : ne pas les relancer avant.
- Appli (1.0.99) : une image liée n'est plus jamais montrée, sauf sur les cartes d'éléments choisies par Maxime ; une photo
  retirée par le robot disparaît aussi des cartes déjà gagnées (`poserDonnees`), à l'ouverture de la fiche ou 25 cartes par démarrage.
- 24/12, règle durcie après relecture (homonymes, orchidée « Moore », machine « Church ») : un portrait n'est montré que s'il est choisi sur
  la fiche Wikidata du savant, si la fiche du fichier ne montre que lui, ou si le fichier porte son nom complet **et rien d'autre**
  (`identite_sure`, `nom_seul`). Témoins : 12 781 vues de villes et d'universités regardées, aucune prise pour un portrait.
- Chaque publication repart des images d'avant le robot (`restaurer`) : une photo retirée en attendant d'être regardée peut revenir.
- Bilan du 24/12 au matin : 57 796 savants avec portrait, 610 992 cartes avec image ; il reste environ 233 000 photos Wikimedia et 60 000
  photos GBIF à ouvrir.

## 30 secondes par question et heure sûre (25/12/2026)

- **30 secondes** (`tempsQuestion`, jeux_logique.dart) : le temps part quand la question s'affiche et court toujours, même si on quitte
  l'écran ou l'appli. À la fin, la question compte comme jouée : Juste Chiffre valide le nombre choisi (rien choisi : 0 point,
  `sansReponse`), Ce jour-là montre la bonne réponse (`choix` -1). La pochette bonus reste due. Lecteur d'écran allumé : 2 minutes.
  La barre est dans `chrono.dart`. Le widget de l'écran d'accueil ne montre la question du Juste Chiffre qu'une fois jouée.
- **Heure sûre** (`heure_sure.dart`) : heure d'internet (en-tête `Date` de Supabase, ou du site), puis temps écoulé depuis l'allumage du
  téléphone (`uptime_telephone.dart`, horloge du système que le réglage de l'heure ne change pas). Sans internet, tout avance normalement ;
  après un redémarrage sans internet, l'heure peut retarder, jamais avancer. Tout ce qui fait gagner quelque chose passe par
  `cartes.maintenant`, `jeux.maintenant` et `journal.maintenant` : ne jamais y remettre `DateTime.now`.
- Fuseau horaire : dates gardées en UTC, et une récompense du jour ne se redonne pas en revenant à la veille (`jourNouveau`).
- Les notifications sont converties à l'heure du téléphone (`versTelephone`).
- **Collection** : un seul enregistrement à la fois (`EtatCartes._sauver`), version précédente gardée dans `cartes_collection.json.avant`.
- Tests : `test/heure_et_chrono_test.dart`.

## Corrections de la vérification de la 1.0.99 (25/12/2026)

- **Pochettes** : `EtatCartes.preparerPochette()` tire les cartes et les garde, sans rien compter ; `ouvrirPochette()` compte et range au
  moment où la pochette est déchirée (`onOuvert`). Fermer pendant « Tes cartes arrivent… » ne perd et ne donne donc rien. Un lot n'est
  pas payé si l'écran est quitté avant l'arrivée des cartes (`encoreLa`).
- **Démarrage raté** : écran avec « Réessayer » (`_Probleme`, main.dart). **À venir** sans réseau la première fois : « Pas de connexion ».
- **Gros texte** : `tailleSansCoupure` rétrécit un titre plutôt que de couper un mot ; le texte dessiné sur une carte ne suit plus le
  réglage de taille du téléphone (la fiche dessous, si).
- **Raretés relues** : la rareté vient des lectures Wikipédia, donc des romancières ou des vedettes étaient Légendaires. La liste
  `.github/cartes/legendaires.txt` (51 cartes) les descend à « Rare », et `cartes_rangs.py` fait monter les suivantes pour garder les mêmes
  quantités. Appliqué à chaque publication (cartes_voir.py et cartes_verifier.py). Une carte déjà gagnée garde sa rareté.
- Savants légendaires encore sans photo (Leibniz, Heidegger…) : leur photo ne sera mise que si le robot des images la prouve.
- Tests : `test/corrections_1_0_99_test.dart`.

## Photos des cartes : suite (26/12/2026)

- Règle ajoutée : une photo **nouvelle** d'un savant doit porter son nom, en plus de la fiche Commons (un événement Land Rover de 2013 avait été
  trouvé pour Maurice Wilks, mort en 1963).
- 199 000 des 267 561 photos Wikimedia ouvertes environ ; le reste et GBIF dans le passage 51962551207. Ensuite : `voir-images/bilan`, relire,
  `voir-images/publier`.
- Un commit `[skip ci]` ne lance pas le robot : après avoir poussé la branche, lancer `voir-images.yml` à la main (`dispatches -f ref=voir-images/…`).
- **Fin (28/12/2026)** : 581 604 cartes avec image, 56 710 savants avec portrait. Une photo jamais ouverte par le robot n'est plus montrée (choix de
  Maxime) : 24 515 plantes et animaux de GBIF, serveur en erreur 504. Pour les faire revenir : pousser sur `voir-images/gbif`, ajouter le numéro du
  passage dans `voir_runs.txt`, puis `voir-images/publier` (le robot repart toujours des cartes d'origine, rien n'est perdu).
