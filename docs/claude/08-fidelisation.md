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
  Pas de nouvel onglet en bas : la barre reste Actualités · Favoris · Vocabulaire · Réglages.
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
