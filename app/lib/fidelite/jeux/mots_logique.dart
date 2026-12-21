// Jeu de vocabulaire « Mots en vrac » (20/12/2026, demande de Maxime : « met le vocabulaire dans les
// jeux plutot et fait en sorte que ce soit un sorte de jeu »).
//
// Les mots sont ceux de la personne : les « mots à connaître » soulignés dans les fiches qu'elle a lues
// (etat.vocabulaire). Une partie = 5 questions. Trois sortes de questions, à tour de rôle :
//  • « Quel mot correspond ? » : une définition, 6 mots proposés ;
//  • « Que veut dire ce mot ? » : un mot, 4 définitions proposées ;
//  • « Écris le mot » : une définition, le mot à taper.
// Révision espacée simple, comptée en parties (on peut rejouer autant qu'on veut) :
//  • un mot raté revient dès la partie suivante ;
//  • un mot su revient après 1, puis 3 parties ; su 3 fois de suite, il est « maîtrisé »
//    (rangé dans « Je savais » de la liste des mots) et ne revient que de temps en temps (15 parties).
// 20/12 (2e demande de Maxime) : UNE partie par jour, et des mots qui reviennent le moins possible :
//  • nombre de questions = 1 par tranche de 10 mots débloqués (au moins 1), 5 au maximum dès 50 mots ;
//  • les mots jamais vus passent d'abord, puis ceux vus il y a le plus longtemps ; un mot raté revient
//    seulement 2 parties plus tard (et jamais deux jours de suite).
// 21/12 (Maxime : « le jeu du vocabulaire est trop facile ») : plus difficile, voir `preparerPartie`
//  • les mauvaises réponses se ressemblent (même domaine, même genre de définition) et viennent aussi des
//    mots des autres fiches du fil, plus seulement des mots de la personne ;
//  • 6 mots proposés au lieu de 4, le domaine n'est montré qu'après la réponse, et la définition cache aussi
//    les mots de la même famille (« planète » dans la définition d'exoplanète) ;
//  • 3e sorte de question : écrire le mot soi-même (première lettre et nombre de lettres donnés).

import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../etat.dart';
import '../../fils.dart' show sansAccents;
import '../journal.dart';

/// Nombre de questions d'une partie, au plus (dès 50 mots débloqués).
const int questionsParPartie = 5;

/// Nombre de questions du jour : 1 par tranche de 10 mots débloqués, entre 1 et 5.
int questionsPourMots(int nbMots) => (nbMots ~/ 10).clamp(1, questionsParPartie);

/// Réponses proposées : des mots (courts) ou des définitions (longues à lire).
const int motsProposes = 6, definitionsProposees = 4;

/// Il faut au moins 4 mots pour proposer 4 réponses.
const int motsMinimum = 4;

/// Bonnes réponses d'affilée (sur des parties différentes) pour qu'un mot soit maîtrisé.
const int foisMaitrise = 3;

/// Ce que la mémoire sait d'un mot.
class SuiviMot {
  /// Bonnes réponses d'affilée (0 à 3 ; 3 = maîtrisé).
  int suite;

  /// Numéro de la partie à partir de laquelle le mot revient.
  int revient;

  /// Nombre de fois vu dans le jeu.
  int vu;

  /// Numéro de la dernière partie où le mot est apparu (-1 : jamais).
  int dernier;
  SuiviMot({this.suite = 0, this.revient = 0, this.vu = 0, this.dernier = -1});

  bool get maitrise => suite >= foisMaitrise;

  List<int> versJson() => [suite, revient, vu, dernier];
  static SuiviMot depuis(Object? j) {
    if (j is List && j.length >= 3) {
      return SuiviMot(
          suite: (j[0] as num).toInt(),
          revient: (j[1] as num).toInt(),
          vu: (j[2] as num).toInt(),
          dernier: j.length >= 4 ? (j[3] as num).toInt() : -1);
    }
    return SuiviMot();
  }
}

/// Une question d'une partie.
class QuestionMot {
  /// Le mot à trouver.
  final MotAppris mot;

