// Le jeu du jour (maquettes 124 et 132, choix de Maxime du 18/12/2026) : la logique, sans écran.
//
// Deux jeux, au même endroit (rubrique « Le jeu du jour » de l'accueil) :
//  - « Le Juste Chiffre » : une question d'estimation par jour (style « make an educated guess »),
//    la même pour tout le monde. On répond avec une réglette ; des points sur 100 selon l'écart.
//    + « Entraînement » : 3 questions de plus par jour, hors classement.
//  - « Ce jour-là » : un quiz à 4 choix sur un anniversaire de la science (la date du jour),
//    avec une question bonus quand il y en a une deuxième.
//
// Tout est sur le téléphone : questions dans app/assets/jeux/*.json, résultats dans
// shared_preferences. Rien n'est envoyé, rien n'est payé.

import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:shared_preferences/shared_preferences.dart';

import '../journal.dart';

// ------------------------------------------------------------------ les questions

/// Textes d'une question du Juste Chiffre dans une langue.
class TexteChiffre {
  final String question, unite, explication;
  const TexteChiffre(this.question, this.unite, this.explication);
}

/// Une question du Juste Chiffre (format : voir le cahier des charges, juste_chiffre.json).
class QuestionChiffre {
  final String id;
  final double reponse, min, max;
  final bool log; // réglette logarithmique (ordres de grandeur)
  final int decimales;
  final String famille;
  final int difficulte; // 1 facile, 2 moyen, 3 difficile
  final Map<String, TexteChiffre> textes;
  final String? source;
  const QuestionChiffre({
    required this.id,
    required this.reponse,
    required this.min,
    required this.max,
    required this.log,
    this.decimales = 0,
    this.famille = 'other',
    this.difficulte = 2,
    required this.textes,
    this.source,
  });

  /// Textes en français si l'appli est en français, sinon en anglais.
  TexteChiffre texte(String langue) => textes[langue == 'fr' ? 'fr' : 'en'] ?? textes.values.first;

  /// Lit une question ; null si elle est incomplète ou incohérente (elle est alors ignorée).
  static QuestionChiffre? lire(Object? brut) {
    try {
      final j = brut as Map<String, dynamic>;
      final textes = <String, TexteChiffre>{
        for (final l in const ['fr', 'en'])
          if (j[l] is Map)
            l: TexteChiffre('${j[l]['question'] ?? ''}', '${j[l]['unite'] ?? ''}', '${j[l]['explication'] ?? ''}'),
      };
      final rep = (j['reponse'] as num).toDouble(), mn = (j['min'] as num).toDouble(), mx = (j['max'] as num).toDouble();
      var log = j['echelle'] != 'lin';
      if (mn <= 0) log = false; // une réglette logarithmique ne peut pas commencer à 0
      if (textes.isEmpty || textes.values.any((t) => t.question.isEmpty) || !(mn < mx) || rep < mn || rep > mx) {
        return null;
      }
      return QuestionChiffre(
        id: '${j['id']}',
        reponse: rep,
        min: mn,
        max: mx,
        log: log,
        decimales: (j['decimales'] as num?)?.toInt() ?? 0,
        famille: '${j['famille'] ?? 'other'}',
        difficulte: ((j['difficulte'] as num?)?.toInt() ?? 2).clamp(1, 3),
        textes: textes,
        source: j['source'] as String?,
      );
    } catch (_) {
      return null;
    }
  }

  /// Position de départ du curseur : le milieu, sauf si la réponse est tout près du milieu
  /// (on ne donne pas la réponse à qui valide sans bouger).
  double get positionDepart {
    final r = positionDe(reponse);
    if ((r - 0.5).abs() >= 0.12) return 0.5;
    return r < 0.5 ? 0.72 : 0.28;
  }

  /// Valeur de la réglette à la position [t] (0 = min, 1 = max).
  double valeurA(double t) {
    t = t.clamp(0.0, 1.0);
    return log ? min * math.pow(max / min, t) : min + (max - min) * t;
  }

