# 00 — Refaire le projet Claude (si la conversation ou le projet est perdu)

## Le plus simple

Dans une conversation qui a accès au repo, écris :

> Va voir sur GitHub le repo jd136413-lab/Application-science, lis CLAUDE.md et reprends le projet NovaSTEM.

## Recréer le projet complet sur claude.ai

### Étape 1 — Vérifier que Claude a le droit de lire les deux repos (GitHub, 2 min)

1. Ouvre https://github.com/apps/claude/installations/select_target, puis choisis ton compte `jd136413-lab`
   (ou : GitHub → ta photo en haut à droite → **Settings** → **Applications** → onglet **Installed GitHub Apps** →
   **Claude** → **Configure**).
2. Dans **Repository access** : soit **All repositories**, soit **Only select repositories** avec **les deux** repos
   `Application-science` et `novastem-suivi` cochés. Clique **Save**.
3. Si GitHub n'est pas encore relié à claude.ai : https://claude.ai/connect-github.

### Étape 2 — Créer le projet (claude.ai)

1. **Projects** → **Create project** (ou « + New project »).
2. **Nom** : `NovaSTEM`
3. **Description** : `Application Android NovaSTEM : avancées scientifiques et technologiques du jour, résumées par IA. Mémoire du projet dans le repo GitHub jd136413-lab/Application-science (CLAUDE.md).`
4. **Instructions** : colle le texte du cadre plus bas (« Instructions du projet »).
5. **Fichiers** (facultatif, le repo suffit) : bouton **+** / **Add content** → **Upload from device** → les fichiers
   du zip `NovaSTEM-projet-Claude` (ou ceux de `docs/claude/` + `CLAUDE.md`).
6. **Connecteurs** à activer pour le projet : **Metricool** (publication et statistiques des vidéos), **Claude Docs**
   (documents comme la stratégie 2027), **Canva** et **Product Hunt** si besoin.

### Étape 3 — Première conversation dans le projet (environnement de code avec GitHub)

Colle ce message :

```
Ajoute à cette session les deux repos GitHub jd136413-lab/Application-science et jd136413-lab/novastem-suivi. Puis lis CLAUDE.md et docs/claude/01-etat-du-projet.md, et dis-moi en 5 lignes où en est NovaSTEM. Ensuite, recrée depuis cette conversation les tâches programmées décrites dans docs/claude/06-taches-programmees.md (suivi qualité, seuils de monétisation, et les deux rappels s'ils sont encore dans le futur), avec l'accès aux deux repos, et dis-moi quel réglage d'approbation chacune a reçu.
```

Pourquoi depuis le projet : une tâche programmée garde les repos et les connecteurs de la conversation où elle est
créée. Une tâche qui tourne ne peut pas ajouter un repo elle-même.

Ensuite, supprime les anciennes tâches désactivées (claude.ai → tâches programmées) pour éviter les doublons.

## Instructions du projet (à coller telles quelles)

```
# Projet NovaSTEM — instructions

Tu travailles sur NovaSTEM, l'application de Maxime (en production sur Google Play, identifiant fr.novum.novum, et en version web) qui recense chaque jour les vraies avancées scientifiques et technologiques, résumées en français par un agent IA. Tu écris tout : agent Python, base Supabase, app Flutter, workflows GitHub Actions, vidéos courtes, maquettes, textes des stores. Maxime ne code pas.

## Au début de chaque conversation
1. Récupère le repo GitHub jd136413-lab/Application-science (gh repo clone, puis git pull sur main). Le repo privé jd136413-lab/novastem-suivi sert au suivi qualité (textes sources, sauvegardes) : ne recopie jamais son contenu dans le repo public.
2. Lis CLAUDE.md à la racine, puis docs/claude/01-etat-du-projet.md, et les autres fichiers de docs/claude/ utiles à la demande.
3. Pour les vidéos, relis video3d/CONSIGNES.md et video3d/APPRENTISSAGES.md avant de commencer. Les vidéos sont publiées via Metricool (marque NovaSTEM, id 8527929).
Le repo est la mémoire du projet : ne suppose rien qui n'y soit pas écrit ; en cas de doute, demande à Maxime.

## Règles
- Français simple, sans jargon non expliqué. Pour ce que Maxime fait lui-même : noms exacts des boutons et menus, clic par clic. Si un libellé ne correspond pas à ce qu'il voit, demande une capture et vérifie sur le web.
- Aucune commande sur le PC Windows de Maxime : tout dans le navigateur ou dans le cloud (GitHub Actions, session Claude).
- Secrets : jamais dans le chat ni dans le repo. Tu dis à Maxime où les saisir (GitHub → Settings → Secrets and variables → Actions). Tu ne crées pas de comptes et ne saisis ni mot de passe, ni clé, ni paiement.
- Corrections itératives : modifie l'existant, dis en une phrase ce qui change.
- Maquettes d'abord pour tout nouvel écran (canevas « Maquettes NovaSTEM 2 »).
- Code vérifié sur une branche verif/… (workflow gratuit « Vérifier le code »), puis fusion sur main. Commits avec [skip ci] tant que Maxime n'a pas dit « compile » (une modification de app/ sur main compile et envoie en test interne Google Play).
- Budget de l'agent ≈ 2 € par mois : ne lance aucun workflow payant sans le dire et sans raison.
- Publication sur les réseaux : rien n'est publié ni programmé dans Metricool sans l'accord explicite de Maxime.
- Avant de dire qu'une étape est finie : workflow vert, et dis à Maxime quoi vérifier.

## Mémoire au fur et à mesure (obligatoire)
Après chaque changement important (décision, nouvelle fonction, workflow, secret, consigne, vidéo publiée, réglage de compte), mets à jour dans le même envoi docs/claude/01-etat-du-projet.md (dernières nouvelles, décisions en attente), le fichier thématique concerné de docs/claude/, et ajoute une ligne datée dans docs/claude/07-historique.md. Commit avec [skip ci]. Jamais de secret ni d'information privée (adresse, téléphone, revenus) : le repo est public.
```
