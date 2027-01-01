# Chaîne « Sonnet + Opus » : écrire les fiches sur l'abonnement, sans API payante

**EN SERVICE. Accord de Maxime le 25/12/2026 à 22h57** (il a choisi « Remplacer l'agent », après le dernier test comparatif) : la chaîne
**publie vraiment** (`ecrire=oui` à la dernière étape), matin et soir. L'agent payant est en pause, le suivi qualité est arrêté.
Décidée par Maxime le 23/12.
**24/12 (Maxime)** : la chaîne doit faire **exactement tout ce que fait l'agent** (photos, vidéos, onglet « À venir »…), avec
une 2e source pour les affirmations fortes et la phrase « équipe, revue, date ».
**01/01/2027 (Maxime, « L'adopter tout de suite »)** : **des actualités pour le plus grand nombre, avec le même sérieux.** Il trouvait les fiches
« trop niche, trop précises, pas assez importantes ». Une vraie avancée doit aussi parler à beaucoup de gens : voir « Choisir pour le plus grand nombre ».
Étude : https://claude.ai/artifact/JtD1Pxird2JiyG5y1SoSyJ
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

**Dates d'« À venir » (Maxime, 28/12 : « vérifier absolument les dates », plus de « Reporté » à tort).** À chaque passage, jusqu'à 6 cartes
reviennent avec la question « Tu vérifies la DATE » (`recherche_web`) : les plus proches d'abord, puis celles pas vérifiées depuis 3 semaines (les
événements passés sont maintenant traités par l'onglet « Passé », ci-dessous). Un article qui annonce un report pose la même question. Toujours chercher ET ouvrir les pages, donner 2 sites
différents : sans eux, le programme refuse le changement et la carte ne bouge pas. Dans le doute, `inconnu`. Un décalage de fuseau horaire ou
d'heure n'est jamais un report.

**Onglet « Passé » (Maxime, 28/12 : « à chaque fin d'événement », « toutes les infos », « peu d'abonnement », « grande qualité »).** À la première
publication qui suit la fin d'un événement (jusqu'à 4 par passage, le plus récent d'abord ; souvent 0 ou 1), la question « Tu écris l'onglet « Passé » »
arrive. Une seule recherche par événement, puis une relecture courte :
1. **Un seul sous-agent Sonnet** (outil Agent, `model: "sonnet"`) répond à TOUTES les questions `recherche_web` du passage (« Passé » et dates), pour
   que les pages web ne remplissent pas la session Opus. Lui donner : le chemin de `relais/questions.json`, celui de `chaine/reponses.json` à compléter,
   `qualite/exemples_passe.json` (deux pages approuvées, avec leurs preuves : même niveau de détail attendu) et ce paragraphe. Il cherche ce qui s'est VRAIMENT
   produit dans des pages parues après l'événement, les OUVRE, copie les phrases qui prouvent chaque fait (2 sites au moins), puis choisit parmi les 17 formes
   celles qui montrent le mieux CET événement : pas de modèle par type, 1 à 4 morceaux. Date fausse ou événement repoussé : `change_de_date`. Même
   événement qu'une autre carte : `meme_que`. Rien de sûr : `inconnu` (le programme redemande deux jours plus tard).
2. Il teste avant de rendre : `python3 agent/bilans.py <questions.json> <reponses.json>` (mêmes contrôles que la publication, gratuit) et corrige jusqu'à
   ✔ partout. Il ne rend à la session principale qu'une ligne par événement, avec ses doutes.
3. **Relecture par Opus** : la question « Tu es le relecteur » arrive au tour suivant. Juger la page contre ses preuves, SANS refaire la recherche ; ouvrir une page
   seulement pour un fait important qui paraît douteux. Ne renvoyer que les champs changés (`corrections`), ou `accord` à false si l'essentiel n'est pas prouvé.
Chiffres qui diffèrent d'un site à l'autre : dire de qui ils viennent, ou ne pas les donner (vu le 28/12 : COP31, ventes de GTA 6, prix du jeu indépendant).
Noter dans `chaine/journal.md` le nombre de pages « Passé » écrites et ce qu'a consommé le sous-agent (affiché à la fin de l'outil Agent), pour suivre le coût.
Une page déjà publiée se remplace avec `corrections_texte.json` : `{"table": "upcoming_events", "id": "<id complet>", "bilan": {…même format…}, "raison": "…", "fait": false}`,
ou `"bilan": {"masque": true}` pour cacher un doublon (mêmes contrôles que la chaîne).

Rien n'est écrit pendant ces tours : `resultats/ecritures.json` liste ce qui serait écrit, `resultats/ajouts.json` montre les
fiches et cartes finales (image, vidéo, traduction comprises), `resultats/rapport.txt` donne le journal.

## Choisir pour le plus grand nombre (Maxime, 01/01/2027)

Règle complète : partie 2 bis de `TRI_C`. Elle s'ajoute au filtre « vraie avancée », elle ne le remplace pas ; les étoiles ne changent pas.
- **Une porte évidente** : « concerne », « émerveille », « change le monde » ou « en parle ». Écrire l'**accroche** (ce qu'on dirait à un ami, 15 mots au plus,
  sans mot technique) AVANT la fiche. Pas d'accroche vraie et simple : sujet spécialisé. Ne pas forcer une porte : « pourrait un jour aider les malades » n'en est pas une.
