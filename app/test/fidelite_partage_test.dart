// Tests de la partie « partage, rendez-vous, réactions » de la fidélisation (19/12/2026) :
// dates des notifications du rendez-vous quotidien (jours sautés, fins de mois, changement d'heure),
// textes variés, heure lisible, réactions (une par fiche, retoucher l'enlève, gardées sur le téléphone).

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/reactions.dart';
import 'package:novum/fidelite/rendez_vous.dart';
import 'package:novum/modele.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('Rendez-vous : dates programmées', () {
    test('pas encore venu, heure à venir : aujourd’hui compris, 7 jours', () {
      final d = prochainsRendezVous(DateTime(2026, 12, 19, 7, 10), rdvMatin, dejaVenu: false);
      expect(d.length, 7);
      expect(d.first, DateTime(2026, 12, 19, 8));
      expect(d.last, DateTime(2026, 12, 25, 8));
    });

    test('déjà venu aujourd’hui : aujourd’hui sauté, demain en premier', () {
      final d = prochainsRendezVous(DateTime(2026, 12, 19, 7, 10), rdvMatin, dejaVenu: true);
      expect(d.length, 7);
      expect(d.first, DateTime(2026, 12, 20, 8));
      expect(d.last, DateTime(2026, 12, 26, 8));
    });

    test('heure passée : aujourd’hui sauté', () {
      final d = prochainsRendezVous(DateTime(2026, 12, 19, 12, 31), rdvMidi, dejaVenu: false);
      expect(d.first, DateTime(2026, 12, 20, 12, 30));
      expect(d.length, 7);
    });

    test('à la minute près : 12 h 30 pile ne programme pas aujourd’hui', () {
      final d = prochainsRendezVous(DateTime(2026, 12, 19, 12, 30), rdvMidi, dejaVenu: false);
      expect(d.first.day, 20);
    });

    test('fin de mois et d’année', () {
      final d = prochainsRendezVous(DateTime(2026, 12, 29, 20), rdvSoir, dejaVenu: true);
      expect(d.map((x) => '${x.year}-${x.month}-${x.day}').toList(),
          ['2026-12-30', '2026-12-31', '2027-1-1', '2027-1-2', '2027-1-3', '2027-1-4', '2027-1-5']);
      expect(d.every((x) => x.hour == 19 && x.minute == 0), true);
    });

    test('29 février (année bissextile 2028)', () {
      final d = prochainsRendezVous(DateTime(2028, 2, 27, 9), rdvMatin, dejaVenu: true);
      expect(d.take(3).map((x) => '${x.month}-${x.day}').toList(), ['2-28', '2-29', '3-1']);
    });

    test('heure précise (21 h 45) gardée chaque jour', () {
      final d = prochainsRendezVous(DateTime(2027, 3, 26, 22), 21 * 60 + 45, dejaVenu: false);
      expect(d.length, 7);
      expect(d.every((x) => x.hour == 21 && x.minute == 45), true);
      // Une seule notification par jour, des jours tous différents
      expect(d.map((x) => x.day).toSet().length, 7);
    });

    test('pas de rappel ou valeur absurde : rien', () {
      expect(prochainsRendezVous(DateTime(2026, 12, 19), rdvAucun, dejaVenu: false), isEmpty);
      expect(prochainsRendezVous(DateTime(2026, 12, 19), 24 * 60, dejaVenu: false), isEmpty);
    });

    test('7 jours sans venir : plus rien au-delà (pas d’insistance)', () {
      // Programmé le 19 au soir : le dernier rappel est le 26 ; si la personne ne revient pas, rien après.
      final d = prochainsRendezVous(DateTime(2026, 12, 19, 22), rdvSoir, dejaVenu: true);
      expect(d.last, DateTime(2026, 12, 26, 19));
    });
  });

  group('Rendez-vous : textes', () {
    test('le texte change d’un jour à l’autre', () {
      final textes = {
        for (var i = 0; i < 5; i++) texteDuRendezVous(DateTime(2026, 12, 19 + i)).$1,
      };
      expect(textes.length, 5);
    });

    test('changement d’année : pas deux fois le même texte de suite', () {
      expect(texteDuRendezVous(DateTime(2026, 12, 31)).$1, isNot(texteDuRendezVous(DateTime(2027, 1, 1)).$1));
    });

    test('accroche d’une vraie fiche quand on en a une', () {
      final (titre, corps) = texteDuRendezVous(DateTime(2026, 12, 20), vedette: '  Un trou noir géant  ');
      expect(titre, textesRendezVous.first.$1);
      expect(corps, 'Un trou noir géant');
    });

    test('heure lisible', () {
      expect(heureLisible(rdvMatin, 'fr'), '8 h');
      expect(heureLisible(rdvMidi, 'fr'), '12 h 30');
      expect(heureLisible(7 * 60 + 5, 'fr'), '7 h 05');
      expect(heureLisible(rdvSoir, 'en'), '19:00');
    });
  });

  group('Réactions', () {
    final a = Avancee(
        id: 'x1', fil: 'science', titre: 'x', resume: '', theme: '', famille: 'space', importance: 3,
        lien: '', source: '', publieLe: DateTime(2026, 12, 19));
    final b = Avancee(
        id: 'x2', fil: 'science', titre: 'y', resume: '', theme: '', famille: 'health', importance: 2,
        lien: '', source: '', publieLe: DateTime(2026, 12, 19));

    setUp(() {
      SharedPreferences.setMockInitialValues({});
      reactions.vider();
    });

    test('une seule réaction par fiche, retoucher l’enlève', () {
      expect(reactions.de('x1'), isNull);
      expect(reactions.toucher(a, 'bluffant'), 'bluffant');
      expect(reactions.toucher(a, 'appris'), 'appris'); // remplacée
      expect(reactions.de('x1'), 'appris');
      expect(reactions.toucher(a, 'appris'), isNull); // enlevée
      expect(reactions.de('x1'), isNull);
    });

    test('totaux par sorte', () {
      reactions.toucher(a, 'suivre');
      reactions.toucher(b, 'suivre');
      expect(reactions.totaux, {'suivre': 2});
    });

    test('gardées sur le téléphone', () async {
      reactions.toucher(b, 'sceptique');
      await Future<void>.delayed(const Duration(milliseconds: 20));
      final p = await SharedPreferences.getInstance();
      expect(p.getString('fidelite_reactions'), contains('"x2":"sceptique"'));
    });

    test('4 réactions, codes uniques', () {
      expect(typesReactions.length, 4);
      expect(typesReactions.map((t) => t.code).toSet().length, 4);
    });
  });
}
