// Tableau périodique des découvertes, version 3 « pochettes et défis » (20/12/2026).
//
// Demande de Maxime (20/12, 10 h 49) : « Développe le D avec plus de rareté, moins de redondance, un côté plus
// éducation pour chaque élément et mêle-le avec des défis : on a droit à une pochette par semaine dans tous
// les cas, mais si on fait des défis on peut en débloquer plus ; plein de défis progressifs ; garde une certaine
// clarté et équilibre le jeu pour qu'on mette vraiment beaucoup de temps à le compléter. »
//
// Version 4 (20/12, 17 h 15, demande de Maxime) : « on débloque les premiers trop vite, il faudrait une
// progression plus linéaire ; défis progressifs encore plus longs pour les derniers, et un peu plus de défis ».
//
// LA RÈGLE, en trois phrases (écran « Comment ça marche ? ») :
//  1. Chaque lundi, une pochette t'attend. Les défis t'en font gagner d'autres.
//  2. Une pochette = 3 cartes, avec parfois un nouvel élément ; au plus tard à la 10e pochette, il y en a un.
//  3. Les doubles deviennent de la poussière d'étoile pour fabriquer un élément qui manque.
//
// Détails (équilibrés par simulation, voir test/fidelite_habitude_test.dart) :
//  • Raretés = vraie abondance sur Terre (raretes.dart).
//  • Progression LINÉAIRE : une pochette ordinaire contient AU PLUS un nouvel élément (chance 10 %, garanti
//    à la 10e pochette sans nouveauté). Le nombre d'éléments gagnés dépend donc du nombre de pochettes, pas de
//    la taille de la collection : on avance au même rythme au début et à la fin. Le nouvel élément est tiré
//    selon la rareté (commun 96, peu commun 58, rare 32, très rare 12, fugace 2, artificiel 1) parmi les
//    raretés où il en manque encore ; les deux autres cartes sont des doubles (de la poussière).
//  • Pochette de bienvenue : 3 nouveaux éléments. Pochette rare : un très rare ou fugace nouveau une fois sur deux.
//    Pochette Laboratoire : un artificiel nouveau garanti.
//  • Pochette de la semaine : une par semaine (lundi), elle attend jusqu'à la suivante sans s'accumuler.
//  • Défis de la semaine : 3, renouvelés chaque lundi ; chacun rapporte 5 poussières, les 3 réussis une
//    pochette de plus.
//  • 17 grands défis à paliers (150 paliers) espacés de plus en plus : le premier vient après 2 semaines
//    environ, les derniers après 3 ans et plus. Chaque palier donne une pochette (rare pour les 2 avant-derniers,
//    Laboratoire pour le dernier).
//  • Poussière d'un double : 1, 2, 3, 6, 15, 30 selon la rareté. Fabriquer : 80, 150, 300, 700, 1 500, 3 000.
//  • Équilibre simulé (jamais affiché dans l'appli), en venant chaque jour : 8 éléments après 1 mois, 18 après
//    3 mois, 47 après 1 an, 78 après 2 ans, tout en ≈ 3 ans ; 5 jours sur 7 ≈ 3 ans et 8 mois ; 3 jours sur 7
//    ≈ 5 ans et demi.
//
// Ce qui avait été gagné avant (versions 1 et 2) est GARDÉ : les éléments restent gagnés, les atomes en
// réserve deviennent de la poussière (10 atomes = 1 poussière), et les compteurs (fiches lues, parties,
// jours…) servent aux grands défis : les paliers déjà atteints donnent leurs pochettes tout de suite.

import 'dart:math' as math;

import 'package:intl/intl.dart';

import '../etat.dart';
import 'elements.dart';
import 'raretes.dart';

/// Nombre de jours entre deux clés de jour (2026-12-19), sans souci d'heure d'été.
int ecartJours(String de, String a) => _lire(a).difference(_lire(de)).inDays;

DateTime _lire(String k) {
  final m = k.split('-');
  return DateTime.utc(int.parse(m[0]), int.parse(m[1]), int.parse(m[2]));
}

String _cle(DateTime d) =>
    '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

/// Lundi de la semaine d'un jour (clé « 2026-12-14 ») : la pochette de la semaine arrive le lundi.
String lundiDe(String jour) {
  final d = _lire(jour);
  return _cle(d.subtract(Duration(days: d.weekday - 1)));
}

/// « 0,4 % », « 29 % » : avancement écrit dans la langue de l'appli (une décimale sous 10 %).
String texteAvancement(double fraction) {
  final v = fraction * 100;
  final f = NumberFormat.decimalPatternDigits(locale: etat.langue, decimalDigits: v < 10 && v > 0 ? 1 : 0);
  return '${f.format(v)} %';
}

// ------------------------------------------------------------------ réglages du jeu

const int cartesParPochette = 3;

/// Poids de chaque rareté pour le tirage d'une carte (commun → artificiel). Le nouvel élément d'une pochette
/// est tiré parmi les raretés où il en manque encore.
const List<int> chancesRaretes = [96, 58, 32, 12, 2, 1];

/// Chance (en %) qu'une pochette ordinaire contienne un nouvel élément…
const int chanceNouveau = 10;

