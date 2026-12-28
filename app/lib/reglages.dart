// =====================================================================
//  RÉGLAGES VISUELS DE NOVUM
// ---------------------------------------------------------------------
//  C'est LE fichier à modifier pour changer l'apparence de l'app :
//  couleurs, polices, noms et icônes des familles, textes affichés.
//
//  Comment le modifier depuis GitHub (sans rien installer) :
//    1. Ouvre ce fichier sur github.com, clique sur le crayon (Edit).
//    2. Change une valeur, par exemple une couleur 0xFFF0466B.
//    3. Clique sur « Commit changes ». L'app est recompilée toute seule
//       (onglet Actions) et la nouvelle version arrive en quelques minutes.
//
//  Les couleurs s'écrivent 0xFF suivi du code couleur habituel :
//    #F0466B  →  0xFFF0466B
// =====================================================================

import 'package:flutter/material.dart';

// ------------------------------- POLICES -------------------------------
// Noms des polices Google Fonts (https://fonts.google.com).
const String policeLogo = 'Fraunces';             // logo « NovaSTEM »
const String policeTitres = 'Bricolage Grotesque'; // titres des avancées
const String policeTexte = 'Figtree';             // tout le reste

// ------------------------------- LOGO ----------------------------------
const String logoSymbole = 'No';      // dans la case
const String logoSuite = 'va';        // collé à la case, même ligne de base
const String logoExposant = 'STEM';   // en exposant après « va » (Science, Technologie, Ingénierie, Maths)
const String nomApp = 'NovaSTEM';     // nom de l'application
const String logoNumero = '102';      // numéro atomique du nobélium
// Couleur des étoiles pleines (note d'importance), partout dans l'app.
const Color couleurEtoiles = Color(0xFFE0A800);   // jaune doré

const Color logoEncreRose = Color(0xFFFF5A8A);
const Color logoEncreBleue = Color(0xFF3D7BFF);

/// Onglet « Soumettre » ouvert à tout le monde ? false : réservé au mode administrateur, avec la
/// pastille « Visible seulement sur ton téléphone ». Passer à true le jour de l'ouverture :
/// l'onglet apparaît pour tous et la pastille disparaît.
const bool soumettrePublic = true;   // 25/11 : l'onglet Soumettre est ouvert à tout le monde

/// Onglet « Soumettre » et boîte à idées affichés ? 06/12/2026 : retirés pour tout le monde, mode administrateur
/// compris (priorité à la pub). Tout le code est conservé : remettre true pour les faire revenir.
const bool ongletSoumettre = false;

// ---------------------------- COULEURS DU FOND --------------------------
class Palette {
  final Color fond, carte, texte, texteDiscret, bordure, pastille, encre, surEncre;
  const Palette({
    required this.fond, required this.carte, required this.texte,
    required this.texteDiscret, required this.bordure, required this.pastille,
    required this.encre, required this.surEncre,
  });
}

const paletteClaire = Palette(
  fond: Color(0xFFF2F1F6),         // fond de l'écran (gris lavande pâle)
  carte: Color(0xFFFFFFFF),        // cartes
  texte: Color(0xFF17161F),        // texte principal
  texteDiscret: Color(0xFF5E5C6B), // dates, sources…
  bordure: Color(0xFFDDDBE5),
  pastille: Color(0xFFE6E4EE),     // fond du sélecteur Sciences / Technologies
  encre: Color(0xFF17161F),        // onglet de période sélectionné
  surEncre: Color(0xFFFFFFFF),
);

const paletteSombre = Palette(
  fond: Color(0xFF0F0F14),
  carte: Color(0xFF1A1A22),
  texte: Color(0xFFF2F1F6),
  texteDiscret: Color(0xFFA9A8B6),
  bordure: Color(0xFF2C2C36),
  pastille: Color(0xFF2A2A35),
  encre: Color(0xFFF2F1F6),
  surEncre: Color(0xFF0F0F14),
);

// ------------------------------- FAMILLES ------------------------------
// Une famille = un nom, une couleur de tuile, la couleur de l'icône sur la
// tuile, la couleur du texte (thème clair / sombre) et une icône Material
// (liste : https://fonts.google.com/icons).
class Famille {
  final String nom;
  final Color couleur;
  final Color icone;
  final Color encreClaire;
  final Color encreSombre;
  final IconData symbole;
  const Famille(this.nom, this.couleur, this.icone, this.encreClaire, this.encreSombre, this.symbole);
}

