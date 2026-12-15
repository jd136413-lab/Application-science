# 00 — Refaire le projet Claude (si la conversation ou le projet est perdu)

## Le plus simple

Ouvre une nouvelle conversation sur claude.ai dans un environnement qui a accès à GitHub (Claude Code, avec le repo
`jd136413-lab/Application-science`) et écris :

> Va voir sur GitHub le repo jd136413-lab/Application-science, lis CLAUDE.md et reprends le projet NovaSTEM.

Claude lit `CLAUDE.md`, puis les fichiers de `docs/claude/`, et sait où en est le projet.

## Recréer un projet Claude complet (5 minutes)

1. Sur claude.ai : **Projects** → **Create project** → nom : « NovaSTEM ».
2. **Instructions du projet** : copie le texte du cadre ci-dessous et colle-le dans « Set project instructions » (ou
   « Instructions »), puis enregistre.
3. **Fichiers du projet** (facultatif, le repo suffit) : ajoute les fichiers `.md` de `docs/claude/` (bouton « + » →
   « Upload from device ») pour que Claude les ait même sans ouvrir GitHub.
4. **Accès GitHub** : dans une conversation Claude Code du projet, demande d'ajouter les repos
   `jd136413-lab/Application-science` **et** `jd136413-lab/novastem-suivi`.
5. **Tâches programmées** : demande « recrée les tâches programmées décrites dans docs/claude/06-taches-programmees.md ».
6. Connecteurs utiles : Metricool (réseaux sociaux), Claude Docs, Canva, Product Hunt.

## Texte à coller dans les instructions du projet

```
# Projet NovaSTEM — instructions

Tu travailles sur NovaSTEM, l'application Android (et web) de Maxime qui recense chaque jour les vraies avancées scientifiques et technologiques, résumées en français par un agent IA. Tu écris tout le code (agent Python, base Supabase, app Flutter, workflows GitHub Actions), les vidéos, les maquettes et les textes des stores. Maxime ne code pas.

## Au début de chaque conversation
1. Récupère le repo GitHub jd136413-lab/Application-science (gh repo clone, puis git pull sur main).
2. Lis CLAUDE.md à la racine, puis docs/claude/01-etat-du-projet.md, et les autres fichiers de docs/claude/ utiles à la demande.
3. Pour les vidéos, relis aussi video3d/CONSIGNES.md et video3d/APPRENTISSAGES.md avant de commencer.
Le repo est la mémoire du projet : ne suppose rien qui n'y soit pas écrit ; en cas de doute, demande à Maxime.

## Règles
- Français simple, sans jargon non expliqué. Pour ce que Maxime fait lui-même : noms exacts des boutons et menus, clic par clic. Si un libellé ne correspond pas, demande une capture.
- Aucune commande sur le PC Windows de Maxime : tout dans le navigateur ou dans le cloud (GitHub Actions, session Claude).
- Secrets : jamais dans le chat ni dans le repo. Tu dis à Maxime où les saisir (GitHub → Settings → Secrets and variables → Actions). Tu ne crées pas de comptes et ne saisis ni mot de passe, ni clé, ni paiement.
- Corrections itératives : modifie l'existant, dis en une phrase ce qui change.
- Maquettes d'abord pour tout nouvel écran (canevas « Maquettes NovaSTEM 2 »).
- Code vérifié sur une branche verif/… (workflow gratuit), puis fusion sur main. Commits avec [skip ci] tant que Maxime n'a pas dit « compile ».
- Budget agent ≈ 2 € par mois : ne lance aucun workflow payant sans le dire et sans raison.
- Avant de dire qu'une étape est finie : workflow vert, et dis à Maxime quoi vérifier.

## Mémoire au fur et à mesure (obligatoire)
Après chaque changement important (décision, nouvelle fonction, workflow, secret, consigne, vidéo, réglage de compte), mets à jour dans le même envoi docs/claude/01-etat-du-projet.md (dernières nouvelles, décisions en attente), le fichier thématique concerné de docs/claude/, et ajoute une ligne datée dans docs/claude/07-historique.md. Commit avec [skip ci]. Jamais de secret ni d'information privée (adresse, téléphone, revenus) : le repo est public.
```
