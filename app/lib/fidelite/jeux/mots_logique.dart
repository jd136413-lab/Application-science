// Jeu de vocabulaire « Mots en vrac » (20/12/2026, demande de Maxime : « met le vocabulaire dans les
// jeux plutot et fait en sorte que ce soit un sorte de jeu »).
//
// Les mots sont ceux de la personne : les « mots à connaître » soulignés dans les fiches qu'elle a lues
// (etat.vocabulaire). Une partie = 5 questions. Deux sortes de questions, en alternance :
//  • « Quel mot correspond ? » : une définition, 4 mots proposés ;
//  • « Que veut dire ce mot ? » : un mot, 4 définitions proposées.
// Révision espacée simple, comptée en parties (on peut rejouer autant qu'on veut) :
//  • un mot raté revient dès la partie suivante ;
//  • un mot su revient après 1, puis 3 parties ; su 3 fois de suite, il est « maîtrisé »
//    (rangé dans « Je savais » de la liste des mots) et ne revient que de temps en temps (15 parties).
// 20/12 (2e demande de Maxime) : UNE partie par jour, et des mots qui reviennent le moins possible :
//  • nombre de questions = 1 par tranche de 10 mots débloqués (au moins 1), 5 au maximum dès 50 mots ;
//  • les mots jamais vus passent d'abord, puis ceux vus il y a le plus longtemps ; un mot raté revient
//    seulement 2 parties plus tard (et jamais deux jours de suite).

import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../etat.dart';
import '../journal.dart';

/// Nombre de questions d'une partie, au plus (dès 50 mots débloqués).
const int questionsParPartie = 5;

/// Nombre de questions du jour : 1 par tranche de 10 mots débloqués, entre 1 et 5.
int questionsPourMots(int nbMots) => (nbMots ~/ 10).clamp(1, questionsParPartie);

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

  /// Les 4 mots proposés (dont le bon), dans l'ordre d'affichage.
  final List<MotAppris> choix;
  const QuestionMot(this.mot, this.depuisDefinition, this.choix);

  int get bonne => choix.indexOf(mot);
}

/// Cache le mot dans sa propre définition (« L'ARN messager est… » → « L'… est… ») pour ne pas
/// donner la réponse. Insensible à la casse.
String definitionSansMot(MotAppris m) {
  final mot = m.mot.trim();
  if (mot.length < 3) return m.definition;
  return m.definition.replaceAll(RegExp(RegExp.escape(mot), caseSensitive: false), '…');
}

/// Prépare une partie : les mots « à revoir » d'abord (ratés, puis jamais vus, puis les moins sus),
/// les mots maîtrisés seulement s'il en manque. [hasard] remplaçable dans les tests.
List<QuestionMot> preparerPartie(List<MotAppris> mots, Map<String, SuiviMot> suivi, int partie, math.Random hasard) {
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
  final questions = <QuestionMot>[];
  for (var i = 0; i < choisis.length; i++) {
    final m = choisis[i];
    final autres = [for (final x in tous) if (x != m) x]..shuffle(hasard);
    // De préférence des mots du même domaine (plus difficile, plus intéressant), complétés au hasard.
    autres.sort((a, b) => (a.famille == m.famille ? 0 : 1).compareTo(b.famille == m.famille ? 0 : 1));
    final propositions = [m, ...autres.take(3)]..shuffle(hasard);
    questions.add(QuestionMot(m, i.isEven, propositions));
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

  List<QuestionMot> nouvellePartie(List<MotAppris> mots, {math.Random? hasard}) =>
      preparerPartie(mots, suivi, parties, hasard ?? math.Random());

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
