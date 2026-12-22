// L'ouverture d'un gros lot : la mosaïque, la vague, les doubles en poussière, puis les 5 plus belles cartes.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart' show etat;
import 'package:novum/fidelite/cartes/avalanche.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/ecran_lots.dart';
import 'package:novum/fidelite/cartes/lots.dart';

Ouverture _lot(int n, {Set<int> doubles = const {}}) {
  final c = [for (var i = 0; i < n; i++) CarteCollection({'q': 'a$i', 'fr': 'Molécule $i', 'fo': 'H2O', 'n': i}, 'matiere', i >= n - 5 ? 5 : i * 3 ~/ n)];
  return Ouverture(c, [for (var i = 0; i < n; i++) !doubles.contains(i)], [for (final i in doubles) poussiereDoubleCarte[c[i].rarete]].fold(0, (a, b) => a + b));
}

Future<void> _attendre(WidgetTester t, int ms) async {
  for (var k = 0; k < ms; k += 50) {
    await t.pump(const Duration(milliseconds: 50));
  }
}

void main() {
  setUp(() {
    etat.langueChoisie = 'fr';
    final m = TestWidgetsFlutterBinding.ensureInitialized().defaultBinaryMessenger;
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/method'), (_) async => null);
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/accelerometer'), (_) async => null);
  });

  test('la mosaïque tient dans l’écran sans chevauchement, les plus belles au centre', () {
    for (final lot in lots.skip(1)) {
      for (final zone in const [Rect.fromLTRB(12, 66, 348, 476), Rect.fromLTRB(12, 66, 378, 740), Rect.fromLTRB(12, 66, 1188, 700)]) {
        final a = Avalanche(_lot(lot.cartes).cartes, List.filled(lot.cartes, true))..placer(zone);
        expect(a.cases.length, lot.cartes);
        for (final (i, r) in a.cases.indexed) {
          expect(zone.inflate(.5).contains(r.topLeft) && zone.inflate(.5).contains(r.bottomRight), isTrue, reason: '${lot.cartes} cartes, $zone');
          for (final q in a.cases.skip(i + 1)) {
            expect(r.deflate(.1).overlaps(q), isFalse);
          }
        }
        final c = zone.center;
        expect((a.cases.last.center - c).distance, lessThan((a.cases.first.center - c).distance));
      }
    }
  });

  test('la vague retourne tout sauf les 5 vedettes, et compte la poussière des doubles', () {
    final o = _lot(100, doubles: {3, 50, 97});
    final a = Avalanche(o.cartes, o.nouvelles);
    expect(a.vues(a.debutVague), 0);
    expect(a.vues(a.fin), 95);
    expect(a.poussiereA(a.fin), poussiereDoubleCarte[o.cartes[3].rarete] + poussiereDoubleCarte[o.cartes[50].rarete]);
    expect(a.poussiere, o.poussiere);
    expect(a.fin, lessThan(8));
  });

  testWidgets('un lot de 25 s’ouvre jusqu’au bout', (t) async {
    t.view.physicalSize = const Size(390, 844);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    await t.pumpWidget(MaterialApp(home: EcranOuvertureLot(_lot(25, doubles: {2, 24}), 'matiere')));
    for (var k = 0; k < 80 && (k == 0 || find.textContaining('Tes cartes arrivent').evaluate().isNotEmpty); k++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
      await _attendre(t, 100);
    }
    expect(find.textContaining('Tes cartes arrivent'), findsNothing);
    await _attendre(t, 2500);
    await t.dragFrom(const Offset(60, 217), const Offset(290, 0));
    await _attendre(t, 4300);
    expect(find.textContaining(' / 25'), findsOneWidget); // la vague est en cours
    await _attendre(t, 3500);
    expect(find.text('Retourne la carte'), findsOneWidget);
    expect(find.text('+1'), findsOneWidget); // le double de la vague
    await t.tap(find.text('Toutes d’un coup'));
    await _attendre(t, 8000);
    expect(find.text('+21'), findsOneWidget); // et la dernière carte, un double Super rare
    expect(t.takeException(), isNull);
    await t.tap(find.text('Voir les 25 cartes'));
    await _attendre(t, 900);
    expect(find.byType(EcranLot), findsOneWidget);
    expect(find.text('Doubles : +21 ✦'), findsOneWidget);
    await t.pumpWidget(const SizedBox());
  });
}
