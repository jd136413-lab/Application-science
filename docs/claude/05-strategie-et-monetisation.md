# 05 — Stratégie 2027 et monétisation

Document complet (privé, claude.ai) : « NovaSTEM : stratégie 2027 » https://claude.ai/artifact/XPyyFiQwxrAE24ajjQpEXe
(8/12/2026, 7 études + relecture critique). Idées produit par difficulté : `docs/FEUILLE_DE_ROUTE.md`.

## Les 3 paris de 2027

1. **Une appli qui fait revenir, et qui se mesure** : une seule mise à jour « rétention et mesure » (notifications à
   l'heure locale, jamais la nuit ; bouton Partager ; fils allégés ; mesure J1/J7/J30 ; recherche dans les
   traductions ; mention IA dans les stories ; version web corrigée : nom NovaSTEM, hors ligne, chargement).
2. **Le français d'abord, tranché par les chiffres** : 6 semaines avec une vidéo FR et une EN par semaine, chacune avec
   un lien suivi ; on garde ce qui amène des installations.
3. **Aucun effort de monétisation en 2027** : la pub rapporte presque rien à cette échelle (≈ 0,005 € par utilisateur
   actif et par mois ; AdMob ne paie qu'à partir de 70 €).

## Les 10 actions (dans l'ordre)

1. Lire les vrais chiffres (Supabase → Usage, statistiques de l'app, Play Console).
2. Décider du statut de commerçant Google Play → **option B choisie le 11/12** (voir plus bas).
3. Vérifier la fiche Play Store en cherchant « novastem » sur 3 téléphones.
4. Sécurité minimale : limite de dépense Anthropic, jeton cron-job.org avec expiration, approbation avant
   « Repartir à zéro », sauvegarde hebdomadaire de la base (**faite** : `sauvegarde.yml`).
5. Préparer la base pour les nouvelles mesures (migration 027 : fidélité J1/J7/J30 et visites venues des vidéos).
6. La mise à jour « rétention et mesure » (début janvier ; Maxime dit « compile »).
7. 10 vrais utilisateurs français (IUT, promo, proches) et leurs avis.
8. Vidéos FR + EN chaque semaine, 6 semaines.
9. Presse locale (Marseille), une fois les premières notes affichées.
10. Lancement Product Hunt un dimanche de février (brouillon prêt), avant le stage de Maxime (mars-juin 2027).

**Repoussé** jusqu'à une mesure de la rétention à J7 ou un seuil d'utilisateurs : App Store (99 $/an, pas avant
500 installations Android), widget, quiz, audio, « Explique-moi », abonnement, newsletter, sponsors, micro-entreprise,
Reddit/Hacker News, viser d'autres pays en anglais.

## Publicités et achat (déjà codés)

- AdMob, **scénario D** (03/11) et **format B** (08/11) : un bloc sur l'accueil, 1 annonce toutes les 8 avancées dans
  les listes (jamais en 1re position), bandeau en bas d'une avancée ou d'un événement ouvert. Jamais dans « À la une »,
  notifications, Favoris, Vocabulaire, Réglages. Annonces « tout public », catégories sensibles bloquées.
- **Jouer** (choix de Maxime du 22/12 au soir : bandeaux fins, visibles sans descendre) : depuis le 23/12, bandeau fixe en bas de l'onglet (place gardée), et
  avant : bandeau de 60 px entre « Ta
  collection » et « Ta partie du jour », le même dans la Collection sous les pochettes ; fixe en bas des 3 jeux, questions comprises (demande de Maxime du 22/12, 23h10 ; 18 px d'écart avec les réponses) ; bandeau
  fixe en bas des autres écrans de cartes. Jamais pendant l'ouverture d'une pochette.
- **Demandes à Google** (27/12) : une annonce d'accueil au démarrage, les autres seulement quand leur place approche ; aucune sur les robots de
  Google ; tous les bandeaux gardent leur place. Pour juger les pubs, regarder le rapport AdMob **par pays** : « région inconnue » = sans doute des robots.
- Achat unique **« Retirer les annonces »** (~3,99 €) ; « membres fondateurs » (testeurs d'avant les pubs) sans pub.
- Écran de chargement des pubs au démarrage (6 s au plus).

## Statut de commerçant Google Play

- Obligatoire de se déclarer avant le **1er février 2027** (sinon mises à jour bloquées).
- **Choix de Maxime (11/12) : option B** = garder pubs et achat, se déclarer commerçant. Conséquence : coordonnées
  affichées sur Google Play à partir du 1er mars 2027 ; revenus à déclarer.
- À faire par Maxime avant le 15/01 (conseillé) : Play Console → Gérer le compte → Détails du compte → À propos de vous,
  puis Contenu de l'appli pour NovaSTEM. Claude le guide clic par clic.

## Réseaux sociaux et seuils de monétisation

Suivi chaque lundi par une tâche programmée (désactivée depuis le 14/12, voir `06-taches-programmees.md`) :
500 abonnés (cadeaux Reels, Étoiles Facebook, 1er palier YouTube), 1 000 (Creator Marketplace, revenus YouTube),
10 000 + 100 000 vues/30 j (TikTok Creator Rewards). Les règles changent : toujours vérifier.

## Risques à surveiller

Épuisement (trop de chantiers) ; perte des fiches (Supabase gratuit sans sauvegarde → sauvegarde hebdo en place) ;
exactitude des résumés (une fiche 5★ fausse en notification casserait la confiance) ; Flutter figé ; un seul
déclencheur (cron-job.org) ; transfert Supabase (première limite gratuite qui sautera, vers 300 utilisateurs actifs
sans fils allégés) ; AI Act : signaler le texte écrit par IA (fait sur la fiche, à ajouter dans les stories).
