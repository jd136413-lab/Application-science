// Le jeu du jour (maquettes 124 et 132, choix de Maxime du 18/12/2026) : la logique, sans écran.
//
// Deux jeux, au même endroit (écran « Le jeu du jour », ouvert par la manette de l'en-tête de l'accueil) :
//  - « Le Juste Chiffre » : une question d'estimation par jour (style « make an educated guess »),
//    choisie pour chaque personne (voir plus bas). On répond avec une réglette élargie (on peut viser bien plus petit
//    ou bien plus grand que la réponse) ; des points sur 100 selon l'écart.
//  - « Ce jour-là » : un quiz à 4 choix sur une date de l'histoire des sciences.
// 30 secondes par question (Maxime, 25/12) : le temps part quand la question s'affiche et ne s'arrête plus, même si on
// quitte l'écran ou l'appli ; à la fin, la question compte comme jouée (sans réponse : 0 point).
// Une seule question par jour et par jeu (demande de Maxime du 20/12 : plus d'entraînement ni de bonus).
// Chaque personne a son propre ordre, et n'avance que quand elle joue (Maxime, 23/12) : qui joue une fois par
// semaine met 7 fois plus de temps à voir toutes les questions. Avant : la même question pour tous, selon la date.
//
// Tout est sur le téléphone : questions dans app/assets/jeux/*.json, résultats dans
// shared_preferences. Rien n'est envoyé, rien n'est payé.

import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:shared_preferences/shared_preferences.dart';

import '../../nombres.dart';
import '../../traductions_pretes.dart' show cleTexte;
import '../heure_sure.dart';
import '../journal.dart';
import 'unites_traduites.dart';

// ------------------------------------------------------------------ les questions

/// Questions des deux jeux dans les langues autres que le français et l'anglais (26/12/2026) : un fichier par langue dans
/// l'appli (assets/jeux/langues/, fabriqué par agent/langues/), lu seulement pour la langue choisie.
class TraductionsJeux {
  static String _langue = '';
  static Map<String, String> _textes = const {};

  static Future<void> charger(String langue, {Future<String> Function(String chemin)? lire}) async {
    if (langue == _langue || langue == 'fr' || langue == 'en') return;
    try {
      final j = jsonDecode(await (lire ?? rootBundle.loadString)('assets/jeux/langues/$langue.json')) as Map<String, dynamic>;
      _textes = {for (final e in (j['textes'] as Map<String, dynamic>).entries) e.key: langue == 'ko' ? motsEntiers('${e.value}') : '${e.value}'};
      _langue = langue;
    } catch (_) {} // pas de fichier : les questions restent en anglais
  }

  /// Tous les textes traduits, ou null s'il en manque un seul (une question ne se lit pas en deux langues).
  static List<String>? tous(List<String> francais, String langue) {
    if (langue != _langue) return null;
    final l = [for (final t in francais) t.trim().isEmpty ? '' : _textes[cleTexte(t)]];
    return l.contains(null) ? null : l.cast<String>();
  }
}

/// L'anglais en attendant la traduction : dans une page en arabe ou en ourdou, une marque invisible garde le « ? » et le
/// point à la fin de la phrase.
String _enAttendant(String anglais, String langue) => langue == 'ar' || langue == 'ur' ? '$anglais\u200E' : anglais;

