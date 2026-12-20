// Tests du jeu de vocabulaire « Mots en vrac » (20/12/2026) : préparation d'une partie, révision
// espacée (un mot raté revient tout de suite, su 3 fois = maîtrisé), mot caché dans sa définition.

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

  test('une partie : 5 questions, 4 choix dont le bon, mots différents, sens alternés', () {
    final mots = [for (var i = 0; i < 12; i++) mot('mot$i', famille: i.isEven ? 'space' : 'health')];
    final q = preparerPartie(mots, {}, 0, Random(3));
    expect(q.length, questionsParPartie);
    expect(q.map((x) => x.mot.mot).toSet().length, questionsParPartie);
    for (final x in q) {
      expect(x.choix.length, 4);
      expect(x.choix.toSet().length, 4);
      expect(x.bonne, greaterThanOrEqualTo(0));
    }
    expect(q[0].depuisDefinition, true);
    expect(q[1].depuisDefinition, false);
  });

  test('avec 4 mots seulement : 4 questions', () {
    final q = preparerPartie([mot('aa1'), mot('bb2'), mot('cc3'), mot('dd4')], {}, 0, Random(2));
    expect(q.length, 4);
  });

  test('le mot est caché dans sa propre définition', () {
    expect(definitionSansMot(mot('Exoplanète')), 'Définition de …, un mot savant.');
  });

  test('révision espacée : raté revient tout de suite ; su 3 fois = maîtrisé', () {
    final m = MemoireMots();
    final mots = [for (var i = 0; i < 10; i++) mot('mot$i')];
    etat.vocabulaire = mots;
    var q = m.nouvellePartie(mots, hasard: Random(5));
    final rate = q.first.mot;
    final r = m.terminer(q, [false, true, true, true, true]);
    expect(r.bonnes, 4);
    expect(r.meilleureSuite, 4);
    expect(m.suiviDe(rate).suite, 0);
    // La partie suivante reprend le mot raté en priorité.
    q = m.nouvellePartie(mots, hasard: Random(6));
    expect(q.map((x) => x.mot).contains(rate), true);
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