// Le code à gauche (ex. 'space') vient de la base : ne pas le modifier.
const Map<String, Famille> familles = {
  // ------ Fil Sciences ------
  'space':       Famille('Espace', Color(0xFF5B4CF0), Colors.white, Color(0xFF4A3BD6), Color(0xFFB3AAFF), Icons.public),
  'environment': Famille('Environnement & climat', Color(0xFF12A37F), Colors.white, Color(0xFF0B7D61), Color(0xFF6EE2BE), Icons.eco),
  'health':      Famille('Santé & médecine', Color(0xFFF0466B), Colors.white, Color(0xFFC8264B), Color(0xFFFF9BB1), Icons.favorite),
  'technology':  Famille('Technologie & IA', Color(0xFF1E8FE0), Colors.white, Color(0xFF0F6FB3), Color(0xFF8CCBFF), Icons.memory),
  'physics':     Famille('Physique & chimie', Color(0xFFFF7A1A), Color(0xFF2A1300), Color(0xFFB85000), Color(0xFFFFB27A), Icons.science),
  'life':        Famille('Vivant', Color(0xFFF2C230), Color(0xFF2B2000), Color(0xFF8A6A00), Color(0xFFF7D86A), Icons.biotech),
  'earth':       Famille('Terre & histoire', Color(0xFFB5653A), Colors.white, Color(0xFF8E4E2B), Color(0xFFE8A57E), Icons.terrain),
  'other':       Famille('Humain & société', Color(0xFF9B3D8F), Colors.white, Color(0xFF8A3480), Color(0xFFE7A9DE), Icons.diversity_3), // prune ; ex-« Autre » (31/10)
  // ------ Fil Technologies ------
  'mobile':      Famille('Appareils & objets', Color(0xFF5B4CF0), Colors.white, Color(0xFF4A3BD6), Color(0xFFB3AAFF), Icons.smartphone),
  'computing':   Famille('Informatique & puces', Color(0xFF1E8FE0), Colors.white, Color(0xFF0F6FB3), Color(0xFF8CCBFF), Icons.memory),
  'ai_software': Famille('IA & logiciels', Color(0xFFF0466B), Colors.white, Color(0xFFC8264B), Color(0xFFFF9BB1), Icons.auto_awesome),
  'mobility':    Famille('Transports', Color(0xFFFF7A1A), Color(0xFF2A1300), Color(0xFFB85000), Color(0xFFFFB27A), Icons.directions_car),
  'aerospace':   Famille('Espace, aviation & défense', Color(0xFF12A37F), Colors.white, Color(0xFF0B7D61), Color(0xFF6EE2BE), Icons.rocket_launch),
  'energy_home': Famille('Énergie & maison', Color(0xFFF2C230), Color(0xFF2B2000), Color(0xFF8A6A00), Color(0xFFF7D86A), Icons.bolt),
  'gaming':      Famille('Jeux vidéo & consoles', Color(0xFFC24CF0), Colors.white, Color(0xFF9A2BC4), Color(0xFFE2A8FF), Icons.sports_esports),
  'tech_other':  Famille('Industrie & fabrication', Color(0xFF9B3D8F), Colors.white, Color(0xFF8A3480), Color(0xFFE7A9DE), Icons.precision_manufacturing), // prune ; ex-« Autre » (31/10)
};

Famille familleDe(String code) => familles[code] ?? familles['other']!;

// Ordre d'affichage des familles de chaque fil (filtres, premier lancement).
const List<String> famillesSciences = [
  // 10/11/2026 : « Technologie & IA » retiré de Sciences (la tech a son fil). La famille
  // 'technology' reste dans [familles] pour les anciennes fiches, mais n'est plus proposée.
  // 25/11/2026 : « Humain & société » retiré (psychologie → Santé, sociétés du passé → Terre & histoire).
  'space', 'environment', 'health', 'physics', 'life', 'earth',
];
const List<String> famillesTech = [
  'mobile', 'computing', 'ai_software', 'mobility', 'aerospace', 'energy_home', 'gaming', 'tech_other',
];
List<String> famillesDuFil(String fil) => fil == 'tech' ? famillesTech : famillesSciences;

// ------------------------------- TEXTES --------------------------------
const String texteSciences = 'Sciences';
const String texteTechnologies = 'Technologies';
const List<String> motsImportance = ['', 'Intéressant', 'Notable', 'Important', 'Majeur', 'Rupture']; // barème du 21/10
const String texteLireArticle = 'Lire l’article';

// ---- Nouveau résumé (maquette 33) ----
const String texteAvant = 'Avant';
const String texteDecouverte = 'La découverte'; // fil Sciences
const String texteNouveaute = 'La nouveauté'; // fil Technologies
const String texteEtApres = 'Et après ?';
const String texteMotsAConnaitre = 'Les mots à connaître';