/// Chance (en %) qu'une pochette rare contienne un nouvel élément très rare ou fugace.
const int chanceNouveauRare = 50;

/// … garanti à la [garantieNouveau]e pochette ordinaire de suite sans nouveauté.
const int garantieNouveau = 10;

/// Poussière d'étoile donnée par un double, selon la rareté.
const List<int> poussiereDouble = [1, 2, 3, 6, 15, 30];

/// Prix de fabrication d'un élément manquant, selon la rareté.
const List<int> prixFabrication = [80, 150, 300, 700, 1500, 3000];

/// Poussière d'un défi de la semaine réussi.
const int poussiereDefiSemaine = 5;

/// « Pile dans le mille » au Juste Chiffre : 99 points ou plus.
const int pointsPile = 99;

/// Atomes de la version 2 → poussière (10 atomes = 1 poussière).
const int atomesParPoussiere = 10;

int prixDe(ElementChimique e) => prixFabrication[rareteDe(e.z).index];

// ------------------------------------------------------------------ pochettes

enum TypePochette { normale, rare, labo }

class Pochette {
  final TypePochette type;

  /// D'où elle vient : 'semaine', 'bienvenue', 'defis_semaine', 'famille:alcalin', ou l'id d'un grand défi
  /// suivi du palier ('lecteur:3').
  final String origine;
  final String jour;
  const Pochette(this.type, this.origine, this.jour);

  bool get deLaSemaine => origine == 'semaine';

  List<Object> versJson() => [type.index, origine, jour];

  static Pochette depuis(Object? o) {
    final l = o as List;
    return Pochette(TypePochette.values[(l[0] as num).toInt().clamp(0, 2)], '${l[1]}', '${l[2]}');
  }
}

/// Une carte sortie d'une pochette.
class Carte {
  final ElementChimique element;
  final bool nouveau;

  /// Poussière gagnée (un double), 0 sinon.
  final int poussiere;
  const Carte(this.element, this.nouveau, this.poussiere);
  Rarete get rarete => rareteDe(element.z);
}

// ------------------------------------------------------------------ compteurs et grands défis

/// Ce que comptent les grands défis (valeurs « depuis toujours », qui ne baissent jamais).
enum Compteur {
  fiches, // fiches lues (une fois par fiche)
  fiches4, // fiches lues de 4 étoiles ou plus
  joursActifs, // jours où la personne a lu ou joué
  serie, // record de jours d'affilée
  semaines, // semaines complètes (5 jours actifs ou plus)
  jcJoues, // parties du Juste Chiffre
  jc80, // parties du Juste Chiffre à 80 points ou plus
  piles, // « Pile dans le mille » (99 points ou plus)
  quizJustes, // bonnes réponses au quiz « Ce jour-là »
  vocParties, // parties de « Mots en vrac »
  motsMaitrises, // mots maîtrisés (record)
  partages, // découvertes partagées
  collection, // éléments dans le tableau
  familles, // familles chimiques complètes
  semainesReussies, // semaines où les 3 défis de la semaine ont été réussis
  fabriques, // éléments fabriqués avec la poussière
  ouvertes, // pochettes ouvertes
}

class GrandDefi {
  final String id;
  final String titre; // français, traduit avec tr()
  final String quoi; // ce qu'on compte, ex. « Fiches lues »
  final Compteur compteur;
  final List<int> paliers;

  /// Récompense de chaque palier.
  final List<TypePochette> recompenses;
  const GrandDefi(this.id, this.titre, this.quoi, this.compteur, this.paliers, this.recompenses);
}

const _n = TypePochette.normale, _r = TypePochette.rare, _l = TypePochette.labo;

/// Récompenses d'un défi à [n] paliers : pochettes ordinaires, puis rares pour les 2 avant-derniers paliers,
/// Laboratoire pour le dernier.
List<TypePochette> _recompenses(int n) => [for (var i = 0; i < n; i++) i == n - 1 ? _l : (i >= n - 3 ? _r : _n)];

GrandDefi _defi(String id, String titre, String quoi, Compteur c, List<int> paliers) =>
    GrandDefi(id, titre, quoi, c, paliers, _recompenses(paliers.length));