- **Un seul pays ne suffit pas** (Maxime, 01/01/2027, 18h46, à propos de la fiche « la Grèce interdit les comptes aux moins de 15 ans ») : une loi, un service ou un chantier qui ne
  touche qu'un pays, France comprise, est écarté, ou raconté avec un angle mondial PROUVÉ (chercher quels autres pays font pareil, 2 sources). Les découvertes, exploits et
  grandes premières restent acceptés d'où qu'ils viennent, comme les règles de toute l'Union européenne et les fusées très connues (Ariane).
- **Dosage d'une journée** : 4 fiches au plus en tout (2 par passage en général) : une grande actualité quand il y en a une, deux sujets utiles ou étonnants,
  **un spécialisé au plus**. `equilibre.txt` dit combien sont déjà parues aujourd'hui. Une avancée ★★★ ou de public 3 passe même si les 4 sont atteintes.
  Un passage sans bon sujet publie une seule fiche, ou aucune (le dire dans le journal) : jamais de remplissage.
- **Plafond des familles** : il ne ferme la porte qu'aux sujets spécialisés. Pour garder de la variété, 2 fiches de la même famille au plus par jour, sauf ★★★.
- **Grands sujets** : ne pas dépendre de la seule collecte. À chaque passage, 2 recherches WebSearch (« actualité scientifique de la semaine », « biggest science
  news this week ») et les titres des grands médias de `titres.tsv` (BBC, Guardian, Le Monde, Futura, Sciences et Avenir, Live Science). Un grand sujet absent des
  fiches se lit avec `mode=lire` (communiqué ou étude), aux mêmes conditions : étude ou annonce de moins de 10 jours, texte complet, 2e source.
- **Titre** : il reprend l'accroche, donc ce qui étonne ou ce que ça change, pas la méthode (partie « LE TITRE » de `CONSIGNE`). Toujours exact.
- Santé : jamais de conseil médical ; « lié à » quand l'étude ne montre qu'un lien.

## « À venir » pour le plus grand nombre (Maxime, 01/01/2027, 18h01 : « même changement pour les À venir »)

Constat du 01/01 : 23 fusées et satellites sur 56 cartes, 2 de santé, aucun animal ; 55 cartes sur 86 notées ★★★, donc hors de tous les plafonds.
- **Une carte doit donner envie à un non-passionné de noter la date** : elle passe par une des 4 portes et a une accroche vraie et simple (point 1 de `CONSIGNE`
  dans `agent/a_venir.py`). `public` 1 = passionnés seulement : pas de carte. Étoiles : 1 ou 2 en général, 3 si les journaux télévisés en parleront.
