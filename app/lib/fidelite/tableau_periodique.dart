// Tableau périodique des découvertes, version 2 (20/12/2026, demande de Maxime : « rendre le tableau
// périodique encore plus long à compléter mais en simplifiant sa compréhension [...] tu peux aussi en
// faire gagner avec les jeux »).
//
// LA RÈGLE, en une phrase : « Tu gagnes des atomes en lisant et en jouant ; dès que tu en as assez,
// le prochain élément du tableau apparaît. Les 17 légendaires se gagnent chacun par un exploit. »
// Trois notions seulement : les atomes, le prix de chaque case, les exploits des légendaires.
//
//  • Atomes : fiche lue 10 (une fois par fiche) · Juste Chiffre : les points ÷ 5 (0 à 20), et
//    « Pile dans le mille » (99 points ou plus) + 100 · quiz « Ce jour-là » : 20 si juste, 5 sinon ·
//    jeu de vocabulaire « Mots en vrac » : 2 par bonne réponse (3 parties comptées par jour).
//  • Les 101 éléments « normaux » arrivent tout seuls, dans l'ordre du tableau (H, He, Li…),
//    chacun pour son prix (10 atomes pour l'hydrogène… environ 2 900 pour les derniers).
//  • Les 17 légendaires (or, platine, néon, francium…) ne s'achètent pas : chacun a son exploit
//    (« Pile dans le mille au Juste Chiffre » pour l'or, « 7 bonnes réponses de suite » pour le
//    rhodium…). L'oganesson, le dernier, arrive quand les 117 autres sont là.
//
// Durées : voir la simulation dans test/fidelite_habitude_test.dart et `dureeReguliere` plus bas.
//
// Ce qui avait été gagné avec la version 1 (19/12, version 1.0.83 : découvertes, fusions, éclats)
// est GARDÉ : les éléments découverts restent gagnés, et les rencontres et éclats en plus sont
// changés en atomes (`depuisJson`, migration).

import 'package:intl/intl.dart';

import '../etat.dart';
import 'elements.dart';

/// Nombre de jours entre deux clés de jour (2026-12-19), sans souci d'heure d'été.
int ecartJours(String de, String a) {
  DateTime lire(String k) {
    final m = k.split('-');
    return DateTime.utc(int.parse(m[0]), int.parse(m[1]), int.parse(m[2]));
  }

  return lire(a).difference(lire(de)).inDays;
}

/// « 0,4 % », « 29 % » : avancement écrit dans la langue de l'appli (une décimale sous 10 %).
String texteAvancement(double fraction) {
  final v = fraction * 100;
  final f = NumberFormat.decimalPatternDigits(locale: etat.langue, decimalDigits: v < 10 && v > 0 ? 1 : 0);
  return '${f.format(v)} %';
}

// ------------------------------------------------------------------ les atomes

/// Atomes d'une fiche lue (une seule fois par fiche).
const int atomesFiche = 10;

/// « Pile dans le mille » au Juste Chiffre : 99 points ou plus.
const int pointsPile = 99;

/// Bonus d'un « Pile dans le mille ».
const int atomesPile = 100;

/// Atomes d'une partie du Juste Chiffre : les points ÷ 5 (0 à 20), + 100 pour un « Pile dans le mille ».
int atomesChiffre(int points) => (points.clamp(0, 100) / 5).round() + (points >= pointsPile ? atomesPile : 0);

/// Atomes du quiz « Ce jour-là » : 20 pour une bonne réponse, 5 pour avoir joué.
int atomesQuiz(bool juste) => juste ? 20 : 5;

/// Atomes d'une bonne réponse au jeu de vocabulaire (les 3 premières parties du jour seulement).
const int atomesMot = 2;
const int partiesVocabComptees = 3;

// ------------------------------------------------------------------ les exploits (légendaires)

/// Ce que compte un exploit.
enum Compteur {
  jc90, // parties du Juste Chiffre à 90 points ou plus
  doubles, // jours où les deux jeux sont réussis (quiz juste et 80 points ou plus)
  quizSuite, // meilleure suite de bonnes réponses au quiz
  piles, // « Pile dans le mille »
  jc80Suite, // meilleure suite de jours d'affilée à 80 points ou plus
  serie, // record de jours d'affilée sur NovaSTEM
  moyenneMois, // meilleure moyenne du Juste Chiffre sur un mois (20 parties au moins)
  quizJustes, // bonnes réponses au quiz, au total
  jcJoues, // parties du Juste Chiffre, au total
  fiches, // fiches lues, au total
  vocParfaites, // parties parfaites au jeu de vocabulaire (5 sur 5)
  motsMaitrises, // mots maîtrisés au jeu de vocabulaire (record)
  joursActifs, // jours actifs au total
  autres, // éléments gagnés (pour l'oganesson : les 117 autres)
}