  /// Position (0 à 1) d'une valeur sur la réglette.
  double positionDe(double v) {
    if (log) {
      if (v <= min) return 0;
      return (math.log(v / min) / math.log(max / min)).clamp(0.0, 1.0);
    }
    return ((v - min) / (max - min)).clamp(0.0, 1.0);
  }

  /// Valeur « ronde » proche de [v] pour l'affichage pendant qu'on fait glisser la réglette :
  /// 2 chiffres significatifs sur une réglette logarithmique (380 000, 1,2 million),
  /// un pas régulier sur une réglette linéaire (8 850 m, 71 %).
  double arrondir(double v) {
    if (v <= 0) return 0;
    if (log) {
      final pas = math.pow(10, (math.log(v) / math.ln10).floor() - 1).toDouble();
      final pasMin = math.pow(10, -decimales).toDouble();
      final p = math.max(pas, pasMin);
      return (v / p).round() * p;
    }
    final brut = (max - min) / 200;
    var p = math.pow(10, (math.log(brut) / math.ln10).floor()).toDouble();
    p = math.max(p, math.pow(10, -decimales).toDouble());
    return ((v / p).round() * p).clamp(min, max);
  }
}

/// Textes d'une question du quiz « Ce jour-là » dans une langue.
class TexteQuiz {
  final String question, explication;
  final List<String> choix;
  final int bonne;
  const TexteQuiz(this.question, this.choix, this.bonne, this.explication);
}

/// Une question « Ce jour-là » (format : voir le cahier des charges, ce_jour_la_*.json).
class QuestionQuiz {
  final String id;
  final int? annee;
  final String famille;
  final Map<String, TexteQuiz> textes;
  final String? source;
  const QuestionQuiz({required this.id, this.annee, this.famille = 'other', required this.textes, this.source});

  TexteQuiz texte(String langue) => textes[langue == 'fr' ? 'fr' : 'en'] ?? textes.values.first;

  static QuestionQuiz? lire(Object? brut) {
    try {
      final j = brut as Map<String, dynamic>;
      final textes = <String, TexteQuiz>{};
      for (final l in const ['fr', 'en']) {
        final t = j[l];
        if (t is! Map) continue;
        final choix = [for (final c in t['choix'] as List) '$c'];
        final bonne = (t['bonne'] as num).toInt();
        if (choix.length < 2 || bonne < 0 || bonne >= choix.length || '${t['question'] ?? ''}'.isEmpty) continue;
        textes[l] = TexteQuiz('${t['question']}', choix, bonne, '${t['explication'] ?? ''}');
      }
      if (textes.isEmpty) return null;
      return QuestionQuiz(
        id: '${j['id']}',
        annee: (j['annee'] as num?)?.toInt(),
        famille: '${j['famille'] ?? 'other'}',
        textes: textes,
        source: j['source'] as String?,
      );
    } catch (_) {
      return null;
    }
  }
}

// ------------------------------------------------------------------ chargement

/// Toutes les questions des deux jeux. Un fichier absent ou abîmé donne simplement une liste vide :
/// l'écran affiche alors un message gentil, rien ne plante.
class DonneesJeux {
  final List<QuestionChiffre> chiffres;
  final Map<String, List<QuestionQuiz>> jours; // "12-19" -> questions (a, puis b)
  DonneesJeux(this.chiffres, this.jours);

  static const fichierChiffres = 'assets/jeux/juste_chiffre.json';
  static const fichiersQuiz = ['assets/jeux/ce_jour_la_1.json', 'assets/jeux/ce_jour_la_2.json'];