/// Les 17 grands défis. Paliers espacés de plus en plus (pour quelqu'un qui vient chaque jour : le premier
/// vers 2 semaines, puis 1, 3, 5, 7, 10 mois… les derniers après 3 ans et plus).
final List<GrandDefi> grandsDefis = [
  _defi('lecteur', 'Lecteur', 'Fiches lues', Compteur.fiches, [40, 120, 250, 400, 600, 850, 1100, 1400, 1800, 2200, 2700, 3300]),
  _defi('decouvertes', 'Grandes découvertes', 'Fiches de 4 étoiles ou plus lues', Compteur.fiches4,
      [15, 50, 100, 180, 270, 380, 520, 680, 860, 1100]),
  _defi('fidele', 'Fidèle', 'Jours de visite', Compteur.joursActifs, [14, 45, 90, 150, 225, 320, 430, 560, 710, 880, 1070, 1300]),
  _defi('serie', 'Série', 'Jours d’affilée (record)', Compteur.serie, [7, 21, 45, 90, 150, 250, 365, 500, 730, 1000]),
  _defi('semaines', 'Semaines complètes', 'Semaines avec 5 jours de visite', Compteur.semaines,
      [2, 6, 13, 21, 32, 46, 62, 80, 100, 125, 155]),
  _defi('hebdo', 'Semaines réussies', 'Semaines avec les 3 défis réussis', Compteur.semainesReussies, [2, 6, 12, 20, 30, 45, 62, 82, 105, 130]),
  _defi('chiffre', 'Juste Chiffre', 'Parties jouées', Compteur.jcJoues, [14, 45, 90, 150, 225, 320, 430, 560, 710, 880, 1100]),
  _defi('viser', 'Viser juste', 'Parties à 80 points ou plus', Compteur.jc80, [5, 15, 30, 50, 80, 120, 170, 230, 300]),
  _defi('pile', 'Pile dans le mille', 'Parties à 99 points ou plus', Compteur.piles, [1, 3, 6, 10, 15, 22]),
  _defi('historien', 'Historien', 'Bonnes réponses à Ce jour-là', Compteur.quizJustes, [10, 30, 60, 100, 150, 210, 280, 370, 470, 600]),
  _defi('mots', 'Mots en vrac', 'Parties jouées', Compteur.vocParties, [10, 40, 90, 150, 225, 320, 430, 560, 720]),
  _defi('maitrises', 'Mots maîtrisés', 'Mots maîtrisés', Compteur.motsMaitrises, [5, 15, 30, 50, 80, 120, 170, 230]),
  _defi('partageur', 'Partageur', 'Découvertes partagées', Compteur.partages, [1, 3, 7, 15, 30, 50]),
  _defi('ouvreur', 'Ouvreur', 'Pochettes ouvertes', Compteur.ouvertes, [10, 30, 60, 100, 150, 220, 300, 400, 520]),
  _defi('artisan', 'Artisan', 'Éléments fabriqués', Compteur.fabriques, [1, 3, 6, 10, 15, 21, 28]),
  _defi('collection', 'Collectionneur', 'Éléments dans ton tableau', Compteur.collection, [20, 40, 60, 80, 95, 105, 112, 116]),
  GrandDefi('familles', 'Familles complètes', 'Familles chimiques complètes', Compteur.familles, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
      [_r, _r, _r, _r, _r, _l, _r, _l, _r, _l, _l]),
];

final Map<String, GrandDefi> grandDefiDe = {for (final d in grandsDefis) d.id: d};

/// Nombre total de paliers.
final int nombrePaliers = grandsDefis.fold(0, (s, d) => s + d.paliers.length);

// ------------------------------------------------------------------ défis de la semaine

/// Ce que comptent les défis de la semaine (remis à zéro chaque lundi).
enum CompteurSemaine { fiches, fiches4, jcJoues, jcMeilleur, quizJustes, vocParties, jours, partages }

class ModeleDefiSemaine {
  final String id;
  final String texte; // français avec {n}, traduit avec tr()
  final CompteurSemaine compteur;
  final int objectif;
  final String famille; // 'lecture', 'jeux', 'mots', 'visite', 'partage'
  const ModeleDefiSemaine(this.id, this.texte, this.compteur, this.objectif, this.famille);
}

const List<ModeleDefiSemaine> modelesSemaine = [
  ModeleDefiSemaine('lis5', 'Lis {n} fiches', CompteurSemaine.fiches, 5, 'lecture'),
  ModeleDefiSemaine('lis8', 'Lis {n} fiches', CompteurSemaine.fiches, 8, 'lecture'),
  ModeleDefiSemaine('lis4et', 'Lis {n} fiches de 4 étoiles ou plus', CompteurSemaine.fiches4, 2, 'lecture'),
  ModeleDefiSemaine('jc3', 'Joue {n} fois au Juste Chiffre', CompteurSemaine.jcJoues, 3, 'jeux'),
  ModeleDefiSemaine('jc70', 'Fais {n} points ou plus au Juste Chiffre', CompteurSemaine.jcMeilleur, 70, 'jeux'),
  ModeleDefiSemaine('jc85', 'Fais {n} points ou plus au Juste Chiffre', CompteurSemaine.jcMeilleur, 85, 'jeux'),
  ModeleDefiSemaine('quiz2', 'Réponds juste {n} fois à Ce jour-là', CompteurSemaine.quizJustes, 2, 'jeux'),
  ModeleDefiSemaine('quiz4', 'Réponds juste {n} fois à Ce jour-là', CompteurSemaine.quizJustes, 4, 'jeux'),
  ModeleDefiSemaine('voc3', 'Joue {n} jours à Mots en vrac', CompteurSemaine.vocParties, 3, 'mots'),
  ModeleDefiSemaine('voc5', 'Joue {n} jours à Mots en vrac', CompteurSemaine.vocParties, 5, 'mots'),
  ModeleDefiSemaine('jours3', 'Viens {n} jours cette semaine', CompteurSemaine.jours, 3, 'visite'),
  ModeleDefiSemaine('jours5', 'Viens {n} jours cette semaine', CompteurSemaine.jours, 5, 'visite'),
  ModeleDefiSemaine('partage1', 'Partage une découverte', CompteurSemaine.partages, 1, 'partage'),
];