// ---- Résumé à blocs (plan D, maquette 109, 25/11/2026) ----
// Intertitres fixes : clé écrite par l'agent → (libellé Sciences, libellé Technologies).
// Le premier bloc « comment » a souvent sa propre question, écrite par l'agent pour le sujet.
const Map<String, (String, String)> libellesBlocs = {
  'ce_qu_ils_ont_fait': ('Qu’ont-ils fait ?', 'Qu’est-ce que c’est ?'),
  'comment_ca_marche': ('Comment ça marche ?', 'Comment ça marche ?'),
  'comment_le_sait_on': ('Comment le sait-on ?', 'Comment le sait-on ?'),
  'sur_qui': ('Sur qui, sur combien ?', 'Testé sur quoi ?'),
  'par_rapport_a_quoi': ('Par rapport à quoi ?', 'Qu’est-ce qui est nouveau ?'),
  'pourquoi_surprenant': ('Pourquoi est-ce surprenant ?', 'Pourquoi est-ce surprenant ?'),
  'explication': ('Quelle explication ?', 'Quelle explication ?'),
  'effets_indesirables': ('Quels effets indésirables ?', 'Quels risques ?'),
  'cause_ou_lien': ('Cause ou simple lien ?', 'Cause ou simple lien ?'),
  'disponible': ('Disponible quand, où ?', 'Prix et disponibilité'),
  'qui_doute': ('Qui l’a vérifié, qui doute ?', 'Qui l’a vérifié, qui doute ?'),
  'avant_le_produit': ('Que manque-t-il avant un usage ?', 'Que manque-t-il avant un produit ?'),
  'a_quoi_ca_sert': ('À quoi ça pourrait servir ?', 'À quoi ça pourrait servir ?'),
};
const String texteEnBref = 'En bref';
const String texteEnChiffres = 'En chiffres';
const String texteInconnu = 'Ce qu’on ne sait pas encore';

/// Badges « type d'étude » : code enregistré par l'agent → (libellé, niveau de preuve).
/// Niveau : 'vert' = le plus solide, 'jaune' = étape intermédiaire, 'bleu' = observation,
/// simulation ou annonce.
const Map<String, (String, String)> badgesEtude = {
  'essai_clinique': ('Essai clinique', 'vert'),
  'humain': ('Étude chez l’humain', 'vert'),
  'animal': ('Étude chez l’animal', 'jaune'),
  'cellules': ('Étude sur des cellules', 'jaune'),
  'laboratoire': ('Expérience en labo', 'jaune'),
  'simulation': ('Simulation / modèle', 'bleu'),
  'observation': ('Observation', 'bleu'),
  'terrain': ('Fouilles / terrain', 'bleu'),
  'donnees': ('Analyse de données', 'bleu'),
  'en_vente': ('En vente', 'vert'),
  'annonce': ('Annoncé', 'bleu'),
  'demonstration': ('Démonstration', 'jaune'),
  'prototype': ('Prototype', 'jaune'),
  'mise_a_jour': ('Mise à jour', 'bleu'),
};

/// Couleurs des badges : (fond clair, texte clair, fond sombre, texte sombre).
const Map<String, (Color, Color, Color, Color)> couleursBadges = {
  'vert': (Color(0xFFDDF5EC), Color(0xFF0B6B53), Color(0xFF12382E), Color(0xFF8FE3C4)),
  'jaune': (Color(0xFFFFF1D6), Color(0xFF7A4B00), Color(0xFF3A2E12), Color(0xFFF7D58A)),
  'bleu': (Color(0xFFE3E8F4), Color(0xFF2F3E66), Color(0xFF232B40), Color(0xFFB7C4EA)),
};
const String texteMentionResume = 'Résumé généré par IA · l’article source fait foi'; // obligatoire (AI Act, art. 50)
const String texteVide = 'Pas encore d’avancée ici';
// Adresse de la version web (GitHub Pages). Le bouton « Partager » envoie un
// lien vers la page avancee.html de ce site, qui montre l'avancée et propose
// de télécharger l'app.
const String lienWeb = 'https://jd136413-lab.github.io/Application-science';
String lienPartage(String id) => '$lienWeb/avancee.html?id=$id';
const String lienGooglePlay = 'https://play.google.com/store/apps/details?id=fr.novum.novum';

// Heures d'arrivée des nouvelles avancées, À L'HEURE DE PARIS : l'agent est
// lancé par cron-job.org à 8 h 20 et 18 h 20 (Europe/Paris) et finit quelques
// minutes plus tard. L'app les convertit dans le fuseau horaire du téléphone.
// Si tu changes les horaires dans cron-job.org, change-les aussi ici.
const List<(int, int)> heuresArriveeParis = [(8, 30), (18, 30)];