/// L'exploit d'un élément légendaire : ce qu'il faut faire, écrit sur sa case.
class Exploit {
  final String symbole;
  final Compteur compteur;
  final int objectif;

  /// Texte court (français, traduit avec tr()), écrit sur la case.
  final String texte;
  const Exploit(this.symbole, this.compteur, this.objectif, this.texte);
}

/// Les 17 légendaires, du plus accessible au plus rare.
const List<Exploit> exploits = [
  Exploit('Ag', Compteur.jc90, 1, '90 points ou plus au Juste Chiffre'),
  Exploit('Ar', Compteur.vocParfaites, 1, 'Un sans-faute au jeu de vocabulaire'),
  Exploit('Ne', Compteur.doubles, 1, 'Les deux jeux réussis le même jour'),
  Exploit('Rh', Compteur.quizSuite, 7, '7 bonnes réponses de suite au quiz'),
  Exploit('Au', Compteur.piles, 1, 'Pile dans le mille au Juste Chiffre'),
  Exploit('Os', Compteur.jc80Suite, 3, '80 points ou plus 3 jours d’affilée'),
  Exploit('Rn', Compteur.serie, 30, '30 jours d’affilée sur NovaSTEM'),
  Exploit('Kr', Compteur.motsMaitrises, 30, '30 mots maîtrisés au jeu de vocabulaire'),
  Exploit('Ir', Compteur.moyenneMois, 65, 'Moyenne de 65 points sur un mois'),
  Exploit('Pd', Compteur.quizJustes, 100, '100 bonnes réponses au quiz'),
  Exploit('W', Compteur.jcJoues, 200, '200 parties du Juste Chiffre'),
  Exploit('Re', Compteur.quizSuite, 10, '10 bonnes réponses de suite au quiz'),
  Exploit('Pt', Compteur.piles, 10, '10 fois Pile dans le mille'),
  Exploit('Xe', Compteur.joursActifs, 365, '365 jours actifs'),
  Exploit('Ra', Compteur.fiches, 1500, '1 500 fiches lues'),
  Exploit('Fr', Compteur.serie, 100, '100 jours d’affilée sur NovaSTEM'),
  Exploit('Og', Compteur.autres, 117, 'Le dernier : quand les 117 autres sont là'),
];

final Map<String, Exploit> exploitDe = {for (final x in exploits) x.symbole: x};

bool estLegendaire(String s) => exploitDe.containsKey(s);

/// Prix d'un élément normal, en atomes : 11 × numéro atomique + un peu plus pour les lourds
/// (10 pour l'hydrogène, 300 pour le fer, 1 450 pour le plomb, 2 900 pour les derniers).
/// Arrondi à 5, 10 ou 50 près pour rester lisible. 0 pour un légendaire (il ne s'achète pas).
int prix(ElementChimique e) {
  if (estLegendaire(e.symbole)) return 0;
  final x = 11 * e.z + 0.001 * e.z * e.z * e.z;
  if (x < 100) return (x / 5).round() * 5;
  if (x < 1000) return (x / 10).round() * 10;
  return (x / 50).round() * 50;
}

/// Somme des prix de tous les éléments normaux.
final int prixTotal = elements.fold(0, (s, e) => s + prix(e));

/// Durées de la simulation (test/fidelite_habitude_test.dart), affichées dans « Comment ça marche ? ».
/// Personne très régulière : 3 fiches et les deux jeux chaque jour, une partie de vocabulaire, scores moyens.
const String dureeReguliere = 'environ 4 ans et demi';

// ------------------------------------------------------------------ ce qui vient de se passer

/// Gain d'une action : atomes et éléments obtenus (pour la petite célébration).
class Gain {
  final int atomes;
  final List<String> elements;
  const Gain(this.atomes, this.elements);
  static const rien = Gain(0, []);
  bool get vide => atomes == 0 && elements.isEmpty;
}

// ------------------------------------------------------------------ le tableau

class Tableau {
  /// Éléments gagnés : symbole → jour (2026-12-20).
  final Map<String, String> gagnes = {};

  /// Atomes en réserve pour le prochain élément (toujours moins que son prix).
  int atomes = 0;