final Map<String, ModeleDefiSemaine> modeleSemaineDe = {for (final m in modelesSemaine) m.id: m};

// ------------------------------------------------------------------ ce qui vient de se passer

/// Ce qu'une action vient de rapporter (pour la petite célébration) : pochettes gagnées, grands défis
/// passés (id:palier), défis de la semaine réussis, poussière.
class Gain {
  final List<Pochette> pochettes;
  final List<String> paliers;
  final List<String> defisSemaine;
  final int poussiere;
  const Gain([this.pochettes = const [], this.paliers = const [], this.defisSemaine = const [], this.poussiere = 0]);
  static const rien = Gain();
  bool get vide => pochettes.isEmpty && paliers.isEmpty && defisSemaine.isEmpty && poussiere == 0;
}

// ------------------------------------------------------------------ le tableau

class Tableau {
  /// Éléments gagnés : symbole → jour (2026-12-20).
  final Map<String, String> gagnes = {};

  /// Nombre de cartes reçues pour chaque élément (doubles compris).
  final Map<String, int> exemplaires = {};

  /// Poussière d'étoile en réserve.
  int poussiere = 0;

  /// Pochettes qui attendent d'être ouvertes (les plus anciennes d'abord).
  final List<Pochette> aOuvrir = [];

  /// Pochettes ouvertes depuis le début.
  int pochettesOuvertes = 0;

  /// Lundi de la dernière pochette de la semaine donnée.
  String semaineDonnee = '';

  /// Grands défis : id → nombre de paliers atteints.
  final Map<String, int> paliers = {};

  /// Familles chimiques complètes (déjà récompensées).
  final Set<String> famillesFaites = {};

  final Map<Compteur, int> compteurs = {};

  // Défis de la semaine
  String semaineDefis = '';
  final List<String> defisDeLaSemaine = [];
  final Set<String> defisSemaineFaits = {};
  bool bonusSemaineDonne = false;
  final Map<CompteurSemaine, int> compteursSemaine = {};
  String _dernierJourActif = '';

  // Une seule partie comptée par jour pour chaque jeu.
  String _jourChiffre = '', _jourQuiz = '', _jourVocab = '';

  /// Fiches déjà comptées (une fiche ne compte qu'une fois).
  final List<String> fichesComptees = [];

  /// Première ouverture faite (pochette de bienvenue, lectures d'avant comptées).
  bool amorce = false;

  /// Pochettes ordinaires ouvertes de suite sans nouvel élément (au bout de [garantieNouveau] - 1, le
  /// suivant est garanti).
  int sansNouveau = 0;

  /// Chance (en %) que la prochaine pochette ordinaire contienne un nouvel élément.
  int get chanceProchaine => sansNouveau >= garantieNouveau - 1 ? 100 : chanceNouveau;

  /// Pochettes ordinaires au plus avant un nouvel élément garanti (1 = la prochaine).
  int get garantieDans => (garantieNouveau - sansNouveau).clamp(1, garantieNouveau);

  /// Ce que la dernière ouverture a rapporté en plus (paliers « Collectionneur », familles complètes).
  Gain gainOuverture = Gain.rien;

  /// Hasard (remplaçable dans les tests).
  math.Random hasard = math.Random();

  // ------------------------------------------------------------------ lecture de l'état

  bool gagne(String s) => gagnes.containsKey(s);
  int get nombreGagnes => gagnes.length;
  int c(Compteur k) => compteurs[k] ?? 0;
  int cs(CompteurSemaine k) => compteursSemaine[k] ?? 0;
  double get avancement => nombreGagnes / elements.length;
  bool get complet => nombreGagnes >= elements.length;
  int exemplairesDe(String s) => exemplaires[s] ?? (gagne(s) ? 1 : 0);
  bool get pochetteSemaineEnAttente => aOuvrir.any((p) => p.deLaSemaine);

  /// Éléments gagnés d'une rareté.
  int gagnesDe(Rarete r) => elements.where((e) => rareteDe(e.z) == r && gagne(e.symbole)).length;

  /// Peut-on fabriquer [e] maintenant ?
  bool fabricable(ElementChimique e) => !gagne(e.symbole) && poussiere >= prixDe(e);

  /// L'élément manquant le moins cher à fabriquer (pour « le prochain »), ou null.
  ElementChimique? get prochainAFabriquer {
    ElementChimique? choix;
    for (final e in elements) {
      if (gagne(e.symbole)) continue;
      if (choix == null || prixDe(e) < prixDe(choix)) choix = e;
    }
    return choix;
  }

  /// Avancement d'un grand défi : (paliers atteints, valeur, objectif du prochain palier ou null si fini).
  (int, int, int?) etatDefi(GrandDefi d) {
    final p = paliers[d.id] ?? 0;
    final v = switch (d.compteur) {
      Compteur.collection => nombreGagnes,
      Compteur.ouvertes => pochettesOuvertes,
      _ => c(d.compteur),
    };
    return (p, v, p < d.paliers.length ? d.paliers[p] : null);
  }