  /// [lire] : remplaçable dans les tests (par défaut, les fichiers de l'appli).
  static Future<DonneesJeux> charger({Future<String> Function(String chemin)? lire}) async {
    lire ??= rootBundle.loadString;
    final chiffres = <QuestionChiffre>[];
    try {
      final j = jsonDecode(await lire(fichierChiffres)) as Map<String, dynamic>;
      final vus = <String>{};
      for (final q in (j['questions'] as List? ?? const [])) {
        final x = QuestionChiffre.lire(q);
        if (x != null && vus.add(x.id)) chiffres.add(x);
      }
    } catch (_) {}
    final jours = <String, List<QuestionQuiz>>{};
    for (final f in fichiersQuiz) {
      try {
        final j = jsonDecode(await lire(f)) as Map<String, dynamic>;
        for (final e in (j['jours'] as Map<String, dynamic>? ?? const {}).entries) {
          final l = [for (final q in e.value as List) QuestionQuiz.lire(q)].whereType<QuestionQuiz>().toList();
          if (l.isNotEmpty) (jours[e.key] ??= []).addAll(l);
        }
      } catch (_) {}
    }
    for (final l in jours.values) {
      l.sort((a, b) => a.id.compareTo(b.id));
    }
    return DonneesJeux(chiffres, jours);
  }

  // ---------------------------------------------- la question du jour (la même pour tous)

  /// Premier jour du jeu : le défi n° 1.
  static final DateTime debut = DateTime.utc(2026, 12, 19);

  /// Numéro du jour depuis [debut] (0 le premier jour), d'après la date du téléphone.
  static int numeroJour(DateTime d) => DateTime.utc(d.year, d.month, d.day).difference(debut).inDays;

  final Map<int, List<QuestionChiffre>> _ordres = {};

  /// Ordre des questions pendant le tour n° [tour] : mélangé, mais le même sur tous les
  /// téléphones (graine fixe, calcul identique sur Android et sur le web).
  List<QuestionChiffre> ordreDuTour(int tour) => _ordres.putIfAbsent(tour, () {
        final l = List.of(chiffres);
        final cles = {for (final q in l) q.id: melanger(hacher('${q.id}#$tour'))};
        l.sort((a, b) {
          final c = cles[a.id]!.compareTo(cles[b.id]!);
          return c != 0 ? c : a.id.compareTo(b.id);
        });
        return l;
      });

  /// Question du jour n° [j] : on fait le tour de toutes les questions (une par jour, sans
  /// répétition), puis un nouveau tour recommence dans un autre ordre.
  QuestionChiffre? chiffreDuNumero(int j) {
    final n = chiffres.length;
    if (n == 0) return null;
    final tour = (j / n).floor();
    return ordreDuTour(tour)[j - tour * n];
  }

  QuestionChiffre? chiffreDuJour(DateTime d) => chiffreDuNumero(numeroJour(d));

  /// Les 3 questions d'entraînement du jour : les questions des jours passés, en remontant,
  /// sans celle du jour ni celles déjà jouées ([deja]). Si tout a été joué : on en reprend.
  List<QuestionChiffre> entrainementDuJour(DateTime d, Set<String> deja, {int combien = 3}) {
    final j = numeroJour(d);
    final duJour = chiffreDuNumero(j)?.id;
    final res = <QuestionChiffre>[];
    final pris = <String>{if (duJour != null) duJour};
    for (final strict in const [true, false]) {
      for (var k = 1; k <= chiffres.length && res.length < combien; k++) {
        final q = chiffreDuNumero(j - k);
        if (q == null || pris.contains(q.id) || (strict && deja.contains(q.id))) continue;
        pris.add(q.id);
        res.add(q);
      }
    }
    return res;
  }

  /// Clé du quiz « Ce jour-là » : "12-19".
  static String cleQuiz(DateTime d) => '${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

  /// Questions « Ce jour-là » du jour : la première, puis la bonus (vide s'il n'y en a pas).
  List<QuestionQuiz> quizDuJour(DateTime d) => jours[cleQuiz(d)] ?? const [];
}