- **Passent toujours** : `public` 3 ou ★★★★ et plus. `public` 3 est rare (quelques-uns par mois) ; ne jamais le mettre pour faire entrer une carte.
- **Fusées** : 10 au plus dans l'onglet (`FUSEES_MAX`). Astronautes, Lune, Mars, grand télescope, défense contre les astéroïdes, station privée, Starship, **et les vols d'Ariane** (Maxime, 01/01, 18h46 : très visibles en Europe et dans le monde).
  Plus de premiers vols de petits lanceurs ni de satellites ordinaires.
- **Un seul pays ne suffit pas** : même règle que pour les actualités. Une seule carte quand plusieurs pays font la même chose.
- **À chercher plutôt** : décision sur un médicament ou un vaccin contre une maladie connue, règle qui change la vie (téléphones, IA, voitures), événement du ciel visible à
  l'œil nu ou aux jumelles, animaux et nature (comptages, retour d'une espèce), grande première en énergie ou en transport, grand sommet, jeu vidéo très attendu.
- **Chaque dimanche soir**, 3 recherches WebSearch de grands événements des 3 à 12 prochains mois (une santé ou vie pratique, une ciel ou nature, une technologie). Un événement
  absent de `a_venir.txt`, avec une date trouvée sur 2 sites, se lit avec `mode=lire` puis se met dans `cartes`. 2 par dimanche au plus. Rien de sûr : rien.
- **Jamais de date sur un seul site, jamais de rumeur ni de fuite.** Vérifier aussi l'affirmation du titre : le 01/01, beaucoup de sites disaient que la règle européenne
  du 18/02/2027 imposait des batteries amovibles sur les téléphones, alors qu'ils suivent un autre texte.
- `agent/calendrier_a_venir.json` : 14 grands événements choisis à la main le 01/01, ajoutés du 2 au 5 janvier (`_des`). Ne pas en refaire une carte (le contrôle des
  doublons garde toujours celle du calendrier).

## Déroulé d'un passage (la session principale est en Opus)

0. Effacer `chaine/reponses.json` du passage précédent (`{}`).
1. **Collecte** (`mode=collecte`, environ 5 min). Si `meta.json` (champ `heure`) date de moins de 3 h, réutiliser cette
   collecte : une nouvelle ne rendrait presque rien, car les articles déjà vus sont retirés.
   Pour un essai comparatif seulement (jamais en service normal), ajouter `inputs[avant]=<jour>T08:00:00+01:00` à la collecte (toujours en refaire une) ET à `publier` : la base est lue
   comme avant les deux passages de l'agent du jour, pour partir de la même situation que lui (rien ne peut alors être écrit).
   `publier` dépose alors aussi `resultats/agent.json` : les fiches et cartes de l'agent du jour, telles que corrigées.