  /// Le grand défi pas fini le plus proche de son prochain palier (pour l'onglet Jouer et le widget).
  GrandDefi? get defiLePlusProche {
    GrandDefi? choix;
    var meilleur = -1.0;
    for (final d in grandsDefis) {
      final (p, v, o) = etatDefi(d);
      if (o == null) continue;
      final avant = p == 0 ? 0 : d.paliers[p - 1];
      final f = (v - avant) / (o - avant);
      if (f > meilleur) {
        meilleur = f;
        choix = d;
      }
    }
    return choix;
  }

  /// Avancement d'un défi de la semaine : (fait, objectif).
  (int, int) etatDefiSemaine(String id) {
    final m = modeleSemaineDe[id];
    if (m == null) return (0, 1);
    return (cs(m.compteur).clamp(0, m.objectif), m.objectif);
  }

  // ------------------------------------------------------------------ la semaine

  /// À appeler à l'ouverture et à chaque action : pochette de la semaine et nouveaux défis le lundi.
  Gain semaine(String jour) {
    final lundi = lundiDe(jour);
    final ps = <Pochette>[];
    if (semaineDonnee != lundi) {
      semaineDonnee = lundi;
      // Elle attend jusqu'à la suivante, sans s'accumuler.
      aOuvrir.removeWhere((p) => p.deLaSemaine);
      final p = Pochette(TypePochette.normale, 'semaine', jour);
      aOuvrir.add(p);
      ps.add(p);
    }
    if (semaineDefis != lundi) {
      semaineDefis = lundi;
      compteursSemaine.clear();
      defisSemaineFaits.clear();
      bonusSemaineDonne = false;
      _choisirDefisSemaine(lundi);
    }
    return Gain(ps);
  }

  /// 3 défis : un de lecture, un de jeu (ou de visite pour qui ne joue jamais), un troisième varié.
  /// Tirés au sort à partir du lundi (les mêmes si on rouvre l'appli), sans répéter la semaine d'avant.
  void _choisirDefisSemaine(String lundi) {
    final avant = defisDeLaSemaine.toSet();
    final r = math.Random(lundi.hashCode ^ 0x5eed);
    final joue = c(Compteur.jcJoues) + c(Compteur.quizJustes) > 0;
    final mots = c(Compteur.vocParties) > 0 || {for (final m in etat.vocabulaire) m.mot.toLowerCase()}.length >= 4;
    ModeleDefiSemaine tirer(bool Function(ModeleDefiSemaine) ok, Set<String> pris) {
      final l = modelesSemaine.where((m) => ok(m) && !pris.contains(m.id)).toList();
      final frais = l.where((m) => !avant.contains(m.id)).toList();
      final choix = frais.isNotEmpty ? frais : l;
      return choix[r.nextInt(choix.length)];
    }

    final pris = <String>{};
    final a = tirer((m) => m.famille == 'lecture', pris);
    pris.add(a.id);
    // Deux défis de lecture qui comptent la même chose ne vont pas ensemble.
    final b = tirer((m) => joue ? m.famille == 'jeux' : m.famille == 'visite', pris);
    pris.add(b.id);
    final c3 = tirer(
        (m) =>
            m.compteur != a.compteur &&
            m.compteur != b.compteur &&
            (m.famille == 'visite' || m.famille == 'partage' || (m.famille == 'mots' && mots) || (m.famille == 'jeux' && joue)),
        pris);
    defisDeLaSemaine
      ..clear()
      ..addAll([a.id, b.id, c3.id]);
  }

  void _plusSemaine(CompteurSemaine k, [int n = 1]) => compteursSemaine[k] = cs(k) + n;

  void _maxSemaine(CompteurSemaine k, int v) {
    if (v > cs(k)) compteursSemaine[k] = v;
  }

  /// Un jour d'activité (lecture ou jeu) : compte pour le défi « Viens N jours ».
  void _actif(String jour) {
    if (_dernierJourActif == jour) return;
    _dernierJourActif = jour;
    _plusSemaine(CompteurSemaine.jours);
  }

  // ------------------------------------------------------------------ actions

  void _plus(Compteur k, [int n = 1]) => compteurs[k] = c(k) + n;

  void _max(Compteur k, int v) {
    if (v > c(k)) compteurs[k] = v;
  }

  /// Après chaque action : défis de la semaine, grands défis, familles.
  Gain _fin(String jour, [List<Pochette> deja = const []]) {
    final ps = <Pochette>[...deja];
    final pal = <String>[];
    final ds = <String>[];
    var pous = 0;
    for (final id in defisDeLaSemaine) {
      if (defisSemaineFaits.contains(id)) continue;
      final (f, o) = etatDefiSemaine(id);
      if (f >= o) {
        defisSemaineFaits.add(id);
        ds.add(id);
        pous += poussiereDefiSemaine;
      }
    }
    if (!bonusSemaineDonne && defisDeLaSemaine.isNotEmpty && defisSemaineFaits.length >= defisDeLaSemaine.length) {
      bonusSemaineDonne = true;
      _plus(Compteur.semainesReussies);
      ps.add(Pochette(TypePochette.normale, 'defis_semaine', jour));
    }
    poussiere += pous;
    _verifierFamilles();
    _verifierPaliers(jour, ps, pal);
    aOuvrir.addAll(ps.where((p) => !aOuvrir.contains(p)));
    return Gain(ps, pal, ds, pous);
  }

