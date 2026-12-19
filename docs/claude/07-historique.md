# 07 — Historique du projet (grandes étapes)

Une ligne par étape, la plus récente en bas. Détail jour par jour : `docs/JOURNAL.md` (jusqu'au 09/11) puis
`qualite/journal.md` (chaque passage depuis le 25/11) et l'historique Git. **Claude ajoute une ligne datée ici
après chaque changement important.**

## Octobre 2026 — construction et publication

- 18/10 — Phase 0 : ménage du premier essai (ancien repo archivé, ancien Supabase supprimé), repo public
  `Application-science`, projet Supabase, clé Anthropic + limite de dépense.
- 18/10 — Phase 1 : table `advances`, index, lecture publique (RLS). Phase 2 : agent Python (Haiku par défaut, anti-doublons,
  sorties JSON garanties). Phase 3 : maquettes, nom **Novum**, logo « No 102 » (case du nobélium), fils Sciences et
  Technologies, images libres seulement.
- 19/10 — Phases 4 à 8 : app Flutter compilée dans le cloud (web + APK), onglets par période, filtres, tri, favoris,
  thème sombre, 20 langues (traduction sur le téléphone par ML Kit), icône, clé de signature fixe, notifications Firebase.
- 19/10 — Agent automatique 2 fois par jour via **cron-job.org** (l'horaire de GitHub ne se déclenchait pas).
- 20/10 — Nouvelle marque **NovaSTEM** (recherche INPI/TMview), mention IA (AI Act), compte Play Console vérifié.
- 21-23/10 — Statistiques anonymes, nouveau barème d'étoiles, écran Notifications, résumé en 3 parties, onglet
  Vocabulaire, nouvelle stratégie des sources (≈ 160 puis 180 sources), contrôle de la semaine, envoi automatique
  sur Google Play (tests internes), onglet Nouveautés.
- 24/10 — **Test fermé ouvert** sur Google Play (version 1.0.40, 12 testeurs, France, Belgique, Canada).
- 31/10 — Traductions faites par l'agent, familles élargies, plusieurs sources par avancée, nouvel accueil « magazine ».

## Novembre 2026 — qualité, pubs, vidéos

- 01-03/11 — Onglet **À venir** (événements), infos pratiques, plusieurs sources.
- 03-05/11 — Rédaction en deux temps (réécriture + relecture), traitement par lot (−50 %), essais A/B des consignes,
  budget fixé à **2 € par mois** (04/11), `economie.py`.
- 07-08/11 — **Publicités AdMob** (scénario D, format B) et achat « Retirer les annonces » ; vidéos officielles à
  l'appui des fiches ; bilan qualité sur 15 jours (6,7 → 7,7 / 10).
- 09-10/11 — Statistiques sans robots ; traductions des événements À venir.
- 17-18/11 — Onglet **Soumettre** et boîte à idées (propositions des lecteurs, mode administrateur, sécurité).
- 25/11 — Résumé **« à blocs »** (chapô, En chiffres, questions, limites) pour les fiches et les cartes À venir.
- 25/11 — Lancement du **suivi qualité automatique** (tâche programmée après chaque passage, `qualite/`).

## Décembre 2026 — vérification des sources, stratégie, vidéos

- 02/12 — Fusion des doublons et corrections de texte via le workflow gratuit `corriger-cartes`.
- 04/12 — Vidéo tardigrade (3D Blender).
- 06/12 — Décision : le suivi qualité **vérifie chaque fiche sur ses sources** et corrige (priorité n° 1).
- 07/12 — Repo privé `novastem-suivi` alimenté par l'agent (secret `SUIVI_TOKEN`) ; études vidéo (styles, de la vidéo à
  l'installation) ; moteur vidéo 2D, mascotte Nova.
- 08/12 — **Stratégie 2027** (7 études) ; sauvegarde hebdomadaire de la base ; correctif de l'agent (lecture limitée à
  1 000 lignes).
- 10/12 — Vidéo quasi-lune en FR et EN ; voix FR Edge Rémy.
- 11/12 — Test de 3 formats de vidéo ; bandeau de fin « tape NovaSTEM dans Google Play » ; liens suivis `app.html` ;
  migration 027 (fidélité J1/J7/J30) ; banc d'essai des voix → **Gemini Puck** ; option B pour le statut de commerçant.
- 12/12 — Signature vidéo permanente (version B) ; Puck aussi en anglais.
- 13/12 — Vidéos en **2,5D** (moteur 3D maison en C, effets de cinéma), 6 vidéos de janvier FR + EN ; dates au lieu
  de « aujourd'hui / demain ».
- 14/12 — Le projet Claude est perdu ; les tâches programmées sont désactivées.
- 15/12 — Toute la mémoire du projet est mise dans le repo : `CLAUDE.md` + `docs/claude/`.
- 15/12 — Précisé par Maxime : app **en production** sur Google Play ; vidéos publiées **via Metricool**.
- 15/12 — Tâches programmées recréées ; nouvelle règle vidéos : sujets, puis vidéos validés par Maxime avant publication.
- 15/12 — 6 nouvelles vidéos (12 versions FR/EN) fabriquées et envoyées à Maxime pour vérification ; janvier inchangé, nouvelles vidéos à partir de février.
- 15/12 — Accord de Maxime : les 6 vidéos programmées dans Metricool (03, 08, 13, 18, 23/02 et 03/03), descriptions avec question pour les commentaires.
- 16/12 — Suivi qualité : titre simplifié refusé s'il garde les mêmes noms propres (`titres.py`) ; 23 corrections de fiches.
- 16/12 soir — Suivi qualité : `corriger_cartes.py` accepte un `id` (corriger une seule fiche quand la phrase existe ailleurs) ; 21 corrections de fiches (dont 2 erreurs de fond sur la fiche Galleri).
- 17/12 matin — Suivi qualité : carte The Duskbloods faussée par un article sur Squadron 42 (date, fausse alerte « reporté ») ; réparée et garde-fou ajouté dans `a_venir.py` (nom propre de la carte exigé dans l'article) ; `corriger_cartes.py` répare aussi les champs d'une carte ; 22 corrections de fiches.
- 17/12 soir — Suivi qualité : 30 corrections de fiches (dont « Mercedes constructeur américain », 1 604 ch, étude ADN de juin datée, signal GJ 725A capté une seule fois) ; filtre doublons : mots d'habillage nature.com ignorés ; alerte au relecteur pour une « limite » qui est un projet.
- 17/12 soir — Étude « faire beaucoup plus de vues » : les 3 premières secondes décident (Instagram : 23-35 % de zappeurs → ≈ 1 300 vues, plus de 60 % → 24-144) ; pistes « Devine ! », « Qui gagne ? » (physique simulée), vidéos de 15-25 s qui bouclent ; contrainte de Maxime : tout gratuit. Doc : https://claude.ai/artifact/WiJ4uPLdMCSp5W2z8kqmmb
- 17/12 soir — Décision de Maxime : les 5 vidéos de février restent telles quelles ; le nouveau format (« Devine ! », « Qui gagne ? », 15-25 s) démarre en mars (16 publications libres = 4 vidéos). 8 sujets proposés, choix en attente.
- 17/12 nuit — Maxime choisit 4 sujets pour mars (billes « qui gagne ? », bouchon fantôme, 3 portes, pendules qui dansent). Fabrication : billes et pendules en 3D Blender (physique exacte), bouchon (simulation de 22 voitures) et 3 portes (1 000 parties jouées) en 2D ; chaîne adaptée (titre immédiat, boucle, textes à l'écran). Envoi à Maxime pour vérification avant toute programmation.
- 18/12 nuit — Rendus finaux des 4 vidéos de mars (FR + EN) terminés dans GitHub Actions (≈ 1 min 30 par image en 3D finale, 20 serveurs à la fois : compter 4-5 h pour deux vidéos 3D en deux langues). Envoyées à Maxime pour vérification ; pas encore programmées.
- 18/12 matin — Vidéos de mars v2 (demande de Maxime : plus d'explications, légendes, mesures). Nouveau module `video3d/incrust.py` + `projets/<sujet>/incrustations.py` (dessins ASS calculés avec la même physique et la même caméra que Blender), option `sous_titres.marge_bas`. Corrigé au contrôle : clignotement des incrustations (pas de fondu sur un dessin refait à chaque image), sous-titres qui recouvraient la scène, nombre « 1 000 » coupé en deux lignes. FR envoyée à Maxime pour vérification.
- 18/12 soir — Maxime : garder les consignes de la v2 (explications, angle de caméra, légendes, mesures écrites, innover) pour toutes les vidéos. Ajouté à `video3d/CONSIGNES.md` et `docs/claude/04-videos.md`.
- 19/12 — Signature NovaSTEM descendue à y 252-324 px (cachée par le haut de TikTok « Pour toi », remarque de Maxime), ajoutée aux vidéos 3D. Rendus finaux FR+EN de mars ; billes (08/03), portes (13/03), bouchon (23/03) programmés dans Metricool sur 4 réseaux ; pendules (18/03) programmés aussi. Mars complet (20/20).
