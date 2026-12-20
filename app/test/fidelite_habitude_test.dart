// Tests de la partie « habitude » de la fidélisation (19/12/2026, tableau v2 le 20/12) :
// série et jokers, tableau périodique (atomes, exploits, migration, simulation de durée).

import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/elements.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/serie.dart';
import 'package:novum/fidelite/tableau_periodique.dart';

Set<String> jours(DateTime fin, List<int> ilYA) => {for (final n in ilYA) cleJour(DateTime(fin.year, fin.month, fin.day - n))};

void main() {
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

  group('Tableau périodique (version 2 : atomes et exploits)', () {
    const j = '2026-12-20';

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

    test('17 légendaires, 101 éléments avec un prix croissant', () {
      expect(exploits.length, 17);
      expect(exploits.map((x) => x.symbole).toSet().length, 17);
      final normaux = elements.where((e) => !estLegendaire(e.symbole)).toList();
      expect(normaux.length, 101);
      expect(prix(parSymbole['H']!), 10);
      for (var i = 1; i < normaux.length; i++) {
        expect(prix(normaux[i]), greaterThanOrEqualTo(prix(normaux[i - 1])));
      }
      expect(prix(parSymbole['Au']!), 0);
      // ignore: avoid_print
      print('Prix : He ${prix(parSymbole['He']!)}, Fe ${prix(parSymbole['Fe']!)}, Pb ${prix(parSymbole['Pb']!)}, '
          'Ts ${prix(parSymbole['Ts']!)} ; total $prixTotal atomes');
    });

    test('atomes des jeux', () {
      expect(atomesChiffre(0), 0);
      expect(atomesChiffre(57), 11);
      expect(atomesChiffre(98), 20);
      expect(atomesChiffre(99), 120); // Pile dans le mille
      expect(atomesQuiz(true), 20);
      expect(atomesQuiz(false), 5);
    });

    test('la première fiche donne l’hydrogène ; jamais deux fois la même fiche', () {
      final t = Tableau();
      final g = t.lecture('a', j);
      expect(g.atomes, 10);
      expect(g.elements, ['H']);
      expect(t.lecture('a', j).vide, true);
      expect(t.prochain!.symbole, 'He');
      expect(t.resteAtomes(parSymbole['He']!), prix(parSymbole['He']!));
    });

    test('les éléments arrivent dans l’ordre, en sautant les légendaires', () {
      final t = Tableau()..amorcer(150, j);
      expect(t.gagne('H') && t.gagne('He') && t.gagne('F'), true);
      expect(t.gagne('Ne'), false); // légendaire : par un exploit
      expect(t.prochain!.z, greaterThan(10));
      expect(t.atomes, lessThan(prix(t.prochain!)));
    });

    test('exploits du Juste Chiffre : argent à 90, or au Pile dans le mille, osmium 3 jours à 80', () {
      final t = Tableau();
      expect(t.jeuChiffre(91, '2026-12-20').elements, contains('Ag'));
      expect(t.jeuChiffre(99, '2026-12-20').vide, true); // une partie par jour
      expect(t.jeuChiffre(99, '2026-12-21').elements, contains('Au'));
      expect(t.gagne('Os'), false);
      expect(t.jeuChiffre(80, '2026-12-22').elements, contains('Os'));
      expect(t.c(Compteur.jcJoues), 3);
    });

    test('suite de 80 coupée par un jour manqué', () {
      final t = Tableau();
      t.jeuChiffre(85, '2026-12-20');
      t.jeuChiffre(85, '2026-12-21');
      t.jeuChiffre(85, '2026-12-23');
      expect(t.gagne('Os'), false);
      expect(t.c(Compteur.jc80Suite), 2);
    });

    test('quiz : 7 bonnes réponses de suite → rhodium ; les deux jeux réussis → néon', () {
      final t = Tableau();
      for (var i = 0; i < 6; i++) {
        t.quiz(true, '2026-12-${10 + i}');
      }
      t.quiz(false, '2026-12-16');
      expect(t.progresExploit(exploitDe['Rh']!), (0, 7));
      for (var i = 0; i < 7; i++) {
        t.quiz(true, '2026-12-${17 + i}');
      }
      expect(t.gagne('Rh'), true);
      expect(t.gagne('Ne'), false);
      t.jeuChiffre(82, '2026-12-23');
      expect(t.gagne('Ne'), true);
    });

    test('moyenne du mois : 20 parties au moins', () {
      final t = Tableau();
      for (var d = 1; d <= 19; d++) {
        t.jeuChiffre(80, '2027-01-${d.toString().padLeft(2, '0')}');
      }
      expect(t.gagne('Ir'), false);
      t.jeuChiffre(80, '2027-01-20');
      expect(t.gagne('Ir'), true);
    });

    test('vocabulaire : 2 atomes par bonne réponse, 3 parties comptées par jour, argon et krypton', () {
      final t = Tableau();
      expect(t.vocabulaire(3, 5, 0, j).atomes, 6);
      expect(t.gagne('Ar'), false);
      expect(t.vocabulaire(5, 5, 2, j).elements, contains('Ar')); // sans-faute
      expect(t.vocabulaire(4, 5, 2, j).atomes, 8);
      expect(t.vocabulaire(5, 5, 2, j).atomes, 0); // 4e partie du jour : pour le plaisir
      expect(t.vocabulaire(2, 5, 30, '2026-12-21').elements, contains('Kr'));
    });

    test('fidélité : radon à 30 jours d’affilée, xénon à 365 jours actifs', () {
      final t = Tableau();
      expect(t.jours(29, 29, j).elements, isEmpty);
      expect(t.jours(30, 30, j).elements, ['Rn']);
      expect(t.jours(365, 30, j).elements, ['Xe']);
    });

    test('sauvegarde aller-retour', () {
      final t = Tableau()..amorcer(40, j);
      t.jeuChiffre(85, '2026-12-20');
      t.quiz(true, '2026-12-20');
      final u = Tableau()..depuisJson(t.versJson());
      expect(u.gagnes, t.gagnes);
      expect(u.atomes, t.atomes);
      expect(u.atomesTotal, t.atomesTotal);
      expect(u.compteurs, t.compteurs);
      expect(u.quiz(true, '2026-12-20').vide, true); // déjà compté ce jour-là
      expect(u.jeuChiffre(85, '2026-12-21').atomes, 17);
      expect(u.c(Compteur.jc80Suite), 2);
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
      // H avait 8 rencontres en plus (80 atomes) + 12 éclats (60 atomes) : de quoi gagner B, C, N…
      expect(t.gagne('B'), true);
      expect(t.lecture('x2', j).vide, true); // fiche déjà comptée
      final u = Tableau()..depuisJson(t.versJson());
      expect(u.gagnes, t.gagnes);
    });

    // Simulation : combien de temps pour tout compléter ?
    int simuler({required bool Function(int jour) actif, required int graine, Map<String, int>? jalons}) {
      final hasard = Random(graine);
      final t = Tableau();
      var jour = DateTime(2027, 1, 1);
      var n = 0, fiche = 0, actifs = 0, serie = 0, record = 0;
      // Scores « moyens » : moyenne ~58 points, ~3 % de « Pile dans le mille », 65 % de bonnes réponses au quiz.
      int points() {
        final x = hasard.nextDouble();
        if (x < 0.03) return 99 + hasard.nextInt(2);
        if (x < 0.12) return 90 + hasard.nextInt(9);
        if (x < 0.25) return 80 + hasard.nextInt(10);
        return 15 + hasard.nextInt(65);
      }

      while (!t.complet && n < 8000) {
        final k = cleJour(jour);
        if (actif(n)) {
          actifs++;
          serie++;
          if (serie > record) record = serie;
          for (var i = 0; i < 3; i++) {
            t.lecture('f${fiche++}', k);
          }
          t.jeuChiffre(points(), k);
          t.quiz(hasard.nextDouble() < 0.65, k);
          // Une partie de vocabulaire (5 mots, 75 % de bonnes réponses) ; environ un mot maîtrisé de plus tous les 2 jours.
          var bonnes = 0;
          for (var i = 0; i < 5; i++) {
            if (hasard.nextDouble() < 0.75) bonnes++;
          }
          t.vocabulaire(bonnes, 5, actifs ~/ 2, k);
          t.jours(actifs, record, k);
        } else {
          serie = 0;
        }
        n++;
        if (jalons != null) {
          for (final x in [5, 10, 20, 30, 59, 89, 110]) {
            if (t.nombreGagnes >= x) jalons.putIfAbsent('$x éléments', () => n);
          }
          if (t.prochain == null) jalons.putIfAbsent('101 normaux', () => n);
          for (final x in exploits) {
            if (t.gagne(x.symbole)) jalons.putIfAbsent(x.symbole, () => n);
          }
        }
        jour = DateTime(jour.year, jour.month, jour.day + 1);
      }
      return n;
    }

    test('simulation : très régulier ≈ 4 à 5 ans, occasionnel bien plus', () {
      final jr = <String, int>{};
      final regulier = simuler(actif: (_) => true, graine: 7, jalons: jr);
      final jo = <String, int>{};
      final occasionnel = simuler(actif: (n) => n % 7 < 3, graine: 7, jalons: jo);
      // ignore: avoid_print
      print('Régulier : $regulier jours ($jr)');
      // ignore: avoid_print
      print('Occasionnel (3 jours sur 7) : $occasionnel jours ($jo)');
      expect(regulier, inInclusiveRange(1460, 1830)); // 4 à 5 ans
      expect(jr['5 éléments']!, lessThanOrEqualTo(3)); // progrès visible tout de suite
      expect(jr['20 éléments']!, lessThanOrEqualTo(60));
      // 3 jours sur 7 : les 101 éléments à prix prennent plus de 2 fois plus longtemps, et les exploits
      // de série (30 et 100 jours d'affilée) demandent de venir régulièrement au moins une fois.
      expect(jo['101 normaux']!, greaterThan(jr['101 normaux']! * 2));
      expect(occasionnel, greaterThan(regulier * 2));
    });
  });
}
