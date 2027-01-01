# 03 — L'agent de collecte, les fiches et le suivi qualité

Détails techniques : `agent/README.md`. Ici, l'essentiel pour reprendre.

## Ce que fait un passage de l'agent (`agent/main.py`)

1. **Lecture des flux** RSS (≈ 180 sources fiables, science et tech, françaises et anglaises : `agent/sources.py`),
   en alternant les sources. Bilan des sources réécrit chaque matin : `agent/bilan_sources.md`.
2. **Anti-doublons gratuit** (`doublons.py`) : lien déjà vu (table `seen_urls`), titres quasi identiques, 3 indices
   rares en commun avec un article retenu. **Les doublons sont la priorité n° 1 de Maxime.**
3. **Présélection et tri par Claude** (consigne `consignes_v3.TRI_C`, définition d'une avancée dans
   `classification.md` + `prompt.py`) : regroupement par sujet, nombre de sources qui en parlent, décision
   Sciences / Technologies / les deux / « none », thème, importance. Réflexion activée en effort « low » pour le tri.
4. **Rédaction en deux temps** (`redaction_blocs.py`, consignes `CONSIGNE` et `CONSIGNE_RELECTURE`) : réécriture puis
   relecture, par le **traitement par lot** d'Anthropic (−50 %). Résumé « à blocs » : chapô, « En chiffres »,
   2 à 4 questions-réponses propres au sujet (« Par rapport à quoi ? », « Comment le sait-on ? »…), 1 à 3 vraies
   limites. Filtres du programme (`fiche_blocs.py`) : unités, notes d'équipe, limites passe-partout, répétitions,
   nombres absents des sources (alerte au relecteur).
5. **Titres** relus (`titres.py`, relecture ciblée), **traductions** (`traduction.py`), **image libre** si la source
   la permet (communiqués, NASA, ESO, PLOS… ; jamais d'image générée, jamais de photo d'agence), **vidéo
   officielle** à l'appui si l'article en contient une (`videos.py`).
6. **À venir** (`a_venir.py`, `a_venir_blocs.py`, `calendrier_a_venir.json`) : cartes d'événements (lancements,
   éclipses, salons, santé, nature), 8 résumés au plus par passage, mises à jour de dates et « C'est arrivé ». **Depuis le 01/01/2027, pour le plus grand nombre** : note `public`
   1 à 3 et accroche, 10 fusées au plus (`FUSEES_MAX`), `public` 3 ou ★★★★ passent quand c'est plein. Une date prouvée par la chaîne n'est plus écrasée par le calendrier
   (sauf `_date_du`). Test gratuit : `agent/test_a_venir_public.py`.
7. **Notifications** Firebase par famille et niveau d'importance (`notifications.py`).
8. Copie des textes sources et des statistiques de lecture dans le repo privé `novastem-suivi`
   (`passages/<date>-<heure>-<run>/`).
9. Résumé en fin de journal : fiches, ignorées, doublons, erreurs, coût, budget du mois.

