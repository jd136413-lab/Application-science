// La grande ouverture d'une pochette, jouée jusqu'au bout : cartes une à une, puis toutes d'un coup.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/ecrans_cartes.dart' show nomRarete;
import 'package:novum/fidelite/cartes/ouverture_paquet.dart';
import 'package:novum/fidelite/cartes/sons.dart';
import 'package:novum/etat.dart' show etat;

List<CarteCollection> _cartes(List<int> raretes) =>
    [for (final (i, r) in raretes.indexed) CarteCollection({'q': 'essai$i', 'fr': 'Molécule $i', 'fo': 'H2O', 'n': 1}, 'matiere', r)];

Future<void> _ouvrir(WidgetTester t, List<int> raretes) async {
  t.view.physicalSize = const Size(390, 844);
  t.view.devicePixelRatio = 1;
  addTearDown(t.view.reset);
  await t.pumpWidget(MaterialApp(
      home: Scaffold(body: OuverturePaquet(cartes: _cartes(raretes), nouvelles: const [true, false, true, false, true], boutons: const [Text('Suite')], onFermer: () {}))));
  // la pochette et les cartes deviennent des images hors du temps simulé
  for (var k = 0; k < 60 && (k == 0 || find.textContaining('Tes cartes arrivent').evaluate().isNotEmpty); k++) {
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
    await _attendre(t, 100);
  }
  expect(find.textContaining('Tes cartes arrivent'), findsNothing);
  await _attendre(t, 2500);
  // seul le doigt qui glisse sur la coupure ouvre la pochette : ni un toucher, ni un geste ailleurs
  await t.tapAt(const Offset(195, 217));
  await t.tapAt(const Offset(195, 430));
  await t.dragFrom(const Offset(60, 430), const Offset(290, 0));
  await _attendre(t, 3500);
  expect(find.text('Retourne la carte'), findsNothing);
  await t.dragFrom(const Offset(60, 217), const Offset(290, 0));
  // les cartes sortent de la pochette : cette étape ne doit pas être sautée
  await _attendre(t, 900);
  expect(find.text('Retourne la carte'), findsNothing);
  await _attendre(t, 2200);
  // et le geste qui a déchiré n'a pas retourné la première carte
  expect(find.text('Retourne la carte'), findsOneWidget);
}

Future<void> _attendre(WidgetTester t, int ms) async {
  for (var k = 0; k < ms; k += 50) {
    await t.pump(const Duration(milliseconds: 50));
  }
}

final _sons = <String>[]; // les sons demandés, dans l'ordre

void main() {
  setUp(() {
    _sons.clear();
    Sons.temoin = (nom, _) => _sons.add(nom);
    etat.langueChoisie = 'fr';
    // pas de capteur d'inclinaison pendant les essais
    final m = TestWidgetsFlutterBinding.ensureInitialized().defaultBinaryMessenger;
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/method'), (_) async => null);
    m.setMockMethodCallHandler(const MethodChannel('dev.fluttercommunity.plus/sensors/accelerometer'), (_) async => null);
  });

  testWidgets('une à une avec une Légendaire, puis toutes d’un coup', (t) async {
    await _ouvrir(t, [0, 1, 2, 3, 9]);
    for (var i = 0; i < 5; i++) {
      await t.tapAt(const Offset(195, 350));
      await _attendre(t, i == 4 ? 6000 : 1900);
      expect(find.text('Touche pour continuer'), findsOneWidget, reason: 'carte ${i + 1}');
      await t.tapAt(const Offset(195, 350));
      await _attendre(t, 900);
    }
    expect(find.text('Ta pochette'), findsOneWidget);
    expect(find.text('Suite'), findsOneWidget);
    // chaque étape a son son, dans l'ordre ; les doubles (2e et 4e) ont celui de la poussière
    final suite = [for (final s in _sons) if (!s.startsWith('cran_')) s];
    // le chœur suit le doigt : jamais en arrière, jamais deux fois le même morceau, jusqu'au dernier
    final crans = [for (final s in _sons) if (s.startsWith('cran_')) int.parse(s.substring(5))];
    expect(crans.last, Sons.crans - 1);
    for (var k = 1; k < crans.length; k++) {
      expect(crans[k], greaterThan(crans[k - 1]));
    }
    expect(suite.where((s) => s != 'poussiere'), [
      'ouvre',
      'revele_0', 'revele_1', 'revele_2', 'montee_3', 'revele_3', 'montee_9', 'revele_9', // puis seulement la musique
    ]);
    expect(suite.where((s) => s == 'poussiere').length, 2);
    await t.pumpWidget(const SizedBox());

    // une deuxième pochette, toutes les cartes d’un coup (même essai : le dessin de la pochette n’est préparé qu’une fois)
    await _ouvrir(t, [0, 0, 1, 2, 4]);
    await t.tap(find.text('Toutes d’un coup'));
    await _attendre(t, 4500);
    expect(find.text('Ta pochette'), findsOneWidget);
    expect(find.text('Suite'), findsOneWidget);
    expect(find.text(nomRarete(4)), findsOneWidget);
    await t.pumpWidget(const SizedBox());
  });
}