  /// true : on montre la définition, on choisit le mot ; false : on montre le mot, on choisit la définition.
  final bool depuisDefinition;

  /// Les mots proposés (dont le bon), dans l'ordre d'affichage : 6 mots ou 4 définitions.
  final List<MotAppris> choix;

  /// Mot à écrire soi-même (dans la langue de l'app) ; null : question à choix.
  final String? aEcrire;
  const QuestionMot(this.mot, this.depuisDefinition, this.choix, {this.aEcrire});

  int get bonne => choix.indexOf(mot);
}

/// Lettres et chiffres seulement, en minuscules, sans accents (pour comparer deux mots).
String motSimple(String t) => sansAccents(t).replaceAll(RegExp(r'[^\p{L}\p{M}\p{N}]', unicode: true), '');

final RegExp _unMot = RegExp(r'[\p{L}\p{M}\p{N}]+', unicode: true);

/// Cache le mot dans sa propre définition (« L'ARN messager est… » → « L'… est… ») pour ne pas donner la
/// réponse. En français, cache aussi les mots de la même famille : « planète » dans la définition
/// d'exoplanète, « supraconductrice » dans celle de supraconducteur.
String definitionSansMot(MotAppris m, {bool famille = true}) {
  final mot = m.mot.trim();
  if (mot.length < 3) return m.definition;
  final sans = m.definition.replaceAll(RegExp(RegExp.escape(mot), caseSensitive: false), '…');
  if (!famille) return sans;
  final parties = [for (final x in _unMot.allMatches(mot)) motSimple(x[0]!)].where((x) => x.length >= 5).toList();
  if (parties.isEmpty) return sans;
  return sans.replaceAllMapped(_unMot, (x) {
    final d = motSimple(x[0]!);
    if (d.length < 5) return x[0]!;
    for (final p in parties) {
      if (d.startsWith(p.substring(0, math.max(5, p.length - 3)))) return '…';
      if (d.length >= 6 && p.contains(d)) return '…';
    }
    return x[0]!;
  });
}

/// Le mot tapé est-il le bon ? Majuscules, accents, espaces et tirets ne comptent pas ; une faute de frappe
/// est acceptée dès 6 lettres, deux dès 11.
bool motEcritJuste(String ecrit, String attendu) {
  final a = motSimple(ecrit), b = motSimple(attendu);
  if (a.isEmpty) return false;
  if (a == b) return true;
  final permis = b.length >= 11 ? 2 : (b.length >= 6 ? 1 : 0);
  return (a.length - b.length).abs() <= permis && _ecart(a, b) <= permis;
}

/// Nombre de lettres à changer, ajouter ou retirer pour passer de [a] à [b] (deux lettres inversées = 1).
int _ecart(String a, String b) {
  final d = [for (var i = 0; i <= a.length; i++) List.filled(b.length + 1, 0)..[0] = i];
  for (var j = 0; j <= b.length; j++) {
    d[0][j] = j;
  }
  for (var i = 1; i <= a.length; i++) {
    for (var j = 1; j <= b.length; j++) {
      final pareil = a[i - 1] == b[j - 1] ? 0 : 1;
      d[i][j] = math.min(math.min(d[i - 1][j] + 1, d[i][j - 1] + 1), d[i - 1][j - 1] + pareil);
      if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1]) d[i][j] = math.min(d[i][j], d[i - 2][j - 2] + 1);
    }
  }
  return d[a.length][b.length];
}

/// Le mot tel qu'on peut le demander par écrit (dans la langue [langue]), ou null s'il est trop long
/// ou pas encore traduit.
String? motAEcrire(MotAppris m, String langue) {
  final t = (langue == 'fr' ? m.mot : m.traductions[langue])?.trim() ?? '';
  final lettres = motSimple(t).length;
  if (lettres < 2 || lettres > 18 || t.contains(RegExp(r'[()/,;]')) || t.split(RegExp(r'\s+')).length > 2) return null;
  return t;
}