**Interrupteur unique de dépense** : `agent/economie.py`. Modèle par défaut **Claude Haiku 5.5** ; Sonnet seulement
pour quelques contrôles (doublons d'À venir, choix de la vidéo de la semaine). Budget : `BUDGET_MOIS = 2.30` $,
`PLAFOND_SECURITE = 3.50` $ dans `main.py`. Les fichiers `consignes_v2/v3/v4.py` sont tous utilisés malgré leur nom.

## Barème d'importance (étoiles)

1 = mineur ou très spécialisé ; 2 = incrémental ou limité ; 3 = solide et notable ; 4 = avancée majeure (première
mondiale, impact sur beaucoup de personnes) ; 5 = rupture exceptionnelle. Critères : nouveauté réelle, ampleur,
solidité des preuves (essai humain > animal > simulation). Exigeant : la plupart à 2 ou 3. Se méfier des communiqués.
Familles et couleurs de l'app : `app/lib/reglages.dart`.

## Décisions de Maxime sur le contenu (ne pas reproposer)

- 18/10 : une avancée = augmentation des connaissances fondamentales ou nouveaux outils, procédés ou systèmes qui
  transforment nos capacités d'action. En cas de doute, écarter.
- Images : pas d'illustration générée ; photo seulement sous licence libre, avec crédit exact.
- 26/11 : « première » et « record » au sens **mondial** (une première nationale n'est pas une avancée).
- 26/11 : images des communiqués acceptées si elles montrent vraiment le sujet.
- 26/11 : 8 résumés À venir par passage au plus (budget).
- 27/11 : la diversité des domaines prime (plafond par famille). **Assoupli le 01/01/2027** : le plafond ne ferme plus la porte qu'aux sujets spécialisés.
- **01/01/2027 : des actualités pour le plus grand nombre, avec le même sérieux.** Une vraie avancée doit aussi concerner les gens, les émerveiller, changer le monde ou
  être dans les conversations ; 4 fiches par jour au plus, dont une spécialisée ; titres qui disent d'abord ce qui étonne ou ce que ça change. Acceptés en plus : grande
  décision officielle déjà prise, record du climat, évaluation publiée d'un outil très utilisé, médicament en net progrès contre une maladie très répandue. Étoiles inchangées.
  Règles : `TRI_C` (2 et 2 bis), `qualite/CHAINE.md`, « LE TITRE » dans `redaction_blocs.py`. Étude : https://claude.ai/artifact/JtD1Pxird2JiyG5y1SoSyJ
- 02/12 : fusion des doublons publiés autorisée en autonomie (`qualite/fusions.json`) ; 1 à 3 vraies limites par fiche ;
  cartes À venir à source trop pauvre : pas de résumé.
- 06/12 : **priorité n° 1 du suivi qualité = vérifier chaque fiche sur ses sources et corriger** tout ce qui est faux
  ou flou (corrections de texte autorisées en autonomie, sans plafond).
- 08/11 : on garde l'ancienne consigne de rédaction (essai v4 non retenu) ; seule la relecture ciblée des titres reste.

## Le suivi qualité (`qualite/`)

- Protocole complet : `qualite/PROTOCOLE.md` (à appliquer à la lettre).
- Après chaque passage : récupérer le run, lire les fiches (API Supabase publique), **vérifier chaque fiche et carte
  sur ses sources** (texte privé, sinon recherche web + lecture, recoupement pour les affirmations fortes), écrire les
  corrections dans `qualite/corrections_texte.json` (`table`, `avant` = texte exact, `apres`, `raison`, `fait`: false ; `id` facultatif depuis le 16/12 pour ne corriger qu'une fiche ; depuis le 17/12, `id` + `champs` répare la date, le statut, les infos pratiques ou les sources d'une carte À venir ; depuis le 25/12, `remettre` : "<id>" remet une carte À venir retirée à tort, reprise dans la dernière sauvegarde qui la contient),
  pousser **sans** `[skip ci]` → le workflow gratuit `corriger-cartes` les applique et met `fait`: true.
- Noter chaque fiche sur 10 (Exactitude 3, Clarté 2, Questions 1,5, Chiffres 1, Limites 1, Économie 1, Titre 0,5) dans
  `qualite/notes.jsonl` ; journal par passage dans `qualite/journal.md` ; corrections du programme dans
  `qualite/corrections.md` ; idées et corrections majeures dans `qualite/propositions.md`.
- Au plus **2 corrections mineures du programme** par passage en autonomie (branche `verif/`) ; tout ce qui coûte plus,
  change le format, touche `app/` ou allonge les consignes de plus de ~10 lignes = **proposition** à Maxime.
- Principe d'équilibre de Maxime : ni prompt trop long, ni barrières trop exigeantes ; une règle mécanique se corrige
  dans le programme, pas dans la consigne ; croissance nette des consignes ≤ 0 sur une semaine.
- Défauts récurrents connus (déc. 2026) : sujets anciens repris comme actualités, titres plus affirmatifs que la
  source, limites passe-partout ou absentes, détails non sourcés, peu d'images (souvent 0 sur 4).
- Moyenne glissante des fiches (6 passages) au 14/12 : **7,52 / 10**.
