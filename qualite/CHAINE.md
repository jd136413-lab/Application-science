# Chaîne « Sonnet + Opus » : écrire les fiches sur l'abonnement, sans API payante

Décidée par Maxime le 23/12. **Période d'essai : on ne publie RIEN** (`ecrire=non`) tant que Maxime n'a pas dit oui.
**24/12 (Maxime)** : la chaîne doit faire **exactement tout ce que fait l'agent** (photos, vidéos, onglet « À venir »…), avec
une 2e source pour les affirmations fortes et la phrase « équipe, revue, date ». Dernier test comparatif le 25/12 au soir ;
ensuite il décide de remplacer l'agent ou non.
Aucun appel à l'API Anthropic, ne jamais lancer `agent.yml`. Repos : `jd136413-lab/Application-science` (public) et
`jd136413-lab/novastem-suivi` (privé ; ne jamais recopier ses textes dans le public).

## Le workflow « Chaîne Claude » (gratuit)

Lancer : `gh api -X POST repos/jd136413-lab/Application-science/actions/workflows/chaine.yml/dispatches -f ref=main -f "inputs[mode]=collecte" -f "inputs[jeton]=<repère>"`
Attendre : retrouver le lancement par son titre (`.../workflows/chaine.yml/runs?per_page=5`, champ `display_title`), puis
relire son état toutes les 45 s jusqu'à `completed`. Résultats : `git fetch origin chaine-donnees` dans le repo privé, puis
`git show FETCH_HEAD:<fichier>`.

## Le relais (`agent/relais.py`)

Après la rédaction, ce sont les **programmes de l'agent eux-mêmes** qui tournent (titres, vidéos, images, traductions, « À
venir », lancements, doublons, notifications, bilan des sources), avec leurs consignes et leurs garde-fous. Quand l'un d'eux
veut interroger Claude, sa question est déposée dans `relais/questions.json` (branche `chaine-donnees`) :
`consignes` (texte et schéma de réponse, une seule fois) et `questions` (`cle`, `consigne`, `contenu`, parfois `images` à
regarder avec Read, ou `recherche_web` : chercher avec WebSearch).
La session répond dans `chaine/reponses.json`, à côté du fichier de travail : `{"<cle>": <réponse au format du schéma>}`. Garder
les réponses déjà données, ajouter les nouvelles, pousser, relancer le même mode. Recommencer jusqu'à « 0 question »
(3 à 5 tours : une réponse peut entraîner une autre question). Appliquer chaque consigne à la lettre : dans le doute, pas de
vidéo, pas d'image, pas de carte. **Ne jamais répondre au hasard pour finir plus vite.**

Rien n'est écrit pendant ces tours : `resultats/ecritures.json` liste ce qui serait écrit, `resultats/ajouts.json` montre les
fiches et cartes finales (image, vidéo, traduction comprises), `resultats/rapport.txt` donne le journal.

## Déroulé d'un passage (la session principale est en Opus)

0. Effacer `chaine/reponses.json` du passage précédent (`{}`).
1. **Collecte** (`mode=collecte`, environ 5 min). Si `meta.json` (champ `heure`) date de moins de 3 h, réutiliser cette
   collecte : une nouvelle ne rendrait presque rien, car les articles déjà vus sont retirés.
   Pendant l'essai comparatif, ajouter `inputs[avant]=<jour>T08:00:00+01:00` à la collecte (toujours en refaire une) ET à `publier` : la base est lue
   comme avant les deux passages de l'agent du jour, pour partir de la même situation que lui (rien ne peut alors être écrit).
   `publier` dépose alors aussi `resultats/agent.json` : les fiches et cartes de l'agent du jour, telles que corrigées.
2. **Choix et dossiers : par un sous-agent Sonnet** (outil Agent, `model: "sonnet"`). Lui donner les points de la section
   « Consignes du sous-agent » ci-dessous.