/// Hachage FNV-1a sur 32 bits, écrit pour donner le même résultat sur Android et sur le web
/// (pas de multiplication qui dépasse la précision des nombres JavaScript).
int hacher(String s) {
  var h = 0x811c9dc5;
  for (final c in utf8.encode(s)) {
    h = (h ^ c) & 0xFFFFFFFF;
    // h × 16777619 (0x01000193 = 2^24 + 2^8 + 0x93), modulo 2^32
    h = (((h << 24) & 0xFFFFFFFF) + ((h << 8) & 0xFFFFFFFF) + h * 0x93) & 0xFFFFFFFF;
  }
  return h;
}

/// Multiplication modulo 2^32, exacte aussi sur le web (on coupe [b] en deux moitiés de 16 bits).
int _mul32(int a, int b) => (((a * (b >> 16)) & 0xFFFF) * 65536 + a * (b & 0xFFFF)) & 0xFFFFFFFF;

/// Brassage final (celui de MurmurHash3) : deux textes presque identiques (« jc0001#0 » et
/// « jc0001#1 ») donnent des nombres sans rapport, pour un vrai mélange à chaque tour.
int melanger(int h) {
  h = (h ^ (h >> 16)) & 0xFFFFFFFF;
  h = _mul32(h, 0x85ebca6b);
  h = (h ^ (h >> 13)) & 0xFFFFFFFF;
  h = _mul32(h, 0xc2b2ae35);
  return (h ^ (h >> 16)) & 0xFFFFFFFF;
}

// ------------------------------------------------------------------ les points

/// Écart « en ordres de grandeur » entre la proposition et la vraie valeur :
/// 0 = pile, 0,3 = 2 fois trop (ou pas assez), 1 = 10 fois.
double ecartLog(double proposition, double reponse) {
  if (proposition <= 0 || reponse <= 0) return proposition == reponse ? 0 : 6;
  return (math.log(proposition / reponse) / math.ln10).abs();
}

/// Points sur 100, formule douce (en cloche « large » : on gagne toujours quelque chose si on
/// a le bon ordre de grandeur) : points = 100 / (1 + (écart / s)²), arrondi.
/// - réglette logarithmique, s = 0,4 : pile 100 · 25 % d'écart ≈ 94 · 2 fois ≈ 64 ·
///   3 fois ≈ 41 · 10 fois ≈ 14 · 100 fois ≈ 4.
/// - réglette linéaire (pourcentages, altitudes…), s = 0,15, plus exigeante car l'ordre de
///   grandeur est déjà donné : 10 % d'écart ≈ 91 · 25 % ≈ 57 · 50 % ≈ 23.
int pointsPour(QuestionChiffre q, double proposition) {
  final e = ecartLog(proposition, q.reponse);
  final s = q.log ? 0.4 : 0.15;
  return (100 / (1 + (e / s) * (e / s))).round().clamp(0, 100);
}

/// Sens et taille de l'écart, pour la phrase sous le score.
/// ('pile', 0) · ('plus', 12) = 12 % de plus · ('moins', 12) · ('grand', 3.0) = 3 fois trop grand · ('petit', 3.0)
(String, double) ecart(double proposition, double reponse) {
  if (reponse <= 0) return ('pile', 0);
  final r = proposition / reponse;
  if ((r - 1).abs() < 0.01) return ('pile', 0);
  if (r >= 1.5) return ('grand', r);
  if (r <= 1 / 1.5) return ('petit', r <= 0 ? double.infinity : 1 / r);
  return r > 1 ? ('plus', ((r - 1) * 100).roundToDouble()) : ('moins', ((1 - r) * 100).roundToDouble());
}

// ------------------------------------------------------------------ écrire les nombres

// Séparateur des milliers en français : espace insécable (l'espace fine U+202F n'existe pas
// dans toutes les polices : elle s'affichait sans largeur).
const _espaceFine = '\u00A0';