  /// Atomes gagnés depuis le début.
  int atomesTotal = 0;

  /// Compteurs des exploits (valeurs « depuis toujours », qui ne baissent jamais).
  final Map<Compteur, int> compteurs = {};

  // État des jeux pour les suites et la moyenne du mois.
  String _jourChiffre = '', _jourQuiz = '';
  int _pointsDuJour = -1; // points du Juste Chiffre de _jourChiffre
  bool _quizJusteDuJour = false;
  int _suiteQuiz = 0, _suite80 = 0;
  String _jour80 = '';
  String _mois = '';
  int _moisSomme = 0, _moisParties = 0;
  String _jourVocab = '';
  int _partiesVocab = 0; // parties de vocabulaire de _jourVocab

  /// Fiches déjà comptées (une fiche ne donne des atomes qu'une fois).
  final List<String> fichesComptees = [];

  /// Lectures d'avant le tableau déjà comptées (fait une fois).
  bool amorce = false;

  // ------------------------------------------------------------------ lecture de l'état

  bool gagne(String s) => gagnes.containsKey(s);
  int get nombreGagnes => gagnes.length;
  int c(Compteur k) => compteurs[k] ?? 0;

  /// Avancement de toute la collection (en nombre d'éléments), de 0 à 1.
  double get avancement => nombreGagnes / elements.length;
  bool get complet => nombreGagnes >= elements.length;

  /// Prochain élément à venir avec les atomes (le plus léger pas encore gagné), ou null.
  ElementChimique? get prochain {
    for (final e in elements) {
      if (!estLegendaire(e.symbole) && !gagne(e.symbole)) return e;
    }
    return null;
  }

  /// Atomes qu'il faut encore gagner pour obtenir [e] (en comptant les éléments avant lui).
  int resteAtomes(ElementChimique e) {
    if (gagne(e.symbole) || estLegendaire(e.symbole)) return 0;
    var reste = -atomes;
    for (final x in elements) {
      if (x.z > e.z) break;
      if (!gagne(x.symbole)) reste += prix(x);
    }
    return reste < 0 ? 0 : reste;
  }

  /// Avancement d'un exploit : (fait, objectif). Pour une suite : la suite en cours ; pour la
  /// moyenne du mois : la moyenne du mois en cours (elle compte à partir de 20 parties).
  (int, int) progresExploit(Exploit x) {
    final o = x.objectif;
    if (gagne(x.symbole)) return (o, o);
    final v = switch (x.compteur) {
      Compteur.autres => nombreGagnes,
      Compteur.moyenneMois => _moisParties == 0 ? 0 : (_moisSomme / _moisParties).round(),
      Compteur.quizSuite => _suiteQuiz,
      Compteur.jc80Suite => _suite80,
      _ => c(x.compteur),
    };
    return (v.clamp(0, o), o);
  }

  /// Parties du Juste Chiffre ce mois-ci (pour l'exploit de la moyenne : 20 au moins).
  int get partiesDuMois => _moisParties;

  /// Le légendaire pas encore gagné le plus avancé (pour « le prochain exploit »).
  Exploit? get exploitLePlusProche {
    Exploit? choix;
    var meilleur = -1.0;
    for (final x in exploits) {
      if (gagne(x.symbole)) continue;
      final (f, o) = progresExploit(x);
      final v = f / o;
      if (v > meilleur) {
        meilleur = v;
        choix = x;
      }
    }
    return choix;
  }

  // ------------------------------------------------------------------ gagner

  void _gagner(String s, String jour, List<String> ev) {
    if (gagnes.containsKey(s)) return;
    gagnes[s] = jour;
    ev.add(s);
  }

  /// Dépense les atomes en réserve : les éléments arrivent dans l'ordre, tant qu'il y en a assez.
  void _depenser(String jour, List<String> ev) {
    while (true) {
      final e = prochain;
      if (e == null || atomes < prix(e)) break;
      atomes -= prix(e);
      _gagner(e.symbole, jour, ev);
    }
  }

  /// Vérifie les exploits (et l'oganesson en dernier).
  void _verifierExploits(String jour, List<String> ev) {
    for (final x in exploits) {
      if (gagne(x.symbole)) continue;
      final ok = switch (x.compteur) {
        Compteur.autres => nombreGagnes >= elements.length - 1,
        _ => c(x.compteur) >= x.objectif,
      };
      if (ok) _gagner(x.symbole, jour, ev);
    }
  }