  void _verifierPaliers(String jour, List<Pochette> ps, List<String> pal) {
    for (final d in grandsDefis) {
      while (true) {
        final (p, v, o) = etatDefi(d);
        if (o == null || v < o) break;
        paliers[d.id] = p + 1;
        pal.add('${d.id}:${p + 1}');
        ps.add(Pochette(d.recompenses[p], '${d.id}:${p + 1}', jour));
      }
    }
  }

  void _verifierFamilles() {
    for (final cat in Categorie.values) {
      if (famillesFaites.contains(cat.name)) continue;
      if (elements.where((e) => e.categorie == cat).every((e) => gagne(e.symbole))) famillesFaites.add(cat.name);
    }
    _max(Compteur.familles, famillesFaites.length);
  }

  /// Une fiche lue (une seule fois par fiche). [etoiles] : son importance (1 à 5).
  Gain lecture(String id, String jour, {int etoiles = 0}) {
    if (id.isEmpty || fichesComptees.contains(id)) return Gain.rien;
    fichesComptees.add(id);
    if (fichesComptees.length > 3000) fichesComptees.removeRange(0, fichesComptees.length - 3000);
    _actif(jour);
    _plus(Compteur.fiches);
    _plusSemaine(CompteurSemaine.fiches);
    if (etoiles >= 4) {
      _plus(Compteur.fiches4);
      _plusSemaine(CompteurSemaine.fiches4);
    }
    return _fin(jour);
  }

  /// Le Juste Chiffre du jour (une seule partie comptée par jour).
  Gain jeuChiffre(int points, String jour) {
    if (_jourChiffre == jour) return Gain.rien;
    _jourChiffre = jour;
    _actif(jour);
    _plus(Compteur.jcJoues);
    _plusSemaine(CompteurSemaine.jcJoues);
    _maxSemaine(CompteurSemaine.jcMeilleur, points);
    if (points >= 80) _plus(Compteur.jc80);
    if (points >= pointsPile) _plus(Compteur.piles);
    return _fin(jour);
  }

  /// Le quiz « Ce jour-là » du jour (une seule réponse comptée par jour).
  Gain quiz(bool juste, String jour) {
    if (_jourQuiz == jour) return Gain.rien;
    _jourQuiz = jour;
    _actif(jour);
    if (juste) {
      _plus(Compteur.quizJustes);
      _plusSemaine(CompteurSemaine.quizJustes);
    }
    return _fin(jour);
  }

  /// La partie du jour de « Mots en vrac » et le nombre de mots maîtrisés.
  Gain vocabulaire(int maitrises, String jour) {
    _max(Compteur.motsMaitrises, maitrises);
    if (_jourVocab == jour) return _fin(jour);
    _jourVocab = jour;
    _actif(jour);
    _plus(Compteur.vocParties);
    _plusSemaine(CompteurSemaine.vocParties);
    return _fin(jour);
  }

  /// Une découverte partagée.
  Gain partage(String jour) {
    _plus(Compteur.partages);
    _plusSemaine(CompteurSemaine.partages);
    return _fin(jour);
  }

  /// Jours actifs, record de série et semaines complètes (calculés depuis le journal).
  Gain jours(int joursActifs, int recordSerie, int semainesCompletes, String jour) {
    _max(Compteur.joursActifs, joursActifs);
    _max(Compteur.serie, recordSerie);
    _max(Compteur.semaines, semainesCompletes);
    return _fin(jour);
  }

  /// Première ouverture : une pochette de bienvenue, et les fiches déjà lues comptent (sans célébration).
  Gain amorcer(int lecturesPassees, String jour) {
    if (amorce) return Gain.rien;
    amorce = true;
    final p = Pochette(TypePochette.normale, 'bienvenue', jour);
    if (lecturesPassees > c(Compteur.fiches)) _max(Compteur.fiches, lecturesPassees.clamp(0, 2000));
    return _fin(jour, [p]);
  }

  // ------------------------------------------------------------------ ouvrir, fabriquer

