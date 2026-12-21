// Cartes à collectionner : tirage des raretés, arrivée des pochettes, doubles et fabrication (21/12/2026).
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';

CarteCollection _c(String id, int r, [String a = 'vivant']) => CarteCollection({'q': id, 'fr': 'carte $id', 'n': 1}, a, r);

void main() {
  test('la courbe des 10 raretés fait 1 000 000', () {
    expect(cartesParRarete.fold(0, (s, v) => s + v), 1000000);
  });

  test('tirage : la part de chaque rareté suit la courbe', () {
    final h = math.Random(7);
    final n = List.filled(10, 0);
    const essais = 2000000;
    for (var i = 0; i < essais; i++) {
      n[rareteTiree(h.nextDouble())]++;
    }
    for (var k = 0; k < 10; k++) {
      final attendu = cartesParRarete[k] / 1e6 * essais;
      expect((n[k] - attendu).abs(), lessThan(attendu * 0.12 + 30), reason: nomsRaretes[k]);
    }
  });

  test('pochettes : une toutes les 3 h, 4 au maximum', () {
    final c = Collection()..pochettesEnAttente = 0;
    final t0 = DateTime(2026, 12, 21, 8);
    c.avancer(t0);
    expect(c.pochettesEnAttente, 0);
    c.avancer(t0.add(const Duration(hours: 2, minutes: 59)));
    expect(c.pochettesEnAttente, 0);
    c.avancer(t0.add(const Duration(hours: 3)));
    expect(c.pochettesEnAttente, 1);
    expect(c.avantProchaine(t0.add(const Duration(hours: 4))), const Duration(hours: 2));
    c.avancer(t0.add(const Duration(days: 2)));
    expect(c.pochettesEnAttente, pochettesMaxEnAttente);
    expect(c.avantProchaine(t0.add(const Duration(days: 2))), isNull);
    c.bonus();
    expect(c.pochettesEnAttente, pochettesMaxEnAttente + 1);
  });

  test('ouverture : la plus rare en dernier, doubles comptés, recyclage et fabrication', () {
    final c = Collection();
    final o = c.ranger([_c('Q1', 9), _c('Q2', 0), _c('Q3', 4), _c('Q2', 0), _c('Q4', 1)], DateTime(2026, 12, 21));
    expect(o.cartes.last.rarete, 9);
    expect(o.nouvelles.where((n) => n).length, 4);
    expect(c.total, 4);
    expect(c.doubles(), (1, 1));
    expect(c.recyclerDoubles(), 1);
    expect(c.poussiere, 1);
    c.poussiere = 600;
    expect(c.fabriquer(_c('Q9', 5, 'ciel'), DateTime(2026, 12, 21)), isTrue);
    expect(c.poussiere, 0);
    expect(c.fabriquer(_c('Q10', 0), DateTime(2026, 12, 21)), isFalse);
  });

  test('vitrine, recherche et sauvegarde', () {
    final c = Collection();
    c.ranger([_c('Q1', 9), _c('Q2', 0)], DateTime(2026, 12, 21));
    c.cartes['Q1']!.carte.d['fr'] = 'Éléphant d’Afrique';
    c.basculerVitrine('Q1');
    c.basculerVitrine('inconnue');
    expect(c.vitrine, ['Q1']);
    expect(c.chercher('elephant', 'fr').single.carte.id, 'Q1');
    final relue = Collection.depuisTexte(c.versTexte());
    expect(relue.total, 2);
    expect(relue.vitrine, ['Q1']);
    expect(relue.cartes['Q1']!.carte.rarete, 9);
    expect(Collection.depuisTexte('abîmé').total, 0);
  });
}
