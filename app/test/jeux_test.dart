// Tests du « jeu du jour » (Juste Chiffre et Ce jour-là) : question du jour, points, nombres, chargement.
// Lancer : flutter test test/jeux_test.dart

import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/jeux/ce_jour_la.dart';
import 'package:novum/fidelite/jeux/ecran_jeux.dart' show texteResultat;
import 'package:novum/fidelite/jeux/jeux_commun.dart' show insecables;
import 'package:novum/fidelite/jeux/jeux_logique.dart';
import 'package:shared_preferences/shared_preferences.dart';

Future<String> lireVrai(String chemin) => File(chemin).readAsString();

QuestionChiffre q(String id,
        {double rep = 100, double min = 1, double max = 10000, bool log = true, String unite = 'km', int decimales = 0}) =>
    QuestionChiffre(
        id: id, reponse: rep, min: min, max: max, log: log, decimales: decimales, textes: {'fr': TexteChiffre('?', unite, '')});

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('chargement', () {
    test('les vrais fichiers se lisent et sont cohérents', () async {
      final d = await DonneesJeux.charger(lire: lireVrai);
      expect(d.chiffres.length, greaterThanOrEqualTo(20));
      for (final c in d.chiffres) {
        expect(c.reponse, inInclusiveRange(c.min, c.max), reason: c.id);
        expect(c.textes.containsKey('fr') && c.textes.containsKey('en'), isTrue, reason: c.id);
      }
      expect(d.jours.length, greaterThan(100));
      for (final e in d.jours.entries) {
        expect(RegExp(r'^\d\d-\d\d$').hasMatch(e.key), isTrue, reason: e.key);
        for (final x in e.value) {
          expect(x.texte('fr').choix.length, 4, reason: x.id);
          expect(x.texte('fr').bonne, x.texte('en').bonne, reason: x.id);
        }
      }
    });

    test('fichier absent ou abîmé : listes vides, pas de plantage', () async {
      final d = await DonneesJeux.charger(lire: (c) async => c.contains('chiffre') ? '{pas du json' : throw 'absent');
      expect(d.chiffres, isEmpty);
      expect(d.jours, isEmpty);
      expect(d.quiz, isEmpty);
      expect(prochaineQuestion(d.chiffres, (x) => x.id, const [], 1), isNull);
    });

    test('questions incohérentes ignorées', () async {
      final d = await DonneesJeux.charger(
          lire: (c) async => c.contains('chiffre')
              ? jsonEncode({
                  'questions': [
                    {'id': 'a', 'reponse': 5, 'min': 10, 'max': 20, 'fr': {'question': 'x'}}, // hors bornes
                    {'id': 'b', 'reponse': 15, 'min': 10, 'max': 20, 'fr': {'question': 'x'}},
                    {'id': 'c', 'reponse': 'quinze'},
                    {'id': 'd', 'reponse': 50, 'min': 0, 'max': 100, 'echelle': 'log', 'en': {'question': 'y'}},
                  ]
                })
              : '{"jours": {"12-19": [{"id": "z", "fr": {"question": "q", "choix": ["a","b"], "bonne": 5}}]}}');
      expect(d.chiffres.map((x) => x.id), ['b', 'd']);
      expect(d.chiffres[1].log, isFalse, reason: 'min = 0 : réglette linéaire');
      expect(d.jours, isEmpty);
      // Une question sans « fr » s'affiche en anglais.
      expect(d.chiffres[1].texte('fr').question, 'y');
    });
  });

  group('les questions de chaque personne', () {
    final ids = [for (var i = 1; i <= 7; i++) 'jc000$i'];
    List<String> parties(int graine, int n) {
      final l = <String>[];
      for (var i = 0; i < n; i++) {
        l.add(prochaineQuestion(ids, (x) => x, l, graine)!);
      }
      return l;
    }

    test('chacun son ordre, toujours le même pour la même personne', () {
      expect(parties(12, 7), parties(12, 7));
      expect({for (var g = 1; g <= 20; g++) parties(g, 7).join()}.length, greaterThan(15));
      expect(prochaineQuestion(ids.reversed.toList(), (x) => x, const [], 5), prochaineQuestion(ids, (x) => x, const [], 5));
    });

    test('toutes les questions passent avant qu’une seule revienne, et jamais deux fois de suite', () {
      for (var g = 1; g <= 30; g++) {
        final l = parties(g, 28);
        for (var tour = 0; tour < 4; tour++) {
          expect(l.sublist(tour * 7, tour * 7 + 7).toSet().length, 7);
        }
        for (var i = 1; i < l.length; i++) {
          expect(l[i], isNot(l[i - 1]));
        }
      }
    });

    test('questions ajoutées dans une mise à jour : elles passent d’abord', () {
      expect(prochaineQuestion([...ids, 'neuve'], (x) => x, parties(3, 7), 3), 'neuve');
    });

    test('hachage identique partout (valeurs de référence FNV-1a)', () {
      expect(hacher(''), 0x811c9dc5);
      expect(hacher('a'), 0xe40c292c);
      expect(hacher('foobar'), 0xbf9cf968);
      expect(melanger(1), 0x514e28b7);
      expect(melanger(0x811c9dc5), 0xab3e7c0b);
      expect(melanger(0xFFFFFFFF), 0x81f16f39);
    });
  });

  group('points', () {
    final l = q('x', rep: 1000, min: 1, max: 1e6);
    final lin = q('y', rep: 70, min: 0, max: 100, log: false);

    test('formule douce sur l’écart logarithmique', () {
      expect(pointsPour(l, 1000), 100);
      expect(pointsPour(l, 1250), inInclusiveRange(92, 96));
      expect(pointsPour(l, 2000), inInclusiveRange(60, 68));
      expect(pointsPour(l, 500), pointsPour(l, 2000), reason: 'symétrique : 2 fois trop = 2 fois pas assez');
      expect(pointsPour(l, 3000), inInclusiveRange(38, 44));
      expect(pointsPour(l, 10000), inInclusiveRange(11, 16));
      expect(pointsPour(l, 100000), lessThan(6));
      expect(pointsPour(l, 0), 0);
    });

    test('plus exigeant sur une réglette linéaire', () {
      expect(pointsPour(lin, 70), 100);
      expect(pointsPour(lin, 63), inInclusiveRange(85, 95));
      expect(pointsPour(lin, 35), lessThan(30));
      expect(pointsPour(lin, 0), 0);
    });

    test('écart en mots', () {
      final k = q('k', rep: 1000, min: 1, max: 1e6);
      expect(ecartPour(k, 1000).$1, 'pile');
      expect(ecartPour(k, 1005).$1, 'pile');
      expect(ecartPour(k, 1120), ('plus', 12.0));
      expect(ecartPour(k, 880), ('moins', 12.0));
      expect(ecartPour(k, 3000), ('grand', 3.0));
      expect(ecartPour(k, 250), ('petit', 4.0));
    });

    test('années : écart sur la plage, en années', () {
      final a = q('a', rep: 1900, min: 1820, max: 2000, log: false, unite: '');
      expect(a.annee, isTrue);
      expect(pointsPour(a, 1900), 100);
      expect(pointsPour(a, 1910), inInclusiveRange(72, 80), reason: '10 ans sur une plage de 180 ans');
      expect(pointsPour(a, 1950), lessThan(15));
      expect(pointsPour(a, 1890), pointsPour(a, 1910));
      expect(ecartPour(a, 1912), ('tard', 12.0));
      expect(ecartPour(a, 1888), ('tot', 12.0));
      expect(ecartPour(a, 1900).$1, 'pile');
    });

    test('températures négatives : des points (et plus « pile » à tous les coups)', () {
      final t = q('t', rep: -89.2, min: -150, max: 0, log: false, unite: '°C', decimales: 1);
      expect(pointsPour(t, -89.2), 100);
      expect(pointsPour(t, -80), inInclusiveRange(70, 80));
      expect(pointsPour(t, 20), lessThan(5));
      expect(ecartPour(t, -80).$1, 'dessus');
      final (sens, x) = ecartPour(t, -99.2);
      expect(sens, 'dessous');
      expect(x, closeTo(10, 1e-9));
    });
  });

  group('réglette élargie (20/12)', () {
    void allerRetour(QuestionChiffre x) {
      var avant = -double.infinity;
      for (var i = 0; i <= 400; i++) {
        final t = i / 400;
        final v = x.valeurA(t);
        expect(v, greaterThanOrEqualTo(avant), reason: '${x.id} : la réglette monte toujours');
        avant = v;
        expect(x.positionDe(v), closeTo(t, 1e-6), reason: '${x.id} : position ↔ valeur, t = $t');
      }
    }

    test('ordres de grandeur : ÷ 1 000 et × 1 000 au-delà des bornes du fichier', () {
      final x = q('x', rep: 384400, min: 1000, max: 1e7);
      expect(x.borneBasse, closeTo(1, 1e-6));
      expect(x.borneHaute, closeTo(1e10, 1e10 * 1e-9));
      // La zone plausible (bornes du fichier) occupe le milieu de la piste.
      expect(x.positionDe(1000), closeTo(0.16, 1e-9));
      expect(x.positionDe(1e7), closeTo(0.84, 1e-9));
      allerRetour(x);
    });

    test('pas d’à-coup au raccord, accélération vers les bouts', () {
      final x = q('x', rep: 384400, min: 1000, max: 1e7);
      double pente(double t) => (math.log(x.valeurA(t + 1e-5)) - math.log(x.valeurA(t - 1e-5))) / 2e-5;
      expect(pente(0.84 + 2e-5), closeTo(pente(0.84 - 2e-5), pente(0.84) * 0.01));
      expect(pente(0.99), greaterThan(pente(0.86) * 1.5));
      expect(pente(0.01), greaterThan(pente(0.14) * 1.5));
    });

    test('quantités positives : de 0 à 1 000 fois la borne haute', () {
      final x = q('b', rep: 30, min: 0, max: 40, log: false, unite: 'm');
      expect(x.borneBasse, 0);
      expect(x.borneHaute, closeTo(40000, 1e-6));
      expect(x.positionDe(0), 0);
      expect(x.positionDe(40), closeTo(0.84, 1e-9));
      allerRetour(x);
      final y = q('c', rep: 424, min: 100, max: 1500, log: false, unite: 'ppm');
      expect(y.borneBasse, closeTo(0, 1e-9));
      expect(y.borneHaute, closeTo(1.5e6, 1e-3));
      allerRetour(y);
    });

    test('années, pourcentages, températures : des plages raisonnables', () {
      final a = q('a', rep: 1900, min: 1820, max: 2000, log: false, unite: '');
      expect(a.borneBasse, closeTo(820, 1e-9));
      expect(a.borneHaute, closeTo(2030, 1e-9));
      allerRetour(a);
      final p = q('p', rep: 90, min: 40, max: 100, log: false, unite: '%');
      expect(p.borneBasse, closeTo(0, 1e-9));
      expect(p.borneHaute, 100);
      allerRetour(p);
      final t = q('t', rep: -89.2, min: -150, max: 0, log: false, unite: '°C');
      expect(t.borneBasse, closeTo(-273.15, 1e-9), reason: 'jamais sous le zéro absolu');
      expect(t.borneHaute, closeTo(150000, 1e-6));
      allerRetour(t);
    });

    test('les 200 vraies questions : bornes élargies, réponse dans la zone plausible, départ qui ne trahit rien', () async {
      final d = await DonneesJeux.charger(lire: lireVrai);
      for (final x in d.chiffres) {
        allerRetour(x);
        final r = x.positionDe(x.reponse);
        expect(r, inInclusiveRange(x.echelle.debutPlausible, x.echelle.finPlausible), reason: x.id);
        expect((x.positionDepart - r).abs(), greaterThanOrEqualTo(0.1), reason: '${x.id} : le départ ne donne pas la réponse');
        if (x.log) {
          expect(x.borneBasse, closeTo(x.min / 1000, x.min / 1e6), reason: x.id);
          expect(x.borneHaute, closeTo(x.max * 1000, x.max), reason: x.id);
        } else if (!x.annee && x.texte('fr').unite != '%' && x.texte('fr').unite != '°C') {
          expect(x.borneHaute, closeTo(x.max * 1000, x.max), reason: x.id);
          expect(x.borneBasse, lessThanOrEqualTo(0), reason: x.id);
        }
        // Une réponse extrême est possible et vaut (presque) 0 point (sauf les pourcentages, bornés à 0-100 %).
        if (x.texte('fr').unite != '%') {
          expect(math.min(pointsPour(x, x.valeurA(0)), pointsPour(x, x.valeurA(1))), lessThan(5), reason: x.id);
        }
        expect(pointsPour(x, x.reponse), 100, reason: x.id);
      }
    });
  });

  group('écrire les nombres', () {
    const fine = '\u00A0';
    test('français', () {
      expect(ecrireNombre(384400, 'fr'), '384${fine}400');
      expect(ecrireNombre(13.8, 'fr', decimales: 1), '13,8');
      expect(ecrireNombre(5, 'fr', decimales: 1), '5');
      expect(ecrireAvecUnite(384400, 'km', 'fr'), '384${fine}400\u00A0km');
      expect(ecrireAvecUnite(1.2e6, 'km', 'fr'), '1,2 million de km');
      expect(ecrireAvecUnite(3.1e9, 'paires de bases', 'fr'), '3,1 milliards de paires de bases');
      expect(ecrireAvecUnite(1e6, 'espèces', 'fr'), '1 million d’espèces');
      expect(ecrireAvecUnite(3.7e13, 'cellules', 'fr'), '37${fine}000 milliards de cellules');
      expect(ecrireAvecUnite(71, '%', 'fr'), '71\u00A0%');
      expect(ecrireAvecUnite(86e9, '', 'fr'), '86 milliards');
      expect(ecrireAvecUnite(1e17, '', 'fr'), '100 millions de milliards');
    });
    test('anglais', () {
      expect(ecrireNombre(384400, 'en'), '384,400');
      expect(ecrireAvecUnite(1.25e6, 'km', 'en'), '1.25 million km');
      expect(ecrireAvecUnite(16e9, 'transistors', 'en'), '16 billion transistors');
      expect(ecrireAvecUnite(3.7e13, 'cells', 'en'), '37 trillion cells');
      expect(ecrireAvecUnite(71, '%', 'en'), '71%');
    });
    test('valeurs rondes de la réglette', () {
      expect(l(384400), 380000);
      expect(l(1234567), 1200000);
      expect(q('e', rep: 8849, min: 1000, max: 20000, log: false).arrondir(8849), 8850);
      expect(q('p', rep: 71, min: 0, max: 100, log: false).arrondir(70.6), 71);
      // Zones extrêmes : 2 chiffres significatifs, même sous les décimales du fichier.
      expect(l(0.003421), closeTo(0.0034, 1e-12));
      expect(q('e', rep: 8849, min: 1000, max: 20000, log: false).arrondir(1234567), 1200000);
      expect(q('a', rep: 1900, min: 1820, max: 2000, log: false, unite: '').arrondir(1234.6), 1235);
    });
    test('très petits et très grands nombres', () {
      expect(ecrireAvecUnite(0.0034, 'km', 'fr'), '0,0034\u00A0km');
      expect(ecrireAvecUnite(0.0000007, 'g', 'en'), '0.0000007\u00A0g');
      expect(ecrireAvecUnite(1e20, '', 'fr'), '100 milliards de milliards');
      expect(ecrireAvecUnite(3e21, 'km', 'en'), '3,000 quintillion km');
      expect(q('a', rep: 1969, min: 1900, max: 2020, log: false, unite: '').ecrire(1969, 'fr'), '1969');
    });
  });

  test('partage façon Wordle : le score, jamais la réponse', () {
    final t = texteResultat(12, 82, 'Combien ?');
    expect(t, contains('82/100'));
    expect(t, contains('🟩🟩🟩🟩⬜'));
    expect(t, contains('12'));
    expect(t, contains('Combien ?'));
    expect(texteResultat(1, 30, 'Combien ?'), contains('🟧🟧⬜⬜⬜'));
  });

  group('mémoire des résultats', () {
    setUp(() async {
      SharedPreferences.setMockInitialValues({});
      jeux.vider();
      jeux.maintenant = () => DateTime(2026, 12, 19, 10);
      await jeux.assurerCharge(lire: lireVrai);
    });

    test('une seule partie par jour, statistiques et série', () {
      final qj = jeux.chiffreDuJour!;
      final pts = jeux.jouerChiffre(qj, qj.reponse);
      expect(pts, 100);
      expect(jeux.jouerChiffre(qj, qj.reponse * 10), 100, reason: 'déjà joué : on garde la première réponse');
      expect(jeux.statsChiffre.joues, 1);
      jeux.maintenant = () => DateTime(2026, 12, 20, 9);
      expect(jeux.statsChiffre.serie, 1, reason: 'pas encore joué aujourd’hui : la série tient encore');
      final q2 = jeux.chiffreDuJour!;
      expect(q2.id, isNot(qj.id));
      jeux.jouerChiffre(q2, q2.reponse * 2);
      final s = jeux.statsChiffre;
      expect(s.joues, 2);
      expect(s.serie, 2);
      expect(s.meilleur, 100);
      expect(s.moyenne, closeTo((100 + pointsPour(q2, q2.reponse * 2)) / 2, 0.01));
      jeux.maintenant = () => DateTime(2026, 12, 22, 9);
      expect(jeux.statsChiffre.serie, 0);
    });

    test('on n’avance que quand on joue : ne pas venir ne fait sauter aucune question', () async {
      final premiere = jeux.chiffreDuJour!.id, quiz1 = jeux.quizDuJour!.id;
      jeux.maintenant = () => DateTime(2027, 2, 3, 9);
      expect(jeux.chiffreDuJour!.id, premiere);
      expect(jeux.quizDuJour!.id, quiz1);
      expect(jeux.numeroDefi, 1);
      jeux.jouerChiffre(jeux.chiffreDuJour!, 3);
      expect(jeux.chiffreDuJour!.id, premiere, reason: 'jouée aujourd’hui : elle reste affichée');
      expect(jeux.numeroDefi, 1);
      jeux.maintenant = () => DateTime(2027, 2, 10, 9);
      expect(jeux.chiffreDuJour!.id, isNot(premiere));
      expect(jeux.numeroDefi, 2);
      // après avoir fermé l'appli : le même ordre, la même question
      final suivante = jeux.chiffreDuJour!.id, graine = jeux.graine;
      await Future<void>.delayed(const Duration(milliseconds: 20));
      jeux.chiffre.clear();
      jeux.quiz.clear();
      jeux.vider();
      await jeux.assurerCharge(lire: lireVrai);
      expect(jeux.graine, graine);
      expect(jeux.chiffreDuJour!.id, suivante);
      expect(jeux.quizDuJour!.id, quiz1);
    });

    test('la date de chaque question est trouvée une fois, dans les deux langues', () {
      for (final q in jeux.donnees!.quiz) {
        expect(q.mois, inInclusiveRange(1, 12));
        for (final l in ['fr', 'en']) {
          expect(dateDansQuestion.allMatches(insecables(q.texte(l).question)).length, 1, reason: '${q.id} $l');
          expect(dateDansQuestion.firstMatch(q.texte(l).question)![0], contains('${q.annee!.abs()}'), reason: '${q.id} $l');
        }
      }
    });

    test('« il y a … ans » compte l’anniversaire du jour exact', () {
      const q = QuestionQuiz(id: 'x', annee: 1977, mois: 9, jour: 5, textes: {});
      etat.langueChoisie = 'fr';
      expect(ilYA(q, DateTime(2026, 9, 4)), contains('48'));
      expect(ilYA(q, DateTime(2026, 9, 5)), contains('49'));
    });

    test('quiz : juste ou faux, une seule réponse par jour', () {
      jeux.maintenant = () => DateTime(2026, 12, 19, 10);
      final qq = jeux.quizDuJour!;
      final bonne = qq.texte('fr').bonne;
      expect(jeux.repondreQuiz(qq, (bonne + 1) % 4, 'fr'), isFalse);
      expect(jeux.repondreQuiz(qq, bonne, 'fr'), isFalse, reason: 'une seule réponse');
      expect(jeux.statsQuiz.joues, 1);
      expect(jeux.statsQuiz.justes, 0);
    });

    test('point « à jouer » de la manette', () {
      expect(jeux.resteAJouer, isTrue);
      final qj = jeux.chiffreDuJour!;
      jeux.jouerChiffre(qj, qj.reponse);
      expect(jeux.resteAJouer, isTrue, reason: 'le quiz reste à jouer');
      jeux.repondreQuiz(jeux.quizDuJour!, 0, 'fr');
      expect(jeux.resteAJouer, isFalse);
      jeux.maintenant = () => DateTime(2026, 12, 20, 8);
      expect(jeux.resteAJouer, isTrue, reason: 'nouveau jour, nouveaux jeux');
    });
  });
}

double l(double v) => q('z', rep: 10, min: 1, max: 1e7).arrondir(v);
