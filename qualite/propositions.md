# Propositions

## Corrections majeures à demander à Maxime

- **FAIT (17/12 soir)** — **Faux « doublon du passage » sur l'habillage des pages nature.com** (4e cas après le
  04/12, le 09/12 et le 13/12) : l'antibiotique contre la tuberculose trouvé dans un champ (Nature, pré-noté 2★ par
  2 sources) a été écarté comme « même sujet » que le peptide CGRP, avec pour indices « bluesky, explorer, facebook,
  internet, javascript, linkedin ». **Correction mineure prévue au prochain passage** (plafond de 2 atteint ce matin) :
  ajouter ces mots d'habillage (réseaux sociaux, « Internet Explorer », « JavaScript », « CSS ») à `doublons._COMMUNS`.
  **17/12 soir : fait** (19 mots ajoutés, voir corrections.md) ; effet à mesurer sur 4 passages.
  **18/12 matin : 5e cas**, sur d'autres mots : le semi-conducteur inspiré du téflon (Nature Communications, 1★) écarté
  comme doublon du Velociraptor, indices « academy, national, natural » (PNAS, Muséum d'histoire naturelle, fondation
  nationale chinoise). **Fait** : 9 noms d'institutions ajoutés. Si un 6e cas arrive, changer de méthode plutôt que
  d'allonger la liste : ne compter que les indices présents aussi dans le **titre** de l'article (petite correction).
  **25/12 soir : 6e cas** : la méduse « immortelle » (Futura Sciences, 1★) écartée comme doublon du drone bûcheron, indices
  « certaines, lire, video » (habillage de Futura : « Lire la suite », « EN VIDÉO »). **Correction mineure à faire au prochain
  passage** (plafond de 2 atteint ce soir) : changer de méthode dans `main.py`, exiger qu'au moins un indice commun soit aussi
  dans le titre de l'un des deux articles.
- **FAIT (18/12 matin) — nouveau** — **Fausse alerte « avance » pour une échéance repoussée** : Nebula-1 (Deep Blue
  Aerospace) et Hyperbola-3 (i-Space) sont passées de « d'ici fin 2026 » à « d'ici fin 2027 », et les téléphones qui
  les suivaient ont reçu « avancé ». Corrigé dans `a_venir.py` (le sens est maintenant calculé pour toutes les dates).
  Les 2 alertes déjà envoyées ne se rattrapent pas.
- **FAIT (19/12 soir) — nouveau** — **Deux cartes À venir supprimées à tort par le contrôle des doublons** :
  « l'Allemagne reporte le test de sa fusée réutilisable » retirée comme « doublon » du lanceur japonais Epsilon S
  (deux pays, deux fusées), puis Epsilon S elle-même retirée comme « incohérente » alors que le juge écrivait « Rien
  de contradictoire ». Corrigé dans `a_venir.py` (deux lancements de la base aux adresses différentes ne sont jamais un
  doublon ; une raison « rien de contradictoire » ne retire plus rien). Epsilon S pourra revenir seule. **À faire
  par Maxime, seulement s'il le souhaite** : la carte allemande reste bloquée dans la table `upcoming_refus` ; pour
  la rendre, Supabase → **Table Editor** → `upcoming_refus` → ligne dont la raison commence par « doublon de « Fusées :
  le Japon teste » → **Delete** (sinon rien de grave : elle ne réapparaîtra pas).
- **FAIT (21/12 matin) — nouveau** — **Carte À venir créée en double** : « Fusées : Starship tente son 16e vol après
  une fuite » (Space.com) a été créée à côté de « Starship : la plus grande fusée du monde repart en test » (même vol,
  même jour, 21/12 à 22h) ; le contrôle des doublons (Sonnet) a répondu « aucun doublon ». Garde-fou gratuit ajouté dans
  `a_venir.py` (même type, même jour à un jour près, un nom du titre en commun : pas de nouvelle carte, la source est
  ajoutée à la carte existante). Les deux cartes de ce matin restent jusqu'au vol de ce soir. **À décider par Maxime
  (correction majeure, suppression)** : permettre au suivi qualité de retirer une carte À venir en double par une
  entrée `{"table": "upcoming_events", "supprimer": "<id>"}` dans `corrections_texte.json` (une dizaine de lignes dans
  `corriger_cartes.py`, gratuit). Recommandé : oui, seulement pour les doublons.