/// Racines des mots importants d'une définition (5 lettres ou plus), pour repérer celles qui parlent de la même chose.
Set<String> _racines(String t) => {
      for (final x in _unMot.allMatches(t))
        if (motSimple(x[0]!) case final r when r.length >= 5) r.substring(0, 5)
    };

/// À quel point [b] peut être confondu avec [a] : plus c'est grand, plus la mauvaise réponse est tentante.
double ressemblance(MotAppris a, MotAppris b) {
  var n = a.famille == b.famille ? 2.0 : 0.0;
  final da = _unMot.allMatches(a.definition).map((x) => motSimple(x[0]!)).toList();
  final db = _unMot.allMatches(b.definition).map((x) => motSimple(x[0]!)).toList();
  // même genre de définition : « Molécule qui… », « Mouvement des… »
  if (da.isNotEmpty && db.isNotEmpty && da.first.length >= 4 && da.first == db.first) n += 2;
  n += math.min(3, _racines(a.definition).intersection(_racines(b.definition)).length) * 1.0;
  // mots de même allure : même terminaison, longueur proche
  final ma = motSimple(a.mot), mb = motSimple(b.mot);
  if (ma.length > 4 && mb.length > 4 && ma.substring(ma.length - 3) == mb.substring(mb.length - 3)) n += 1;
  n -= math.min(1.0, (ma.length - mb.length).abs() / 12);
  // une définition bien plus longue ou plus courte que les autres se repère tout de suite
  n -= math.min(1.0, (a.definition.length - b.definition.length).abs() / 80);
  return n;
}

/// Prépare une partie : les mots « à revoir » d'abord (ratés, puis jamais vus, puis les moins sus),
/// les mots maîtrisés seulement s'il en manque. [hasard] remplaçable dans les tests.
/// [reserve] : mots d'autres fiches, seulement pour les mauvaises réponses. [langue] : langue de l'app.
List<QuestionMot> preparerPartie(List<MotAppris> mots, Map<String, SuiviMot> suivi, int partie, math.Random hasard,
    {List<MotAppris> reserve = const [], String langue = 'fr'}) {
  // Un seul exemplaire par mot (insensible à la casse).
  final uniques = <String, MotAppris>{};
  for (final m in mots) {
    if (m.mot.trim().isEmpty || m.definition.trim().isEmpty) continue;
    uniques.putIfAbsent(m.mot.toLowerCase(), () => m);
  }
  final tous = uniques.values.toList();
  if (tous.length < motsMinimum) return const [];
  SuiviMot s(MotAppris m) => suivi[m.mot.toLowerCase()] ?? SuiviMot();
  // Note de priorité : plus petite = plus urgent. Jamais vus d'abord ; puis les mots « dus » (ratés,
  // puis les moins sus) ; ensuite ceux qui ne sont pas encore dus ; les maîtrisés en dernier. À égalité,
  // le mot vu il y a le plus longtemps passe avant : les mêmes mots reviennent le moins possible.
  double priorite(MotAppris m) {
    final x = s(m);
    double base;
    if (x.vu == 0) {
      base = -2; // jamais vu
    } else if (x.maitrise) {
      base = 30.0 + (x.revient <= partie ? 0 : 5);
    } else if (x.revient > partie) {
      base = 10.0 + (x.revient - partie);
    } else if (x.suite == 0) {
      base = -1; // raté, et de nouveau dû
    } else {
      base = x.suite.toDouble();
    }
    // Vu à la partie précédente : jamais tout de suite (sauf s'il ne reste rien d'autre).
    if (x.dernier >= 0 && partie - x.dernier <= 1) base += 50;
    // Plus il est ancien, plus il passe devant (entre 0 et 0,8).
    final anciennete = x.dernier < 0 ? 1.0 : math.min(1.0, (partie - x.dernier) / 30);
    return base + (1 - anciennete) * 0.8 + hasard.nextDouble() * 0.1;
  }

  final classes = [for (final m in tous) (m, priorite(m))]..sort((a, b) => a.$2.compareTo(b.$2));
  final choisis = classes.take(questionsPourMots(tous.length)).map((e) => e.$1).toList();
  final leurres = {...uniques};
  for (final m in reserve) {
    if (m.mot.trim().isNotEmpty && m.definition.trim().isNotEmpty) leurres.putIfAbsent(m.mot.toLowerCase(), () => m);
  }
  final questions = <QuestionMot>[];
  for (var i = 0; i < choisis.length; i++) {
    final m = choisis[i];
    // Trois sortes de questions, à tour de rôle d'une partie à l'autre. Un mot déjà su 2 fois de suite doit être
    // écrit pour devenir maîtrisé. Pas d'écriture à la toute première partie : on découvre d'abord le jeu.
    final ecrit = motAEcrire(m, langue);
    final sorte = (partie + i) % 3;
    if (ecrit != null && partie > 0 && (sorte == 2 || s(m).suite == foisMaitrise - 1)) {
      questions.add(QuestionMot(m, true, [m], aEcrire: ecrit));
      continue;
    }
    final depuisDefinition = sorte != 1;
    // Les mauvaises réponses : les plus faciles à confondre, avec un peu de hasard pour qu'elles changent. Un mot
    // contenu dans l'autre (« ARN » et « ARN messager ») est écarté : les deux pourraient être justes.
    final simple = motSimple(m.mot);
    final autres = [
      for (final x in leurres.values)
        if (x != m && x.definition != m.definition)
          if (motSimple(x.mot) case final y when !y.contains(simple) && !simple.contains(y))
            (x, ressemblance(m, x) + hasard.nextDouble() * 1.2)
    ]..sort((a, b) => b.$2.compareTo(a.$2));
    final propositions = [m, ...autres.take(depuisDefinition ? motsProposes - 1 : definitionsProposees - 1).map((e) => e.$1)]
      ..shuffle(hasard);
    questions.add(QuestionMot(m, depuisDefinition, propositions));
  }
  return questions;
}

