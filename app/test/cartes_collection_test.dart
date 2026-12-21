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

  test('plus rares, recherche, nom dans la langue et sauvegarde', () {
    final c = Collection();
    c.ranger([_c('Q1', 9), _c('Q2', 0)], DateTime(2026, 12, 21));
    c.cartes['Q1']!.carte.d['fr'] = 'Éléphant d’Afrique';
    expect(c.plusRares().first.carte.id, 'Q1');
    expect(c.chercher('elephant', 'fr').single.carte.id, 'Q1');
    c.cartes['Q1']!.carte.retenirLangue('es', nom: 'elefante africano', description: 'especie de mamífero');
    final relue = Collection.depuisTexte(c.versTexte());
    expect(relue.total, 2);
    expect(relue.cartes['Q1']!.carte.rarete, 9);
    expect(relue.cartes['Q1']!.carte.nom('es'), 'Elefante africano');
    expect(relue.cartes['Q1']!.carte.description('es'), 'especie de mamífero');
    expect(relue.cartes['Q1']!.carte.nom('fr'), 'Éléphant d’Afrique');
    expect(Collection.depuisTexte('abîmé').total, 0);
  });

  test('Méga spéciale : 1 pochette sur 25 environ, garantie à la 40e, éléments qui manquent d’abord', () {
    final h = math.Random(3);
    final c = Collection();
    var oui = 0, maxSans = 0, sans = 0;
    for (var i = 0; i < 20000; i++) {
      if (c.megaDansPochette(h.nextDouble())) {
        oui++;
        sans = 0;
      } else {
        sans++;
        maxSans = math.max(maxSans, sans);
      }
    }
    expect(oui / 20000, inInclusiveRange(0.045, 0.07)); // 1/25 + la garantie
    expect(maxSans, lessThan(garantieMega));
    final poids = List.filled(118, 1);
    final vus = <int>{};
    for (var i = 0; i < 118; i++) {
      final z = c.choisirElement(h.nextDouble(), poids);
      expect(vus.add(z), isTrue, reason: 'jamais un élément déjà gagné tant qu’il en manque');
      c.ranger([CarteCollection({'q': 'el:$z', 'z': z, 'n': z}, albumElements, rareteMega)], DateTime(2026, 12, 21));
    }
    expect(c.elementsGagnes.length, 118);
    expect(nomsRaretes[rareteMega], 'Méga spéciale');
    expect(c.peutFabriquer(rareteMega), isFalse);
  });
}