/// Écrit un nombre « à la française » ou « à l'anglaise », avec au plus [decimales] décimales
/// (les zéros inutiles sont retirés) : 384 400 · 13,8 · 0,05 / 384,400 · 13.8.
String ecrireNombre(double v, String langue, {int decimales = 0}) {
  final fr = langue == 'fr';
  final neg = v < 0;
  v = v.abs();
  var texte = v.toStringAsFixed(decimales.clamp(0, 6));
  if (texte.contains('.')) texte = texte.replaceFirst(RegExp(r'\.?0+$'), '');
  final parties = texte.split('.');
  final entier = parties[0];
  final b = StringBuffer();
  for (var i = 0; i < entier.length; i++) {
    if (i > 0 && (entier.length - i) % 3 == 0) b.write(fr ? _espaceFine : ',');
    b.write(entier[i]);
  }
  if (parties.length > 1) b.write('${fr ? ',' : '.'}${parties[1]}');
  return '${neg ? '-' : ''}$b';
}

/// Les grands nombres en mots : 1,2 million · 16 milliards · 37 000 milliards (fr) ;
/// 1.2 million · 16 billion · 37 trillion (en). Renvoie (nombre, mot) ; mot vide sous le million.
(String, String) ecrireGrand(double v, String langue, {int decimales = 0}) {
  final fr = langue == 'fr';
  final a = v.abs();
  String court(double x) => ecrireNombre(x, langue, decimales: x < 10 ? 2 : (x < 100 ? 1 : 0));
  if (a < 1e6) return (ecrireNombre(v, langue, decimales: a < 1 ? math.max(decimales, 2) : decimales), '');
  if (a < 1e9) {
    final x = v / 1e6;
    return (court(x), fr ? (x.abs() >= 2 ? 'millions' : 'million') : 'million');
  }
  if (a < 1e12) {
    final x = v / 1e9;
    return (court(x), fr ? (x.abs() >= 2 ? 'milliards' : 'milliard') : 'billion');
  }
  if (fr) {
    if (a < 1e15) return (ecrireNombre(v / 1e9, langue), 'milliards');
    final x = v / 1e15;
    return (court(x), x.abs() >= 2 ? 'millions de milliards' : 'million de milliards');
  }
  if (a < 1e15) return (court(v / 1e12), 'trillion');
  return (court(v / 1e15), 'quadrillion');
}

/// Nombre complet avec son unité : « 384 400 km », « 1,2 million de km », « 71 % », « 16 billion transistors ».
String ecrireAvecUnite(double v, String unite, String langue, {int decimales = 0}) {
  final (n, mot) = ecrireGrand(v, langue, decimales: decimales);
  final fr = langue == 'fr';
  if (unite.isEmpty) return mot.isEmpty ? n : '$n $mot';
  if (unite == '%') return fr ? '$n\u00A0%' : (mot.isEmpty ? '$n%' : '$n $mot %');
  if (mot.isEmpty) return '$n\u00A0$unite';
  if (fr && RegExp(r'^[A-Za-zÀ-ÿ]').hasMatch(unite)) {
    final voyelle = RegExp(r'^[aeiouyàâéèêëîïôöûüAEIOUYÉÈ]').hasMatch(unite);
    return '$n $mot ${voyelle ? 'd’' : 'de '}$unite';
  }
  return '$n $mot $unite';
}

// ------------------------------------------------------------------ les résultats (sur le téléphone)

/// Une partie jouée du Juste Chiffre.
class PartieChiffre {
  final String id;
  final double proposition;
  final int points;
  const PartieChiffre(this.id, this.proposition, this.points);
  Map<String, dynamic> versJson() => {'id': id, 'prop': proposition, 'pts': points};
  static PartieChiffre? depuis(Object? j) {
    if (j is! Map) return null;
    return PartieChiffre('${j['id']}', (j['prop'] as num?)?.toDouble() ?? 0, (j['pts'] as num?)?.toInt() ?? 0);
  }
}

/// Une réponse au quiz « Ce jour-là ».
class ReponseQuiz {
  final String id;
  final int choix;
  final bool juste;
  const ReponseQuiz(this.id, this.choix, this.juste);
  Map<String, dynamic> versJson() => {'id': id, 'choix': choix, 'juste': juste};
  static ReponseQuiz? depuis(Object? j) {
    if (j is! Map) return null;
    return ReponseQuiz('${j['id']}', (j['choix'] as num?)?.toInt() ?? 0, j['juste'] == true);
  }
}