/// « milliards d'années » : un grand nombre et ce que l'on compte. Ailleurs qu'en français et en anglais, le grand
/// nombre s'écrit avec la valeur (« 138億 » en japonais pour 13,8 milliards).
final RegExp _grandNombre = RegExp(r"^(milliards de milliards|millions de milliards|milliards|millions)(?: d[’']| de |$)");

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
  QuestionChiffre({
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

  /// Textes dans la langue de l'appli ; en anglais si la question n'y est pas encore traduite.
  TexteChiffre texte(String langue) {
    final fr = textes['fr'];
    final t = fr == null || langue == 'fr' ? null : TraductionsJeux.tous([fr.question, fr.explication], langue);
    if (t != null) return TexteChiffre(t[0], unite(langue), t[1]);
    final x = textes[langue == 'fr' ? 'fr' : 'en'] ?? textes.values.first;
    if (langue == 'fr' || langue == 'en') return x;
    return TexteChiffre(_enAttendant(x.question, langue), unite(langue), _enAttendant(x.explication, langue));
  }

  /// Par combien multiplier une valeur du fichier pour l'écrire (« 13,8 », en milliards d'années) dans [langue].
  double facteur(String langue) => langue == 'fr' || langue == 'en'
      ? 1
      : switch (_grandNombre.firstMatch(_uniteFr)?[1]) {
          'milliards de milliards' => 1e18,
          'millions de milliards' => 1e15,
          'milliards' => 1e9,
          'millions' => 1e6,
          _ => 1,
        };

  /// L'unité dans [langue], accordée avec la valeur [v] du fichier ; sans valeur, la forme de « plusieurs ».
  String unite(String langue, [double? v]) {
    if (langue == 'fr' || langue == 'en') return (textes[langue] ?? textes.values.first).unite;
    var fr = _uniteFr.replaceFirst(_grandNombre, '');
    if (fr == 'années') fr = 'ans';
    final x = v == null ? null : v * facteur(langue);
    return choisirForme(unitesJeux[langue]?[fr] ?? fr, x == null || x.abs() >= 1e6 ? null : x, langue);
  }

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

  /// Unité en français (sert à reconnaître les années, les pourcentages et les degrés Celsius).
  String get _uniteFr => (textes['fr'] ?? textes.values.first).unite.trim();

  /// Question dont la réponse est une année (« En quelle année… ? »).
  bool get annee => !log && decimales == 0 && min >= 1000 && max <= 2100 && _uniteFr.isEmpty;

  /// L'écart se mesure par rapport à la plage plausible (années, températures, valeurs négatives),
  /// et non en « nombre de fois » (qui n'a pas de sens pour 1900 contre 1910, ou -2 °C contre 15 °C).
  bool get ecartSurPlage => annee || min < 0 || reponse <= 0;

  /// La réglette élargie (calculée une fois).
  late final EchelleReglette echelle = EchelleReglette.pour(this);

  /// Bornes de la réglette élargie (bien au-delà des bornes du fichier).
  double get borneBasse => echelle.valeurA(0);
  double get borneHaute => echelle.valeurA(1);

  /// Position de départ du curseur : le milieu, sauf si la réponse est tout près du milieu
  /// (on ne donne pas la réponse à qui valide sans bouger).
  double get positionDepart {
    final r = positionDe(reponse);
    if ((r - 0.5).abs() >= 0.1) return 0.5;
    return r < 0.5 ? 0.7 : 0.3;
  }

  /// Valeur de la réglette à la position [t] (0 = tout à gauche, 1 = tout à droite).
  double valeurA(double t) => echelle.valeurA(t);

  /// Position (0 à 1) d'une valeur sur la réglette.
  double positionDe(double v) => echelle.positionDe(v);

  /// Valeur « ronde » proche de [v] pour l'affichage pendant qu'on fait glisser la réglette :
  /// 2 chiffres significatifs sur une réglette logarithmique et dans les zones extrêmes
  /// (380 000, 1,2 million, 0,0034), un pas régulier dans la zone plausible d'une réglette
  /// linéaire (8 850 m, 71 %), l'année entière pour une année.
  double arrondir(double v) {
    if (annee) return v.roundToDouble();
    if (v == 0) return 0;
    if (log || v > max || v < min) {
      final a = v.abs();
      final pas = math.pow(10, (math.log(a) / math.ln10).floor() - 1).toDouble();
      // Les décimales du fichier servent de pas minimal, sauf pour les toutes petites valeurs
      // (zone extrême à gauche d'une réglette logarithmique : 0,0034 ne doit pas devenir 0).
      final pasMin = math.pow(10, -decimales).toDouble();
      final p = a >= pasMin * 10 ? math.max(pas, pasMin) : pas;
      return (v / p).round() * p;
    }
    final brut = (max - min) / 200;
    var p = math.pow(10, (math.log(brut) / math.ln10).floor()).toDouble();
    p = math.max(p, math.pow(10, -decimales).toDouble());
    return ((v / p).round() * p).clamp(min, max);
  }

  /// Décimales à montrer pour [v] : celles du fichier, ou plus pour les toutes petites valeurs.
  int decimalesPour(double v, {int auMoins = 0}) => math.max(math.max(decimales, auMoins), decimalesUtiles(v));

  /// [v] écrit avec son unité (« 384 400 km », « 0,0034 km », « -273,15 °C ») ; une année sans
  /// séparateur des milliers (« 1969 », pas « 1 969 »).
  String ecrire(double v, String langue, {int auMoins = 0}) =>
      annee
          ? '${v.round()}'
          : ecrireAvecUnite(v * facteur(langue), unite(langue, v), langue, decimales: decimalesPour(v * facteur(langue), auMoins: auMoins));

  /// [v] en grand, coupé en (nombre, mot) : (« 1,2 », « million ») ; une année entière.
  (String, String) ecrireEnGrand(double v, String langue, {int auMoins = 0}) =>
      annee ? ('${v.round()}', '') : ecrireGrand(v * facteur(langue), langue, decimales: decimalesPour(v * facteur(langue), auMoins: auMoins));
}

/// Décimales qu'il faut pour montrer 2 chiffres significatifs d'un nombre plus petit que 1 (0 sinon).
int decimalesUtiles(double v) {
  final a = v.abs();
  if (a == 0 || a >= 1) return 0;
  return (1 - (math.log(a) / math.ln10).floor()).clamp(0, 9);
}

/// La réglette élargie du Juste Chiffre (20/12/2026, demande de Maxime : « pouvoir mettre une valeur
/// bien plus dans les extrêmes »).
///
/// La piste a 3 zones :
///  - au milieu (68 % de la largeur) : la zone plausible, entre les bornes du fichier ; elle se
///    règle finement, exactement comme avant ;
///  - à gauche et à droite (16 % chacune) : les zones extrêmes, qui vont beaucoup plus loin
///    (÷ 1 000 et × 1 000 pour les ordres de grandeur, jusqu'à 0, jusqu'au zéro absolu…) ; le
///    curseur y accélère en douceur (au raccord, même vitesse qu'au milieu ; au bout, très vite).
/// On calcule dans « l'espace de la réglette » u : u = log10(valeur) pour une réglette
/// logarithmique, u = valeur sinon.
class EchelleReglette {
  final bool log;
  /// Zone plausible [a, b] (en u) et longueur des zones extrêmes à gauche et à droite (en u).
  final double a, b, extG, extD;
  /// Largeur des zones extrêmes sur la piste (0 = pas de zone).
  final double largG, largD;
  /// Accélération dans chaque zone extrême (0 = vitesse constante).
  late final double _cG = _courbure(extG, _vitesse * largG), _cD = _courbure(extD, _vitesse * largD);

  static const double largeurZone = 0.16;

  EchelleReglette._(this.log, this.a, this.b, this.extG, this.extD, this.largG, this.largD);

  /// Zones extrêmes de largeur [largeurZone] ; plus étroites si elles vont moins loin que ce que la
  /// zone plausible parcourrait sur la même largeur (on continue alors simplement à la même vitesse).
  factory EchelleReglette.zones(bool log, double a, double b, double extG, double extD) {
    extG = math.max(0, extG);
    extD = math.max(0, extD);
    final pente = (b - a) / (1 - 2 * largeurZone); // u par unité de piste, si les deux zones sont pleines
    double larg(double e) => e <= 0 ? 0 : math.min(largeurZone, e / pente);
    return EchelleReglette._(log, a, b, extG, extD, larg(extG), larg(extD));
  }

  /// Les règles d'élargissement, selon la sorte de question.
  factory EchelleReglette.pour(QuestionChiffre q) {
    if (q.log) {
      // Ordres de grandeur : 3 de plus de chaque côté (÷ 1 000 et × 1 000).
      return EchelleReglette.zones(true, _log10(q.min), _log10(q.max), 3, 3);
    }
    final etendue = q.max - q.min;
    if (q.annee) {
      // Années : jusqu'à 1 000 ans plus tôt, et jusqu'en 2030 (plage raisonnable).
      return EchelleReglette.zones(false, q.min, q.max, 1000, math.max(0, 2030 - q.max));
    }
    final unite = q._uniteFr;
    if (unite == '%') {
      // Pourcentages : de 0 à 100 %, pas au-delà.
      return EchelleReglette.zones(false, q.min, q.max, q.min, 100 - q.max);
    }
    if (unite == '°C') {
      // Températures : jusqu'au zéro absolu (impossible d'aller plus bas), et 1 000 fois l'étendue au-dessus.
      return EchelleReglette.zones(false, q.min, q.max, q.min - (-273.15), 1000 * etendue);
    }
    if (q.min >= 0) {
      // Quantités positives (longueurs, durées, masses…) : jusqu'à 0, et jusqu'à 1 000 fois la borne haute.
      return EchelleReglette.zones(false, q.min, q.max, q.min, q.max * 999);
    }
    return EchelleReglette.zones(false, q.min, q.max, 1000 * etendue, 1000 * etendue);
  }

  double get _vitesse => (b - a) / (1 - largG - largD);

  /// Courbure c telle que la zone extrême, partie à la vitesse [m] (u par largeur de zone),
  /// arrive exactement au bout [e] : m (e^c - 1) / c = e. Trouvée par dichotomie.
  static double _courbure(double e, double m) {
    if (e <= 0 || m <= 0) return 0;
    final r = e / m;
    if ((r - 1).abs() < 1e-6) return 0;
    double f(double c) => c.abs() < 1e-9 ? 1 : (math.exp(c) - 1) / c;
    var lo = r > 1 ? 0.0 : -60.0, hi = r > 1 ? 60.0 : 0.0;
    for (var i = 0; i < 80; i++) {
      final mil = (lo + hi) / 2;
      if (f(mil) < r) {
        lo = mil;
      } else {
        hi = mil;
      }
    }
    return (lo + hi) / 2;
  }

  /// Distance parcourue dans une zone extrême à la fraction [x] (0 à 1) de sa largeur.
  static double _avance(double x, double m, double c) => c.abs() < 1e-9 ? m * x : m * (math.exp(c * x) - 1) / c;

  /// Fraction de la largeur de zone pour une distance [d] (inverse de _avance).
  static double _recul(double d, double m, double c) =>
      c.abs() < 1e-9 ? d / m : math.log(math.max(1e-12, 1 + c * d / m)) / c;

  /// u à la position t.
  double uA(double t) {
    t = t.clamp(0.0, 1.0);
    // Les deux bouts tombent exactement sur les bornes (0 doit rester 0, pas 0,00000000000003).
    if (t == 0) return a - extG;
    if (t == 1) return b + extD;
    if (largG > 0 && t < largG) return a - _avance((largG - t) / largG, _vitesse * largG, _cG);
    if (largD > 0 && t > 1 - largD) return b + _avance((t - (1 - largD)) / largD, _vitesse * largD, _cD);
    return a + _vitesse * (t - largG);
  }

  /// Position d'un u.
  double positionU(double u) {
    if (u < a) {
      if (largG <= 0) return 0;
      return (largG - largG * _recul(math.min(a - u, extG), _vitesse * largG, _cG)).clamp(0.0, 1.0);
    }
    if (u > b) {
      if (largD <= 0) return 1;
      return (1 - largD + largD * _recul(math.min(u - b, extD), _vitesse * largD, _cD)).clamp(0.0, 1.0);
    }
    return (largG + (u - a) / _vitesse).clamp(0.0, 1.0);
  }

  double valeurA(double t) {
    final u = uA(t);
    return log ? math.pow(10, u).toDouble() : u;
  }

  double positionDe(double v) {
    if (log) return v <= 0 ? 0 : positionU(_log10(v));
    return positionU(v);
  }

  /// Début et fin de la zone plausible sur la piste.
  double get debutPlausible => largG;
  double get finPlausible => 1 - largD;
}

double _log10(double x) => math.log(x) / math.ln10;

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

  /// La date de l'événement (mois 1 à 12, jour), d'après sa place dans le fichier.
  final int? mois, jour;
  const QuestionQuiz({required this.id, this.annee, this.famille = 'other', required this.textes, this.source, this.mois, this.jour});

  /// Textes dans la langue de l'appli ; en anglais si la question n'y est pas encore traduite.
  TexteQuiz texte(String langue) {
    final fr = textes['fr'];
    final t = fr == null || langue == 'fr' ? null : TraductionsJeux.tous([fr.question, fr.explication, ...fr.choix], langue);
    if (t != null) return TexteQuiz(t[0], t.sublist(2), fr!.bonne, t[1]);
    final x = textes[langue == 'fr' ? 'fr' : 'en'] ?? textes.values.first;
    if (langue != 'ar' && langue != 'ur') return x;
    return TexteQuiz(_enAttendant(x.question, langue), [for (final c in x.choix) _enAttendant(c, langue)], x.bonne, _enAttendant(x.explication, langue));
  }

  static QuestionQuiz? lire(Object? brut, {String date = ''}) {
    try {
      final j = brut as Map<String, dynamic>;
      final textes = <String, TexteQuiz>{};
      final d = date.split('-');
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
        mois: d.length == 2 ? int.tryParse(d[0]) : null,
        jour: d.length == 2 ? int.tryParse(d[1]) : null,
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
  final Map<String, List<QuestionQuiz>> jours; // "12-19" -> questions
  DonneesJeux(this.chiffres, this.jours);

  /// Toutes les questions « Ce jour-là », toutes dates confondues.
  late final List<QuestionQuiz> quiz = [for (final l in jours.values) ...l];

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
          final l = [for (final q in e.value as List) QuestionQuiz.lire(q, date: e.key)].whereType<QuestionQuiz>().toList();
          if (l.isNotEmpty) (jours[e.key] ??= []).addAll(l);
        }
      } catch (_) {}
    }
    for (final l in jours.values) {
      l.sort((a, b) => a.id.compareTo(b.id));
    }
    return DonneesJeux(chiffres, jours);
  }
}