// Fenêtre affichée quand on appuie sur le bouton retour du téléphone dans le fil
const String texteQuitterTitre = 'Quitter NovaSTEM ?';
const String texteQuitterMessage = 'Veux-tu vraiment quitter l’application ?';
const String texteAnnuler = 'Annuler';
const String texteQuitter = 'Quitter';
const String texteVideDetail = 'L’agent n’a encore rien publié dans ce fil.';
const String texteErreur = 'Pas de connexion';
const String texteErreurDetail = 'Impossible de charger les avancées. Vérifie ta connexion, puis réessaie.';
const String texteReessayer = 'Réessayer';

// Onglets du fil : « Nouveautés » (jours = 0 : avancées marquées NOUVEAU),
// puis les périodes cumulatives, avec le nombre de jours couverts.
const List<(String, int)> periodes = [
  ('Nouveautés', 0),
  ('Cette semaine', 7),
  ('Ce mois-ci', 31),
  ('Cette année', 366),
];
const int periodeParDefaut = 1; // 0 = Nouveautés, 1 = Cette semaine…

/// Rubriques de l'accueil magazine (maquette 64), dans l'ordre par défaut, et si elles
/// sont affichées. L'ordre et l'affichage se changent dans « Personnaliser l'accueil ».
const List<(String, bool)> rubriquesParDefaut = [
  // 20/12 : « Les 3 du jour » et « Le jeu du jour » retirées (les jeux sont dans l'onglet « Jouer »).
  // Ordre « du jour au futur » (maquette 108 A, choix de Maxime 22/11) : on descend dans le temps.
  ('une', true), // À la une : la plus grande avancée du jour
  ('suivis', true), // Mes domaines suivis (bulles) ; l'annonce de l'accueil vient juste après
  ('nouveau', true), // Nouveau pour vous (sans les domaines suivis, maquette 107 A)
  ('top', true), // Le top de la semaine
  ('domaines', true), // Ce mois-ci par domaine
  ('avenir', true), // À venir : comptes à rebours, tout en bas
];

/// Ancien ordre par défaut (avant le 22/11) : sert à mettre à jour ceux qui ne l'ont jamais changé.
const List<String> ancienOrdreRubriques = ['une', 'avenir', 'nouveau', 'top', 'domaines', 'suivis'];

/// Une avancée reste « Nouveau » pendant ce délai après son ajout, tant qu'elle n'a pas été ouverte.
const Duration dureeNouveaute = Duration(days: 3);
const String texteTriRecent = 'Plus récent';
const String texteTriImportant = 'Plus important';
const String texteFiltres = 'Filtres';
const String texteNouveautesVide = 'Tu es à jour';
const String texteNouveautesVideDetail =
    'Tu as vu toutes les nouveautés. Les prochaines avancées arrivent bientôt.';
const String texteVoirSemaine = 'Voir cette semaine';

// Premier lancement
const String texteBienvenueTitre = 'Qu’est-ce qui te passionne ?';
const String texteBienvenueDetail = 'Choisis tes domaines. Tu pourras les changer à tout moment.';

// Barre du bas
const String texteOngletActualites = 'Actualités';
const String texteOngletEvenements = 'Événements'; // « À venir » et « Passé » (29/12/2026)
const String texteOngletFavoris = 'Favoris';
const String texteOngletVocabulaire = 'Vocabulaire';
const String texteOngletJouer = 'Jouer'; // remplace l'onglet Vocabulaire (20/12/2026)
const String texteOngletReglages = 'Réglages';

// Réglages
const String texteNosSources =
    'Les avancées viennent de sources scientifiques et technologiques reconnues. '
    'Elles sont sélectionnées et résumées par une intelligence artificielle ; l’article source fait foi.';
// Politique de confidentialité (pages publiées avec la version web)
const String lienConfidentialiteFr = 'https://jd136413-lab.github.io/Application-science/confidentialite.html';
const String lienConfidentialiteEn = 'https://jd136413-lab.github.io/Application-science/privacy.html';
const String lienContact = 'https://jd136413-lab.github.io/Application-science/contact.html';
/// Numéro de version (1.0.<numéro de compilation>), fourni à la compilation.
const String versionApp = String.fromEnvironment('VERSION', defaultValue: '1.0');
const String texteVersion = 'NovaSTEM 1.0 · sans compte, tes choix restent sur ce téléphone';

// --------------------------- MISE EN PAGE ------------------------------
const double tailleTitreCarte = 19;   // taille des titres dans les cartes
const double arrondiCarte = 20;       // arrondi des cartes

/// Version publiée sur le site (page « Jouer », 21/12/2026) : le même code que l'appli Android, mais seul l'écran
/// Jouer est montré, à l'intérieur des pages du site. Vrai seulement avec --dart-define=SITE=true (site.yml).
const bool surSite = bool.fromEnvironment('SITE');