2. **Choix et dossiers : par un sous-agent Sonnet** (outil Agent, `model: "sonnet"`). Lui donner les points de la section
   « Consignes du sous-agent » ci-dessous.
   **Puis juge toi-même chaque sujet proposé (filtre « vraie avancée », Maxime, 25/12)**, avec la partie 2 de `TRI_C` : un test ou une
   évaluation de produits, une mise à jour en cours de déploiement, une promesse sans démonstration ne sont PAS des avancées. Dans le
   doute, non. Un sujet écarté n'est pas remplacé à tout prix : 1 ou 2 bonnes fiches valent mieux que 4. Écrire dans chaque fiche
   `avancee` (une phrase : ce que l'on sait ou ce que l'on peut faire de nouveau).
   **Juge ensuite à qui il parle** (section ci-dessus) et écris `public` (1 à 3), `porte` et `accroche`. Relis aussi toi-même `titres.tsv` et les sujets
   que le sous-agent dit avoir écartés : le 01/01, le seul ★★★ du matin avait d'abord été écarté.
   **Étoiles sévères** (partie 3 de `TRI_C`) : 1 est la note normale (2 fiches sur 3), 2 pour les plus fortes, 3 quelques fois par
   SEMAINE ; entre deux notes, la plus basse. À partir de 3, écrire `etoiles_raison`. Ne jamais monter une note pour passer le plafond d'une famille.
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
   - **Un chiffre dit toujours où il a été mesuré** (chez l'animal, dans un appareil de laboratoire, par simulation) : 25/12, « 96 % » venait
     d'un estomac artificiel. Une carte « À venir » reportée dit qu'elle l'a été, et depuis quand.
   - Le **titre** ne promet jamais plus que la source (« serait », « pourrait » si c'est une hypothèse) et passe le test du passant.
4. Écrire `chaine/travail.json` sur TA branche du repo privé, commit, push :
   ```json
   {"fiches": [{"n": "012", "complements": ["L1"], "fil": "science", "theme": "...", "importance": 1, "avancee": "...",
                "public": 2, "porte": "émerveille", "accroche": "...", "releve": [], "...": "...",
                "verification": [{"affirmation": "...", "source2": "https://...", "verdict": "confirmé"}]}],
    "doublons": [{"n": "030", "cible": "titre exact d'une fiche de publies.txt"}],
    "cartes": [{"n": "044", "famille": "space"}],
    "attente": ["051"]}
   ```
   `cartes` : les articles qui annoncent un événement daté **qui intéresse le plus grand nombre** (section ci-dessus), ou la date nouvelle, le
   report ou l'annulation d'une carte déjà dans l'onglet (le relais posera la question de la carte). `attente` : sujets forts dont aucun texte complet n'est lisible ; ils reviennent 3 jours de suite.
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
   Relancer alors **une seule fois** avec `inputs[ecrire]=oui` (accord du 25/12, en haut) et sans `avant` : le programme refuse d'écrire s'il
   reste une question. Vérifier que `rapport.txt` commence par « PUBLICATION » et que les écritures refusées sont à 0. S'il dit autre chose ou
   si le lancement échoue, NE PAS relancer à l'aveugle (les notifications partiraient deux fois) : lire d'abord le rapport, et prévenir Maxime.
   Une erreur découverte après la publication se corrige avec `qualite/corrections_texte.json` (workflow gratuit `corriger-cartes`).
   Le même fichier remet une carte « À venir » retirée à tort (`{"table": "upcoming_events", "remettre": "<id>", "raison": "…", "fait": false}`).
8. Écrire les fiches françaises, lisibles, dans `/mnt/project-files/essai-chaine/AAAA-MM-JJ.md` (titre, ★, texte,
   sources, image, vidéo, recoupements, alertes restantes ; puis les cartes « À venir » ajoutées ou changées) pour que Maxime
   puisse les relire (ajouter `-matin` ou `-soir` au nom).
9. **Le dimanche**, à la fin du passage du soir (même relais, mêmes `branche` et `fichier`) : `mode=semaine` (grands sujets ratés).
   Répondre, relancer, noter les sujets ratés dans le journal. Les 3 recherches de grands événements « À venir » (section plus haut) se font, elles, AVANT l'étape 4.
   **Plus de vidéo de la semaine le samedi** (Maxime, 27/12) : ne lancer ni `mode=video` ni `video.yml`.
   **Propositions des lecteurs** : comme avant, seulement quand Maxime le demande (il est prévenu sur son téléphone). `mode=lecteurs`, répondre,
   puis `inputs[ecrire]=oui`. Gratuit, à la place du workflow payant « Soumissions ».
10. Ajouter une ligne à `chaine/journal.md` sur ta branche privée (date, nombre de fiches, note `public` de chacune, alertes restantes).

## Consignes du sous-agent Sonnet

- `git fetch origin chaine-donnees` dans le repo privé ; lire `titres.tsv` (n, fil, source, état, titre), `publies.txt`,
  `a_venir.txt`, `equilibre.txt`. Critère de choix : `TRI_C` dans `agent/consignes_v3.py`, appliqué À LA LETTRE : la partie 2 (« none » : test
  de média ou de fabricant, comparatif, mise à jour, promesse…, avec ses exceptions grand public), la partie 2 bis (à qui ça parle) et les étoiles de la partie 3.
- Appliquer la section « Choisir pour le plus grand nombre » : faire les 2 recherches de grands sujets, puis classer les vraies avancées par `public`, du plus large
  au plus spécialisé. Un sujet très repris mais sans fait nouveau reste écarté.
- Suivre `equilibre.txt` : environ 4 fiches sur 10 en Technologies sur la semaine, sans forcer ; pas de sujet SPÉCIALISÉ dans une famille au plafond ;
  priorité à l'article qui raconte qu'un événement attendu a eu lieu.
- Proposer **4 sujets au plus** (Opus en garde 2 en général, selon ce qui est déjà paru dans la journée), dont un spécialisé au plus, sans doublon avec `publies.txt` ni entre eux, et vérifier que l'étude ou l'annonce date de
  moins de 10 jours : c'est la date de l'ÉTUDE qui compte, pas celle de l'article (26/12 : un fossile publié 17 jours plus tôt est passé).
- État « bloqué » ou « extrait » : prendre un autre article lisible du même sujet, sinon trouver le communiqué officiel avec
  WebSearch et le faire lire en entier (`mode=lire`, `inputs[urls]`), ce qui crée `textes/L1.txt`, etc. Ne jamais se
  contenter d'un extrait ou d'un résumé de page : pas de texte complet, pas de sujet (le mettre dans `attente` s'il est fort).
- Pour chaque sujet, joindre dans `complements` une **seconde source indépendante** lisible quand elle existe, et noter dans
  `vigilance` : la revue, la date exacte de l'étude, l'équipe, si elle est relue ou non, et les affirmations à recouper.
- `cartes` : d'abord les articles qui changent la date d'une carte de `a_venir.txt` (report, avance, annulation, date enfin précise), puis 3 au plus qui annoncent un
  événement daté intéressant le plus grand nombre (section « À venir » plus haut ; pas de petite fusée, de satellite ordinaire ni de composant). Souvent aucun.
- Rendre seulement un JSON court (aucun texte recopié) : `{"sujets": [{"n": "012", "complements": ["045", "L1"],
  "fil": "science", "theme": "...", "importance": 1, "avancee": "ce qui est nouveau, en une phrase",
  "public": 2, "porte": "émerveille", "accroche": "...", "vigilance": "..."}], "ecartes": ["031 : raison en 8 mots", "(les 5 plus forts écartés)"], "doublons": [{"n": "...", "cible": "..."}],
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
| « À venir » : calendrier, lancements (nouvelles dates, « lancé » ou « échec »), cartes, reports, infos pratiques, résumés, doublons, onglet « Passé » | `publier` + relais |
| Source ajoutée à une fiche déjà publiée, notifications, bilan des sources, copie privée pour le suivi | `publier` |
| Contrôle du dimanche, propositions des lecteurs (vidéo du samedi arrêtée le 27/12) | modes `semaine`, `lecteurs` |

## Bascule du 25/12/2026 et retour en arrière

- `agent.yml` reste prêt : sa case `reprendre` est décochée, donc cron-job.org appuie dans le vide, sans coût. À revoir le 08/01/2027 avec Maxime.
- La tâche « Suivi qualité des fiches NovaSTEM » est en pause, pas supprimée.
- **Pour revenir à l'agent** : `default: true` sous `reprendre` dans `agent.yml`, tâche « Suivi qualité » réactivée, tâche « Chaîne » en pause.
- Le 03/01/2027 (fin des limites doublées de l'abonnement) : mesurer la consommation avec Maxime ; si c'est trop, un seul passage par jour.
- Le bilan des sources (`agent/bilan_sources.md`) est enregistré par `chaine.yml` au passage du matin.
