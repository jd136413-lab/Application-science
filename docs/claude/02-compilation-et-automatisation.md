# 02 — Comment Claude travaille et compile en autonomie

## Le principe

Maxime n'a rien à installer. Claude travaille dans une **session cloud** (Claude Code sur claude.ai, avec accès en
écriture au repo GitHub) : il modifie le code, le pousse sur GitHub, et **GitHub Actions** fait tout le reste
(compiler, publier, lancer l'agent). Maxime lit les résultats dans l'onglet **Actions** du repo et teste sur son
téléphone (POCO, Android).

Pour que Claude puisse travailler, la session doit avoir accès au repo `jd136413-lab/Application-science`
(et `jd136413-lab/novastem-suivi` pour le suivi qualité). L'outil `gh` (API REST) sert à lire les exécutions
(`gh run list`, `gh run view <id> --log`).

## Le cycle d'une modification

1. Claude modifie le code dans une branche `verif/<sujet>` et la pousse **sans** `[skip ci]`.
2. Le workflow gratuit **« Vérifier le code »** (`verifier.yml`) analyse le code (Flutter analyze, tests Python).
   Référence : « 2 issues found » = normal (avertissements connus).
3. Si c'est vert, fusion en squash sur `main` avec `[skip ci]` dans le message, puis suppression de la branche
   (`gh api -X DELETE repos/jd136413-lab/Application-science/git/refs/heads/<branche>`).
4. **Compiler** : quand Maxime dit « compile », Claude pousse sur `main` une modification de `app/` **sans**
   `[skip ci]` (ou Maxime lance « Compiler l'app » à la main). Le workflow `app.yml` :
   - complète le projet Flutter (dossiers Android et web), pose l'icône et l'écran de démarrage ;
   - signe avec la clé fixe (`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`) ;
   - numéro de version = numéro d'exécution du workflow (`1.0.<run_number>`, toujours croissant) ;
   - publie l'**APK de test** dans Releases (étiquette `apercu`, lien fixe `novum.apk`) et la **version web** sur
     GitHub Pages ;
   - fabrique le fichier Google Play `.aab` et l'**envoie tout seul en « Tests internes »** sur Google Play
     (compte de service Firebase autorisé uniquement sur les canaux de test). La mise en production depuis le
     test interne se fait par Maxime dans la Play Console.
   - Flutter est figé en **3.47.9** (à mettre à jour avant l'été 2027).
5. Claude vérifie que le workflow est vert et dit à Maxime quoi tester.

Commits de Claude : messages clairs en français ; `[skip ci]` sur tout ce qui ne doit rien déclencher
(docs, qualité, vidéos, réglages).

## Les workflows (`.github/workflows/`)

**Automatiques**

| Workflow | Déclenchement | Coût |
|---|---|---|
| `chaine.yml` « Chaîne Claude » | la tâche programmée Claude « Chaîne Sonnet + Opus », 8 h 11 et 18 h 11 (Paris) ; voir `qualite/CHAINE.md` | gratuit |
| `langues.yml` « Robot des langues » | après « Chaîne Claude », et à 8 h 10 et 18 h 10 UTC : traduit les nouvelles fiches dans 18 langues avec un modèle libre, branche `traductions` ; voir `09-langues.md` | gratuit |
| `agent.yml` « Agent de collecte » | **en pause depuis le 25/12/2026** (case `reprendre` décochée : rien ne tourne) ; avant : cron-job.org à 8 h 20 et 18 h 20 (Paris) ; + contrôle de la semaine le dimanche soir | ≈ 0,05 $ / passage |
| `app.yml` « Compiler l'app » | push sur `main` touchant `app/**` (ou à la main ; case « Google Play ») | gratuit |
| `site.yml` « Publier le site » | push touchant `site/**`, `app/web_extra/**`, `app/web_site/**` ou le code de l'appli (la page « Jouer » est l'appli compilée pour le web) ; relancé par les robots des cartes | gratuit |
| `images-cartes.yml` « Images des cartes » | branche `images/…` poussée (avec « essai » dans le nom : rien n'est publié) : images, molécules, ciel, infos Wikidata, puis publie `cartes-tout.tar` dans la Release « cartes » et relance le site ; les morceaux séparés partent lentement (limite GitHub de 1 000 demandes par heure) | gratuit |
| `cartes.yml` « Fabriquer les cartes » | branche `cartes/…` : refait TOUT le million (efface les images ajoutées, à relancer ensuite) | gratuit |
| `corriger-cartes.yml` | push de `qualite/corrections_texte.json` ou `qualite/fusions.json` : applique les corrections de texte et les fusions de doublons dans la base, remet les cartes À venir retirées à tort (aucun appel à Claude) | gratuit |
| `verifier.yml` « Vérifier le code » | push sur une branche `verif/**` | gratuit |
| `propositions-notif.yml` | toutes les heures : prévient le téléphone administrateur d'une proposition de lecteur | gratuit |
| `sauvegarde.yml` | dimanche 3 h 17 : sauvegarde de la base vers le repo privé | gratuit |
| `decouvrir-sources.yml`, `titres.yml` | aussi lancés par un push de branche `sources/…`, `titres/…` (essais de Claude) | selon |
| `video.yml` « Vidéo de la semaine » | **arrêtée le 27/12/2026** (décision de Maxime), workflow désactivé sur GitHub | — |

**À la main** (Actions → nom → « Run workflow ») : Envoyer une version sur Google Play (`envoyer-play.yml`),
Soumissions, Contrôle de la semaine, Vidéo 3D et 2D (`video3d.yml`),
Banc d'essai des voix FR (`banc-voix.yml`), Traduire les fiches, Réécrire les titres, Revérifier les vidéos,
Tester les vidéos officielles / les images / des sources, Découvrir des sources, Télécharger des images,
Essai des modèles, Essai des résumés, Nettoyer les branches, **Repartir à zéro** (⚠️ supprime toutes les fiches,
demande d'écrire « SUPPRIMER TOUTES LES FICHES »).

## Les secrets GitHub (noms exacts, valeurs jamais dans le repo)

| Secret | Utilisé par |
|---|---|
| `ANTHROPIC_API_KEY` | agent, soumissions, titres, traductions, vidéo de la semaine, essais |
| `SUPABASE_URL`, `SUPABASE_SECRET_KEY` | agent et outils (écriture) |
| `SUPABASE_PUBLISHABLE_KEY` | app et site (lecture seule, injectée par `--dart-define`) |
| `FIREBASE_SERVICE_ACCOUNT` | notifications (agent) et envoi Google Play |
| `GOOGLE_SERVICES_JSON` | app (Firebase) |
| `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD` | signature de l'app (le fichier .p12 est gardé par Maxime) |
| `ADMOB_APP_ID`, `ADMOB_ACCUEIL`, `ADMOB_LISTE`, `ADMOB_BANDEAU` | publicités |
| `SUIVI_TOKEN` | écriture dans le repo privé `novastem-suivi` (agent, sauvegarde) |
| `GEMINI_API_KEY` | voix des vidéos (Gemini, banc d'essai) |
| `ELEVENLABS_API_KEY`, `GOOGLE_TTS_API_KEY` | anciennes voix de la vidéo de la semaine |

Ajout d'un secret : Settings → Secrets and variables → Actions → New repository secret → nom exact → valeur →
Add secret (un par un).

## Base de données

Migrations SQL dans `database/` (voir `database/README.md`) : Maxime les lance à la main dans Supabase
(SQL Editor → New query → New blank query → coller → Run). Prochain numéro libre : voir le README.
La lecture publique passe par la clé publishable (RLS en lecture seule) ; l'agent écrit avec la clé secrète.
La clé publishable se lit aussi dans la page `app.html` du site GitHub Pages (motif `sb_publishable_…`).

## Pièges connus

- Les dossiers commençant par un point (`.github`) se créent sur GitHub en tapant le chemin complet dans le nom.
- Supabase : clés dans « Connect » ou Settings → API Keys (publishable `sb_publishable_` / secret `sb_secret_`).
- La console Anthropic n'affiche une clé qu'une fois : la coller tout de suite dans les secrets GitHub.
- L'horaire intégré de GitHub (`schedule`) ne s'est jamais déclenché pour l'agent : c'est pour ça que cron-job.org
  le lance. Pour arrêter : cron-job.org → Cronjobs → « Agent Novum » → ÉDITER → désactiver ; ou Actions →
  « Agent de collecte » → « ··· » → Disable workflow.
- `actions/download-artifact` s'arrête à 100 fichiers : utiliser `gh run download`.
- Le proxy de la session peut refuser la suppression d'une branche : la laisser, « Nettoyer les branches » le fera.