/// La prochaine question d'une personne : parmi celles qu'elle a le moins vues (jamais vues d'abord), la première dans
/// son ordre à elle, tiré de sa [graine]. Tant qu'elle ne joue pas ([deja] ne change pas), c'est toujours la même. Toutes les
/// questions passent avant qu'une seule revienne ; elles reviennent alors dans un autre ordre.
T? prochaineQuestion<T>(List<T> toutes, String Function(T) id, Iterable<String> deja, int graine) {
  if (toutes.isEmpty) return null;
  final vues = <String, int>{};
  for (final x in deja) {
    vues[x] = (vues[x] ?? 0) + 1;
  }
  final moins = toutes.map((q) => vues[id(q)] ?? 0).reduce(math.min);
  T? choix;
  int? cle;
  for (final q in toutes) {
    final i = id(q);
    if ((vues[i] ?? 0) != moins || (toutes.length > 1 && deja.isNotEmpty && i == deja.last)) continue;
    final k = melanger(hacher('$i#$graine#$moins'));
    if (cle == null || k < cle || (k == cle && i.compareTo(id(choix as T)) < 0)) {
      choix = q;
      cle = k;
    }
  }
  return choix ?? toutes.first;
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

/// Écart d'une proposition rapporté à la plage plausible de la question (bornes du fichier) :
/// 0 = pile, 0,1 = un dixième de la plage (ex. 18 ans pour une plage 1820-2000).
double ecartPlage(QuestionChiffre q, double proposition) => (proposition - q.reponse).abs() / (q.max - q.min);

/// Points sur 100, formule douce (en cloche « large » : on gagne toujours quelque chose si on
/// a le bon ordre de grandeur) : points = 100 / (1 + (écart / s)²), arrondi.
/// - réglette logarithmique, écart en ordres de grandeur, s = 0,4 : pile 100 · 25 % d'écart ≈ 94 ·
///   2 fois ≈ 64 · 3 fois ≈ 41 · 10 fois ≈ 14 · 100 fois ≈ 4 · 1 000 fois (zone extrême) ≈ 2.
/// - réglette linéaire (pourcentages, altitudes…), s = 0,15, plus exigeante car l'ordre de
///   grandeur est déjà donné : 10 % d'écart ≈ 91 · 25 % ≈ 57 · 50 % ≈ 23 · 10 fois ≈ 2.
/// - années, températures et valeurs négatives : écart rapporté à la plage plausible, s = 0,1 :
///   5 % de la plage ≈ 80 · 10 % ≈ 50 · 30 % ≈ 10 (1910 au lieu de 1900 sur 1820-2000 ≈ 76).
int pointsPour(QuestionChiffre q, double proposition) {
  final double e, s;
  if (q.ecartSurPlage) {
    e = ecartPlage(q, proposition);
    s = 0.1;
  } else {
    e = ecartLog(proposition, q.reponse);
    s = q.log ? 0.4 : 0.15;
  }
  return (100 / (1 + (e / s) * (e / s))).round().clamp(0, 100);
}

/// Sens et taille de l'écart, pour la phrase sous le score.
/// ('pile', 0) · ('plus', 12) = 12 % de plus · ('moins', 12) · ('grand', 3.0) = 3 fois trop grand ·
/// ('petit', 3.0) · années : ('tard', 12) = 12 ans trop tard · ('tot', 12) ·
/// températures et valeurs négatives : ('dessus', 5) = 5 (°C) au-dessus · ('dessous', 5).
(String, double) ecartPour(QuestionChiffre q, double proposition) {
  final reponse = q.reponse;
  if (q.ecartSurPlage) {
    final d = proposition - reponse;
    if (d.abs() < (q.annee ? 0.5 : 0.005 * (q.max - q.min))) return ('pile', 0);
    if (q.annee) return (d > 0 ? 'tard' : 'tot', d.abs().roundToDouble());
    return (d > 0 ? 'dessus' : 'dessous', d.abs());
  }
  final r = proposition / reponse;
  if ((r - 1).abs() < 0.01) return ('pile', 0);
  if (r >= 1.5) return ('grand', r);
  if (r <= 1 / 1.5) return ('petit', r <= 0 ? double.infinity : 1 / r);
  return r > 1 ? ('plus', ((r - 1) * 100).roundToDouble()) : ('moins', ((1 - r) * 100).roundToDouble());
}

// ------------------------------------------------------------------ écrire les nombres

/// Un nombre écrit comme dans la langue, avec au plus [decimales] décimales
/// (les zéros inutiles sont retirés) : 384 400 · 13,8 · 0,05 / 384,400 · 13.8.
String ecrireNombre(double v, String langue, {int decimales = 0}) => nombreEcrit(v, langue, decimales: decimales);

/// Les grands nombres en mots : 1,2 million · 16 milliards · 37 000 milliards (fr) ;
/// 1.2 million · 16 billion · 37 trillion (en) ; 120万 (ja). Renvoie (nombre, mot) ; mot vide sous le million.
(String, String) ecrireGrand(double v, String langue, {int decimales = 0}) {
  final a = v.abs();
  if (a < 1e6) {
    return (ecrireNombre(v, langue, decimales: a < 1 ? math.max(math.max(decimales, 2), decimalesUtiles(a)) : decimales), '');
  }
  return grandEnMots(v, langue);
}

/// Nombre complet avec son unité : « 384 400 km », « 1,2 million de km », « 71 % », « 16 billion transistors ».
String ecrireAvecUnite(double v, String unite, String langue, {int decimales = 0}) {
  final (n, mot) = ecrireGrand(v, langue, decimales: decimales);
  return avecUnite(n, mot, unite, langue);
}

// ------------------------------------------------------------------ les résultats (sur le téléphone)

/// Une partie jouée du Juste Chiffre.
class PartieChiffre {
  final String id;
  final double proposition;
  final int points;

  /// Le temps s'est écoulé avant toute réponse.
  final bool sansReponse;
  const PartieChiffre(this.id, this.proposition, this.points, {this.sansReponse = false});
  Map<String, dynamic> versJson() => {'id': id, 'prop': proposition, 'pts': points, if (sansReponse) 'vide': true};
  static PartieChiffre? depuis(Object? j) {
    if (j is! Map) return null;
    return PartieChiffre('${j['id']}', (j['prop'] as num?)?.toDouble() ?? 0, (j['pts'] as num?)?.toInt() ?? 0,
        sansReponse: j['vide'] == true);
  }
}

/// Une réponse au quiz « Ce jour-là » ([choix] vaut -1 quand le temps s'est écoulé avant la réponse).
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

/// Le temps pour répondre à une question.
const Duration tempsQuestion = Duration(seconds: 30);

/// Une question affichée et pas encore jouée : le temps court.
class QuestionOuverte {
  final String id;
  final DateTime debut;
  final Duration temps;
  const QuestionOuverte(this.id, this.debut, this.temps);
  List<Object> versJson() => [id, debut.toUtc().toIso8601String(), temps.inSeconds];
  static QuestionOuverte? depuis(Object? j) {
    if (j is! List || j.length < 3) return null;
    final d = DateTime.tryParse('${j[1]}');
    return d == null ? null : QuestionOuverte('${j[0]}', d.toLocal(), Duration(seconds: (j[2] as num).toInt()));
  }
}

class MemoireJeux extends ChangeNotifier {
  static const _cle = 'jeux_resultats';
  static const _joursGardes = 800;

  /// jour (2026-12-19) -> partie du jour
  final Map<String, PartieChiffre> chiffre = {};
  /// jour -> réponse au quiz
  final Map<String, ReponseQuiz> quiz = {};

  DonneesJeux? donnees;

  /// L'ordre des questions de cette personne : un nombre tiré au hasard une fois, gardé sur le téléphone.
  int graine = 0;

  /// Vieilles parties du Juste Chiffre effacées de la mémoire (pour que le numéro du défi continue).
  int _oubliees = 0;
  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _enCours;

  /// L'heure sûre (heure_sure.dart) : avancer celle du téléphone ne donne pas de question en plus. Remplaçable dans les tests.
  DateTime Function() maintenant = heureSure.maintenant;
  String get aujourdhui => cleJour(maintenant());

  /// Charge les questions et les résultats, une seule fois (appelé par la rubrique et l'écran).
  Future<void> assurerCharge({Future<String> Function(String chemin)? lire}) =>
      _enCours ??= _charger(lire);

  /// Les questions dans [langue] ; à rappeler quand la langue change.
  Future<void> changerLangue(String langue, {Future<String> Function(String chemin)? lire}) async {
    await TraductionsJeux.charger(langue, lire: lire);
    notifyListeners();
  }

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
        for (final e in (j['quiz'] as Map<String, dynamic>? ?? const {}).entries) {
          final x = ReponseQuiz.depuis(e.value);
          if (x != null) quiz[e.key] = x;
        }
        graine = (j['graine'] as num?)?.toInt() ?? 0;
        _oubliees = (j['oubliees'] as num?)?.toInt() ?? 0;
        for (final e in (j['ouvertes'] as Map<String, dynamic>? ?? const {}).entries) {
          final x = QuestionOuverte.depuis(e.value);
          if (x != null) _ouvertes[e.key] = x;
        }
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer.
    }
    if (graine == 0) {
      graine = 1 + math.Random().nextInt(1 << 30);
      await _sauver(); // tout de suite : la question ne doit pas changer à la prochaine ouverture
    }
    _charge = true;
    heureSure.addListener(notifyListeners); // la vraie date vient d'arriver d'internet
    _verifierTemps(); // appli fermée pendant une question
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

    final avant = chiffre.length;
    tronquer(chiffre);
    _oubliees += avant - chiffre.length;
    tronquer(quiz);
    try {
      final p = await SharedPreferences.getInstance();
      await p.setString(
          _cle,
          jsonEncode({
            'chiffre': {for (final e in chiffre.entries) e.key: e.value.versJson()},
            'quiz': {for (final e in quiz.entries) e.key: e.value.versJson()},
            'graine': graine,
            'oubliees': _oubliees,
            if (_ouvertes.isNotEmpty) 'ouvertes': {for (final e in _ouvertes.entries) e.key: e.value.versJson()},
          }));
    } catch (_) {}
  }

  // ---------------------------------------------- 30 secondes par question

  static const jeuChiffre = 'chiffre', jeuQuiz = 'quiz';
  final Map<String, QuestionOuverte> _ouvertes = {};
  Timer? _finTemps;

  /// Le nombre choisi sur la réglette, pas encore validé : il compte si le temps s'écoule.
  double? brouillon;

  /// La question vient de s'afficher : le temps part (sauf s'il court déjà pour elle).
  void ouvrirQuestion(String jeu, String id, {Duration temps = tempsQuestion}) {
    if (_ouvertes[jeu]?.id == id) return _verifierTemps();
    _ouvertes[jeu] = QuestionOuverte(id, maintenant(), temps);
    if (jeu == jeuChiffre) brouillon = null;
    _sauver();
    _verifierTemps();
  }

  /// Temps restant et temps total de la question ouverte.
  (Duration, Duration) tempsRestant(String jeu) {
    final o = _ouvertes[jeu];
    if (o == null) return (Duration.zero, tempsQuestion);
    final reste = o.temps - maintenant().difference(o.debut);
    return (reste.isNegative ? Duration.zero : (reste > o.temps ? o.temps : reste), o.temps);
  }

  /// Enregistre les questions dont le temps est écoulé, et se réveille à la fin de la prochaine.
  void _verifierTemps() {
    _finTemps?.cancel();
    Duration? prochaine;
    for (final jeu in [..._ouvertes.keys]) {
      final (reste, _) = tempsRestant(jeu);
      if (reste == Duration.zero) {
        _tempsEcoule(jeu, _ouvertes.remove(jeu)!);
      } else if (prochaine == null || reste < prochaine) {
        prochaine = reste;
      }
    }
    if (prochaine != null) _finTemps = Timer(prochaine, _verifierTemps);
  }

  void _tempsEcoule(String jeu, QuestionOuverte o) {
    // appli fermée pendant la question : elle compte pour le jour où elle a été vue, la suivante attend
    final fin = o.debut.add(o.temps), jour = cleJour(maintenant().difference(fin).inMinutes < 1 ? maintenant() : fin);
    final auj = jour == aujourdhui;
    if (jeu == jeuChiffre) {
      final q = donnees?.chiffres.where((q) => q.id == o.id).firstOrNull, v = brouillon;
      if (q != null) {
        chiffre.putIfAbsent(jour, () => v == null ? PartieChiffre(o.id, 0, 0, sansReponse: true) : PartieChiffre(o.id, v, pointsPour(q, v)));
      }
      brouillon = null;
      if (auj) journal.noter('jeu_chiffre', detail: '${chiffre[jour]?.points ?? 0}');
    } else {
      quiz.putIfAbsent(jour, () => ReponseQuiz(o.id, -1, false));
      if (auj) journal.noter('quiz_jour', detail: 'temps');
    }
    notifyListeners();
    _sauver();
  }

  void _fermerQuestion(String jeu) {
    _ouvertes.remove(jeu);
    if (_ouvertes.isEmpty) _finTemps?.cancel();
  }

  /// Pour les tests : plus aucun temps qui court.
  @visibleForTesting
  void arreterTemps() {
    _ouvertes.clear();
    _finTemps?.cancel();
  }

  // ---------------------------------------------- Juste Chiffre

  (Object?, int, String, int)? _cleChiffre, _cleQuiz;
  QuestionChiffre? _chiffreSuivant;
  QuestionQuiz? _quizSuivant;

  /// La question à jouer aujourd'hui : celle déjà jouée ce jour, sinon la prochaine de cette personne.
  QuestionChiffre? get chiffreDuJour {
    final toutes = donnees?.chiffres ?? const <QuestionChiffre>[], faite = partieDuJour?.id;
    if (faite != null) {
      for (final q in toutes) {
        if (q.id == faite) return q;
      }
    }
    final cle = (donnees, chiffre.length, chiffre.isEmpty ? '' : chiffre.values.last.id, graine);
    if (cle != _cleChiffre) {
      _cleChiffre = cle;
      _chiffreSuivant = prochaineQuestion(toutes, (q) => q.id, chiffre.values.map((x) => x.id), graine);
    }
    return _chiffreSuivant;
  }

  PartieChiffre? get partieDuJour => chiffre[aujourdhui];

  /// Numéro du défi de cette personne : 1 pour sa première partie.
  int get numeroDefi => _oubliees + chiffre.length + (partieDuJour == null ? 1 : 0);

  /// Joue la question du jour (une seule fois par jour). Renvoie les points.
  int jouerChiffre(QuestionChiffre q, double proposition) {
    _verifierTemps(); // retour dans l'appli après la fin du temps
    final deja = partieDuJour;
    if (deja != null) return deja.points;
    final pts = pointsPour(q, proposition);
    chiffre[aujourdhui] = PartieChiffre(q.id, proposition, pts);
    _fermerQuestion(jeuChiffre);
    journal.noter('jeu_chiffre', detail: '$pts');
    notifyListeners();
    _sauver();
    return pts;
  }

  /// Statistiques du Juste Chiffre.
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

  /// Un jeu du jour reste à jouer (point rose sur la manette de l'en-tête de l'accueil).
  bool get resteAJouer =>
      charge && ((chiffreDuJour != null && partieDuJour == null) || (quizDuJour != null && reponseDuJour == null));

  // ---------------------------------------------- Ce jour-là

  QuestionQuiz? get quizDuJour {
    final toutes = donnees?.quiz ?? const <QuestionQuiz>[], faite = reponseDuJour?.id;
    if (faite != null) {
      for (final q in toutes) {
        if (q.id == faite) return q;
      }
    }
    final cle = (donnees, quiz.length, quiz.isEmpty ? '' : quiz.values.last.id, graine);
    if (cle != _cleQuiz) {
      _cleQuiz = cle;
      _quizSuivant = prochaineQuestion(toutes, (q) => q.id, quiz.values.map((x) => x.id), graine);
    }
    return _quizSuivant;
  }

  ReponseQuiz? get reponseDuJour => quiz[aujourdhui];

  /// Répond au quiz du jour. Une seule réponse par jour.
  bool repondreQuiz(QuestionQuiz q, int choix, String langue) {
    _verifierTemps();
    final deja = quiz[aujourdhui];
    if (deja != null) return deja.juste;
    final juste = choix == q.texte(langue).bonne;
    quiz[aujourdhui] = ReponseQuiz(q.id, choix, juste);
    _fermerQuestion(jeuQuiz);
    journal.noter('quiz_jour', detail: juste ? 'juste' : 'faux');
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
    quiz.clear();
    arreterTemps();
    heureSure.removeListener(notifyListeners);
    _enCours = null;
    graine = _oubliees = 0;
    donnees = null;
    _charge = false;
  }
}

final jeux = MemoireJeux();