/// Statistiques affichées sous les jeux.
class StatsJeux {
  final int joues, meilleur, serie;
  final double moyenne;
  final int justes; // quiz seulement
  const StatsJeux({this.joues = 0, this.meilleur = 0, this.serie = 0, this.moyenne = 0, this.justes = 0});
}

class MemoireJeux extends ChangeNotifier {
  static const _cle = 'jeux_resultats';
  static const _joursGardes = 800;

  /// jour (2026-12-19) -> partie du jour
  final Map<String, PartieChiffre> chiffre = {};
  /// jour -> parties d'entraînement de ce jour-là
  final Map<String, List<PartieChiffre>> entrainement = {};
  /// jour -> réponse au quiz (et à la question bonus)
  final Map<String, ReponseQuiz> quiz = {};
  final Map<String, ReponseQuiz> bonus = {};

  DonneesJeux? donnees;
  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _enCours;

  /// Horloge remplaçable dans les tests.
  DateTime Function() maintenant = DateTime.now;
  String get aujourdhui => cleJour(maintenant());

  /// Charge les questions et les résultats, une seule fois (appelé par la rubrique et l'écran).
  Future<void> assurerCharge({Future<String> Function(String chemin)? lire}) =>
      _enCours ??= _charger(lire);

  Future<void> _charger(Future<String> Function(String chemin)? lire) async {
    donnees = await DonneesJeux.charger(lire: lire);
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString(_cle);
      if (brut != null) {
        final j = jsonDecode(brut) as Map<String, dynamic>;
        for (final e in (j['chiffre'] as Map<String, dynamic>? ?? const {}).entries) {
          final x = PartieChiffre.depuis(e.value);
          if (x != null) chiffre[e.key] = x;
        }
        for (final e in (j['entr'] as Map<String, dynamic>? ?? const {}).entries) {
          entrainement[e.key] = [for (final x in e.value as List) PartieChiffre.depuis(x)].whereType<PartieChiffre>().toList();
        }
        for (final e in (j['quiz'] as Map<String, dynamic>? ?? const {}).entries) {
          final x = ReponseQuiz.depuis(e.value);
          if (x != null) quiz[e.key] = x;
        }
        for (final e in (j['bonus'] as Map<String, dynamic>? ?? const {}).entries) {
          final x = ReponseQuiz.depuis(e.value);
          if (x != null) bonus[e.key] = x;
        }
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer.
    }
    _charge = true;
    notifyListeners();
  }

  Future<void> _sauver() async {
    void tronquer(Map<String, Object> m) {
      if (m.length <= _joursGardes) return;
      final cles = m.keys.toList()..sort();
      for (final k in cles.take(m.length - _joursGardes)) {
        m.remove(k);
      }
    }

    tronquer(chiffre);
    tronquer(entrainement);
    tronquer(quiz);
    tronquer(bonus);
    try {
      final p = await SharedPreferences.getInstance();
      await p.setString(
          _cle,
          jsonEncode({
            'chiffre': {for (final e in chiffre.entries) e.key: e.value.versJson()},
            'entr': {for (final e in entrainement.entries) e.key: [for (final x in e.value) x.versJson()]},
            'quiz': {for (final e in quiz.entries) e.key: e.value.versJson()},
            'bonus': {for (final e in bonus.entries) e.key: e.value.versJson()},
          }));
    } catch (_) {}
  }

  // ---------------------------------------------- Juste Chiffre

  QuestionChiffre? get chiffreDuJour => donnees?.chiffreDuJour(maintenant());
  PartieChiffre? get partieDuJour => chiffre[aujourdhui];

  /// Numéro du défi (n° 1 le 19/12/2026).
  int get numeroDefi => DonneesJeux.numeroJour(maintenant()) + 1;