/// Résultat d'une partie terminée.
class ResultatPartie {
  final int bonnes, total, meilleureSuite;
  final List<(MotAppris, bool)> detail;

  /// Mots qui viennent de passer « maîtrisés » pendant cette partie.
  final List<String> nouveauxMaitrises;
  const ResultatPartie(this.bonnes, this.total, this.meilleureSuite, this.detail, this.nouveauxMaitrises);
}

/// Mémoire du jeu (clé 'jeu_mots' de shared_preferences).
class MemoireMots extends ChangeNotifier {
  static const _cle = 'jeu_mots';

  final Map<String, SuiviMot> suivi = {};

  /// Parties jouées depuis toujours (sert aussi d'horloge de la révision espacée).
  int parties = 0;

  /// Meilleur score (bonnes réponses sur 5) et meilleure suite de bonnes réponses d'affilée.
  int meilleurScore = 0, meilleureSuite = 0;

  /// Bonnes réponses au total.
  int bonnesTotal = 0;

  /// Jour de la dernière partie (2026-12-20) et son score : une seule partie par jour.
  String dernierJour = '';
  int dernieresBonnes = 0, dernierTotal = 0;

  /// Horloge remplaçable dans les tests.
  DateTime Function() maintenant = DateTime.now;

  bool get joueAujourdhui => dernierJour == cleJour(maintenant());

  /// La partie du jour reste à jouer (assez de mots appris, pas encore jouée aujourd'hui) : point rose de l'onglet Jouer.
  bool get resteAJouer =>
      _charge && !joueAujourdhui && {for (final m in etat.vocabulaire) m.mot.toLowerCase()}.length >= motsMinimum;

  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _enCours;

  Future<void> assurerCharge() => _enCours ??= _charger();

