// Tests du jeu de vocabulaire « Mots en vrac » (20/12/2026) : préparation d'une partie, révision
// espacée (un mot raté revient 2 parties plus tard, su 3 fois = maîtrisé), mot caché dans sa définition.
// Depuis le 20/12 (demande de Maxime) : une seule partie par jour, 1 question pour 10 mots, 5 au maximum.

import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/jeux/mots_logique.dart';
import 'package:shared_preferences/shared_preferences.dart';

MotAppris mot(String m, {String famille = 'space'}) => MotAppris(
    mot: m,
    definition: 'Définition de $m, un mot savant.',
    idAvancee: 'a',
    titreAvancee: 'Fiche',
    famille: famille,
    appris: DateTime(2026, 12, 1),
    statut: 'nouveau');

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('moins de 4 mots : pas de partie', () {
    expect(preparerPartie([mot('a1'), mot('b2'), mot('c3')], {}, 0, Random(1)), isEmpty);
  });

  test('nombre de questions : 1 pour 10 mots, 5 au maximum', () {
    expect(questionsPourMots(4), 1);
    expect(questionsPourMots(19), 1);
    expect(questionsPourMots(25), 2);
    expect(questionsPourMots(49), 4);
    expect(questionsPourMots(50), 5);
    expect(questionsPourMots(300), 5);
  });

  test('une partie à 50 mots : 5 questions, 6 mots ou 4 définitions dont la bonne réponse, sens alternés', () {
    final mots = [for (var i = 0; i < 50; i++) mot('mot$i', famille: i.isEven ? 'space' : 'health')];
    final q = preparerPartie(mots, {}, 0, Random(3));
    expect(q.length, 5);
    expect(q.map((x) => x.mot.mot).toSet().length, 5);
    for (final x in q) {
      expect(x.choix.length, x.depuisDefinition ? 6 : 4);
      expect(x.choix.toSet().length, x.choix.length);
      expect(x.aEcrire, isNull); // première partie : rien à écrire
      expect(x.bonne, greaterThanOrEqualTo(0));
    }
    expect(q[0].depuisDefinition, true);
    expect(q[1].depuisDefinition, false);
  });

  test('avec 4 ou 12 mots : 1 seule question', () {
    expect(preparerPartie([mot('aa1'), mot('bb2'), mot('cc3'), mot('dd4')], {}, 0, Random(2)).length, 1);
    expect(preparerPartie([for (var i = 0; i < 12; i++) mot('m$i')], {}, 0, Random(2)).length, 1);
  });

  test('peu de mots : chaque mot passe une fois avant de revenir', () {
    final m = MemoireMots();
    final mots = [for (var i = 0; i < 8; i++) mot('mot$i')];
    etat.vocabulaire = mots;
    final vus = <String>[];
    for (var k = 0; k < 8; k++) {
      final q = m.nouvellePartie(mots, hasard: Random(k));
      vus.add(q.single.mot.mot);
      m.terminer(q, [true]);
    }
    expect(vus.toSet().length, 8);
  });

  test('une seule partie par jour', () {
    final m = MemoireMots();
    var jour = DateTime(2026, 12, 20, 9);
    m.maintenant = () => jour;
    final mots = [for (var i = 0; i < 20; i++) mot('mot$i')];
    etat.vocabulaire = mots;
    expect(m.joueAujourdhui, false);
    final q = m.nouvellePartie(mots, hasard: Random(1));
    expect(q.length, 2);
    m.terminer(q, [true, false]);
    expect(m.joueAujourdhui, true);
    expect(m.dernieresBonnes, 1);
    expect(m.dernierTotal, 2);
    jour = DateTime(2026, 12, 20, 23, 50);
    expect(m.joueAujourdhui, true);
    jour = DateTime(2026, 12, 21, 0, 10);
    expect(m.joueAujourdhui, false);
    // Gardé dans la sauvegarde.
    final n = MemoireMots()
      ..maintenant = (() => DateTime(2026, 12, 20, 12))
      ..depuisJson(m.versJson());
    expect(n.joueAujourdhui, true);
    expect(n.dernieresBonnes, 1);
  });

  test('le mot est caché dans sa propre définition', () {
    expect(definitionSansMot(mot('Exoplanète')), 'Définition de …, un mot savant.');
  });

  test('révision espacée : raté revient 2 parties plus tard ; su 3 fois = maîtrisé', () {
    final m = MemoireMots();
    final mots = [for (var i = 0; i < 4; i++) mot('mot$i')];
    etat.vocabulaire = mots;
    // Tous vus une fois et sus, pour que seul le mot raté soit « dû ».
    for (final x in mots) {
      m.suivi[x.mot.toLowerCase()] = SuiviMot(suite: 1, revient: 50, vu: 1, dernier: 0);
    }
    m.parties = 5;
    var q = m.nouvellePartie(mots, hasard: Random(5));
    final rate = q.single.mot;
    final r = m.terminer(q, [false]);
    expect(r.bonnes, 0);
    expect(m.suiviDe(rate).suite, 0);
    // Pas le lendemain…
    q = m.nouvellePartie(mots, hasard: Random(6));
    expect(q.single.mot == rate, false);
    m.terminer(q, [true]);
    // … mais le surlendemain, en priorité.
    q = m.nouvellePartie(mots, hasard: Random(7));
    expect(q.single.mot, rate);
    // Su 3 fois de suite (sur 3 parties) : maîtrisé.
    final s = SuiviMot();
    m.suivi[rate.mot.toLowerCase()] = s;
    for (var k = 0; k < 3; k++) {
      m.terminer([QuestionMot(rate, true, mots.take(4).toList()..remove(rate)..add(rate))], [true]);
    }
    expect(m.suiviDe(rate).maitrise, true);
    expect(m.nombreMaitrises, 1);
    // Un mot maîtrisé passe après les autres.
    q = m.nouvellePartie(mots, hasard: Random(7));
    expect(q.map((x) => x.mot).contains(rate), false);
  });

  test('mauvaises réponses : les plus proches d’abord, aussi parmi les mots des autres fiches', () {
    MotAppris d(String m, String def, String f) => MotAppris(
        mot: m, definition: def, idAvancee: 'a', titreAvancee: 'F', famille: f, appris: DateTime(2026), statut: 'nouveau');
    final miens = [
      d('Enzyme', 'Protéine qui accélère une réaction chimique dans la cellule.', 'health'),
      for (var i = 0; i < 8; i++) d('Astre$i', 'Objet lointain numéro $i du ciel profond.', 'space'),
    ];
    final reserve = [
      d('Kinase', 'Protéine qui accroche un phosphate dans la cellule.', 'health'),
      d('Anticorps', 'Protéine qui reconnaît un intrus dans la cellule.', 'health'),
      d('Récepteur', 'Protéine qui capte un signal de la cellule.', 'health'),
      d('Enzymes', 'Pluriel : les deux mots seraient justes.', 'health'),
    ];
    var vues = 0;
    for (var k = 0; k < 40; k++) {
      for (final q in preparerPartie(miens, {}, 0, Random(k), reserve: reserve)) {
        if (q.mot.mot != 'Enzyme') continue;
        vues++;
        expect(q.choix.map((x) => x.mot).contains('Enzymes'), false);
        expect(q.choix.map((x) => x.mot), containsAll(['Enzyme', 'Kinase', 'Anticorps', 'Récepteur']));
      }
    }
    expect(vues, greaterThan(0));
  });

  test('mot à écrire : à tour de rôle, et toujours pour passer « maîtrisé »', () {
    final mots = [for (var i = 0; i < 50; i++) mot('mot$i')];
    expect(preparerPartie(mots, {}, 1, Random(3)).where((q) => q.aEcrire != null).length, 2);
    final suivi = {for (final m in mots) m.mot: SuiviMot(suite: 2, vu: 2, dernier: 0)};
    expect(preparerPartie(mots, suivi, 9, Random(3)).every((q) => q.aEcrire != null), true);
    // Autre langue : le mot traduit, ou un choix s'il n'est pas encore traduit.
    expect(preparerPartie(mots, suivi, 9, Random(3), langue: 'en').every((q) => q.aEcrire == null), true);
    expect(motAEcrire(mot('Atome').avecTraduction('en', 'Atom'), 'en'), 'Atom');
    expect(motAEcrire(mot('Microscope à effet tunnel'), 'fr'), isNull);
  });

  test('mot écrit : accents, majuscules et petites fautes acceptés', () {
    expect(motEcritJuste(' photosynthese', 'Photosynthèse'), true);
    expect(motEcritJuste('fotosynthese', 'Photosynthèse'), true);
    expect(motEcritJuste('arn-messager', 'ARN messager'), true);
    expect(motEcritJuste('neruone', 'Neurone'), true);
    expect(motEcritJuste('atone', 'Atome'), false);
    expect(motEcritJuste('proton', 'Neurone'), false);
    expect(motEcritJuste('', 'Atome'), false);
  });

  test('mots de la même famille cachés dans la définition', () {
    MotAppris d(String m, String def) => MotAppris(
        mot: m, definition: def, idAvancee: 'a', titreAvancee: 'F', famille: 'space', appris: DateTime(2026), statut: 'nouveau');
    expect(definitionSansMot(d('Exoplanète', 'Planète qui tourne autour d’une autre étoile.')), '… qui tourne autour d’une autre étoile.');
    expect(definitionSansMot(d('Supraconducteur', 'Matière supraconductrice à froid.')), 'Matière … à froid.');
    expect(definitionSansMot(d('Tectonique des plaques', 'Mouvement des plaques de la Terre.')), 'Mouvement des … de la Terre.');
    expect(definitionSansMot(d('Qubit', 'Unité d’information quantique.')), 'Unité d’information quantique.');
  });

  test('sauvegarde aller-retour', () {
    final m = MemoireMots()
      ..parties = 7
      ..meilleurScore = 5
      ..suivi['atome'] = SuiviMot(suite: 2, revient: 9, vu: 4);
    final n = MemoireMots()..depuisJson(m.versJson());
    expect(n.parties, 7);
    expect(n.meilleurScore, 5);
    expect(n.suivi['atome']!.revient, 9);
  });
}
