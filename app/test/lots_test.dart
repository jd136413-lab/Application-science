// Les lots de cartes par catégorie, payés en poussière (23/12/2026).
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/lots.dart';

void main() {
  test('plus le lot est gros, moins la carte est chère, et jamais moins que ce que rendraient ses doubles', () {
    expect([for (final l in lots) l.remise], [0, 10, 20, 25]);
    for (var i = 1; i < lots.length; i++) {
      expect(lots[i].prix / lots[i].cartes, lessThan(lots[i - 1].prix / lots[i - 1].cartes));
      expect(lots[i].garantie!, greaterThan(lots[i - 1].garantie ?? 0));
    }
    var rendu = 0.0;
    for (var r = 0; r < 10; r++) {
      rendu += cartesParRarete[r] / 1000000 * poussiereDoubleCarte[r];
    }
    for (final l in lots) {
      expect(l.prix, greaterThan(2 * (rendu * l.cartes + (l.garantie == null ? 0 : poussiereDoubleCarte[l.garantie!]))));
    }
  });

  test('le lot a le bon nombre de cartes, la rareté promise, et la courbe des pochettes', () {
    final h = math.Random(7);
    for (final l in lots) {
      final compte = List.filled(11, 0);
      for (var k = 0; k < 2000; k++) {
        final r = raretesLot(l, h);
        expect(r.length, l.cartes);
        expect(r.last, greaterThanOrEqualTo(l.garantie ?? 0));
        for (final x in r) {
          compte[x]++;
        }
      }
      expect(compte[rareteMega], 0); // pas d'élément dans les lots
      expect(compte[0] / (2000 * l.cartes), closeTo(.75, .03));
    }
  });

  test('acheter retire la poussière et range les cartes ; sans assez de poussière, rien ne change', () {
    final c = Collection()..poussiere = 540;
    final attente = c.pochettesAOuvrir;
    final tirees = [for (var i = 0; i < 25; i++) CarteCollection({'q': 'c$i', 'n': i}, 'ciel', i == 3 ? 4 : 0)];
    final o = c.acheterLot(lots[1], tirees, DateTime(2026, 12, 23));
    expect(o!.cartes.last.rarete, 4);
    expect(o.nouvelles.every((n) => n), isTrue);
    expect((c.poussiere, c.total, c.pochettesAOuvrir, c.pochettesOuvertes), (90, 25, attente, 0));
    expect(c.acheterLot(lots[0], tirees, DateTime(2026, 12, 23)), isNull);
    expect((c.poussiere, c.total), (90, 25));
  });
}