  Future<void> _charger() async {
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString(_cle);
      if (brut != null) depuisJson(jsonDecode(brut) as Map<String, dynamic>);
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer.
    }
    _charge = true;
    notifyListeners();
  }

  void depuisJson(Map<String, dynamic> j) {
    suivi.clear();
    for (final e in (j['s'] as Map? ?? const {}).entries) {
      suivi[e.key.toString()] = SuiviMot.depuis(e.value);
    }
    parties = (j['p'] as num?)?.toInt() ?? 0;
    meilleurScore = (j['ms'] as num?)?.toInt() ?? 0;
    meilleureSuite = (j['mu'] as num?)?.toInt() ?? 0;
    bonnesTotal = (j['b'] as num?)?.toInt() ?? 0;
    dernierJour = (j['j'] as String?) ?? '';
    final r = j['r'];
    if (r is List && r.length >= 2) {
      dernieresBonnes = (r[0] as num).toInt();
      dernierTotal = (r[1] as num).toInt();
    }
  }

  Map<String, dynamic> versJson() => {
        's': {for (final e in suivi.entries) e.key: e.value.versJson()},
        'p': parties,
        'ms': meilleurScore,
        'mu': meilleureSuite,
        'b': bonnesTotal,
        'j': dernierJour,
        'r': [dernieresBonnes, dernierTotal],
      };

  Future<void> _sauver() async {
    try {
      final p = await SharedPreferences.getInstance();
      await p.setString(_cle, jsonEncode(versJson()));
    } catch (_) {}
  }

  SuiviMot suiviDe(MotAppris m) => suivi[m.mot.toLowerCase()] ?? SuiviMot();

  /// Mots maîtrisés parmi ceux de la personne.
  int maitrisesParmi(List<MotAppris> mots) => mots.where((m) => suiviDe(m).maitrise).length;

  /// Mots maîtrisés (tous ceux suivis).
  int get nombreMaitrises => suivi.values.where((s) => s.maitrise).length;

  List<QuestionMot> nouvellePartie(List<MotAppris> mots,
          {math.Random? hasard, List<MotAppris> reserve = const [], String langue = 'fr'}) =>
      preparerPartie(mots, suivi, parties, hasard ?? math.Random(), reserve: reserve, langue: langue);

  /// Enregistre une partie terminée : met à jour la révision espacée, les records, et la note dans le
  /// journal (le tableau périodique l'écoute). [reponses] : pour chaque question, juste ou non.
  ResultatPartie terminer(List<QuestionMot> questions, List<bool> reponses) {
    final detail = <(MotAppris, bool)>[];
    final nouveaux = <String>[];
    var bonnes = 0, suite = 0, meilleure = 0;
    for (var i = 0; i < questions.length && i < reponses.length; i++) {
      final m = questions[i].mot;
      final juste = reponses[i];
      final s = suivi.putIfAbsent(m.mot.toLowerCase(), SuiviMot.new);
      s.vu++;
      s.dernier = parties;
      if (juste) {
        bonnes++;
        suite++;
        meilleure = math.max(meilleure, suite);
        final avant = s.maitrise;
        s.suite = math.min(foisMaitrise, s.suite + 1);
        // Revient après 1 partie, puis 3 ; maîtrisé : dans 15 parties.
        s.revient = parties + 1 + switch (s.suite) { 1 => 1, 2 => 3, _ => 15 };
        if (s.maitrise && !avant) {
          nouveaux.add(m.mot);
          etat.classerMot(m.mot, 'su');
        }
      } else {
        suite = 0;
        s.suite = 0;
        s.revient = parties + 2; // revient 2 parties plus tard (jamais le lendemain)
        if (!m.aRevoir) etat.classerMot(m.mot, 'revoir');
      }
      detail.add((m, juste));
    }
    parties++;
    dernierJour = cleJour(maintenant());
    dernieresBonnes = bonnes;
    dernierTotal = questions.length;
    bonnesTotal += bonnes;
    meilleurScore = math.max(meilleurScore, bonnes);
    meilleureSuite = math.max(meilleureSuite, meilleure);
    _sauver();
    notifyListeners();
    journal.noter('vocabulaire', detail: '$bonnes/${questions.length}');
    return ResultatPartie(bonnes, questions.length, meilleure, detail, nouveaux);
  }

  @visibleForTesting
  void vider() {
    suivi.clear();
    parties = meilleurScore = meilleureSuite = bonnesTotal = dernieresBonnes = dernierTotal = 0;
    dernierJour = '';
  }
}

final motsEnVrac = MemoireMots();
