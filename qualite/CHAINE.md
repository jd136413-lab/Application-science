# Chaîne « Sonnet + Opus » : écrire les fiches sur l'abonnement, sans API payante

Décidée par Maxime le 23/12. **Période d'essai : on ne publie RIEN** (`ecrire=non`) tant que Maxime n'a pas dit oui.
Aucun appel à l'API Anthropic, ne jamais lancer `agent.yml`. Repos : `jd136413-lab/Application-science` (public) et
`jd136413-lab/novastem-suivi` (privé ; ne jamais recopier ses textes dans le public).

## Le workflow « Chaîne Claude » (gratuit)

Lancer : `gh api -X POST repos/jd136413-lab/Application-science/actions/workflows/chaine.yml/dispatches -f ref=main -f "inputs[mode]=collecte" -f "inputs[jeton]=<repère>"`
Attendre : retrouver le lancement par son titre (`.../workflows/chaine.yml/runs?per_page=5`, champ `display_title`), puis
relire son état toutes les 45 s jusqu'à `completed`. Résultats : `git fetch origin chaine-donnees` dans le repo privé, puis
`git show FETCH_HEAD:<fichier>`.

## Déroulé d'un passage (la session principale est en Opus)

1. **Collecte** (`mode=collecte`, environ 5 min). Si `meta.json` (champ `heure`) date de moins de 3 h, réutiliser cette
   collecte : une nouvelle ne rendrait presque rien, car les articles déjà vus sont retirés.
2. **Choix et dossiers : par un sous-agent Sonnet** (outil Agent, `model: "sonnet"`). Lui donner les points de la section
   « Consignes du sous-agent » ci-dessous.
3. **Écriture (toi, Opus)** : lire `choix.json` et SEULEMENT les textes cités (`textes/<n>.txt`). Lire les consignes de
   rédaction dans `agent/redaction_blocs.py` (`CONSIGNE`) et les clés/profils de `agent/fiche_blocs.py`. Pour les cartes,
   `CONSIGNE` de `agent/a_venir.py`. Une fiche = les champs de `redaction_blocs.schema(fil)` : `releve` (chaque fait avec
   une citation COPIÉE mot pour mot d'un des textes, sinon le programme retire le bloc), `absents`, `title`, `chapo`,
   `en_chiffres`, `blocs`, `limites`, `mots`, `type_etude`.
4. Écrire `chaine/travail.json` sur TA branche du repo privé, commit, push :
   ```json
   {"fiches": [{"n": "012", "complements": ["L1"], "fil": "science", "theme": "...", "importance": 3, "releve": [], "...": "..."}],
    "doublons": [{"n": "030", "cible": "titre exact d'une fiche de publies.txt"}],
    "a_venir": [{"n": "044", "titre": "...", "date": "AAAA-MM-JJ", "precision": "jour", "heure": "", "fuseau": "", "fin": "",
                 "type": "...", "famille": "...", "prevu": "...", "pourquoi": "...", "lieu": "...", "importance": 2,
                 "statut": "prevu", "meme_que": ""}],
    "arrives": [{"carte": "id de a_venir.txt", "n": "012"}]}
   ```
   Les champs et valeurs permises des cartes sont ceux de `SCHEMA` dans `agent/a_venir.py` (`meme_que` = id de la carte
   déjà présente, vide sinon).
   Si `n` est une page lue à la demande (`L1`…), ajouter `"source_nom"` (« Université Waseda ») et `"source_date"`
   (`AAAA-MM-JJ`).
5. **Contrôle** (`mode=controle`, `inputs[branche]=<ta branche>`, `inputs[fichier]=chaine/travail.json`). Lire
   `resultats/controle.json` et `resultats/rapport.txt`.
6. **Relecture** : corriger chaque alerte et vérifier chaque chiffre, nom et affirmation contre les textes (grille de
   `qualite/PROTOCOLE.md`). Puis ajouter à chaque fiche `"en"`, la traduction anglaise de `a_traduire` : mêmes champs
   (`title`, `avant`, `decouverte`, `apres`, `blocs` avec EXACTEMENT le même nombre d'éléments, `mots`).
7. Pousser, puis `mode=publier` avec `inputs[ecrire]=non` (essai) et vérifier que le rapport n'a pas d'erreur et que
   `traduction_acceptee` est vrai. `inputs[ecrire]=oui` seulement après l'accord écrit de Maxime (à noter ici avec sa date).
8. Pendant l'essai : écrire les fiches françaises, lisibles, dans `/mnt/project-files/essai-chaine/AAAA-MM-JJ.md` (titre, ★,
   texte, sources, alertes restantes) pour que Maxime puisse les comparer à celles de l'agent.
9. Ajouter une ligne à `chaine/journal.md` sur ta branche privée (date, nombre de fiches, alertes restantes).

## Consignes du sous-agent Sonnet

- `git fetch origin chaine-donnees` dans le repo privé ; lire `titres.tsv` (n, fil, source, état, titre), `publies.txt`,
  `a_venir.txt`. Critère de choix : `TRI_C` dans `agent/consignes_v3.py`.
- Choisir **4 sujets au plus**, sans doublon avec `publies.txt` ni entre eux, et vérifier que l'étude ou l'annonce date de
  moins de 10 jours.
- État « bloqué » ou « extrait » : prendre un autre article lisible du même sujet, sinon trouver le communiqué officiel avec
  WebSearch et le faire lire en entier (`mode=lire`, `inputs[urls]`), ce qui crée `textes/L1.txt`, etc. Ne jamais se
  contenter d'un extrait ou d'un résumé de page : pas de texte complet, pas de sujet.
- Rendre seulement un JSON court (aucun texte recopié) : `{"sujets": [{"n": "012", "complements": ["045", "L1"],
  "fil": "science", "theme": "...", "importance": 3, "vigilance": "..."}], "doublons": [{"n": "...", "cible": "..."}],
  "cartes": [{"n": "...", "raison": "événement daté annoncé"}], "arrives": []}` (c'est le `choix.json` de l'étape 3).
