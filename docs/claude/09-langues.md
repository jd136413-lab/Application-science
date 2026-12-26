# 09 — Les 20 langues (26/12/2026, demande de Maxime)

« Un énorme effort pour que l'appli soit réellement utilisable dans toutes les langues » : traduction des fiches la plus rapide
possible, tout le reste aussi bien présenté qu'en français, cartes à collectionner comprises.

## Les textes de l'appli
- `app/traductions/*.txt` (une phrase française après `@`, puis une ligne par langue) → `python3 traductions/generer.py` →
  `lib/textes_traduits.dart`. Ne jamais modifier le fichier généré. Pluriels : formes séparées par ` || ` (2 ; 3 en pl, ru, uk ; 4 en ar).
- Unités du Juste Chiffre : `app/traductions/jeux_unites.csv`. Noms des pays des savants : `lib/fidelite/cartes/pays_savants.dart`.
- Nombres, durées, signes : `lib/nombres.dart` (`nombreEcrit`, `dureeEcrite`, `avecSigne`, `nombreTape`) ; dates : `lib/dates.dart`.
  Chiffres 0-9 dans toutes les langues.
- Écritures par langue : `police()` dans `lib/widgets.dart` (Onest ru/uk, Vazirmatn ar/ur, Mukta hi, Hind Siliguri bn, Be Vietnam Pro vi).
- `surUneLigne(Text)` : un titre d'une ligne rétrécit au lieu d'être coupé. Droite à gauche (ar, ur) : `PositionedDirectional`,
  `AlignmentDirectional`, `EdgeInsetsDirectional`, jamais `left` / `right` pour un bouton.
- Widgets du téléphone : `app/android_extra/res/values-<langue>/nw_textes.xml` (indonésien = `values-in`).
- **Registre** : on tutoie, sauf pt-BR você, hi आप, bn আপনি, ur آپ, ja です・ます, ko 해요, id Anda, vi bạn.
- **Mots choisis pour « avancée »** : advance, avance, avanço, Neuigkeit, novità/scoperta, nieuws, odkrycie, открытие, відкриття,
  gelişme/keşif, إنجاز, खोज, আবিষ্কার, دریافت, 进展, ニュース, 소식, penemuan, tin.

## Les fiches et les questions des jeux
- L'agent (ou la chaîne) écrit le français et l'anglais. Le **robot des langues** (`.github/workflows/langues.yml`,
  `agent/langues/traduire.py`) traduit le reste à l'avance avec un modèle libre, **Gemma 4 26B-A4B** (Apache 2.0), sur les machines
  gratuites de GitHub : aucune clé, aucun coût. Il part après chaque passage de la chaîne et à 9 h 10 et 19 h 10 (Paris, hiver).
- Résultat : branche **`traductions`**, un fichier par langue. L'appli le télécharge au démarrage (`lib/traductions_pretes.dart`).
  Ordre dans l'appli : fichier préparé → traduction du téléphone (ML Kit, depuis l'anglais) → anglais en attendant.
- Contrôles du robot : écriture, longueur, nombres et dates, répétitions. Une traduction douteuse est refaite, puis laissée au téléphone.
- **Relecture automatique** (`langues-verifier.yml`, `agent/langues/verifier.py`) après chaque traduction : un petit modèle libre
  (bge-m3) compare le sens de chaque traduction à celui de son texte et des textes voisins. Celle qui n'est pas à sa place est
  retirée avec toute sa question ou toute sa fiche, puis refaite. Raison : le 26/12, avec l'ancienne consigne (une simple liste),
  2 % des textes avaient reçu la traduction du voisin. Depuis, les réponses sont numérotées.
- Questions des deux jeux : `app/assets/jeux/langues/<langue>.json`, dans l'appli (sans réseau). Pour de nouvelles questions : lancer le
  robot à la main en mode `jeux`, relire, puis `python3 agent/langues/vers_appli.py <copie de la branche traductions-jeux>`.
- **Corrections à la main** : `agent/langues/corrections.json` (`texte français ou anglais → langue → traduction`), appliquées par
  `vers_appli.py` par-dessus le robot. Le robot se trompe surtout sur les mots rares seuls (animaux, pièces de bateau, maladies, noms de
  personnes) : le 26/12, les réponses courtes ont été comparées aux noms de Wikidata, 819 corrections sur 402 textes.
- Modèles essayés le 25/12 et refusés : TranslateGemma 4B (hindi, ourdou, turc mauvais) et 12B (lent, erreurs de sens), MADLAD-400 3B
  (invente), Gemma 4 12B (bon, mais moins bien et plus lent que le 26B).

## Vérifier
- `flutter test test/langues_ecrans_test.dart` ouvre 36 écrans dans les 20 langues. Avec `CAPTURES`, `POLICES`, `DONNEES`, `LANGUES`,
  `ECRANS`, il en fait des images (mode d'emploi en tête du fichier).