  void _max(Compteur k, int v) {
    if (v > c(k)) compteurs[k] = v;
  }

  void _plus(Compteur k, [int n = 1]) => compteurs[k] = c(k) + n;

  Gain _fin(int atomesGagnes, String jour) {
    final ev = <String>[];
    atomes += atomesGagnes;
    atomesTotal += atomesGagnes;
    _depenser(jour, ev);
    _verifierExploits(jour, ev);
    return Gain(atomesGagnes, ev);
  }

  /// Une fiche lue (une seule fois par fiche).
  Gain lecture(String id, String jour) {
    if (id.isEmpty || fichesComptees.contains(id)) return Gain.rien;
    fichesComptees.add(id);
    if (fichesComptees.length > 2000) fichesComptees.removeRange(0, fichesComptees.length - 2000);
    _plus(Compteur.fiches);
    return _fin(atomesFiche, jour);
  }

  /// Le Juste Chiffre du jour (une seule partie comptée par jour).
  Gain jeuChiffre(int points, String jour) {
    if (_jourChiffre == jour) return Gain.rien;
    _jourChiffre = jour;
    _pointsDuJour = points;
    _plus(Compteur.jcJoues);
    if (points >= 90) _plus(Compteur.jc90);
    if (points >= pointsPile) _plus(Compteur.piles);
    // 80 points ou plus des jours qui se suivent.
    if (points >= 80) {
      _suite80 = (_jour80.isNotEmpty && ecartJours(_jour80, jour) == 1) ? _suite80 + 1 : 1;
      _jour80 = jour;
      _max(Compteur.jc80Suite, _suite80);
    } else {
      _suite80 = 0;
      _jour80 = '';
    }
    // Moyenne du mois civil (20 parties au moins pour compter).
    final mois = jour.substring(0, 7);
    if (mois != _mois) {
      _mois = mois;
      _moisSomme = 0;
      _moisParties = 0;
    }
    _moisSomme += points;
    _moisParties++;
    if (_moisParties >= 20) _max(Compteur.moyenneMois, (_moisSomme / _moisParties).floor());
    _double(jour);
    return _fin(atomesChiffre(points), jour);
  }

  /// Le quiz « Ce jour-là » du jour (une seule réponse comptée par jour).
  Gain quiz(bool juste, String jour) {
    if (_jourQuiz == jour) return Gain.rien;
    _jourQuiz = jour;
    _quizJusteDuJour = juste;
    if (juste) {
      _plus(Compteur.quizJustes);
      _suiteQuiz++;
      _max(Compteur.quizSuite, _suiteQuiz);
    } else {
      _suiteQuiz = 0;
    }
    _double(jour);
    return _fin(atomesQuiz(juste), jour);
  }

  /// Les deux jeux réussis le même jour (quiz juste et 80 points ou plus).
  void _double(String jour) {
    if (_jourChiffre == jour && _jourQuiz == jour && _quizJusteDuJour && _pointsDuJour >= 80) _plus(Compteur.doubles);
  }

  /// Une partie du jeu de vocabulaire « Mots en vrac » : [bonnes] sur [total], et le nombre de mots
  /// maîtrisés. Rejouable sans limite, mais seules les 3 premières parties du jour rapportent des atomes.
  Gain vocabulaire(int bonnes, int total, int maitrises, String jour) {
    if (jour != _jourVocab) {
      _jourVocab = jour;
      _partiesVocab = 0;
    }
    _partiesVocab++;
    if (total >= 5 && bonnes >= total) _plus(Compteur.vocParfaites);
    _max(Compteur.motsMaitrises, maitrises);
    return _fin(_partiesVocab <= partiesVocabComptees ? bonnes.clamp(0, total) * atomesMot : 0, jour);
  }

  /// Jours actifs au total et record de série (exploits de fidélité).
  Gain jours(int joursActifs, int recordSerie, String jour) {
    _max(Compteur.joursActifs, joursActifs);
    _max(Compteur.serie, recordSerie);
    return _fin(0, jour);
  }

  /// Première ouverture du tableau : les fiches déjà lues comptent (150 au plus), sans célébration.
  void amorcer(int lecturesPassees, String jour) {
    if (amorce) return;
    amorce = true;
    final n = lecturesPassees.clamp(0, 150);
    _plus(Compteur.fiches, n);
    _fin(n * atomesFiche, jour);
  }

  // ------------------------------------------------------------------ sauvegarde