- **FAIT (21/12 soir)** — **Phrase automatique « Le nombre de personnes ou d'échantillons étudiés n'est pas
  précisé » fausse** (récurrent : phages le 19/12 soir, un seul patient ; rat-taupe ce matin, 72 animaux et « personnes »
  pour des rongeurs). Corrigée en texte les deux fois. Elle est traduite une fois pour toutes dans l'appli : la changer
  ou en ajouter une variante (« Le nombre d'animaux étudiés… ») demande une modification de l'appli (`app/`), donc
  l'accord de Maxime. Idée gratuite sans toucher l'appli, à appliquer au 3e cas : ne pas ajouter cette phrase quand la
  fiche est une étude animale ou parle d'« un patient ».
  **21/12 soir : 3e cas** (pouce robotique, plus de 100 participants écrits dans l'encadré). **Fait** sans toucher
  l'appli : la phrase n'est plus ajoutée quand la fiche donne un effectif ou porte sur des animaux (voir
  corrections.md). Effet à mesurer sur 4 passages.
- **FAIT (22/12 matin) — nouveau** — **Carte À venir retirée à tort (3e cas, après la fusée allemande et Epsilon S)** :
  Hyperbola-3 (i-Space, premier vol en 2027) retirée comme « incohérente » avec pour raison « annoncée sans nom de
  lancement officiel » : le juge n'avait pas reçu le nom officiel, il n'y avait donc rien à comparer. Corrigé dans
  `a_venir.py` (sans nom officiel fourni, une carte ne peut plus être retirée pour incohérence ; ce refus ne bloque plus
  la carte, qui pourra revenir seule).
- **nouveau (23/12 matin)** — **Phrase automatique « Aucun groupe de comparaison n'est mentionné » fausse** (Alzheimer :
  15 volontaires sous placebo, absents de l'article lu par l'agent). Quand la source se tait, le programme affirme un manque
  que le lecteur prend pour un défaut de l'étude. 1er cas. Idée gratuite si cela revient : écrire « L'article ne parle pas
  de groupe de comparaison » (phrase traduite dans l'appli : à changer aux deux endroits).
- **FAIT (23/12 soir)** — **Phrase « Ni durée de vie ni date de commercialisation » encore hors sujet** (IA du MIT,
  solvant de recyclage). Correction mineure prévue au prochain passage (plafond de 2 atteint ce matin) : ne plus l'ajouter
  quand le chapô parle d'« une intelligence artificielle », comme c'est déjà le cas pour « modèle d'IA » et « logiciel ».
- **nouveau (23/12 soir)** — **Comparaison de taille fausse dans une carte À venir** (Starship « deux fois plus haute qu'un
  immeuble de 40 étages » : elle fait 124 m, soit 40 étages). Corrigé en texte, 1er cas. Idée gratuite si cela revient :
  alerte au relecteur des cartes quand le texte dit « fois plus » et que ce rapport n'est pas dans la source.
- **nouveau (23/12 soir)** — **Fiche dépassée le lendemain** : la fiche Starship du 22/12 matin annonçait encore le retour du
  vaisseau après son succès, et la carte du vol disait « jamais réussi ». Corrigé en texte. Idée gratuite pour le suivi :
  relire les fiches et cartes de la semaine sur le même sujet dès qu'une suite est publiée.
- **nouveau (24/12 matin)** — **Pourquoi la revue et la date manquent si souvent** (3 fiches sur 4 ce matin ; récurrent) : la
  consigne du rédacteur (règle 9 de `redaction_blocs.py`) interdit d'écrire « publié dans » et « la revue », alors que le
  suivi qualité les rajoute presque à chaque passage. **À décider par Maxime** (gratuit, consigne pas plus longue) : remplacer
  cette interdiction par « une seule phrase courte en fin de chapô : équipe, date et revue ; dire si l'étude n'est pas encore
  relue ». Recommandé : oui, environ une correction de moins par fiche.
  **24/12, 20h37** : Maxime dit oui pour la chaîne « Sonnet + Opus » (fait dans `CHAINE.md`). La consigne de l'agent payant n'est
  pas changée avant le test comparatif du 25/12, pour ne pas fausser la comparaison.
  **24/12 soir** : encore 3 fiches sur 4 sans revue.
  **25/12 matin** : 2 fiches sur 2 sans revue ni date.
  **25/12 soir** : 3 fiches sur 4 sans date, et une date fausse (souris de Stanford : mars 2026, pas décembre).
- **FAIT (25/12, 23h) — nouveau** — **Carte À venir retirée à tort (4e cas)** : « Réseaux sociaux : la France veut les interdire aux moins
  de 15 ans » (3★, 1er avril 2027) prise pour un doublon de la carte du Royaume-Uni. **Cause corrigée** dans `a_venir.py`. La
  carte, elle, ne reviendra pas par le même article (Journal du Geek, refusé) ; un nouvel article pourra la recréer (débat
  à l'Assemblée en janvier 2027). **À décider par Maxime** (gratuit) : permettre au suivi qualité de remettre une carte retirée à
  tort (à partir de la sauvegarde du repo privé). **Maxime dit oui le 25/12 à 22h57** : fait dans `corriger_cartes.py` (entrée
  `remettre`, voir PROTOCOLE.md), et la carte française est remise, avec la date d'examen à l'Assemblée.
- **nouveau (25/12 soir)** — **ScienceDaily republie des études anciennes sous sa propre date** (souris de Stanford : parue le
  11/03/2026, affichée « December 24, 2026 »). Le texte lu s'arrête à 10 000 caractères, avant la référence de la revue. Idée gratuite :
  pour ScienceDaily, garder toujours la fin de la page (référence et DOI) en coupant plutôt le milieu.
- **nouveau (25/12 soir)** — **Phrase automatique « Aucune date ni aucun pays de disponibilité » hors sujet** (programme
  d'exercice). Corrigée en texte, 1er cas. Idée gratuite si cela revient : ne pas l'ajouter quand le chapô parle d'exercice, de
  régime ou d'opération.
- **nouveau (24/12 soir)** — **Erreur recopiée d'un article mal traduit** (Journal du Geek, Mach 5 : « utiliser un véhicule
  expérimental pour lancer une fusée-sonde », c'est l'inverse). Le relecteur ne compare la fiche qu'à cet article : il ne peut
  pas la voir. Corrigé en texte, 1er cas. Idée gratuite si cela revient : pour une fiche à une seule source généraliste,
  préférer le communiqué d'origine quand l'article en donne le lien.
  **25/12 matin : 2e cas** (Live Science, pile comestible : « 96 % » dit chez l'animal alors que c'est un estomac simulé, et des
  rats à la place des souris). Le communiqué et d'autres articles donnaient la bonne version. L'idée devient utile : à décider
  après le test comparatif du 25/12 (la chaîne « Sonnet + Opus » demande déjà une 2e source pour les affirmations fortes).
- **nouveau (24/12 matin)** — **Prépublication non signalée** (IA de Google : étude déposée sur arXiv, pas encore relue par
  d'autres scientifiques ; le blog lu par l'agent ne le disait pas clairement). Corrigé en texte. La proposition ci-dessus
  réglerait aussi ce cas.
- **nouveau (23/12 matin)** — **Report d'Ariane 6 non vu par l'agent** : annoncé le 22/12 au soir, la carte affichait encore
  le 23/12 à 1 h 36 après le passage de 8h20. Corrigé en texte. Idée gratuite : au passage qui suit l'heure prévue d'un
  lancement, revérifier sa carte en premier dans le calendrier officiel.
- **nouveau (22/12 soir)** — **Illustration d'artiste créditée « Photo : NASA »** (Haumea) : le crédit est écrit d'avance
  dans `agent/sources.py` pour les 3 sources NASA, alors que leurs images sont souvent des vues d'artiste. Idée gratuite :
  crédit « Image : NASA ». À faire avec une vérification dans l'appli, qui traduit le mot « Photo » en 20 langues.
- **nouveau (22/12 soir)** — **Mesure en miles restée dans l'encadré** malgré l'alerte au relecteur (Haumea, « 1 250 miles » ;
  1er cas depuis le 02/12). Corrigée en texte. Idée gratuite si cela revient : conversion automatique en km par le
  programme quand une valeur de l'encadré ne contient que des miles.
- **nouveau (22/12 matin)** — **Carte Vega-C : « premier lot » d'IRIDE faux** depuis sa création (39 satellites déjà en
  orbite, ESA, 02/10/2026), passé au travers de deux corrections. Corrigé en texte. Idée gratuite pour le suivi : revérifier
  le fond d'une carte à chaque report, pas seulement sa date.
- **nouveau (21/12 soir)** — **Titre rendu plus affirmatif par la simplification « test du passant »** : « Webb repère
  des premières étoiles dans la galaxie Hebe » est devenu « le télescope spatial James Webb repère des toutes
  premières étoiles », alors que l'ESA écrit « may have provided the first look ». Corrigé en texte (« a peut-être
  vu certaines des premières étoiles »). Cas isolé (le titre d'Erra, ce matin, était trop fort dès l'origine). Idée
  gratuite si cela revient : refuser un titre simplifié qui ajoute « toutes premières », « première fois » ou
  « record » absents du titre d'origine (petit filtre dans le programme, aucune ligne de consigne).
- **nouveau (19/12 soir)** — **Sujet ancien présenté comme une nouvelle (3★)** : fiche cosmologie DES, tirée d'une
  reprise par Wired (19/12) d'un article de Quanta du 16/11 sur des résultats publiés en janvier et mai 2026. La fiche
  le dit (« parus en 2026 ») mais garde 3★. Cas isolé ce mois-ci ; à surveiller (idée gratuite si cela revient : alerte
  au juge quand la seule date de résultat citée a plus de 3 mois).
  **20/12 matin : 2e cas** (récurrent, 2 passages sur les 4 derniers) : boucliers thermiques, étude parue en 2025 et
  communiqué de Berkeley Lab du 24/09/2026, repris par Techno-Science le 20/12. La fiche le dit dès le chapô et reste
  à 2★ (acceptable). Au 3e cas : appliquer l'alerte ci-dessus (correction mineure, aucune ligne de consigne).
  **20/12 soir : 3e cas** (modèle d'IA de Santa Cruz : travaux de juin 2024 et début 2025, repris par Tom's Hardware le
  20/12 comme une nouveauté). Mais ici la source ne donne **aucune date** : l'alerte « date de plus de 3 mois » n'aurait
  rien vu, elle n'est donc pas appliquée. L'alerte existante (`etude_ancienne`) s'est déclenchée à tort sur la
  biographie du journaliste (« writing … since 2021 »). Pas de filtre sûr ; le suivi qualité continue de corriger
  le texte (il l'a fait ce soir). Idée gratuite, à valider : quand une fiche Technologies repose sur une seule source
  sans revue ni date d'étude, ajouter « travaux de quelle année ? » à la liste de contrôle du relecteur (une ligne
  remplacée, pas ajoutée).
  **21/12 soir : 4e cas** (diabète néonatal d'Exeter, paru en avril 2026, repris par ScienceDaily le 21/12 ; la fiche
  ne donnait aucune date). La source ne datait l'étude que par son DOI Elsevier (« 10.1016/j.ajhg.2026.02… ») :
  **fait**, l'alerte existante se déclenche maintenant aussi sur un DOI Elsevier de plus de 4 mois (gratuit, aucune
  ligne de consigne).
  **22/12 soir : 5e cas** (soufre lunaire de l'université Brown, étude du 10/09/2025, reprise par ScienceDaily le
  22/12/2026) : datée seulement par sa référence de revue. **Fait**, l'alerte lit aussi ce format. L'alerte ne fait
  qu'ajouter la date dans la fiche. **À décider par Maxime** : ne plus publier du tout une étude parue il y a plus de 6 mois
  (moins de fiches certains soirs, aucun coût).
- **nouveau (20/12 matin)** — **Limite de carte À venir qui n'est que l'horaire** : Epsilon S, seule limite « Le
  lancement est prévu le 1er février 2027, entre 03h30 et 08h00 UTC » (déjà vu le 26/11 : Ariane 62, H3). Corrigée en
  texte. Idée gratuite si cela revient : dans `a_venir_blocs.py`, alerte au relecteur pour une limite qui ne contient
  qu'une date ou une fenêtre de tir, sans mot d'incertitude (glisser, report, météo, confirmé…).
- **nouveau (19/12 matin)** — **Réponse vide à la question posée** (récurrent : plasma le 18/12 soir « Oui, selon
  l'entreprise » ; collision quantique le 19/12 matin, où « Comment repère-t-on une particule plus lourde ? » recevait
  seulement « ils ont relevé des signes »). Corrigé en texte les deux fois. Pas de filtre mécanique sûr ; idée gratuite :
  alerte au relecteur quand la réponse d'un bloc « comment » fait moins de 25 mots ou ne contient aucun verbe d'action
  (« mesurent », « comparent »…). À décider si un 3e cas arrive.
- **nouveau (19/12 matin)** — **Bloc retiré avec ses chiffres** : fiche orages tropicaux : le programme a retiré le
  paragraphe « par rapport à quoi » (« sans fait du bon type ») et la fiche est restée sans aucun chiffre alors que la
  source donnait 0,11 W/m² par °C et 25 ans de données (rajoutés en texte). Cas isolé : à surveiller.
- **nouveau (18/12 matin)** — **Résumé de carte pas mis à jour quand la date devient précise** : Starliner est passée
  de « janvier 2027 » au 19/01, mais le résumé disait encore « au plus tôt en janvier » et « date pas encore fixée »
  (corrigé en texte). Le programme ne remplace que les dates écrites en entier. Idée gratuite : quand une carte passe
  au jour près, retirer du résumé les limites « date pas fixée / estimation » (filtre de mots, sans appel à Claude).