  /// Joue la question du jour (une seule fois par jour). Renvoie les points.
  int jouerChiffre(QuestionChiffre q, double proposition) {
    final deja = partieDuJour;
    if (deja != null) return deja.points;
    final pts = pointsPour(q, proposition);
    chiffre[aujourdhui] = PartieChiffre(q.id, proposition, pts);
    journal.noter('jeu_chiffre', detail: '$pts');
    notifyListeners();
    _sauver();
    return pts;
  }

  /// Les 3 questions d'entraînement d'aujourd'hui (fixes pour la journée).
  List<QuestionChiffre> get questionsEntrainement {
    final d = donnees;
    if (d == null) return const [];
    final auj = aujourdhui;
    final deja = <String>{
      for (final e in chiffre.entries)
        if (e.key != auj) e.value.id,
      for (final e in entrainement.entries)
        if (e.key != auj) ...e.value.map((x) => x.id),
    };
    return d.entrainementDuJour(maintenant(), deja);
  }

  List<PartieChiffre> get entrainementDuJour => entrainement[aujourdhui] ?? const [];

  int jouerEntrainement(QuestionChiffre q, double proposition) {
    final l = entrainement.putIfAbsent(aujourdhui, () => []);
    final deja = l.where((x) => x.id == q.id).firstOrNull;
    if (deja != null) return deja.points;
    final pts = pointsPour(q, proposition);
    l.add(PartieChiffre(q.id, proposition, pts));
    notifyListeners();
    _sauver();
    return pts;
  }

  /// Statistiques du Juste Chiffre (questions du jour seulement, pas l'entraînement).
  StatsJeux get statsChiffre {
    final l = chiffre.values.toList();
    if (l.isEmpty) return const StatsJeux();
    return StatsJeux(
      joues: l.length,
      meilleur: l.map((x) => x.points).reduce(math.max),
      moyenne: l.map((x) => x.points).reduce((a, b) => a + b) / l.length,
      serie: serieDe(chiffre.keys.toSet()),
    );
  }

  // ---------------------------------------------- Ce jour-là

  List<QuestionQuiz> get quizDuJour => donnees?.quizDuJour(maintenant()) ?? const [];
  ReponseQuiz? get reponseDuJour => quiz[aujourdhui];
  ReponseQuiz? get reponseBonus => bonus[aujourdhui];

  /// Répond au quiz du jour ([estBonus] : la deuxième question). Une seule réponse par question.
  bool repondreQuiz(QuestionQuiz q, int choix, String langue, {bool estBonus = false}) {
    final m = estBonus ? bonus : quiz;
    final deja = m[aujourdhui];
    if (deja != null) return deja.juste;
    final juste = choix == q.texte(langue).bonne;
    m[aujourdhui] = ReponseQuiz(q.id, choix, juste);
    if (!estBonus) journal.noter('quiz_jour', detail: juste ? 'juste' : 'faux');
    notifyListeners();
    _sauver();
    return juste;
  }

  StatsJeux get statsQuiz => StatsJeux(
        joues: quiz.length,
        justes: quiz.values.where((x) => x.juste).length,
        serie: serieDe(quiz.keys.toSet()),
      );

  /// Jours d'affilée joués, jusqu'à aujourd'hui (ou hier, si on n'a pas encore joué aujourd'hui :
  /// la série n'est pas « perdue » tant que la journée n'est pas finie).
  int serieDe(Set<String> jours) {
    var d = maintenant();
    if (!jours.contains(cleJour(d))) d = d.subtract(const Duration(days: 1));
    var n = 0;
    while (jours.contains(cleJour(d))) {
      n++;
      d = DateTime(d.year, d.month, d.day - 1, 12);
    }
    return n;
  }

  /// Pour les tests : tout effacer.
  @visibleForTesting
  void vider() {
    chiffre.clear();
    entrainement.clear();
    quiz.clear();
    bonus.clear();
    _enCours = null;
    donnees = null;
    _charge = false;
  }
}

final jeux = MemoireJeux();