  Map<String, dynamic> versJson() => {
        'v': 2,
        'g': gagnes,
        'at': atomes,
        'tot': atomesTotal,
        'c': {for (final e in compteurs.entries) e.key.name: e.value},
        'jeux': [_jourChiffre, _jourQuiz, _pointsDuJour, _quizJusteDuJour, _suiteQuiz, _suite80, _jour80, _mois, _moisSomme, _moisParties, _jourVocab, _partiesVocab],
        'fc': fichesComptees,
        'a': amorce,
      };

  void depuisJson(Map<String, dynamic> j) {
    gagnes.clear();
    compteurs.clear();
    fichesComptees
      ..clear()
      ..addAll([for (final x in (j['fc'] as List? ?? const [])) x.toString()]);
    amorce = j['a'] == true;
    if (j['v'] == 2) {
      gagnes.addAll({for (final e in (j['g'] as Map? ?? const {}).entries) e.key.toString(): e.value.toString()});
      atomes = (j['at'] as num?)?.toInt() ?? 0;
      atomesTotal = (j['tot'] as num?)?.toInt() ?? 0;
      for (final e in (j['c'] as Map? ?? const {}).entries) {
        final k = Compteur.values.where((x) => x.name == e.key).firstOrNull;
        if (k != null) compteurs[k] = (e.value as num).toInt();
      }
      final l = j['jeux'];
      if (l is List && l.length >= 10) {
        _jourChiffre = '${l[0]}';
        _jourQuiz = '${l[1]}';
        _pointsDuJour = (l[2] as num).toInt();
        _quizJusteDuJour = l[3] == true;
        _suiteQuiz = (l[4] as num).toInt();
        _suite80 = (l[5] as num).toInt();
        _jour80 = '${l[6]}';
        _mois = '${l[7]}';
        _moisSomme = (l[8] as num).toInt();
        _moisParties = (l[9] as num).toInt();
        if (l.length >= 12) {
          _jourVocab = '${l[10]}';
          _partiesVocab = (l[11] as num).toInt();
        }
      }
      return;
    }
    _migrerV1(j);
  }

  /// Version 1 (19/12/2026) → version 2 : rien de ce qui a été gagné n'est perdu.
  /// - tout élément découvert en version 1 reste gagné (même jour de découverte) ;
  /// - les rencontres en plus (niveaux « étudié », « maîtrisé ») valent 10 atomes chacune,
  ///   les éclats 5 atomes chacun ; ces atomes font aussitôt arriver les éléments suivants.
  void _migrerV1(Map<String, dynamic> j) {
    final rencontres = {
      for (final e in (j['r'] as Map? ?? const {}).entries) e.key.toString(): (e.value as num).toInt(),
    };
    final decouvertLe = {
      for (final e in (j['d'] as Map? ?? const {}).entries) e.key.toString(): e.value.toString(),
    };
    final jour = decouvertLe.values.fold<String>('', (a, b) => b.compareTo(a) > 0 ? b : a);
    var bonus = ((j['e'] as num?)?.toInt() ?? 0) * 5;
    for (final e in elements) {
      final r = rencontres[e.symbole] ?? 0;
      // Seuil de découverte de la version 1 (1 + Z ÷ 12 pour les éléments « par la lecture », 1 sinon).
      final seuilV1 = _voieLectureV1(e) ? 1 + e.z ~/ 12 : 1;
      final d = decouvertLe[e.symbole];
      if (d != null || r >= seuilV1) {
        gagnes[e.symbole] = d ?? jour;
        bonus += (r - seuilV1).clamp(0, 100000) * atomesFiche;
      }
    }
    _plus(Compteur.fiches, fichesComptees.length);
    _plus(Compteur.joursActifs, (j['j'] as num?)?.toInt() ?? 0);
    _fin(bonus, jour.isEmpty ? '2026-12-20' : jour);
    atomesTotal = atomes;
    for (final s in gagnes.keys) {
      final e = parSymbole[s]!;
      atomesTotal += prix(e);
    }
  }

  static bool _voieLectureV1(ElementChimique e) =>
      !const {'He', 'Ne', 'Ar', 'Kr', 'Xe'}.contains(e.symbole) &&
      !const {'Ru', 'Rh', 'Pd', 'Te', 'Re', 'Os', 'Ir', 'Pt', 'Au', 'Po', 'Rn', 'Fr', 'Ra', 'Pa'}.contains(e.symbole) &&
      !(e.z == 43 || e.z == 61 || e.z == 85 || e.z >= 93);
}
