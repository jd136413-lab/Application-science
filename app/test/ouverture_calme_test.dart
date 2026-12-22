// La même ouverture sur un téléphone qui réduit les animations (fichier à part : le dessin de la pochette n'est préparé qu'une fois par fichier).
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/ouverture_paquet.dart';
import 'package:novum/etat.dart' show etat;

List<CarteCollection> _cartes(List<int> raretes) =>
    [for (final (i, r) in raretes.indexed) CarteCollection({'q': 'essai$i', 'fr': 'Molécule $i', 'fo': 'H2O', 'n': 1}, 'matiere', r)];

Future<void> _attendre(WidgetTester t, int ms) async {
  for (var k = 0; k < ms; k += 50) {
    await t.pump(const Duration(milliseconds: 50));
  }
}

void main() {
  setUp(() {
    etat.langueChoisie = 'fr';
    // pas de capteur d'inclinaison pendant les essais
    final m = TestWidgetsFlutterBinding.ensureInitialized().defaultBinaryMessenger;
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/method'), (_) async => null);
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/accelerometer'), (_) async => null);
  });

  testWidgets('animations réduites : les cartes directement, sans montée', (t) async {
    t.view.physicalSize = const Size(360, 640);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    CarteCollection? fiche;
    await t.pumpWidget(MaterialApp(
        home: MediaQuery(
            data: const MediaQueryData(size: Size(360, 640), disableAnimations: true),
            child: Scaffold(
                body: OuverturePaquet(cartes: _cartes([0, 0, 1, 2, 10]), nouvelles: const [true, false, true, false, true], boutons: const [Text('Suite')], onFermer: () {}, onFiche: (c) => fiche = c)))));
    for (var k = 0; k < 60 && find.text('Retourne la carte').evaluate().isEmpty; k++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
      await _attendre(t, 100);
    }
    for (var i = 0; i < 5; i++) {
      await t.tapAt(const Offset(180, 250));
      await _attendre(t, 1900);
      expect(find.text('Touche pour continuer'), findsOneWidget, reason: 'carte ${i + 1}');
      await t.tapAt(const Offset(180, 250));
      await _attendre(t, 900);
    }
    expect(find.text('Suite'), findsOneWidget);
    await t.tapAt(const Offset(180, 250));
    await t.pump();
    expect(fiche?.rarete, 10);
    await _attendre(t, 10000);
    await t.pumpWidget(const SizedBox());
  });
}