  /// Ouvre une pochette (la première en attente si [p] est nul) : ses cartes, dans l'ordre d'affichage
  /// (la plus rare en dernier, pour finir sur la meilleure surprise).
  List<Carte> ouvrir(String jour, [Pochette? p]) {
    p ??= aOuvrir.isEmpty ? null : aOuvrir.first;
    if (p == null || !aOuvrir.remove(p)) return const [];
    pochettesOuvertes++;
    final nouveaux = <ElementChimique>[];
    ElementChimique? manquant(bool Function(Rarete) ok) => _nouveauDans(ok, nouveaux);
    if (p.origine == 'bienvenue') {
      // Bienvenue : 3 nouveaux éléments, communs ou peu communs.
      for (var i = 0; i < cartesParPochette; i++) {
        final e = manquant((r) => r.index <= Rarete.peuCommun.index) ?? manquant((r) => true);
        if (e != null) nouveaux.add(e);
      }
    } else {
      switch (p.type) {
        case TypePochette.labo:
          final e = manquant((r) => r == Rarete.artificiel) ?? manquant((r) => r.index >= Rarete.tresRare.index) ?? manquant((r) => true);
          if (e != null) nouveaux.add(e);
        case TypePochette.rare:
          // Une chance sur deux d'un nouveau très rare ou fugace ; sinon une carte très rare (souvent un double).
          if (hasard.nextInt(100) < chanceNouveauRare) {
            final e = manquant((r) => r == Rarete.tresRare || r == Rarete.fugace) ?? manquant((r) => true);
            if (e != null) nouveaux.add(e);
          }
        case TypePochette.normale:
          if (gagnes.isEmpty || hasard.nextInt(100) < chanceProchaine) {
            final e = manquant((r) => true);
            if (e != null) nouveaux.add(e);
          }
          sansNouveau = nouveaux.isEmpty ? sansNouveau + 1 : 0;
      }
    }
    final cartes = [for (final e in nouveaux) _carte(e, jour)];
    final dejaTires = {for (final e in nouveaux) e.symbole};
    while (cartes.length < cartesParPochette) {
      final e = _double(dejaTires);
      if (e == null) break;
      dejaTires.add(e.symbole);
      cartes.add(_carte(e, jour));
    }
    cartes.sort((a, b) => a.rarete.index.compareTo(b.rarete.index));
    gainOuverture = _fin(jour);
    return cartes;
  }

  /// Un élément qui manque encore : la rareté est tirée selon [chancesRaretes] parmi celles qui ont des
  /// éléments manquants (et que [ok] accepte), puis l'élément au hasard dans cette rareté.
  ElementChimique? _nouveauDans(bool Function(Rarete) ok, List<ElementChimique> exclus) {
    final pris = {for (final e in exclus) e.symbole};
    final parRarete = <Rarete, List<ElementChimique>>{};
    for (final e in elements) {
      final r = rareteDe(e.z);
      if (!ok(r) || gagne(e.symbole) || pris.contains(e.symbole)) continue;
      (parRarete[r] ??= []).add(e);
    }
    if (parRarete.isEmpty) return null;
    final r = _tirerRarete(parRarete.keys.toSet());
    final l = parRarete[r]!;
    return l[hasard.nextInt(l.length)];
  }

  /// Un double : un élément déjà gagné, rareté tirée selon [chancesRaretes] ; pas deux fois le même dans
  /// une pochette tant que c'est possible.
  ElementChimique? _double(Set<String> exclus) {
    final parRarete = <Rarete, List<ElementChimique>>{};
    for (final e in elements) {
      if (!gagne(e.symbole) || exclus.contains(e.symbole)) continue;
      (parRarete[rareteDe(e.z)] ??= []).add(e);
    }
    if (parRarete.isEmpty) {
      final tous = elements.where((e) => gagne(e.symbole)).toList();
      return tous.isEmpty ? null : tous[hasard.nextInt(tous.length)];
    }
    final r = _tirerRarete(parRarete.keys.toSet());
    final l = parRarete[r]!;
    return l[hasard.nextInt(l.length)];
  }

  Rarete _tirerRarete(Set<Rarete> possibles) {
    final l = Rarete.values.where(possibles.contains).toList();
    final total = l.fold(0, (a, r) => a + chancesRaretes[r.index]);
    var x = hasard.nextInt(total);
    for (final r in l) {
      if (x < chancesRaretes[r.index]) return r;
      x -= chancesRaretes[r.index];
    }
    return l.last;
  }

  Carte _carte(ElementChimique e, String jour) {
    final s = e.symbole;
    exemplaires[s] = exemplairesDe(s) + 1;
    if (gagne(s)) {
      final p = poussiereDouble[rareteDe(e.z).index];
      poussiere += p;
      return Carte(e, false, p);
    }
    gagnes[s] = jour;
    return Carte(e, true, 0);
  }

  /// Fabrique [e] avec la poussière d'étoile. Renvoie ce que ça rapporte (paliers « Collectionneur »…).
  Gain? fabriquer(ElementChimique e, String jour) {
    if (!fabricable(e)) return null;
    poussiere -= prixDe(e);
    _plus(Compteur.fabriques);
    gagnes[e.symbole] = jour;
    exemplaires[e.symbole] = exemplairesDe(e.symbole) + 1;
    return _fin(jour);
  }

  // ------------------------------------------------------------------ sauvegarde

  Map<String, dynamic> versJson() => {
        'v': 4,
        'g': gagnes,
        'x': exemplaires,
        'p': poussiere,
        'o': [for (final p in aOuvrir) p.versJson()],
        'po': pochettesOuvertes,
        'sd': semaineDonnee,
        'pal': paliers,
        'fam': famillesFaites.toList(),
        'c': {for (final e in compteurs.entries) e.key.name: e.value},
        'sem': [semaineDefis, defisDeLaSemaine, defisSemaineFaits.toList(), bonusSemaineDonne, _dernierJourActif],
        'cs': {for (final e in compteursSemaine.entries) e.key.name: e.value},
        'jeux': [_jourChiffre, _jourQuiz, _jourVocab],
        'fc': fichesComptees,
        'a': amorce,
        'sn': sansNouveau,
      };

