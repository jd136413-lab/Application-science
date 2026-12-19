// Tests du « jeu du jour » (Juste Chiffre et Ce jour-là) : question du jour, points, nombres, chargement.
// Lancer : flutter test test/jeux_test.dart

import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/jeux/ecran_jeux.dart' show texteResultat;
import 'package:novum/fidelite/jeux/jeux_logique.dart';
import 'package:shared_preferences/shared_preferences.dart';

Future<String> lireVrai(String chemin) => File(chemin).readAsString();

QuestionChiffre q(String id, {double rep = 100, double min = 1, double max = 10000, bool log = true}) =>
    QuestionChiffre(id: id, reponse: rep, min: min, max: max, log: log, textes: const {'fr': TexteChiffre('?', 'km', '')});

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
      expect(d.chiffreDuJour(DateTime(2026, 12, 19)), isNull);
      expect(d.quizDuJour(DateTime(2026, 12, 19)), isEmpty);
      expect(d.entrainementDuJour(DateTime(2026, 12, 19), {}), isEmpty);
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

  group('question du jour', () {
    final d = DonneesJeux([for (var i = 1; i <= 7; i++) q('jc000$i')], {});

    test('la même pour tous, quel que soit l’ordre du fichier', () {
      final d2 = DonneesJeux(d.chiffres.reversed.toList(), {});
      for (var j = -10; j < 40; j++) {
        expect(d2.chiffreDuNumero(j)!.id, d.chiffreDuNumero(j)!.id);
      }
    });

    test('pas de répétition avant d’avoir fait le tour', () {
      for (var tour = -1; tour < 4; tour++) {
        final ids = {for (var k = 0; k < 7; k++) d.chiffreDuNumero(tour * 7 + k)!.id};
        expect(ids.length, 7);
      }
    });

    test('les tours sont mélangés différemment', () {
      final t0 = [for (var k = 0; k < 7; k++) d.chiffreDuNumero(k)!.id];
      final t1 = [for (var k = 7; k < 14; k++) d.chiffreDuNumero(k)!.id];
      expect(t0, isNot(equals(t1)));
    });

    test('numéro du jour selon la date du téléphone', () {
      expect(DonneesJeux.numeroJour(DateTime(2026, 12, 19, 0, 1)), 0);
      expect(DonneesJeux.numeroJour(DateTime(2026, 12, 19, 23, 59)), 0);
      expect(DonneesJeux.numeroJour(DateTime(2027, 3, 28, 12)), 99); // passage à l'heure d'été inclus
    });

    test('hachage identique partout (valeurs de référence FNV-1a)', () {
      expect(hacher(''), 0x811c9dc5);
      expect(hacher('a'), 0xe40c292c);
      expect(hacher('foobar'), 0xbf9cf968);
      expect(melanger(1), 0x514e28b7);
      expect(melanger(0x811c9dc5), 0xab3e7c0b);
      expect(melanger(0xFFFFFFFF), 0x81f16f39);
    });

    test('entraînement : 3 questions, sans celle du jour ni les déjà jouées', () {
      final jour = DateTime(2026, 12, 25);
      final duJour = d.chiffreDuJour(jour)!.id;
      final e = d.entrainementDuJour(jour, {});
      expect(e.length, 3);
      expect(e.map((x) => x.id), isNot(contains(duJour)));
      expect(e.map((x) => x.id).toSet().length, 3);
      final e2 = d.entrainementDuJour(jour, {e[0].id});
      expect(e2.map((x) => x.id), isNot(contains(e[0].id)));
      // Tout déjà joué : on en reprend quand même 3.
      expect(d.entrainementDuJour(jour, d.chiffres.map((x) => x.id).toSet()).length, 3);
    });

    test('quiz : clé MM-JJ, a puis b', () {
      final a = QuestionQuiz(id: 'cj0101a', textes: const {'fr': TexteQuiz('?', ['1', '2', '3', '4'], 0, '')});
      final b = QuestionQuiz(id: 'cj0101b', textes: const {'fr': TexteQuiz('?', ['1', '2', '3', '4'], 0, '')});
      final dq = DonneesJeux(const [], {'01-01': [a, b]});
      expect(DonneesJeux.cleQuiz(DateTime(2027, 1, 1)), '01-01');
      expect(dq.quizDuJour(DateTime(2027, 1, 1)).map((x) => x.id), ['cj0101a', 'cj0101b']);
      expect(dq.quizDuJour(DateTime(2027, 1, 2)), isEmpty);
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
      expect(ecart(1000, 1000).$1, 'pile');
      expect(ecart(1005, 1000).$1, 'pile');
      expect(ecart(1120, 1000), ('plus', 12.0));
      expect(ecart(880, 1000), ('moins', 12.0));
      expect(ecart(3000, 1000), ('grand', 3.0));
      expect(ecart(250, 1000), ('petit', 4.0));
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
    });
  });

  test('partage façon Wordle : le score, jamais la réponse', () {
    final t = texteResultat(12, 82);
    expect(t, contains('82/100'));
    expect(t, contains('🟩🟩🟩🟩⬜'));
    expect(t, contains('12'));
    expect(texteResultat(1, 30), contains('🟧🟧⬜⬜⬜'));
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

    test('quiz : juste ou faux, bonus à part', () {
      jeux.maintenant = () => DateTime(2026, 12, 19, 10);
      final l = jeux.quizDuJour;
      expect(l, isNotEmpty);
      final bonne = l.first.texte('fr').bonne;
      expect(jeux.repondreQuiz(l.first, (bonne + 1) % 4, 'fr'), isFalse);
      expect(jeux.repondreQuiz(l.first, bonne, 'fr'), isFalse, reason: 'une seule réponse');
      if (l.length > 1) expect(jeux.repondreQuiz(l[1], l[1].texte('fr').bonne, 'fr', estBonus: true), isTrue);
      expect(jeux.statsQuiz.joues, 1);
      expect(jeux.statsQuiz.justes, 0);
    });

    test('entraînement fixe pour la journée', () {
      final a = jeux.questionsEntrainement.map((x) => x.id).toList();
      expect(a.length, 3);
      jeux.jouerEntrainement(jeux.questionsEntrainement.first, 1);
      expect(jeux.questionsEntrainement.map((x) => x.id).toList(), a);
      expect(jeux.entrainementDuJour.length, 1);
    });
  });
}

double l(double v) => q('z', rep: 10, min: 1, max: 1e7).arrondir(v);
