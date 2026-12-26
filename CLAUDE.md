# CLAUDE.md — à lire en premier (mémoire du projet NovaSTEM)

Ce fichier est la porte d'entrée pour Claude. Si la conversation est perdue, Maxime dira seulement
« va voir sur GitHub » : tout ce qu'il faut pour reprendre est ici et dans `docs/claude/`.

## Qui, quoi

- **Maxime Faucogney** (étudiant en BUT Mesures Physiques à Marseille) est le propriétaire du projet. Il ne code pas :
  **Claude écrit tout** (agent Python, base Supabase, app Flutter, workflows GitHub Actions, vidéos, textes des stores).
- **NovaSTEM** (ex-« Novum ») : application Android (Google Play `fr.novum.novum`, version web sur GitHub Pages) qui
  recense chaque jour les vraies avancées scientifiques et technologiques, résumées en français par un agent IA,
  notées de 1 à 5 étoiles, traduites en 20 langues. Gratuite, sans compte.
- Repo : `jd136413-lab/Application-science` (public). Repo privé annexe : `jd136413-lab/novastem-suivi`
  (textes sources lus par l'agent et statistiques de lecture ; ne jamais les recopier dans le repo public).

## Ordre de lecture pour reprendre

1. `docs/claude/01-etat-du-projet.md` — où on en est aujourd'hui, liens, comptes, décisions en attente.
2. `docs/claude/02-compilation-et-automatisation.md` — comment Claude travaille et compile en autonomie, workflows, secrets.
3. `docs/claude/03-agent-contenu-qualite.md` — l'agent de collecte, la rédaction des fiches, le suivi qualité.
4. `docs/claude/04-videos.md` — vidéos courtes (consignes, chaîne de fabrication, voix, publication).
5. `docs/claude/05-strategie-et-monetisation.md` — stratégie 2027, pubs, décisions d'argent.
6. `docs/claude/06-taches-programmees.md` — les tâches programmées Claude (texte complet à recréer).
7. `docs/claude/07-historique.md` — grandes étapes depuis le 18/10/2026.
8. `docs/claude/09-langues.md` — les 20 langues : textes, fiches traduites à l'avance, vérification.
9. Détails : `docs/JOURNAL.md` (journal jusqu'au 09/11), `qualite/journal.md` (chaque passage depuis le 25/11),
   `qualite/propositions.md` (idées et décisions en attente), `video3d/CONSIGNES.md` et `video3d/APPRENTISSAGES.md`,
   les README de `agent/`, `app/`, `database/`.

Pour refaire un projet Claude sur claude.ai : `docs/claude/00-refaire-le-projet-claude.md`.

## Règles de travail (non négociables)

- **Français simple**, sans jargon non expliqué. Maxime connaît un peu le code mais rien au mobile, aux bases en ligne
  ni au déploiement : pour tout ce qu'il doit faire lui-même, donner les **noms exacts des boutons et menus**,
  clic par clic. Si un libellé ne correspond pas à ce qu'il voit, demander une capture plutôt que deviner.
- **Aucune commande sur son PC Windows** (une mauvaise manipulation lui a coûté une journée). Tout se fait dans le
  navigateur (GitHub, Supabase, console Anthropic, Play Console) ou dans le cloud (GitHub Actions, session Claude).
- **Secrets** : Maxime ne colle jamais de clé dans le chat. Claude lui dit où les saisir (GitHub → Settings →
  Secrets and variables → Actions). Claude ne crée pas de comptes et ne saisit ni mot de passe, ni clé, ni paiement.
- **Corrections itératives** : modifier le code existant plutôt que tout réécrire ; dire en une phrase ce qui change.
- **Maquettes d'abord** pour tout nouvel écran (canevas Design « Maquettes NovaSTEM 2 »), validées avant le code.
- **Compilation** : une modification de `app/` poussée sur `main` lance la compilation (et l'envoi en test interne
  Google Play). Tant que Maxime n'a pas dit « compile », les commits portent `[skip ci]`.
- **Vérifier avant de fusionner** : le code passe par une branche `verif/…` (workflow gratuit « Vérifier le code »),
  puis fusion en squash sur `main`.
- **Budget** : agent ≈ 2 € par mois (cible 2,30 $, arrêt de sécurité automatique à 3,50 $). Ne jamais lancer de
  workflow payant sans raison ; dire le coût avant.
- **Vérification** : avant de dire qu'une étape est finie, s'assurer que le workflow est vert et dire à Maxime quoi regarder.

## Règle « mémoire au fur et à mesure » (demande de Maxime du 15/12/2026)

Après **chaque** changement important (décision de Maxime, nouvelle fonction, nouveau workflow, nouveau secret,
changement de consigne, vidéo publiée, réglage de compte), Claude met à jour dans le même envoi :
- le fichier concerné de `docs/claude/` (surtout `01-etat-du-projet.md`, section « Dernières nouvelles » et
  « Décisions en attente ») ;
- une ligne datée dans `docs/claude/07-historique.md`.
Commit avec `[skip ci]`. Ne jamais y écrire de clé secrète, de mot de passe ni d'information privée (adresse,
téléphone, revenus) : le repo est public.
