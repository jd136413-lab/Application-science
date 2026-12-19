// Tests de la partie « habitude » de la fidélisation (19/12/2026) :
// série et jokers, choix des 3 du jour, tableau périodique (déblocages, fusions, simulation de durée).

import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/elements.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/serie.dart';
import 'package:novum/fidelite/tableau_periodique.dart';
import 'package:novum/fidelite/trois_du_jour.dart';
import 'package:novum/modele.dart';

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

  group('Les 3 du jour', () {
    final m = DateTime(2026, 12, 19, 12);
    Avancee fiche(String id, String famille, int imp, int heures) => Avancee(
        id: id, fil: 'science', titre: id, resume: '', theme: '', famille: famille, importance: imp,
        lien: '', source: '', publieLe: m.subtract(Duration(hours: heures)), ajouteLe: m.subtract(Duration(hours: heures)));

    test('les plus importantes du jour, familles variées', () {
      final pool = [
        fiche('a', 'space', 3, 2), fiche('b', 'space', 3, 3), fiche('c', 'health', 2, 4),
        fiche('d', 'physics', 1, 5), fiche('e', 'life', 2, 30),
      ];
      // Une fiche du jour passe avant une fiche plus importante de la veille.
      expect(choisirTrois(pool, m, (_) => false).map((a) => a.id), ['a', 'c', 'd']);
    });

    test('jamais une fiche déjà lue', () {
      final pool = [fiche('a', 'space', 3, 2), fiche('c', 'health', 2, 4), fiche('d', 'physics', 1, 5)];
      expect(choisirTrois(pool, m, (id) => id == 'a').map((a) => a.id), ['c', 'd']);
    });

    test('jour pauvre : complète avec la semaine, pas au-delà', () {
      final pool = [fiche('a', 'space', 2, 2), fiche('b', 'space', 2, 50), fiche('c', 'space', 4, 24 * 8)];
      expect(choisirTrois(pool, m, (_) => false).map((a) => a.id), ['a', 'b']);
    });

    test('même famille si rien d’autre', () {
      final pool = [fiche('a', 'space', 2, 2), fiche('b', 'space', 3, 3), fiche('c', 'space', 1, 4), fiche('d', 'space', 1, 5)];
      expect(choisirTrois(pool, m, (_) => false).map((a) => a.id), ['b', 'a', 'c']);
    });
  });

  group('Tableau périodique', () {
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

    test('fusions : les numéros atomiques s’additionnent', () {
      for (final f in fusions.entries) {
        expect(parSymbole[f.value.$1]!.z + parSymbole[f.value.$2]!.z, parSymbole[f.key]!.z, reason: f.key);
      }
      // 70 éléments par la lecture.
      expect(elements.where((e) => voieDe(e.symbole) == Voie.lecture).length, 70);
    });

    test('éléments cités dans un texte français', () {
      expect(elementsCites('Une batterie au lithium-ion et des aimants en néodyme'), {'Li', 'Nd'});
      expect(elementsCites('Or, le fer et l’argent du projet…'), {'Fe'});
      expect(elementsCites('L’HÉLIUM liquide'), {'He'});
      expect(elementsCites('fluorescent'), <String>{});
    });

    test('une fiche lue fait découvrir l’hydrogène, puis le lithium ; jamais deux fois la même fiche', () {
      final t = Tableau();
      final ev = t.lecture('a', 2, 'Rien de chimique', '2026-12-19');
      expect(ev.map((e) => e.toString()), ['H:decouvert']);
      expect(t.lecture('a', 2, '', '2026-12-19'), isEmpty);
      t.lecture('b', 2, '', '2026-12-19');
      expect(t.decouvert('Li'), true);
    });

    test('un élément cité se découvre aussitôt', () {
      final t = Tableau();
      final ev = t.lecture('a', 2, 'Le néodyme des éoliennes', '2026-12-19');
      expect(ev.first.toString(), 'Nd:decouvert');
      expect(t.decouvert('H'), false);
    });

    test('éclats : une fiche 3 étoiles révèle le premier rare', () {
      final t = Tableau();
      final ev = t.lecture('a', 3, '', '2026-12-19');
      expect(ev.map((e) => e.symbole), containsAll(['H', 'Ru']));
      expect(t.raresReveles, 1);
    });

    test('gaz nobles par jours actifs', () {
      final t = Tableau();
      expect(t.jours(2, '2026-12-19'), isEmpty);
      expect(t.jours(7, '2026-12-19').map((e) => e.symbole), ['He', 'Ne']);
      expect(t.jours(5, '2026-12-19'), isEmpty); // ne baisse jamais
    });

    test('fusion : noyaux découverts et une par semaine', () {
      final t = Tableau();
      t.amorcer(150, '2026-12-01');
      t.jours(3, '2026-12-01');
      expect(t.fusionsPossibles(), contains('Tc'));
      expect(t.fusionner('Tc', '2026-12-10')?.symbole, 'Tc');
      expect(t.joursAvantFusion('2026-12-12'), 5);
      expect(t.fusionner('Pm', '2026-12-12'), isNull);
      expect(t.joursAvantFusion('2026-12-17'), 0);
    });

    test('bonus : une fois par jour, fait progresser un élément connu', () {
      final t = Tableau();
      t.lecture('a', 2, '', '2026-12-19');
      t.bonus('trois', '2026-12-19');
      t.bonus('trois', '2026-12-19');
      expect(t.r('H'), 2);
      t.bonus('trois', '2026-12-20');
      expect(t.r('H'), 3);
    });

    test('sauvegarde aller-retour', () {
      final t = Tableau();
      t.lecture('a', 3, 'lithium', '2026-12-19');
      t.jours(3, '2026-12-19');
      final u = Tableau()..depuisJson(t.versJson());
      expect(u.points, t.points);
      expect(u.decouvertLe, t.decouvertLe);
      expect(u.eclats, t.eclats);
    });

    test('simulation : 3 fiches par jour, un jeu un jour sur deux → environ 2 à 3 ans', () {
      // Fiches : 15 % à 3 étoiles, 1 % à 4 étoiles (les « 3 du jour » prennent les plus importantes).
      final hasard = Random(7);
      final t = Tableau();
      var jour = DateTime(2027, 1, 1);
      var n = 0, fiche = 0;
      final jalons = <String, int>{};
      while (!t.complet && n < 3000) {
        n++;
        final k = cleJour(jour);
        for (var i = 0; i < 3; i++) {
          final x = hasard.nextDouble();
          t.lecture('f${fiche++}', x < 0.01 ? 4 : (x < 0.16 ? 3 : 2), '', k);
        }
        t.bonus('trois', k);
        if (n.isEven) t.bonus('jeu_chiffre', k);
        t.jours(n, k);
        final f = t.fusionsPossibles();
        if (f.isNotEmpty) t.fusionner(f.first, k);
        if (t.nombreDecouverts == 118) jalons.putIfAbsent('tout découvert', () => n);
        if (t.avancement >= 0.5) jalons.putIfAbsent('50 %', () => n);
        if (t.nombreDecouverts >= 30) jalons.putIfAbsent('30 éléments', () => n);
        jour = DateTime(jour.year, jour.month, jour.day + 1);
      }
      jalons['100 %'] = n;
      // ignore: avoid_print
      print('Simulation du tableau : $jalons (jours)');
      expect(n, inInclusiveRange(730, 1100)); // 2 à 3 ans
    });
  });
}