- **nouveau (17/12 matin)** — **Carte À venir faussée par l'article d'un autre événement** (erreur de fond, corrigée) :
  un article sur Squadron 42 a changé la date de The Duskbloods et **envoyé une fausse alerte « reporté »** aux
  téléphones qui suivaient la carte. Garde-fou gratuit ajouté ce matin (nom propre de la carte exigé dans l'article).
  Rien à décider ; si un cas revient, idée : ne pas envoyer d'alerte « reporté » quand la nouvelle date est
  exactement celle d'une autre carte de la liste.
- **nouveau (17/12 matin)** — **Fiche sans limites** (benzonitrile ; 2e cas sur les 4 derniers passages, après le canon
  du 14/12) : la source donnait des limites (signal faible, autres noyaux à vérifier) mais le texte de l'agent était un
  résumé payant de 2 900 caractères. Idée gratuite (programme) : alerte au relecteur quand le bloc « limites » manque.
  **19/12 matin : 3e cas** (collision quantique de Caltech : la limite « modèle simplifié à une dimension » était écrite,
  mais dans le paragraphe « par rapport à quoi »). Toujours 1 passage sur les 4 derniers : si un cas revient d'ici le
  21/12, poser l'alerte (petite correction du programme, aucune ligne de consigne).
  **19/12 soir : 4e cas → récurrent** (chien robot de Cortical Labs : « pas encore relue » rangée dans
  « avant_le_produit »). **Fait** (petite correction) : quand le bloc limites manque, le programme y déplace la phrase
  de réserve écrite ailleurs (étude non relue, prépublication, modèle simplifié, chez la souris). Effet à mesurer.
- **nouveau (16/12 soir)** — **Phrase « non précisé » du programme fausse pour un produit déjà vendu** : fiche Galleri :
  le programme a ajouté « Aucune date ni aucun pays de disponibilité n'est annoncé » alors que le test est vendu aux
  États-Unis depuis 2021 (les sources de l'agent, FDA et Science News, ne le disaient pas clairement). Corrigé en texte.
  Même famille que « Ni durée de vie ni date de commercialisation » ajoutée ce soir à un procédé de recyclage (gallium).
  Cas isolé pour l'instant : à surveiller ; si cela revient, ne plus ajouter la phrase « disponible » quand le chapô
  parle d'une autorisation (FDA, EMA, Commission européenne), petit filtre gratuit dans `fiche_blocs.py`.
- **nouveau (16/12 matin)** — **Sujet majeur manqué à cause du plafond Santé** : « première autorisation par la FDA d'un
  test sanguin qui dépiste plusieurs cancers chez les plus de 50 ans » (test Galleri de Grail, pré-noté **4★ par 2
  sources**) n'a pas eu de fiche : le juge l'a noté sous 3★, et la famille Santé était au plafond (22 % sur 7 jours).
  La décision du 27/11 (« la diversité prime ») vise les 2★ ; ici la présélection voyait un 4★. **À décider** (petit
  changement gratuit dans `main.py`, ~2 lignes) : laisser passer le plafond à un article pré-noté 4★ ou plus par au
  moins 2 sources, même si le juge le note ensuite plus bas. Sinon, rien à changer.
  **16/12 soir** : le sujet est revenu au passage suivant et a eu sa fiche (3★). Décision moins urgente : le second
  passage a rattrapé l'oubli cette fois.
- **nouveau (16/12 matin)** — **Base et site bloqués pour la tâche de suivi qualité** : ce matin, le réseau de la session
  refuse `seqpmcovknfgppdolhns.supabase.co` et `jd136413-lab.github.io` (erreur 403). Contournement gratuit utilisé :
  workflow « Sauvegarde de la base » (20 s) puis lecture de la copie dans le repo privé. **Ce que Maxime peut faire**
  (une fois) : dans le projet Claude, **Paramètres du projet → Environnement** (« Project settings → environment »),
  menu **Cloud environment → Add cloud environment**, partie **Network access** : ajouter ces deux adresses dans
  **Allowed domains** (laisser cochée la case des gestionnaires de paquets). Sans cela, le contournement continue de
  marcher. Bonne nouvelle : le repo privé `novastem-suivi` est désormais lisible (demande du 08/12 réglée).
- **nouveau (16/12 matin)** — **Trois passages sans suivi qualité** : 14/12 soir, 15/12 matin et 15/12 soir (tâches
  recréées le 15/12) : 10 fiches jamais vérifiées, dont deux thérapies CRISPR (drépanocytose, thalassémie) et un
  record du tokamak WEST. Si Maxime le souhaite, un prochain passage pourra les vérifier en plus (gratuit, plus long).
- **nouveau (16/12 matin)** — **Fil Technologies vide** : 0 fiche Technologies ce matin (4 Sciences), 1 sur 4 le 14/12
  matin. À surveiller sur 2 passages avant d'agir (le 2e tour devrait combler un fil vide).
  **16/12 soir** : 2 fiches Technologies sur 4. Rien à faire pour l'instant.
  **18/12 matin : 0 Technologies sur 3** (5 sujets Tech à 2★ laissés au plafond de leur famille : fusion chinoise,
  microréacteur Kaleidos, Gemini, taxi volant Joby, Waymo). 2 passages sans Tech sur les 3 derniers jours traités.
  **À décider par Maxime** (touche la règle « diversité » du 27/11) : quand le fil Technologies est vide à la fin du
  tri, laisser passer le meilleur sujet Tech à 2★ même si sa famille est au plafond (aucun coût en plus : 1 fiche).

- **nouveau (14/12 matin)** — **Titre qui contredit le texte de la fiche** (erreur de fond publiée, corrigée en texte) :
  « Biologie : des fragments d'ARN viral protègent les plantes voisines » alors que le chapô et la source parlent de
  **cellules** voisines d'une même plante. Même famille que le titre au chiffre absent du 10/12. 1er cas de ce type : à
  surveiller ; si le cas revient, idée gratuite (programme, sans ligne de consigne) : alerte au relecteur quand un nom
  du titre n'apparaît ni dans le chapô ni dans les blocs.
- **nouveau (14/12 matin)** — **Fiche sans aucune limite** (canon électromagnétique japonais : bloc « limites » absent
  alors que la source en donne une : passer à un canon de calibre moyen reste un défi majeur). 1er cas depuis la règle
  du 02/12 (1 à 3 limites) : à surveiller avant d'agir.

- **nouveau (13/12 soir)** — **Carte À venir créée pour un événement déjà passé** (erreur de fond publiée, corrigée en
  texte) : « Espace : un astronaute pakistanais s'envole vers la station chinoise », datée du 13/12 et « prévue », alors
  que Shenzhou-24 a décollé et s'est amarré à Tiangong le 25/11 (Saudi Gazette, China Daily HK). La carte a été créée
  d'après un reportage rétrospectif de CGTN du 12/12 (« Inside final preparations… »). Ce soir, titre et textes
  réécrits au passé (« retour sur le vol… ») ; le statut et la date ne peuvent pas être changés par `corriger-cartes`.
  La date étant le 13/12, la carte quitte À venir cette nuit. **À décider** : supprimer la carte (suppression = majeure)
  si elle réapparaît en « C'est arrivé ». Idée gratuite pour le programme (mineure, à faire si le cas revient) : avant de
  créer une carte d'après un article de presse, chercher le nom de la mission dans les fiches et cartes des 30 derniers
  jours et dans les lancements passés de la source de lancements ; s'il y figure déjà comme parti, ne pas créer la carte.

- **nouveau (12/12 matin)** — **Projection ou hypothèse présentée comme une mesure** (récurrent, voisin du « chapô plus
  affirmatif que la source » des 03/12 et 06/12) : fiche batterie lithium-soufre : « dans des conditions réalistes, elle
  perd 20 % après 500 cycles » alors que la source dit « en supposant » des conditions réelles (projection), et « les
  essais de charge ont duré 60 minutes » pour une vitesse équivalente. Idée gratuite (programme, sans ligne de consigne) :
  si le texte source contient « assuming », « projected », « could reach », « equivalent » près d'un nombre repris dans
  la fiche, alerte au relecteur « ce chiffre est une projection : le dire ». Correction mineure, à faire si le défaut
  revient au prochain passage.
- **nouveau (12/12 matin)** — **Passage du soir non traité par le suivi qualité** : aucune trace du passage du 11/12 au
  soir (run 48835147894, 4 fiches non vérifiées : hélicoptère d'attaque, laser noué, ocre des Néandertaliens, lunes de
  Webb). À vérifier côté tâche programmée du soir (a-t-elle tourné ?). Si Maxime veut, la tâche suivante peut
  vérifier en plus un passage resté sans section dans le journal.
- **nouveau (10/12 soir)** — **Titre avec un chiffre qui n'est nulle part dans la fiche** (erreur de fond publiée) :
  « Géologie : un robot filme des éruptions explosives à plus de 10 000 m » alors que les roches sont à 6 148 m (la
  fiche ne contenait que « 6 500 m » et « 11 000 m »). Corrigé ce soir à la main. Idée gratuite (programme, sans ligne
  de consigne, ~6 lignes) : à la relecture, si un nombre du titre n'apparaît ni dans les blocs ni dans le texte source,
  garder le titre précédent et le signaler dans le journal. Le plafond de 2 corrections était atteint ce soir : à faire
  au prochain passage si Maxime n'y voit pas d'objection (c'est une correction mineure).
  **Fait en autonomie le 11/12 matin**, en plus simple : l'alerte existante « nombres absents des sources », envoyée
  au relecteur, regarde aussi le titre (3 lignes dans `fiche_blocs.py`, aucune ligne de consigne). Rien à décider.

- **nouveau (10/12 soir)** — **Statut « reporté » d'une carte impossible à corriger après coup** : la fausse alerte des
  Game Awards (corrigée dans le programme ce soir) a laissé la carte au statut « reporté ». `corriger_cartes.py` ne sait
  remplacer que des textes. Idée gratuite : accepter dans `corrections_texte.json` une entrée
  `{"table": "upcoming_events", "statut_prevu": "<id>"}` qui remet le statut à « prévu ». Petit ajout au workflow gratuit.

- **RÉGLÉ le 16/12 (repo privé lisible par la tâche)** — **Accès au repo privé `novastem-suivi` manquant pour la tâche programmée** : l'agent y copie
  bien les textes sources lus (« 4 sources copiées » dans son journal), mais la tâche de suivi qualité reçoit
  « GitHub access to this repository is not enabled for this session » et ne peut pas l'ouvrir. Conséquence : la
  vérification se fait entièrement par recherche web, ce qui marche mais rate ce que l'agent a vraiment lu. **Ce que
  Maxime peut faire** (une seule fois, dans un nouveau chat sur claude.ai) : demander à Claude d'ajouter **les deux**
  dépôts (`jd136413-lab/Application-science` et `jd136413-lab/novastem-suivi`), puis de **recréer la tâche programmée**
  depuis ce chat (une tâche garde les dépôts du chat où elle est créée).

- **nouveau (09/12 soir)** — **Filtre interne des doublons : un faux voisin** : l'article « diagnostic des maladies rares
  par une IA » (Nature Medicine, 2★) a été écarté comme doublon du module solaire avec pour indices « abstract, although,
  here », des mots banals de résumé d'article (un essai randomisé publié dans Nature Medicine perdu). **Fait en
  autonomie** ce soir : ces mots de résumé (« Abstract », « Although », « Here », « However »…) sont ignorés par le
  filtre (`doublons.py`). Rien à décider ; on surveille les « doublons du passage » des prochains journaux.

- **nouveau (09/12 matin)** — **Deux cartes À venir au même titre** : « Starship : la plus grande fusée du monde repart en
  **13/12 matin** : toujours deux cartes « Starship : la plus grande fusée du monde repart en test » (vol 17 avec résumé,
  fin 2027 ; l'autre sans résumé, fin 2026). Toujours à décider.
  test » désigne à la fois le vol du 16/12 (Starbase, Texas) et un vol estimé au 31/03/2027 (Cap Canaveral, Floride). Ce
  sont deux lancements différents, mais côte à côte dans l'app on croira à un doublon. Idée gratuite (programme, sans
  ligne de consigne) : quand une nouvelle carte a exactement le titre d'une carte existante, ajouter le lieu ou le mois
  (« … depuis la Floride »). Une correction de texte ne peut pas le faire aujourd'hui (elle toucherait les deux cartes).

- **nouveau (09/12 matin)** — **Fiches impossibles à vérifier** : la fiche batteries au manganèse (ORNL) n'a pu être
  vérifiée sur aucune source (page refusée, aucun autre média). C'est précisément le cas où le texte lu par l'agent
  (repo privé) servirait : même demande que ci-dessous (ajouter `novastem-suivi` à la tâche).

- **nouveau (08/12 soir)** — **Répétition entre le chapô et un paragraphe, reformulée** (défaut récurrent) : ce soir,
  HappyWan dit « là où les modèles courants font surtout de courts clips » dans le chapô et « Les modèles courants
  produisent surtout de courts clips » dans le paragraphe de comparaison. L'alerte existe déjà mais compare des suites
  de **6 mots identiques** : une reformulation lui échappe. Proposition (gratuite, quelques lignes, aucune ligne de
  consigne) : comparer les phrases sur leurs **mots porteurs** (hors mots courants) et alerter à partir de 4 mots
  porteurs en commun entre le chapô et un paragraphe. À valider, car le seuil peut créer des alertes inutiles.

- **nouveau (08/12 soir) — idée pour l'app** — **Afficher la revue scientifique** : la fiche CIGS ne nomme nulle part
  *Physical Review X*, la fiche ADAR nomme *Nature Biotechnology* seulement comme « source ». Un petit libellé
  « Publié dans … » sous le titre, quand l'agent la connaît, rassure sur le sérieux de l'avancée (donnée : 2 fiches sur
  4 ce soir citent une revue dans le texte, 0 l'affiche comme telle). Demande une colonne et un travail dans `app/`.

- **nouveau (08/12 soir) — idée pour l'app** — **« En chiffres » pour les cartes À venir** : la carte de la conférence ONU
  n'a aucun encadré, alors que la page officielle donne 2,1 milliards de personnes sans eau potable gérée en sécurité et
  3,4 milliards sans assainissement géré. Les cartes d'événements non spatiaux (conférences, salons, votes) auraient
  intérêt à un encadré de 2 chiffres, comme les fiches.

- **nouveau (07/12 soir)** — **Détails non sourcés ou mal traduits** (récurrent : 07/12 matin Futura et Wired, 07/12 soir
  **13/12 matin** : encore 2 fiches (yeux bioniques : « comme dans les rétines de carpe », « moins de corrections
  gourmandes en énergie » ; message par la gravité : « personne n'avait encore envoyé de message ainsi »), corrigés.
  InsideEVs) : « moteur V6 à gaz » (traduction littérale de *gas* = essence), « code reçu sur leur téléphone », vitesse
  d'origine, effet « plus fréquent » inversé (constipation, retatrutide). Idée gratuite et courte (pas de ligne de
  consigne) : ajouter « à gaz » / « au gaz » (moteur) à la liste des faux amis signalés au relecteur ; et, pour les
  effets indésirables, alerte quand la fiche dit « plus fréquent » sans aucun pourcentage dans la source. À valider.
  **08/12 matin : 3e passage de suite** (BYD : « tests en chambres froides » et « conditions douces » absents des sources ;
  gladiolin : résultat de 2024 présenté comme nouveau ; Roman : « un mois au mieux » au lieu de « plus d'un mois »).
  **12/12 soir : toujours là** — une limite inventée (« robustesse à des milieux plus épais non établie », absente de
  l'étude sur les skyrmions), un mécanisme déformé (peau électronique : la chaleur attribuée à l'orientation des
  atomes), une « première application médicale » non sourcée. Corrigés à la main ce soir (20 corrections).

- **FAIT (07/12)** — **Corrections de texte en attente** : les 5 corrections du 05/12 et du 06/12 ont été appliquées par le
  workflow gratuit `corriger-cartes` (06/12 18h19) ; depuis le 07/12, le simple envoi sur main le lance tout seul (19
  corrections appliquées ce matin). Plus rien à faire.

- **nouveau (05/12 soir, mis à jour 09/12 soir : RÉCURRENT, alerte posée puis complétée)** — **Sujets anciens présentés comme des actualités** :
  **24/12 soir : 4 fiches sur 4** (moteur japonais à Mach 5 : annonce du 16/04/2026, reprise par le Journal du Geek le 24/12 ;
  endomètre : The Lancet et congrès ESMO d'octobre, repris par Futura ; prostate : European Urology du 21/10, repris par
  Futura ; sursaut radio : Science du 8/10, repris par Wired). Pire passage à ce jour. Alerte étendue ce soir aux mois de
  l'année en cours, mais elle ne voit que les médias qui datent l'étude (1 texte sur 113). **Décision de Maxime toujours
  attendue : écarter ou dater.** Recommandé : dater, et écarter au-delà de 6 mois (gratuit).
  **18/12 soir : encore 1 fiche** (vitamine B3 contre le déficit en NAXD : Journal of Inherited Metabolic Disease,
  communiqué du 29/07/2026, republié par ScienceDaily le 17/12 ; datée par correction). 8 passages sur les 9 derniers.
  **Piste gratuite (nouveau)** : 5 des derniers cas viennent de ScienceDaily (ADN, bactérie, transistor, plastique,
  vitamine B3). Son texte donne toujours la référence de l'article (DOI) mais jamais sa date. Le programme pourrait
  demander la date de mise en ligne du DOI à Crossref (service public et gratuit, sans Claude) et dater la fiche ou
  l'écarter au-delà de 2 mois. C'est un nouvel appel réseau dans l'agent : à valider par Maxime avec la décision
  « écarter ou dater ».
  **18/12 matin : encore 2 fiches sur 3** (bactérie arctique : Nature Communications du 26/09/2026, communiqué du 03/11,
  republié par ScienceDaily le 17/12 ; bille en lévitation : articles de l'automne, repris par Pour la Science). Datées
  par correction. 7 passages sur les 8 derniers. Décision de Maxime toujours attendue (écarter ou dater).
  **17/12 soir : encore 1 fiche** (ADN sur les parois de grottes : Nature Communications du 23/06/2026, republié par
  ScienceDaily le 16/12 ; datée par correction). 6 passages sur les 7 derniers. L'alerte du programme ne repère qu'une
  **année** passée : une étude de juin de l'année en cours passe. Décision de Maxime toujours attendue (écarter ou dater).
  **16/12 soir : encore 1 fiche** (transistor en carbure de silicium : communiqué de l'université de Kyoto du 19/08/2026,
  repris par ScienceDaily le 15/12 ; la fiche ne date pas le résultat). 5 passages sur les 6 derniers traités.
  **14/12 matin : encore 2 fiches sur 4** (vagues scélérates : étude Ocean Science du 2/02/2026 et vague de novembre
  2020, reprises par Futura le 13/12 ; canon électromagnétique japonais : essais de mai-juin, résultats donnés à Naval
  News le 20/11, repris par le Journal du Geek le 14/12). 4 passages sur les 4 derniers. Décision toujours attendue.
  **13/12 soir : encore 2 fiches sur 4** (record BYD du 1er novembre, publié par Les Numériques le 13/12 ; interface
  cérébrale de Columbia parue dans Brain le 22/10, reprise par Futura). 3 passages sur les 4 derniers : défaut très
  récurrent ; la fiche n'écrit pas la date d'origine.
  **13/12 matin : 2 fiches sur 4** (plastique isolant : Materials Horizons du 18/05/2026, repris par ScienceDaily le
  09/12 ; yeux bioniques : Nature Materials du 17/08/2026, repris par Live Science). La décision de Maxime (écarter
  ou dater) reste attendue.
  **09/12 soir : 5e passage** (inflammation UCL : Nature Communications du 16/01/2026, republiée par ScienceDaily le
  02/12). L'alerte de ce matin ne lit qu'une année passée ; complétée en autonomie par l'année du DOI Nature.
  **09/12 matin : 4e passage** (panneau à eau du MIT : Nature Water, juin 2025, republié par Les Numériques). **Fait en
  autonomie** : une simple alerte au relecteur (« écris l'année dans le chapô »), qui n'écarte aucun sujet. Reste à
  décider par Maxime : faut-il **écarter** ces sujets (« none ») plutôt que les dater ?
  **08/12 matin** : gladiolin contre Candida (étude parue dans Current Biology le 20/08/2026, republiée par ScienceDaily en
  décembre ; la fiche dit maintenant « parue en août 2026 »).
  **07/12 matin : 3 fiches sur 4** (superbilles d'or : article paru le 5/1/2026 ; saumons du Klamath : étude d'août 2026 ;
  gaz entre les étoiles : prépublication de juillet, Quanta du 30/10, republié par Wired le 6/12). Cause : Futura et Wired
  republient de vieux sujets avec une date de flux récente. Proposition (petite, sans ligne de consigne) : dans le texte
  lu par l'agent, repérer une date de parution d'étude (« published », « paru », DOI avec année) plus vieille de 2 mois
  et la donner au relecteur, qui choisit « none » ou ajoute « Étude parue en … » au chapô. À valider par Maxime car elle
  peut écarter des sujets.  la fiche « Biologie : une jeune barge
  rousse vole 13 560 km sans escale » raconte un vol d'**octobre 2022** (record déjà homologué), republié par Futura en
  décembre 2026. La date du flux est récente, donc rien ne l'arrête. Idée gratuite, sans ligne de consigne : une alerte
  au relecteur (ou un « none ») quand le chapô date l'événement principal de plus d'un an (« En octobre 2022, … ») ;
  ou, dans l'app, afficher « Retour sur » plutôt que la date. 1er cas : à surveiller avant d'agir. **06/12 matin : 2e cas possible** (à confirmer sur la source) : fiche sulthiame
  (apnée du sommeil), l'essai FLOW de phase 2 a été présenté dès 2024-2025 ; Les Numériques le présente en décembre 2026.

> 26/11, réponses de Maxime : statut « Lancé » → OUI (agent prêt, migration 026 à lancer par Maxime, app après validation de la maquette 113) ; budget → 8 résumés À venir par passage (fait) ;
> premières de vols habités → seulement les records MONDIAUX (fait, sujet clos) ; deux cartes → corrigées ;
> images des communiqués → acceptées si cohérentes (fait).

- **FAIT (02/12, validé par Maxime : propositions 1 et 2 appliquées)** — **DOUBLON publié** : les fiches « Mathématiques : un algorithme
  quantique fragilise certains cryptages, en théorie » (Nature, 2★) et « Cryptographie : une attaque d'Anthropic ne
  casse pas les codes post-quantiques » (MIT Technology Review, 1★) racontent la même chose et se contredisent en
  partie. Proposition 1 (suppression de fiche = majeure) : supprimer la fiche MIT TR et ajouter ce média aux
  « autres sources » de la fiche Nature. Proposition 2 (filtre gratuit, ~10 lignes dans `main.py`) : juste avant
  « ✓ retenu », comparer l'article aux fiches **retenues pendant le même passage** avec `doublons.indices()` ; à partir
  de 3 indices rares en commun (ici : Anthropic, ML-KEM, ML-DSA, réseaux…), le traiter comme un doublon (sans appel à
  Claude). Aujourd'hui, un article jugé au 1er tour puis publié au 2e tour (« fil plein ») garde ce premier jugement :
  c'est ce chemin qui a laissé passer le doublon. Coût : nul.

- **FAIT (02/12 soir : le lancement de `corriger-cartes.yml` a été accepté ce soir, les 5 corrections + 3 nouvelles sont appliquées, `fait: true`)** — ~~5 corrections de texte prêtes, non appliquées~~ (2e passage de suite où le lancement de
  `corriger-cartes.yml` est refusé à la tâche programmée). Elles sont **déjà écrites** dans
  `qualite/corrections_texte.json` (`fait: false`) : il suffit d'ouvrir GitHub → Actions → « corriger-cartes » →
  « Run workflow » (refaire = non), gratuit. Ou autoriser ce workflow pour la tâche. Les 5 corrections :
  1. fiche Ergo : « cela ne en fait pas » → « cela n'en fait pas » ;
  2. fiche puce multi-organes : « la propagation du tumeur » → « de la tumeur » ;
  3. carte Epsilon S (erreur de fond) : « Epsilon S doit prendre la suite de la fusée M-V, … retirée en 2006 » →
     « Epsilon S est une version améliorée de la fusée Epsilon, qui avait remplacé en 2013 la fusée M-V… » ;
  4. fiche Nature (01/12 soir) : limite sur OpenAI sans contexte → « D'autres entreprises d'IA, comme OpenAI,
     pourraient avoir trouvé des failles sans les rendre publiques. » ;
  5. carte New Glenn (01/12 soir) : phrase circulaire → « C'est le premier essai de l'atterrisseur lunaire de Blue
     Origin, qui doit se poser sans équipage. »
  (La correction IM-3 d'hier n'est plus utile : le programme a retiré la carte ce matin.)

- **Cartes de lancement parties sans « C'est arrivé »** : une carte ne devient « C'est arrivé » que si une
  fiche est publiée. Shenzhou-24 (25/11) est partie, mais aucune fiche n'a suivi (l'article sur l'astronaute pakistanais
  a été jugé « none », c'est une visite) : la carte reste affichée « prévue », au futur, pendant 7 jours. Proposition :
  quand la fiche du lancement (Launch Library) dit « Success », marquer la carte « Lancé » (statut nouveau, donc
  modification de l'app) avec une phrase courte. Coût : nul (pas d'appel à Claude).

- **nouveau (22/12 matin)** — **L'agent pourrait s'arrêter tout seul le 30 ou le 31 décembre** : 2,45 $ dépensés après
  43 passages, encore 19 passages d'ici le 31/12 à ≈ 0,055 $, soit **≈ 3,5 $ en fin de mois, juste au niveau de l'arrêt de
  sécurité (3,50 $)**. Si l'arrêt se déclenche, il n'y a simplement pas de nouvelle fiche jusqu'au 1er janvier (rien n'est
  cassé). Coût par passage normal. À décider par Maxime : ne rien faire (recommandé : au pire un ou deux passages sans
  fiche), ou réduire les résumés À venir par passage jusqu'au 31.
- **Budget du mois au-dessus de la cible** (25/12 soir : **2,86 $**, encore 12 passages, soit ≈ 3,6 $ : un ou deux passages bloqués possibles le 31/12 ; 25/12 matin : **2,79 $**, encore 13 passages, soit ≈ 3,5 $ : seul le dernier passage du 31/12 pourrait être bloqué ; 24/12 soir : **2,75 $**, encore 14 passages, soit ≈ 3,6 $ : toujours un ou deux passages bloqués le 31/12 ; 23/12 soir : **2,64 $**, encore 16 passages, soit ≈ 3,6 $ à ≈ 0,06 $ par passage : seul le dernier passage du 31/12 serait sans doute bloqué ; 23/12 matin : **2,57 $**, encore 17 passages d'ici le 31/12, soit ≈ 3,6 $ à ≈ 0,06 $ par passage : l'arrêt de sécurité de 3,50 $ jouerait vers le 31/12 ; 22/12 soir : **2,51 $** pour 2,30 $ visés ; au rythme actuel (≈ 0,057 $ par passage), ≈ 3,5 $ le 31/12 : l’arrêt de sécurité de 3,50 $ pourrait bloquer le tout dernier passage du mois ; 06/12 soir : **0,66 $** pour un rythme visé de 0,42 $, soit ≈ 3,4 $ en fin de mois à ce rythme, juste sous l’arrêt de 3,50 $ ; 01/12 matin : nouveau mois, **0,06 $** après le premier passage de
  décembre, cible toujours 2,30 $ ; la décision reste à prendre avant fin décembre ; bilan de novembre, 30/11 soir : **2,94 $** dépensés pour 2,30 $ visés, sous l'arrêt de 3,50 $ ; 30/11 matin : **2,89 $**, fin du mois ce soir, sous l'arrêt de 3,50 $ ; 29/11 soir : **2,85 $** pour 2,30 $ visés ; 29/11 matin : 2,81 $ ; les passages coûtent
  maintenant ≈ 0,05 $, donc ≈ 2,9 $ attendus le 30/11 au soir, sous l'arrêt de 3,50 $. Pour décembre, une cible de
  ≈ 3 $ correspondrait au rythme actuel). Historique : 2,57 $ dépensés le 26/11 pour 2,30 $ visés sur le mois
  (≈ 0,075 $ par passage, 2 passages par jour : ≈ 3,2 $ attendus fin novembre, sous l'arrêt de sécurité de 3,50 $).
  Rien d'anormal par passage. À décider par Maxime : relever la cible à ≈ 3 $, ou réduire les résumés À venir
  (15 par passage, ≈ 0,022 $, soit 30 % du coût) maintenant que le rattrapage des anciennes cartes est presque fini
  (3 cartes futures sans résumé).

- **CLOS (27/11, Maxime : « je préfère la diversité »)** — **Le plafond par famille préfère un 1★ à un 2★** : le 27/11 matin, 5 articles à 2★ (implants cérébraux
  dans Nature Medicine, lacs sous la mer Rouge, jet de trou noir vu par l'EHT, disque de roche vaporisée, maladie du sang)
  ont été écartés car leur famille était au plafond, et 2 articles à 1★ (micropuce UV, orques) ont été publiés. Idée :
  laisser un 2★ dépasser le plafond quand le seul autre candidat est à 1★ (aujourd'hui l'exception commence à 3★).
  Modifie la sélection (équilibre des domaines) : à décider par Maxime. Coût : nul.

- **Secret `SUIVI_TOKEN` : FAIT (le repo privé se remplit : « 4 sources copiées » le 08/12 matin). RESTE : donner l'accès du repo privé à la tâche (08/12 matin : toujours refusé) — action de Maxime, 2 min, gratuit** —
  **nouveau (29/11)** : même avec ce secret, la tâche programmée du suivi qualité n'a **pas accès** au repo privé
  `novastem-suivi` (accès refusé : il n'a pas été ajouté à la tâche). À faire aussi : dans une nouvelle conversation sur
  claude.ai, demander d'ajouter les repos `Application-science` ET `novastem-suivi` à la tâche de suivi qualité (une tâche
  ne peut pas s'ajouter un repo elle-même ; il faut la recréer depuis cette conversation). Détail du secret : le journal du 27/11 soir dit
  « secret SUIVI_TOKEN absent, aucune copie privée ». Sans lui, les textes sources et les lectures ne sont pas copiés
  dans `novastem-suivi`, et l'exactitude des fiches ne peut pas être vérifiée sur la source (pages bloquées ici).
  À faire : créer un jeton GitHub (accès en écriture au seul repo `novastem-suivi`), puis l'ajouter dans
  Settings → Secrets and variables → Actions → New repository secret, nom exact `SUIVI_TOKEN`.

## Idées d'amélioration de l'application (justifiées par les données)

- **nouveau (11/12 matin)** — **À venir : les jeux vidéo prennent les places de la semaine** : ce matin, les 2 seules
  nouvelles cartes sont des sorties de jeux (The Duskbloods, Resident Evil Veronica), annoncées aux Game Awards, puis le
  plafond de 8 nouvelles cartes par semaine a refusé un lancement spatial (« la Chine lance un satellite de
  cartographie »). Idée gratuite (programme, sans ligne de consigne) : au plus 2 sorties de jeux par semaine dans ce
  plafond, pour garder la place aux événements scientifiques. À surveiller sur les prochains passages avant de décider.
  Détail lié : une sortie de jeu en boutique reçoit le lieu « En ligne » (Duskbloods) ; mieux vaut « Sur Switch 2 ».

- **nouveau (10/12 matin)** — **Image libre d'une autre génération du modèle** : la fiche Hyundai Nexo (record de 1 469 km
  avec la nouvelle Nexo) montre « 2022 Hyundai Nexo interior » (Wikimedia Commons), l'intérieur de l'ancienne génération.
  Pas faux (même modèle) mais pas la voiture du record. Idée gratuite : pour une photo libre de véhicule, écarter un
  fichier dont le nom porte une année antérieure de plus d'un an à la fiche (petit filtre dans `images.py`). 1er cas.

- **nouveau (10/12 matin)** — **Annonce d'entreprise mêlée à un essai officiel** : fiche Neuralink : le chapô accolait la
  démonstration du bras (étude exploratoire CONVOY) à l'essai pivot LINK autorisé par la FDA, qui porte sur autre chose
  (contrôle d'appareils numériques). Corrigé à la main. Rejoint « Chapô plus affirmatif que la fiche » (récurrent).

- **nouveau (08/12 matin)** — **Le filtre de l'encadré « En chiffres » retire les chiffres avec marge d'erreur** : la fiche
  du micro-levier quantique a perdu son seul chiffre clé, « 1,07 ± 0,04 » (compté comme deux nombres), et s'est retrouvée
  sans encadré. 1er cas : à surveiller ; s'il revient, petite correction du programme (garder la valeur centrale,
  « ≈ 1,07 », en retirant « ± … » avant le contrôle).
- **nouveau (08/12 matin)** — **Fiches de physique fondamentale trop techniques** (suite du 04/12) : fiche micro-levier
  (« état comprimé », « optomécanique », « classique et conditionnel », titre incompréhensible : Clarté 0,75/2) ;
  réécrite à la main. Idée : ajouter « comprimé / optomécanique / conditionnel » à la liste des mots de jargon que le
  relecteur doit expliquer (liste du programme, pas de ligne de consigne).
  **12/12 soir : 3e cas** — fiche skyrmions (Nature Communications) : titre « lumière topologique… milieu aléatoire »,
  « inhomogénéités d'indice de réfraction », « biréfringents », aucun mot à connaître (Clarté 0,5/2, note 5,5). Comme
  le programme n'a pas de liste de mots de jargon, idée concrète et courte : une petite liste (topologique, skyrmion,
  biréfringent, indice de réfraction, optomécanique, comprimé, décalage vers le rouge…) ; si un de ces mots apparaît
  sans être dans « mots » ni expliqué entre parenthèses, alerte « jargon » au relecteur. Aucune ligne de consigne.

- **nouveau (07/12 matin)** — **Erreurs reprises d'un média secondaire** : ce matin, première vérification complète sur les
  sources : 4 fiches sur 4 avaient au moins une erreur, presque toutes venues du média lu (Futura : « KAIST » au lieu de
  KIST ; « jamais atteint ») ou d'un raccourci du rédacteur (« gaz chaud », « sans chiffre donné »). Idée : quand l'article
  du flux cite un communiqué (EurekAlert, site d'université), le lire aussi et le donner en priorité au rédacteur ; et
  ajouter le secret `SUIVI_TOKEN` pour que le suivi qualité lise le texte exact lu par l'agent.

- **nouveau (05/12 matin)** — **Défauts signalés par le programme mais laissés après la relecture** : ce matin, la
  fiche des mini-cerveaux en orbite est partie avec 2 alertes encore ouvertes (« nombres absents des sources : 2024 » et
  « répétition entre comment ça marche et comment le sait-on ») ; la carte du transport maritime aussi (« 2025 » absent,
  répétition). La répétition a été corrigée à la main en base ; la date « mars 2024 » n'a pas pu être vérifiée (source
  non lisible ici). Idée gratuite (pas d'appel en plus, pas de consigne en plus) : quand une alerte « nombre absent des
  sources » reste après la relecture, la noter dans la ligne `##[warning]` du journal, pour que la fiche soit vérifiée en
  priorité. Une suppression automatique de la phrase serait plus risquée (elle peut retirer la réponse à la question).
  À décider par Maxime.
- **Un sujet santé publié dans le fil Technologies** (**05/12 matin : 2e passage de suite** : l'outil d'IA qui repère
  les cancers du rein, Université de Cambridge, pré-noté 2★ health, publié en Technologies `ai_software`). 04/12 soir : l'implant cérébral qui fait chanter
  une patiente atteinte de SLA (Futura Sciences, rubrique santé, pré-noté **3★ health**) est publié en Technologies,
  thème `tech_other`, 2★. Un lecteur qui a choisi « Santé » ne le verra pas dans ses filtres. Le cas revient (implants, outils d'IA médicaux) ; idée gratuite : classer en « les deux » une fiche
  Technologies dont la présélection disait `health`. À décider par Maxime (choix de classement).
- **nouveau (04/12 soir)** — **Fiches d'astrophysique trop techniques** : fiche étoiles à neutrons (Nature Astronomy,
  1★) : « excentricité 0,9924 » sans repère (0 = cercle, près de 1 = très allongée), « recul de Blaauw », « mouvement
  propre », « familles de solutions » ; le système n'est jamais nommé. Clarté 1/2. Même tendance que MedGemma ce matin
  (jargon IA). Idée sans consigne nouvelle : alerte au relecteur quand un mot de la liste `JARGON` (à créer, 20 mots
  courts : excentricité, spin, mouvement propre, F1, MoE…) apparaît sans parenthèse ni « c'est-à-dire ». À essayer si le
  défaut revient au prochain passage.
- **nouveau (04/12 matin)** — **Faux doublons dans le contrôle du passage** : ce matin, 2 articles sans aucun rapport
  **13/12 matin : 3e cas** : « Vénus a peut-être été un monde d'eau » (ScienceDaily, 1★) écarté comme doublon du
  plastique isolant, indices « date, december, share, source, summary » (en-tête de page ScienceDaily). **Fait en
  autonomie** : ces en-têtes et les mois anglais sont ignorés (`doublons.py`). Si un 4e cas arrive, appliquer l'idée
  ci-dessous (ne compter que les indices présents aussi dans le titre ou le résumé français).
  avec la fiche « wallabies » ont été écartés comme « doublon du passage » (un drone militaire Boeing et « Une vieille
  arme contre le paludisme pourrait à nouveau marcher », pré-noté 2★, Science News). Probable cause : les mots anglais à
  majuscule (débuts de phrase, mentions de crédit photo) comptent comme « indices rares », car la rareté est mesurée sur
  des fiches en français. Le journal affiche maintenant les indices en cause (correction de ce matin) ; si le cas revient,
  petite correction possible : ne compter que les indices présents aussi dans le titre ou le résumé français de la fiche.
  **04/12 soir** : le drone Ghost Bat a eu sa fiche ce soir ; aucun faux doublon ce soir. Toujours à surveiller.
- **nouveau (04/12 matin)** — **L'objet du sujet pas nommé ou le « pourquoi » oublié** : fiche du muscle : le muscle
  (pyramidal) n'est jamais nommé ; fiche wallabies : la raison du transport (réserve de viande fraîche, dans le titre de
  la source) n'est pas dite. Cas isolés pour l'instant, à surveiller.
- **nouveau (03/12 soir, mis à jour 06/12 soir)** — **Chapô plus affirmatif que la fiche** : 06/12 soir, c'est le **titre** qui
  devient plus affirmatif : la relecture des titres a changé « des tombes mayas **suggèrent** des liens » en « **révèlent** »
  (1 seul cas sur les 16 derniers passages : pas de filtre pour l'instant ; si ça revient, refuser au programme un titre
  simplifié qui perd « suggère / pourrait / possible / chez la souris »).
  Avant : fiche dengue : le chapô dit « des moustiques
  porteurs de Wolbachia **ont fait nettement reculer** la dengue », alors que le paragraphe « Wolbachia explique-t-elle à
  coup sûr la baisse ? » répond « Pas encore ». Même tendance le 02/12 (batterie, chapô publicitaire). Idée sans consigne
  nouvelle : quand la fiche a un bloc `cause_ou_lien`, alerte au relecteur si le chapô emploie un verbe de cause
  (« fait reculer », « réduit », « guérit », « provoque ») sans « serait / semble / est associé ». À reconsidérer si le
  défaut revient au prochain passage (une seule fiche ce soir).

- **nouveau (03/12 matin)** — **Titres de cartes À venir sans nom** : « Fusées : une jeune entreprise teste son premier
  petit lanceur » (Latitude, Zéphyr), « une jeune entreprise chinoise teste sa nouvelle fusée » (Gravity-2), « la Chine
  teste une nouvelle fusée privée » (Hyperbola-3), « une entreprise américaine » (01/12 soir). Le lecteur ne peut pas
  distinguer les cartes ni chercher le nom. Idée gratuite, sans consigne : si le titre d'une carte ne contient ni le nom
  de la fusée ni celui de l'entreprise (donnés par le calendrier), l'ajouter (« Fusées : Latitude teste Zéphyr, son
  premier petit lanceur »), petit filtre dans `a_venir.py`. Pourrait être la prochaine correction mineure.

- **nouveau (02/12 soir)** — **Cartes À venir : la date-butoir affichée comme une vraie date** : quand le calendrier
  des lancements ne donne qu'un « avant fin décembre 2026 », 12 cartes sur 50 écrivent « La date du 31 décembre 2026
  est une estimation ». Le lecteur croit à un jour précis. Idée gratuite, sans consigne : quand la carte est en
  précision « avant » et que la limite cite le dernier jour du mois, remplacer « le/du 31 décembre 2026 » par
  « fin décembre 2026 » (petit filtre dans `a_venir_blocs.py`). Pourrait être la prochaine correction mineure.

- **nouveau (02/12 soir, mis à jour 10/12 matin : 2e cas)** — **Date d'une limite qui contredit la carte** : 10/12 matin,
  **13/12 matin : 3e et 4e cas** (Themis : « 31 décembre 2026 » alors que la carte dit fin 2027 ; Starship vol 17 :
  « 31 mars 2027 » pour fin 2027), corrigés à la main. **Fait en autonomie** : `a_venir.py` remplace désormais l'ancienne
  date écrite dans le résumé quand la date de la carte change. Rien à décider.
  carte Vega-C IRIDE : l'agent a avancé la date du 31/12 au 23/12, mais la limite disait encore « La date du 31 décembre
  2026 n'est qu'une estimation » (corrigé à la main). Cause : quand la date change (`a_venir.py`, `_changement`), le
  résumé à blocs n'est pas touché. Idée gratuite : à chaque changement de date, remplacer dans les blocs l'ancienne date
  écrite en toutes lettres par la nouvelle (une dizaine de lignes, aucun appel à Claude). Pourrait être la prochaine
  correction mineure si un 3e cas apparaît. 1er cas : carte Astra Rocket 4 : la carte dit « avant
  fin mars 2027 », la limite parlait du « 31 janvier 2027 » (corrigé à la main ce soir). Idée gratuite : alerte au
  relecteur quand une date écrite dans la carte n'est ni la date de l'événement ni une date des sources. 1er cas : à
  surveiller.

- **nouveau (02/12 matin)** — **Limite qui contredit la fiche** : fiche Ergo (Amazon) : le paragraphe donne les scores
  (« deuxième sur DeepSWE, avec 74,2 ») et la limite dit « sans scores publiés dans les documents remis à la presse ».
  Le lecteur ne sait plus quoi croire. Idée gratuite, sans consigne : alerte au relecteur quand une limite dit « sans
  score / aucun chiffre / ne donne aucune valeur » alors que la fiche contient un nombre dans un paragraphe. À valider
  si le cas revient (1er cas).

- **RÉSOLU de lui-même (02/12 soir : l'étape a bien tourné, 122 vidéos examinées, 8 refusées à raison)** — **Étape « Vidéos officielles » plantée** (« JSONDecodeError: Expecting ',' delimiter ») :
  le passage a continué (bon), mais aucune vidéo n'a été cherchée pour les 46 fiches récentes sans vidéo. Idée
  gratuite : réessayer une fois la lecture de la réponse, ou ignorer seulement la ligne fautive. À surveiller : si
  l'erreur revient au prochain passage, la correction devient un petit correctif du programme.

- **nouveau (02/12 matin)** — **Vitesse moyenne recalculée de travers** (fiche Lucid : « 38,5 km/h » pour 1 002,98 km
  en 27 h 07 min, soit ≈ 37 km/h). Peut venir de la source (non lisible ce matin). 1er cas : à surveiller.

- **nouveau (01/12 soir)** — **Texte publicitaire des fiches de fusées dans les cartes À venir** : la carte IM-3 reprend
  « conçue et fabriquée par SpaceX pour transporter de manière fiable et sûre… », tiré de la description de la fusée
  (Launch Library). Idée (mineure, à faire si ça revient) : ne pas passer la description de la fusée au rédacteur, ou
  retirer les phrases contenant « fiable et sûr », « leader », « de pointe ».

- **nouveau (01/12 matin)** — **Une annonce d'entreprise devient une carte À venir** : « Anthropic repousse … son
  prochain modèle Claude » (Journal du Geek) est une nouvelle, pas un événement daté : date « janvier 2027 » au mois
  près, rien à suivre ni à regarder ce jour-là, et un paragraphe sur Sam Altman sans lien avec la carte. Le titre
  disait « la sortie » alors que le texte parle de l'entraînement (corrigé en base ce matin). Idée : n'accepter une
  carte « sortie » d'IA que si un produit et une date de disponibilité sont annoncés ; sinon, l'article peut devenir
  une fiche ou être ignoré. Petit filtre du programme (type « sortie » + précision « mois » + aucune date de
  disponibilité), à décider par Maxime car il change ce qui entre dans À venir.

- **nouveau (30/11 soir)** — **Sujets à 3★ bloqués « en attente d'une version lisible »** : ce soir, le seul sujet à 3★
  de la présélection (essai mondial d'un médicament contre le cancer du poumon comparé au Keytruda, STAT News) n'a pas de
  fiche : l'article est payant (1 827 caractères lus). 16 sujets attendent ainsi une version lisible ; Shenzhou-24 (4★)
  n'en est jamais sorti. Idée (gratuite si c'est un tri) : après 2 passages d'attente, chercher le même sujet dans les
  autres flux déjà lus (titres proches) et rédiger depuis cette autre source ; sinon l'abandonner. À décider par Maxime.


- **nouveau (30/11 matin)** — **Un passage entièrement « santé »** : ce matin, les 4 fiches touchent la santé (cœur,
  nerfs, lecture du cerveau, écoute du cœur), car les 2 fiches Technologies sont des « wearables » médicaux et le plafond
  ne compte que la famille de chaque fil. Les 7 derniers jours montrent déjà health à 26 % en Sciences. Idée (gratuite,
  petit tri) : dans un même passage, pas plus de 2 fiches sur le même grand sujet tous fils confondus (santé, espace…),
  en prenant le candidat suivant (ce matin : trou noir 2★ ou robot UBTech 2★). Modifie l'équilibre éditorial : à décider
  par Maxime. 1 seul cas : à surveiller (30/11 soir : 0 fiche santé sur 4, mais 2 sur 4 touchent l'espace).

- **nouveau (29/11 soir)** — **Sujets à 3★ ratés dans la semaine** (contrôle du dimanche) : « preuves de l'hypothèse de
  Riemann revendiquées grâce à l'IA » (Nature, Science News, The Guardian) et « lâchers de moustiques contre la dengue »
  (Science) n'ont pas de fiche, alors que 33 fiches ont été publiées (la plupart à 1 ou 2★, 3 fiches à 1★ ce soir).
  Le contrôle les trouve, mais rien ne les rattrape. Idée (majeure, coûte ≈ 0,01 $ par fiche) : le dimanche soir, passer
  les sujets « ratés » du contrôle en tête de la présélection du passage suivant, s'ils ont moins de 7 jours. À décider
  par Maxime.

- **nouveau (29/11 soir)** — **À venir : presque que des fusées** : sur les 14 cartes touchées ce soir, 11 sont des
  lancements (« Fusées : … », « Chine : une nouvelle fusée… »). Les lecteurs Santé, Vivant ou Technologies n'ont presque
  rien à venir. Idée : un plafond de lancements (ex. la moitié des cartes de la semaine) et plus de sources d'événements
  hors espace (essais cliniques avec date de résultat, salons tech, éclipses, décisions d'autorisation). Gratuit si
  c'est un tri ; à décider par Maxime (choix éditorial).

- **nouveau (29/11)** — **Fiches sans vraie limite** (**08/12 matin : 8e passage ; les 4 fiches n'ont qu'une limite ; Limites 0,51 en glissante, toujours le critère le plus faible ; l'alerte « 1 seule limite » au relecteur reste l'étape suivante proposée** ; **07/12 matin : 6e passage ; fiche du gaz sans bloc « Limites », 2 fiches à une seule limite (dont une passe-partout) ; Limites 0,55 en glissante, en baisse** ; **06/12 soir : 5e passage de suite ; 2 fiches sur 4 à une seule limite (Tianwen-2 : une étape à venir ; carte de la matière : prépublication) et une limite « la source ne donne aucun avis indépendant » (avion) ; Limites 0,66 en glissante (0,70 ce matin)** ; **06/12 matin : 2 fiches sur 4 n'ont qu'une limite (point rouge, Insta360) ; la carte Vikram-I n'a que deux limites passe-partout (« date approximative », « déroulé non détaillé dans les sources ») ; Limites 0,70 en glissante, stable depuis 4 passages : la consigne du 02/12 ne suffit pas, une alerte du programme « 1 seule limite » au relecteur serait l'étape suivante, sans ligne de consigne** ; **05/12 soir : forage laser sans bloc « Limites » (ses vraies limites sont dans « Comment sait-on… »), les 3 autres fiches n'ont qu'une limite ; Limites 0,70 en glissante** ; **03/12 matin : 4 fiches sur 4 ont un bloc « Limites » après la consigne du 02/12, mais 2 limites répètent le chapô** ; **02/12 soir : 2 fiches sur 4 sans aucun bloc « Limites »** : Gaia, sonde échographique du rein ; Limites reste le critère le plus faible, 0,56 en moyenne glissante) : ce matin, la fiche géologie (« la tectonique *aurait* démarré… »,
  étude qui dit « may have ») n'a aucun bloc « Limites », et la seule limite de la fiche ADN est un projet de l'équipe
  (« L'équipe veut encore augmenter la capacité… », que le programme signale déjà comme « limite générale » mais garde).
  **Récurrent depuis le 29/11 soir** (fiche forêts : seule limite « L'estimation repose sur des données satellitaires »,
  signalée « limite générale » par le programme mais gardée ; 2 passages sur 4). À faire au prochain cas : quand une limite commence par « L'équipe veut / prévoit /
  souhaite », la déplacer vers « Et après ? » au lieu des limites (petit filtre, aucune ligne de consigne).
  **17/12 soir : cas revenu** (« Rivian prévoit de l'ouvrir à tous les modèles… d'ici mi-2027 ») : **fait** sous forme
  d'alerte au relecteur (« limite qui est un projet »), plus sûre qu'un déplacement automatique. Limites : 0,51 en
  glissante, toujours le critère le plus faible.

- **nouveau (29/11)** — **Chiffres « de culture générale » dans l'encadré** : « 85 % de la matière de l'univers est
  invisible » (fiche Webb ce matin), chiffres de MESSENGER dans la fiche BepiColombo (28/11) : l'encadré prend des
  chiffres vrais mais qui ne sont pas ceux de l'étude. Les ordres de grandeur sans nombre sont maintenant retirés
  (correction du 29/11) ; pour ceux-là, un filtre serait trop risqué : à surveiller. **Mis à jour 01/12 matin** :
  3e cas (« 6 heures » d'une autre équipe le 30/11 matin ; ce matin « 1 millionième : consommation du cerveau par
  rapport aux IA » dans la fiche des neurones de Princeton, un chiffre général, pas un résultat de l'étude). Idée
  simple, sans allonger la consigne : que le relecteur retire de l'encadré un chiffre qui ne décrit pas l'étude
  (une ligne à remplacer dans `CONSIGNE_RELECTURE`, pas à ajouter). À valider si le cas revient. **03/12 matin** : les constantes (« 0 K, zéro absolu ») et décomptes de catégories (« 2 voies ») sont maintenant retirés par le programme. **04/12 matin** : 4e cas (« Plus de 4 milliards d'années | Époque des processus à l'origine des premières briques du vivant », fiche Bennu) : le cas revient, la ligne de relecture proposée ci-dessus devient utile (à valider par Maxime).

- **Fait le 20/12 soir** (badges corrigeables par le suivi qualité ; les deux fiches ci-dessous corrigées en « Prototype ») — **Corriger aussi le badge des fiches déjà publiées** : `corriger_cartes.py` ne change que les textes ;
  les fiches « Batteries : un nouvel électrolyte… -50 °C » (28/11) et « Prothèses : une main bionique… » (26/11) affichent
  « En vente » (vert) alors que ce sont un essai de labo et un essai à domicile. Idée : permettre une entrée
  `{"table": "advances", "champ": "type_etude", …}` dans `corrections_texte.json` (petit ajout au programme, gratuit), ou
  corriger les 2 lignes à la main dans Supabase (Table Editor → advances → colonne type_etude → « prototype »).

- **Cartes À venir fondées sur des fuites** : la carte « Apple : trois nouveaux iPhone attendus au
  printemps » (28/11, 3★) ne repose sur aucun événement annoncé (« la date n'est pas confirmée », prix « issus de
  fuites »). Idée : dans l'app, un petit libellé « Rumeur » quand la précision est « mois » et qu'aucune date
  officielle n'existe, ou ne créer la carte qu'une fois l'événement annoncé. 1 seul cas : à surveiller.

- **Missions spatiales scientifiques classées en Technologies** (2e cas le 30/11 soir : une mesure de physique du SLAC,
  impulsions de rayons X, publiée en Technologies « tech_other » ; le rédacteur y a ajouté « Aucun produit ni calendrier »,
  limite sans objet pour une mesure) : le 28/11 matin, BepiColombo (sonde
  scientifique ESA-JAXA, 3★) a été publiée dans le fil Technologies (« satellites ») alors que la famille Espace était au
  plafond en Sciences. Ce n'est pas faux (fil « aérospatial »), mais l'utilisateur qui suit l'Espace ne la verra pas
  dans Sciences. Idée : dans l'app, montrer aussi les fiches « satellites / aerospace » du fil Technologies dans le
  filtre Espace (modification de l'app : à décider par Maxime). 1 seul cas : à surveiller.

- **Chiffre répété entre l'encadré « En chiffres » et le texte** (7 passages de suite le 28/11 soir : 3,52 km, 24 équipements ; avant : 29 %, 4 îles,
  3 synchrotrons, 21 novembre ce matin) : le relecteur est déjà alerté mais corrige rarement. Une correction
  « programme » possible serait de retirer de l'encadré une ligne dont la valeur est déjà dans le chapô ; mais cela
  viderait souvent l'encadré, qui a fait gagner beaucoup de points depuis le 25/11. À discuter : on peut aussi accepter
  la répétition (l'encadré sert de résumé visuel) et ne plus la compter comme défaut.

- **Expliquer le jargon des fiches IA** : la fiche cyclones (27/11 soir) laisse « prédicteurs physiques »,
  « deep learning brut », « mécanisme d'attention » sans explication (Clarté 1/2). Le fil Technologies a déjà une
  liste « mots » vide sur cette fiche : l'app pourrait afficher les définitions au toucher si l'agent les remplit
  (idée à surveiller sur d'autres fiches IA avant d'agir).
  **04/12 matin** : fiche MedGemma 2 : SQL, FHIR, E4B, 26B MoE, score F1, MedAgentBench, « GPU 16 bits » sans
  explication (Clarté 1/2) ; 3e fiche technique en 3 jours (photonique 03/12, paclitaxel 03/12). Le cas se confirme :
  afficher les définitions de la liste `mots` au toucher, ou faire retirer par le relecteur les noms de bancs d'essai.

- **Images** (06/12 soir : 0 sur 4, 3e passage de suite, aucune photo sûre de Tianwen-2 ; 05/12 soir : 0 sur 4 encore ; mis à jour 01/12 matin : 0 sur 4, **5e passage de suite** ; 1 image de communiqué écartée (photo d'agence), 3 « pas de chose précise » ; 30/11 soir : 0 sur 4, 4e passage de suite ; une image de communiqué écartée sans raison écrite dans le journal ; 30/11 matin : 0 sur 4, une photo de chercheurs en blouse écartée à raison ; 29/11 soir : 0 sur 4, 8 vidéos refusées à raison ; 29/11 matin : 0 sur 4 ; 28/11 soir : 1 sur 3 ; 28/11 matin : 1 sur 4, image du communiqué ESA/Webb, la première depuis 6 passages ; avant : 0 sur 2 le 27/11 soir, 5e passage de suite) : 0 fiche sur 4 avec photo le 25/11 au soir, 0 sur 4 le 26/11 au matin, 0 photo
  le 26/11 au soir (1 image tirée d'une vidéo ESA) (« pas de chose
  précise et nommée à montrer » pour chaque fiche). Récurrent : piste à étudier, par exemple accepter l'image fournie
  par l'organisme de recherche (communiqué, revue en accès libre) quand sa licence le permet, ou une illustration par
  famille dans l'app quand il n'y a pas d'image.
- **Premières de vols habités** (mis à jour 26/11 soir) : trois passages de suite sans fiche sur Shenzhou-24 / premier astronaute
  pakistanais (pré-noté 3★). La règle « événement → none » l'écarte. À discuter avec Maxime : faut-il une fiche
  Technologies (1 ou 2★) pour une « vraie première » de vol habité (nouveau pays, record de durée) ? Ce serait une
  phrase à remplacer dans l'exception « engins », pas une règle en plus. Ce soir, le sujet est pré-noté 4★ (3 sources) mais
  reste « en attente d'une version lisible » (article BBC de 680 caractères) : il risque de ne jamais passer.
- **Deux cartes à corriger** (Dream Chaser corrigée le 26/11 ; reste Ariane 64, passée) : la carte Ariane 64 (24/11, passée) annonce des « satellites Internet européens »
  alors que ce sont des satellites Amazon Leo (américains) ; la carte Dream Chaser dit l'Atlas V « retirée » (elle vole
  encore). Correction ponctuelle des deux textes en base (petite tâche de `corriger_cartes.py`, sans appel payant).
- **Intertitre passe-partout** (absent le 27/11 matin) : 2 fiches sur 4 ce soir affichent « Comment le sait-on ? » (le rédacteur
  n'a pas écrit de question). Si cela revient, le programme pourrait retirer le bloc ou reprendre la question du profil
  adaptée au sujet ; à surveiller avant d'agir (1 seul passage).
- **FAIT (27/11)** — Carte Terran R corrigée en base (3 remplacements, toujours en place le 27/11 soir).
- **Ligne « En pratique » pour les directs** : la carte Gaia DR4 vient d'une page ESA « Watch live », mais
  n'a aucune ligne « En pratique » (où et à quelle heure regarder). À surveiller sur d'autres cartes avant d'agir.