3. **Écriture (toi, Opus)** : lire `choix.json` et SEULEMENT les textes cités (`textes/<n>.txt`). Lire les consignes de
   rédaction dans `agent/redaction_blocs.py` (`CONSIGNE`) et les clés/profils de `agent/fiche_blocs.py`. Une seule
   exception à la règle 9 : la phrase « équipe, revue, date » ci-dessous. Une fiche = les champs de `redaction_blocs.schema(fil)` : `releve` (chaque fait avec
   une citation COPIÉE mot pour mot d'un des textes, sinon le programme retire le bloc), `absents`, `title`, `chapo`,
   `en_chiffres`, `blocs`, `limites`, `mots`, `type_etude`. Un sujet qui est à la fois une avancée scientifique et une
   technologie concrète peut donner deux fiches (une par fil), comme l'agent.
   - **Équipe, revue, date (Maxime, 24/12)** : finir le chapô par UNE phrase courte, par exemple « Étude de l'université de
     Kyoto (Japon), parue le 17 décembre dans Nature. » Écrire « pas encore relue par d'autres chercheurs » pour une
     prépublication (arXiv, bioRxiv, medRxiv…), et pour une annonce d'entreprise « annoncé par <entreprise> le <date>, sans
     étude publiée ». Si la revue ou la date est introuvable, le dire simplement ou ne donner que ce qui est sûr : jamais deviner.
     Le reste de la fiche parle de la science, pas de l'article.
   - Le **titre** ne promet jamais plus que la source (« serait », « pourrait » si c'est une hypothèse) et passe le test du passant.
4. Écrire `chaine/travail.json` sur TA branche du repo privé, commit, push :
   ```json
   {"fiches": [{"n": "012", "complements": ["L1"], "fil": "science", "theme": "...", "importance": 3, "releve": [], "...": "...",
                "verification": [{"affirmation": "...", "source2": "https://...", "verdict": "confirmé"}]}],
    "doublons": [{"n": "030", "cible": "titre exact d'une fiche de publies.txt"}],
    "cartes": [{"n": "044", "famille": "space"}],
    "attente": ["051"]}
   ```
   `cartes` : les articles qui annoncent un événement daté, sa date nouvelle ou son report (le relais posera la question de la
   carte). `attente` : sujets forts dont aucun texte complet n'est lisible ; ils reviennent 3 jours de suite.
   Si `n` est une page lue à la demande (`L1`…), ajouter `"source_nom"` (« Université Waseda ») et `"source_date"`
   (`AAAA-MM-JJ`).
5. **Contrôle** (`mode=controle`, `inputs[branche]=<ta branche>`, `inputs[fichier]=chaine/travail.json`). Lire
   `resultats/controle.json` et `resultats/rapport.txt`.
6. **Relecture** : corriger chaque alerte et vérifier chaque chiffre, nom et affirmation contre les textes (grille de
   `qualite/PROTOCOLE.md`).
   **2e source (Maxime, 24/12)** : pour chaque fiche, relever les affirmations fortes (chiffres clés, « première », record,
   essai chez l'humain, date de l'étude, noms, et tout ce que dit le titre) et les recouper avec une **seconde source
   indépendante** : WebSearch, puis WebFetch sur une adresse trouvée (étude, communiqué, autre média ; deux reprises du même
   communiqué comptent pour une seule source). Noter chaque recoupement dans `verification`, avec le verdict : `confirmé`,
   `corrigé` (la fiche suit la source la plus proche de l'étude), `non confirmé` (la fiche écrit « selon <équipe ou
   entreprise> », ou retire l'affirmation et ses étoiles en trop). Une étude de plus de 2 mois : écrire sa date ou changer de sujet.
   Refaire un contrôle, puis ajouter à chaque fiche `"en"`, la traduction anglaise de `a_traduire` : mêmes champs
   (`title`, `avant`, `decouverte`, `apres`, `blocs` avec EXACTEMENT le même nombre d'éléments, `mots`).
7. **Tout le reste du travail de l'agent** : pousser, puis `mode=publier` avec `inputs[ecrire]=non`, répondre aux questions
   (voir « Le relais ») et relancer jusqu'à zéro. Si une réponse change un titre, corriger aussi `title` et `en.title` dans
   `travail.json`. Vérifier à la fin : aucune erreur dans le rapport, `traduction_acceptee` vrai, et regarder chaque image choisie.
   Après l'accord écrit de Maxime seulement (à noter ici avec sa date), relancer une dernière fois avec `inputs[ecrire]=oui` :
   le programme refuse d'écrire s'il reste une question.
8. Pendant l'essai : écrire les fiches françaises, lisibles, dans `/mnt/project-files/essai-chaine/AAAA-MM-JJ.md` (titre, ★, texte,
   sources, image, vidéo, recoupements, alertes restantes ; puis les cartes « À venir » ajoutées ou changées) pour que Maxime
   puisse les comparer à celles de l'agent.
9. **Une fois par semaine**, à la fin du passage du soir (même relais, mêmes `branche` et `fichier`) :
   - **dimanche** : `mode=semaine` (grands sujets ratés). Répondre, relancer, noter les sujets ratés dans le journal ;
   - **samedi** : `mode=video` (choix de l'avancée et texte de la vidéo). Répondre, relancer, puis lire `resultats/video.json`.
     Après la bascule seulement : lancer `video.yml` avec `inputs[avancee]`, `inputs[texte]` (le JSON du champ `texte`) et
     `inputs[enregistrer]=true` ; avec `texte`, cette vidéo n'appelle plus l'API payante.
   **À chaque passage, après la bascule** : `mode=lecteurs` (propositions des lecteurs), avec `inputs[ecrire]=oui` à la fin.
10. Ajouter une ligne à `chaine/journal.md` sur ta branche privée (date, nombre de fiches, alertes restantes).

## Consignes du sous-agent Sonnet

- `git fetch origin chaine-donnees` dans le repo privé ; lire `titres.tsv` (n, fil, source, état, titre), `publies.txt`,
  `a_venir.txt`, `equilibre.txt`. Critère de choix : `TRI_C` dans `agent/consignes_v3.py`.
- Suivre `equilibre.txt` comme l'agent : environ 4 fiches sur 10 en Technologies ; pas de sujet d'une famille au plafond, sauf
  ★★★ ou plus ; priorité à l'article qui raconte qu'un événement attendu a eu lieu.
- Choisir **4 sujets au plus**, sans doublon avec `publies.txt` ni entre eux, et vérifier que l'étude ou l'annonce date de
  moins de 10 jours.
- État « bloqué » ou « extrait » : prendre un autre article lisible du même sujet, sinon trouver le communiqué officiel avec
  WebSearch et le faire lire en entier (`mode=lire`, `inputs[urls]`), ce qui crée `textes/L1.txt`, etc. Ne jamais se
  contenter d'un extrait ou d'un résumé de page : pas de texte complet, pas de sujet (le mettre dans `attente` s'il est fort).
- Pour chaque sujet, joindre dans `complements` une **seconde source indépendante** lisible quand elle existe, et noter dans
  `vigilance` : la revue, la date exacte de l'étude, l'équipe, si elle est relue ou non, et les affirmations à recouper.
- `cartes` : jusqu'à 6 articles qui annoncent un événement daté, une nouvelle date ou un report (tous les domaines).
- Rendre seulement un JSON court (aucun texte recopié) : `{"sujets": [{"n": "012", "complements": ["045", "L1"],
  "fil": "science", "theme": "...", "importance": 3, "vigilance": "..."}], "doublons": [{"n": "...", "cible": "..."}],
  "cartes": [{"n": "...", "famille": "space", "raison": "événement daté, report ou annulation"}], "attente": ["..."]}` (c'est le `choix.json` de l'étape 3).

## Ce que fait l'agent et qui le fait ici

| Travail de l'agent | Dans la chaîne |
|---|---|
| Lire 260 flux, écarter ce qui est déjà publié ou supprimé par l'administrateur | `collecte` |
| Trier, regrouper, équilibrer les familles, chercher une version lisible, liste d'attente | sous-agent Sonnet |
| Écrire et relire les fiches ; 2e source et phrase « équipe, revue, date » (en plus de l'agent) | Opus |
| Contrôles du programme (citations, unités, répétitions, vieux sujets), crédits d'image | `controle` et `publier` |
| Test du passant sur les titres, vidéo de l'article, vidéos de 36 chaînes officielles, image du communiqué, de la vidéo ou photo libre vérifiée | `publier` + relais |
| Traduction anglaise des fiches et des cartes, rattrapage des anciennes | Opus + relais |
| « À venir » : calendrier, lancements (nouvelles dates, « lancé » ou « échec »), cartes, reports, infos pratiques, résumés, doublons, « C'est arrivé » | `publier` + relais |
| Source ajoutée à une fiche déjà publiée, notifications, bilan des sources, copie privée pour le suivi | `publier` |
| Contrôle du dimanche, vidéo du samedi, propositions des lecteurs | modes `semaine`, `video`, `lecteurs` |

## À la bascule (seulement après le oui de Maxime)

1. Noter ici sa date et ses mots ; deux passages par jour ; `ecrire=oui` sans `avant`.
2. Maxime arrête « Agent Novum » sur cron-job.org ; la tâche « Suivi qualité » est arrêtée ou réduite à un contrôle.
3. Vérifier ce qui lance `soumissions.yml` (payant) et le remplacer par `mode=lecteurs`.
4. Garder `agent.yml` prêt à repartir pendant 2 semaines.
5. Recopier une fois par jour `resultats/bilan_sources.md` dans `agent/bilan_sources.md`.
