// Tests de la partie « habitude » de la fidélisation (19/12/2026, tableau v3 « pochettes et défis » le 20/12) :
// série et jokers, tableau périodique (raretés, pochettes, défis, fabrication, migration, simulation de durée).

import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/elements.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/raretes.dart';
import 'package:novum/fidelite/serie.dart';
import 'package:novum/fidelite/tableau_periodique.dart';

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

  group('Tableau périodique (version 3 : pochettes et défis)', () {
    const j = '2026-12-21'; // un lundi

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
      expect(chancesRaretes.fold(0, (a, b) => a + b), 100);
      for (var i = 1; i < prixFabrication.length; i++) {
        expect(prixFabrication[i], greaterThan(prixFabrication[i - 1]));
        expect(poussiereDouble[i], greaterThan(poussiereDouble[i - 1]));
      }
    });

    test('fiches éducatives : chaque élément a une année de découverte et une quantité', () {
      for (final e in elements) {
        expect(anneeDecouverte(e.z), isNotNull, reason: e.symbole);
        expect(texteQuantite(e), isNotEmpty, reason: e.symbole);
      }
      expect(anneeDecouverte(79), 0); // l'or : Antiquité
      expect(anneeDecouverte(43), 1937); // le technétium
    });

    test('pochette de la semaine : une par semaine, elle attend sans s’accumuler', () {
      final t = Tableau()..hasard = Random(1);
      expect(t.semaine(j).pochettes.length, 1);
      expect(t.semaine('2026-12-23').pochettes, isEmpty); // même semaine
      t.semaine('2026-12-28');
      t.semaine('2027-01-04');
      expect(t.aOuvrir.where((p) => p.deLaSemaine).length, 1); // jamais plus d'une en attente
      expect(t.ouvrir('2027-01-04').length, cartesParPochette);
      expect(t.pochetteSemaineEnAttente, false);
      expect(t.semaine('2027-01-06').pochettes, isEmpty);
      expect(t.semaine('2027-01-11').pochettes.length, 1);
    });

    test('bienvenue : une pochette, et les fiches déjà lues comptent pour les grands défis', () {
      final t = Tableau()..hasard = Random(2);
      final g = t.amorcer(60, j);
      expect(g.pochettes.first.origine, 'bienvenue');
      // Lecteur : 10 et 50 fiches → 2 paliers tout de suite.
      expect(t.paliers['lecteur'], 2);
      expect(g.pochettes.length, 3);
      expect(t.amorcer(60, j).vide, true);
    });

    test('défis de la semaine : 3 défis, +10 poussières chacun, une pochette en bonus quand les 3 sont faits', () {
      final t = Tableau()..hasard = Random(3);
      t.semaine(j);
      expect(t.defisDeLaSemaine.length, 3);
      expect(t.defisDeLaSemaine.toSet().length, 3);
      expect(modeleSemaineDe[t.defisDeLaSemaine.first]!.famille, 'lecture');
      // Les mêmes défis si on recalcule la même semaine.
      final u = Tableau()..semaine(j);
      expect(u.defisDeLaSemaine, t.defisDeLaSemaine);
      // On fait tout ce qu'il faut pendant la semaine.
      var defis = 0, bonus = 0, pous = 0;
      for (var d = 0; d < 7; d++) {
        final k = '2026-12-${21 + d}';
        void ajoute(Gain g) {
          defis += g.defisSemaine.length;
          bonus += g.pochettes.where((p) => p.origine == 'defis_semaine').length;
          pous += g.poussiere;
        }

        for (var i = 0; i < 3; i++) {
          ajoute(t.lecture('f$d-$i', k, etoiles: 5));
        }
        ajoute(t.jeuChiffre(90, k));
        ajoute(t.quiz(true, k));
        ajoute(t.vocabulaire(0, k));
        if (d == 0) ajoute(t.partage(k));
      }
      expect(defis, 3);
      expect(bonus, 1);
      expect(pous, 3 * poussiereDefiSemaine);
      // La semaine suivante : de nouveaux défis, pas les mêmes.
      t.semaine('2026-12-28');
      expect(t.defisSemaineFaits, isEmpty);
      expect(t.defisDeLaSemaine.toSet().intersection(u.defisDeLaSemaine.toSet()), isEmpty);
    });

    test('grands défis : 14 défis, 80 paliers, chacun donne une pochette', () {
      expect(grandsDefis.length, 14);
      expect(grandsDefis.fold(0, (a, d) => a + d.paliers.length), 80);
      for (final d in grandsDefis) {
        expect(d.paliers.length, d.recompenses.length, reason: d.id);
        for (var i = 1; i < d.paliers.length; i++) {
          expect(d.paliers[i], greaterThan(d.paliers[i - 1]), reason: d.id);
        }
      }
      final t = Tableau()..hasard = Random(4);
      final g = t.jeuChiffre(99, j);
      expect(g.paliers, ['pile:1']);
      expect(g.pochettes.single.type, TypePochette.rare);
      expect(t.jeuChiffre(99, j).vide, true); // une seule partie comptée par jour
    });

    test('pochettes : 3 cartes différentes, la plus rare en dernier ; rare et Laboratoire tiennent parole', () {
      final t = Tableau()..hasard = Random(5);
      for (var i = 0; i < 200; i++) {
        final p = Pochette(TypePochette.normale, 'test', j);
        t.aOuvrir.add(p);
        final cartes = t.ouvrir(j, p);
        expect(cartes.length, 3);
        expect({for (final c in cartes) c.element.symbole}.length, 3);
        for (var k = 1; k < 3; k++) {
          expect(cartes[k].rarete.index, greaterThanOrEqualTo(cartes[k - 1].rarete.index));
        }
        expect(cartes.any((c) => c.rarete == Rarete.artificiel), false);
      }
      for (var i = 0; i < 30; i++) {
        final p = Pochette(TypePochette.rare, 'test', j);
        t.aOuvrir.add(p);
        expect(t.ouvrir(j, p).last.rarete.index, greaterThanOrEqualTo(Rarete.tresRare.index));
      }
      final avant = t.gagnesDe(Rarete.artificiel);
      final labo = Pochette(TypePochette.labo, 'test', j);
      t.aOuvrir.add(labo);
      final cartes = t.ouvrir(j, labo);
      expect(cartes.last.rarete, Rarete.artificiel);
      expect(cartes.last.nouveau, true);
      expect(t.gagnesDe(Rarete.artificiel), avant + 1);
    });

    test('doubles → poussière ; fabriquer un élément manquant', () {
      final t = Tableau()..hasard = Random(6);
      t.gagnes['H'] = j;
      t.aOuvrir.add(const Pochette(TypePochette.normale, 'test', j));
      var pous = 0;
      for (final c in t.ouvrir(j)) {
        if (!c.nouveau) pous += c.poussiere;
      }
      expect(t.poussiere, pous);
      final he = parSymbole['He']!; // fugace
      t.poussiere = prixDe(he) - 1;
      expect(t.fabricable(he), false);
      expect(t.fabriquer(he, j), isNull);
      t.poussiere = prixDe(he);
      expect(t.fabriquer(he, j), isNotNull);
      expect(t.gagne('He'), true);
      expect(t.poussiere, 0);
      expect(t.fabricable(he), false); // déjà gagné
    });

    test('sauvegarde aller-retour', () {
      final t = Tableau()..hasard = Random(7);
      t.amorcer(12, j);
      t.semaine(j);
      t.jeuChiffre(85, j);
      t.quiz(true, j);
      t.ouvrir(j);
      final u = Tableau()..depuisJson(t.versJson());
      expect(u.gagnes, t.gagnes);
      expect(u.exemplaires, t.exemplaires);
      expect(u.poussiere, t.poussiere);
      expect(u.aOuvrir.length, t.aOuvrir.length);
      expect(u.paliers, t.paliers);
      expect(u.compteurs, t.compteurs);
      expect(u.defisDeLaSemaine, t.defisDeLaSemaine);
      expect(u.compteursSemaine, t.compteursSemaine);
      expect(u.amorce, true);
      expect(u.quiz(true, j).vide, true); // déjà compté ce jour-là
      expect(u.semaine(j).pochettes, isEmpty);
    });

    test('migration de la version 1 (1.0.83) : tout ce qui était gagné est gardé', () {
      final v1 = {
        'r': {'H': 9, 'He': 1, 'Li': 1, 'Be': 1, 'Au': 1, 'Tc': 1, 'B': 0},
        'd': {'H': '2026-12-19', 'He': '2026-12-19', 'Li': '2026-12-19', 'Be': '2026-12-19', 'Au': '2026-12-19', 'Tc': '2026-12-19'},
        'e': 12,
        'j': 3,
        'fc': ['x1', 'x2', 'x3'],
        'a': true,
      };
      final t = Tableau()..depuisJson(Map<String, dynamic>.from(v1));
      for (final s in ['H', 'He', 'Li', 'Be', 'Au', 'Tc']) {
        expect(t.gagne(s), true, reason: s);
      }
      expect(t.gagnes['Au'], '2026-12-19');
      expect(t.lecture('x2', j).vide, true); // fiche déjà comptée
      expect(t.amorce, false);
      expect(t.amorcer(0, j).pochettes.first.origine, 'bienvenue');
    });

    test('migration de la version 2 (1.0.84) : éléments gardés, atomes → poussière, paliers déjà mérités', () {
      final v2 = {
        'v': 2,
        'g': {'H': '2026-12-20', 'He': '2026-12-20', 'Li': '2026-12-20', 'Au': '2026-12-20'},
        'at': 245,
        'c': {'fiches': 55, 'jcJoues': 6, 'piles': 1, 'jc90': 2, 'quizJustes': 4, 'joursActifs': 8, 'serie': 8},
        'fc': ['a', 'b'],
      };
      final t = Tableau()..depuisJson(Map<String, dynamic>.from(v2));
      for (final s in ['H', 'He', 'Li', 'Au']) {
        expect(t.gagne(s), true, reason: s);
      }
      expect(t.poussiere, 24);
      final g = t.amorcer(0, j);
      // Bienvenue + lecteur ×2 (10, 50) + découvertes? non + fidèle (7) + série (7) + chiffre (5) + pile (1).
      expect(g.paliers.toSet(), containsAll(['lecteur:1', 'lecteur:2', 'fidele:1', 'serie:1', 'chiffre:1', 'pile:1']));
      expect(g.pochettes.length, 1 + g.paliers.length);
      final u = Tableau()..depuisJson(t.versJson());
      expect(u.gagnes, t.gagnes);
      expect(u.paliers, t.paliers);
    });

    // Simulation : combien de temps pour tout compléter, avec les vraies règles ?
    int simuler({required bool Function(int jour) actif, required int graine, Map<String, int>? jalons}) {
      final hasard = Random(graine);
      final t = Tableau()..hasard = Random(graine + 1);
      var jour = DateTime(2027, 1, 4); // un lundi
      var n = 0, fiche = 0, actifs = 0, serie = 0, record = 0, semaines = 0, joursSemaine = 0;
      int points() {
        final x = hasard.nextDouble();
        if (x < 0.02) return 99 + hasard.nextInt(2);
        if (x < 0.25) return 80 + hasard.nextInt(19);
        return 15 + hasard.nextInt(65);
      }

      t.amorcer(0, cleJour(jour));
      while (!t.complet && n < 20 * 365) {
        final k = cleJour(jour);
        if (jour.weekday == DateTime.monday) {
          if (joursSemaine == 7) semaines++;
          joursSemaine = 0;
        }
        t.semaine(k);
        if (actif(n)) {
          actifs++;
          joursSemaine++;
          serie++;
          if (serie > record) record = serie;
          for (var i = 0; i < 2 + hasard.nextInt(3); i++) {
            t.lecture('f${fiche++}', k, etoiles: 2 + hasard.nextInt(4));
          }
          t.jeuChiffre(points(), k);
          t.quiz(hasard.nextDouble() < 0.65, k);
          t.vocabulaire(actifs ~/ 4, k);
          if (hasard.nextDouble() < 0.03) t.partage(k);
          t.jours(actifs, record, semaines, k);
          while (t.aOuvrir.isNotEmpty) {
            t.ouvrir(k);
          }
          // Fabrique le moins cher qui manque, dès que possible.
          for (var e = t.prochainAFabriquer; e != null && t.fabricable(e); e = t.prochainAFabriquer) {
            t.fabriquer(e, k);
            while (t.aOuvrir.isNotEmpty) {
              t.ouvrir(k);
            }
          }
        } else {
          serie = 0;
        }
        n++;
        if (jalons != null) {
          for (final x in [30, 59, 89, 110]) {
            if (t.nombreGagnes >= x) jalons.putIfAbsent('$x', () => n);
          }
        }
        jour = DateTime(jour.year, jour.month, jour.day + 1);
      }
      return n;
    }

    test('simulation : tous les jours ≈ 2 à 4 ans, 3 jours sur 7 bien plus', () {
      final jr = <String, int>{};
      final regulier = simuler(actif: (_) => true, graine: 7, jalons: jr);
      final jo = <String, int>{};
      final occasionnel = simuler(actif: (n) => n % 7 < 3, graine: 7, jalons: jo);
      // ignore: avoid_print
      print('Tous les jours : $regulier jours ($jr)');
      // ignore: avoid_print
      print('3 jours sur 7 : $occasionnel jours ($jo)');
      expect(regulier, inInclusiveRange(730, 1460));
      expect(jr['30']!, lessThanOrEqualTo(30)); // progrès visible tout de suite
      expect(occasionnel, greaterThan(regulier * 3 ~/ 2));
    });
  });
}
