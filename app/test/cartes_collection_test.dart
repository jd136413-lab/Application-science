// Cartes à collectionner : tirage des raretés, arrivée des pochettes, doubles et achat à l'unité (21/12/2026).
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

  test('pochettes : une toutes les 6 h, 3 au maximum', () {
    final c = Collection()..pochettesEnAttente = 0;
    final t0 = DateTime(2026, 12, 21, 8);
    c.avancer(t0);
    expect(c.pochettesEnAttente, 0);
    c.avancer(t0.add(const Duration(hours: 5, minutes: 59)));
    expect(c.pochettesEnAttente, 0);
    c.avancer(t0.add(const Duration(hours: 6)));
    expect(c.pochettesEnAttente, 1);
    expect(c.avantProchaine(t0.add(const Duration(hours: 8))), const Duration(hours: 4));
    c.avancer(t0.add(const Duration(days: 2)));
    expect(c.pochettesEnAttente, pochettesMaxEnAttente);
    expect(c.avantProchaine(t0.add(const Duration(days: 2))), isNull);
    c.bonus();
    expect(c.pochettesEnAttente, pochettesMaxEnAttente);
    expect(c.pochettesAOuvrir, pochettesMaxEnAttente + 1);
    c.bonus(5); // série d'un an : rien n'est perdu
    expect(Collection.depuisTexte(c.versTexte()).pochettesAOuvrir, pochettesMaxEnAttente + 6);
  });

  test('ouverture : la plus rare en dernier, double changé en poussière, achat à l’unité', () {
    final c = Collection();
    final o = c.ranger([_c('Q1', 9), _c('Q2', 0), _c('Q3', 4), _c('Q2', 0), _c('Q4', 1)], DateTime(2026, 12, 21));
    expect(o.cartes.last.rarete, 9);
    expect(o.nouvelles.where((n) => n).length, 4);
    expect(c.total, 4);
    expect((o.poussiere, c.poussiere), (1, 1));
    expect(c.ranger([_c('Q1', 9)], DateTime(2026, 12, 22)).poussiere, 300);
    c.poussiere = 800;
    expect(c.acheterCarte(_c('Q1', 0), DateTime(2026, 12, 21)), isFalse); // déjà là
    expect(c.acheterCarte(_c('Q9', 5, 'ciel'), DateTime(2026, 12, 21)), isTrue);
    expect((c.poussiere, c.total), (0, 5));
    expect(c.acheterCarte(_c('Q10', 0), DateTime(2026, 12, 21)), isFalse);
  });

  test('les doubles gardés avant le 23/12/2026 deviennent de la poussière à la lecture', () {
    final c = Collection()..poussiere = 7;
    c.ranger([_c('Q1', 5)], DateTime(2026, 12, 21));
    final relue = Collection.depuisTexte(c.versTexte().replaceFirst('"t":', '"x":3,"t":'));
    expect((relue.total, relue.poussiere), (1, 7 + 2 * 20));
    expect(Collection.depuisTexte(relue.versTexte()).poussiere, 47); // une seule fois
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

  test('Supernova : une pochette sur 1 000, plus rare qu’une Légendaire, éléments qui manquent d’abord', () {
    expect(chanceRarete(rareteMega), closeTo(.0002, 1e-9));
    for (var r = 0; r < rareteMega; r++) {
      expect(chanceRarete(rareteMega), lessThan(chanceRarete(r)), reason: nomsRaretes[r]);
    }
    expect([for (var r = 0; r <= rareteMega; r++) chanceRarete(r)].reduce((a, b) => a + b), closeTo(1, 1e-9));
    final h = math.Random(3);
    final c = Collection();
    final oui = [for (var i = 0; i < 400000; i++) c.megaDansPochette(h.nextDouble())].where((x) => x).length;
    expect(oui, inInclusiveRange(330, 470)); // une pochette sur 400
    final poids = List.filled(118, 1);
    final vus = <int>{};
    for (var i = 0; i < 118; i++) {
      final z = c.choisirElement(h.nextDouble(), poids);
      expect(vus.add(z), isTrue, reason: 'jamais un élément déjà gagné tant qu’il en manque');
      c.ranger([CarteCollection({'q': 'el:$z', 'z': z, 'n': z}, albumElements, rareteMega)], DateTime(2026, 12, 21));
    }
    expect(c.elementsGagnes.length, 118);
    expect(nomsRaretes[rareteMega], 'Supernova');
    expect(c.peutAcheterCarte(rareteMega), isFalse);
  });
}
