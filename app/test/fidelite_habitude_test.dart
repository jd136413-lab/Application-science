// Tests de la partie « habitude » de la fidélisation (19/12/2026) : série et jokers, données des 118 éléments
// (le système de pochettes et défis du tableau a été retiré le 21/12 : les éléments sont des cartes Supernova,
// testées dans cartes_collection_test.dart).

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/elements.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/production.dart';
import 'package:novum/fidelite/raretes.dart';
import 'package:novum/fidelite/serie.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';

Set<String> jours(DateTime fin, List<int> ilYA) => {for (final n in ilYA) cleJour(DateTime(fin.year, fin.month, fin.day - n))};

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final auj = DateTime(2026, 12, 19, 15);

  group('Série', () {
    test('vide : 0', () {
      final s = calculerSerie({}, auj);
      expect(s.serie, 0);
      expect(s.jokers, 0);
    });

    test('aujourd’hui pas encore actif ne casse pas la série', () {
      final s = calculerSerie(jours(auj, [1, 2, 3]), auj);
      expect(s.serie, 3);
      expect(s.aujourdhuiActif, false);
    });

    test('aujourd’hui actif compte', () {
      final s = calculerSerie(jours(auj, [0, 1, 2]), auj);
      expect(s.serie, 3);
      expect(s.aujourdhuiActif, true);
      expect(s.palierDuJour, 3);
    });

    test('un jour manqué sans joker remet à zéro, le record reste', () {
      final s = calculerSerie(jours(auj, [0, 1, 3, 4, 5, 6]), auj);
      expect(s.serie, 2);
      expect(s.record, 4);
    });

    test('une semaine complète donne un joker qui sauve un jour manqué', () {
      // 7 jours actifs (il y a 10 à 4 jours), manqué il y a 3 jours, puis actif.
      final s = calculerSerie(jours(auj, [10, 9, 8, 7, 6, 5, 4, 2, 1, 0]), auj);
      expect(s.serie, 10);
      expect(s.joursJoker, {cleJour(DateTime(2026, 12, 16))});
      expect(s.jokers, 0);
    });

    test('jokers : 2 au plus', () {
      final s = calculerSerie(jours(auj, List.generate(30, (i) => i)), auj);
      expect(s.serie, 30);
      expect(s.jokers, jokersMax);
    });

    test('deux jours manqués avec deux jokers : la série tient', () {
      final actifs = jours(auj, [for (var i = 3; i < 20; i++) i, 0]);
      final s = calculerSerie(actifs, auj);
      expect(s.joursJoker.length, 2);
      expect(s.serie, 18);
    });

    test('changement de mois et d’année', () {
      final d = DateTime(2027, 1, 1, 9);
      final s = calculerSerie(jours(d, [0, 1, 2, 3]), d);
      expect(s.serie, 4);
    });

    test('changement d’heure (fin mars) sans trou', () {
      final d = DateTime(2027, 3, 29, 9);
      final s = calculerSerie(jours(d, [0, 1, 2, 3]), d);
      expect(s.serie, 4);
    });

    test('record gardé même si l’historique est tronqué', () {
      final s = calculerSerie(jours(auj, [0]), auj, recordGarde: 40);
      expect(s.record, 40);
    });
  });

  group('Les 118 éléments (données des cartes Supernova)', () {
    test('disposition : 118 places différentes, dans la grille', () {
      final places = {for (final e in elements) e.place};
      expect(elements.length, 118);
      expect(places.length, 118);
      expect(placeDe(1), (0, 0));
      expect(placeDe(2), (0, 17));
      expect(placeDe(57), (7, 3));
      expect(placeDe(71), (7, 17));
      expect(placeDe(72), (5, 3));
      expect(placeDe(103), (8, 17));
      expect(placeDe(118), (6, 17));
      for (var i = 0; i < elements.length; i++) {
        expect(elements[i].z, i + 1);
      }
    });

    test('raretés : 21 communs, 16 peu communs, 22 rares, 24 très rares, 11 fugaces, 24 artificiels', () {
      final n = {for (final r in Rarete.values) r: elements.where((e) => rareteDe(e.z) == r).length};
      expect(n, {
        Rarete.commun: 21,
        Rarete.peuCommun: 16,
        Rarete.rare: 22,
        Rarete.tresRare: 24,
        Rarete.fugace: 11,
        Rarete.artificiel: 24,
      });
      expect(rareteDe(8), Rarete.commun); // oxygène
      expect(rareteDe(79), Rarete.tresRare); // or
      expect(rareteDe(43), Rarete.fugace); // technétium
      expect(rareteDe(95), Rarete.artificiel); // américium
    });

    test('fiches éducatives : chaque élément a une année de découverte et une quantité', () {
      for (final e in elements) {
        expect(anneeDecouverte(e.z), isNotNull, reason: e.symbole);
        expect(texteQuantite(e), isNotEmpty, reason: e.symbole);
      }
      expect(anneeDecouverte(79), 0); // l'or : Antiquité
      expect(anneeDecouverte(43), 1937); // le technétium
    });

    test('production mondiale : chaque élément a un texte, cube de l’or ≈ 5,6 m', () {
      for (final e in elements) {
        final t = texteProduction(e);
        expect(t.valeur, isNotEmpty, reason: e.symbole);
        expect(t.phrase, isNotEmpty, reason: e.symbole);
      }
      for (final s in productions.keys) {
        expect(elements.any((e) => e.symbole == s), isTrue, reason: s);
      }
      expect(texteCote(productions['Au']!), anyOf('5,6 m', '5.6 m'));
      expect(texteTonnes(3300), contains('3'));
      expect(texteTonnes(1.5e9), anyOf(contains('milliard'), contains('billion')));
      expect(texteProduction(elements.firstWhere((e) => e.symbole == 'Nd')).cube, isFalse);
      expect(texteProduction(elements.firstWhere((e) => e.symbole == 'Og')).valeur, anyOf('Quelques atomes', 'A few atoms'));
    });
  });

  test('pochettes bonus par jour selon la série : 1 dès 3 jours, 5 dès 365', () {
    expect([for (final n in [0, 2, 3, 6, 7, 29, 30, 99, 100, 364, 365, 800]) pochettesPourSerie(n)], [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5]);
  });

  test('pochettes de série : données une seule fois par jour actif', () async {
    SharedPreferences.setMockInitialValues({});
    final e = EtatCartes();
    await e.charger();
    expect(await e.bonusSerie(const EtatSerie(serie: 8)), 0); // aujourd'hui ne compte pas encore
    expect(await e.bonusSerie(const EtatSerie(serie: 8, aujourdhuiActif: true)), 2);
    expect(await e.bonusSerie(const EtatSerie(serie: 8, aujourdhuiActif: true)), 0);
    expect(e.col.pochettesBonus, 2);
    e.dispose();
  });
}