  void depuisJson(Map<String, dynamic> j) {
    gagnes.clear();
    exemplaires.clear();
    aOuvrir.clear();
    paliers.clear();
    famillesFaites.clear();
    compteurs.clear();
    compteursSemaine.clear();
    defisDeLaSemaine.clear();
    defisSemaineFaits.clear();
    fichesComptees
      ..clear()
      ..addAll([for (final x in (j['fc'] as List? ?? const [])) x.toString()]);
    gagnes.addAll({for (final e in (j['g'] as Map? ?? const {}).entries) e.key.toString(): e.value.toString()});
    final v = (j['v'] as num?)?.toInt() ?? 1;
    if (v < 3) {
      _migrer(j, v);
      return;
    }
    amorce = j['a'] == true;
    sansNouveau = (j['sn'] as num?)?.toInt() ?? 0;
    exemplaires.addAll({for (final e in (j['x'] as Map? ?? const {}).entries) e.key.toString(): (e.value as num).toInt()});
    poussiere = (j['p'] as num?)?.toInt() ?? 0;
    for (final o in (j['o'] as List? ?? const [])) {
      try {
        aOuvrir.add(Pochette.depuis(o));
      } catch (_) {}
    }
    pochettesOuvertes = (j['po'] as num?)?.toInt() ?? 0;
    semaineDonnee = '${j['sd'] ?? ''}';
    paliers.addAll({for (final e in (j['pal'] as Map? ?? const {}).entries) e.key.toString(): (e.value as num).toInt()});
    famillesFaites.addAll([for (final x in (j['fam'] as List? ?? const [])) x.toString()]);
    _lireCompteurs(j['c']);
    final s = j['sem'];
    if (s is List && s.length >= 5) {
      semaineDefis = '${s[0]}';
      defisDeLaSemaine.addAll([for (final x in s[1] as List) x.toString()].where(modeleSemaineDe.containsKey));
      defisSemaineFaits.addAll([for (final x in s[2] as List) x.toString()]);
      bonusSemaineDonne = s[3] == true;
      _dernierJourActif = '${s[4]}';
    }
    for (final e in (j['cs'] as Map? ?? const {}).entries) {
      final k = CompteurSemaine.values.where((x) => x.name == e.key).firstOrNull;
      if (k != null) compteursSemaine[k] = (e.value as num).toInt();
    }
    final l = j['jeux'];
    if (l is List && l.length >= 3) {
      _jourChiffre = '${l[0]}';
      _jourQuiz = '${l[1]}';
      _jourVocab = '${l[2]}';
    }
    // Version 3 (1.0.85) → 4 : les paliers ont changé. Ceux déjà atteints avec les nouveaux seuils sont
    // comptés sans redonner de pochettes (elles ont déjà été données avec l'ancien barème).
    if (v == 3) {
      for (final d in grandsDefis) {
        final (_, val, _) = etatDefi(d);
        paliers[d.id] = d.paliers.where((x) => x <= val).length;
      }
    }
  }

  void _lireCompteurs(Object? m) {
    for (final e in (m as Map? ?? const {}).entries) {
      final k = Compteur.values.where((x) => x.name == e.key).firstOrNull;
      if (k != null) compteurs[k] = (e.value as num).toInt();
    }
  }

  /// Versions 1 et 2 → version 3 : rien de ce qui a été gagné n'est perdu.
  /// - les éléments gagnés restent gagnés (version 1 : les éléments « découverts ») ;
  /// - les atomes en réserve deviennent de la poussière (10 atomes = 1) ;
  /// - les compteurs connus servent aux grands défis (les paliers atteints donnent leurs pochettes au
  ///   prochain calcul, avec la pochette de bienvenue : `amorce` reste à faux).
  void _migrer(Map<String, dynamic> j, int v) {
    if (v == 1) {
      gagnes.clear();
      gagnes.addAll({for (final e in (j['d'] as Map? ?? const {}).entries) e.key.toString(): e.value.toString()});
      _max(Compteur.fiches, fichesComptees.length);
      _max(Compteur.joursActifs, (j['j'] as num?)?.toInt() ?? 0);
      return;
    }
    poussiere = ((j['at'] as num?)?.toInt() ?? 0) ~/ atomesParPoussiere;
    final ancien = <String, int>{
      for (final e in (j['c'] as Map? ?? const {}).entries) e.key.toString(): (e.value as num).toInt(),
    };
    _max(Compteur.fiches, ancien['fiches'] ?? 0);
    _max(Compteur.joursActifs, ancien['joursActifs'] ?? 0);
    _max(Compteur.serie, ancien['serie'] ?? 0);
    _max(Compteur.jcJoues, ancien['jcJoues'] ?? 0);
    _max(Compteur.piles, ancien['piles'] ?? 0);
    _max(Compteur.jc80, ancien['jc90'] ?? 0); // au moins les parties à 90 points
    _max(Compteur.quizJustes, ancien['quizJustes'] ?? 0);
    _max(Compteur.motsMaitrises, ancien['motsMaitrises'] ?? 0);
  }
}
