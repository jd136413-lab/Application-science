// « Mon musée » et « Acheter des cartes » (23/12/2026) : tout tient sur un petit téléphone dans les 20 langues, en clair et
// en sombre, et les gestes font ce qu'ils disent (poser, récolter, ouvrir un emplacement, retirer).
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/ecran_lots.dart';
import 'package:novum/fidelite/cartes/ecran_musee.dart';
import 'package:novum/fidelite/cartes/ecrans_cartes.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';
import 'package:novum/fidelite/cartes/musee.dart';
import 'package:novum/fidelite/jeux/ecran_jouer.dart';
import 'package:novum/fidelite/jeux/jeux_logique.dart';
import 'package:novum/langues.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Une vraie police (celle de Flutter) à la place des carrés des tests, plus larges qu'une écriture normale.
Future<void> _polices() async {
  final f = File('${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/Roboto-Bold.ttf');
  if (!f.existsSync()) return;
  final octets = f.readAsBytesSync();
  for (final nom in ['Figtree', 'BricolageGrotesque', 'BeVietnamPro', 'Onest', 'Vazirmatn', 'Mukta', 'HindSiliguri']) {
    for (final g in ['regular', '500', '600', '700', '800']) {
      await (FontLoader('${nom}_$g')..addFont(Future.value(ByteData.sublistView(octets)))).load();
    }
  }
}

var maintenant = DateTime(2026, 12, 23, 9);

/// 16 cartes : 4 du vivant, puis des mélanges ; [posees] sont exposées depuis 12 heures.
void _preparer({int ouverts = 6, int posees = 5, int poussiere = 400}) {
  maintenant = DateTime(2026, 12, 23, 9);
  final c = Collection()..poussiere = poussiere;
  c.extra['noms'] = 3;
  for (var i = 0; i < 16; i++) {
    final x = CarteCollection({'q': 'c$i', 'fr': 'Une carte au nom assez long $i', 'n': i}, i < 4 ? 'vivant' : albums[i % 5], 9 - i % 10);
    for (final l in languesDisponibles.keys) {
      x.marquerLangue(l);
    }
    c.cartes[x.id] = Possedee(x, '2026-12-20T10:00');
  }
  c.museeAvancer(maintenant.subtract(const Duration(hours: 12)));
  c.musee.ouverts = ouverts;
  for (var i = 0; i < posees; i++) {
    c.museePoser(i, 'c$i', maintenant.subtract(const Duration(hours: 12)));
  }
  cartes.col = c;
  cartes.maintenant = () => maintenant;
  cartes.museeActualiser();
}

Future<void> _montrer(WidgetTester t, Widget ecran, {bool sombre = false, double texte = 1}) async {
  t.view
    ..physicalSize = const Size(720, 1160)
    ..devicePixelRatio = 2;
  addTearDown(t.view.reset);
  await t.pumpWidget(MaterialApp(
      key: UniqueKey(),
      theme: ThemeData(brightness: sombre ? Brightness.dark : Brightness.light),
      builder: (context, enfant) => MediaQuery(
          data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(texte), disableAnimations: true), child: enfant!),
      home: ecran));
  await t.pump(const Duration(milliseconds: 600));
}

/// Attend la fin d'un mouvement sans attendre les décors qui bougent toujours.
Future<void> _attendre(WidgetTester t) async {
  for (var k = 0; k < 8; k++) {
    await t.pump(const Duration(milliseconds: 100));
  }
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await initializeDateFormatting();
    await _polices();
    await cartes.charger();
  });
  tearDown(() => etat.changerLangue('fr'));

  testWidgets('tout tient dans les 20 langues, en clair et en sombre', (t) async {
    for (final l in languesDisponibles.keys) {
      etat.changerLangue(l);
      for (final sombre in [false, true]) {
        for (final (nom, e) in [('musée', const EcranCollection(musee: true)), ('lots', const EcranLots(lot: 3)), ('mes cartes', const EcranCollection())]) {
          _preparer();
          await _montrer(t, e, sombre: sombre);
          expect(t.takeException(), isNull, reason: '$nom en $l');
        }
      }
      // les feuilles du bas
      for (final rang in [0, 4, 5, 6]) {
        _preparer(posees: 5);
        await _montrer(t, const EcranCollection(musee: true));
        if (rang >= 4) {
          await t.tap(find.bySemanticsLabel(tr('Salle {n}', n: 2)));
          await _attendre(t);
        }
        final zone = t.getRect(find.byType(PageView)), g = rang.isEven, h = rang % 4 < 2;
        await t.tapAt(Offset(zone.center.dx + (g ? -45 : 45), zone.top + zone.height * (h ? .32 : .7)));
        await _attendre(t);
        expect(find.byType(BottomSheet), findsOneWidget, reason: 'emplacement $rang en $l');
        expect(t.takeException(), isNull, reason: 'feuille de l’emplacement $rang en $l');
      }
      await _montrer(t, const EcranCollection(musee: true));
      ouvrirGainsMusee(t.element(find.byType(VueMusee)));
      await _attendre(t);
      expect(t.takeException(), isNull, reason: 'gains en $l');
    }
  });

  testWidgets('« Mes cartes » : tout est visible sans glisser, petits et grands téléphones, tablette', (t) async {
    for (final l in ['fr', 'de', 'ru', 'ar', 'hi', 'ja']) {
      etat.changerLangue(l);
      for (final (taille, texte) in [(const Size(360, 580), 1.0), (const Size(360, 580), 1.6), (const Size(412, 855), 1.0), (const Size(412, 855), 1.6), (const Size(800, 1220), 1.0)]) {
        _preparer();
        await _montrer(t, const EcranCollection(), texte: texte);
        t.view.physicalSize = taille * 2;
        await t.pump(const Duration(milliseconds: 100));
        expect(t.takeException(), isNull, reason: '$l $taille ×$texte');
        final pouvantGlisser = t.stateList<ScrollableState>(find.byType(Scrollable)).where((s) => s.position.maxScrollExtent > .5 || s.position.physics is! NeverScrollableScrollPhysics);
        expect(pouvantGlisser, isEmpty, reason: '$l $taille ×$texte : rien ne défile');
        final bas = t.getRect(find.text(tr('Les 118 éléments'))).bottom;
        expect(bas, lessThan(taille.height), reason: '$l $taille : la dernière catégorie est visible');
      }
    }
    await t.pump(const Duration(seconds: 5)); // la lecture en ligne des noms dans la langue
  });

  testWidgets('Onglet « Jouer » : tout est visible sans glisser (barre du bas et pub déjà retirées de la hauteur)', (t) async {
    await t.runAsync(() => jeux.assurerCharge(lire: (c) => File(c).readAsString()));
    for (final l in ['fr', 'de', 'ru', 'ar', 'hi', 'ja']) {
      etat.changerLangue(l);
      for (final (taille, texte) in [(const Size(360, 440), 1.0), (const Size(360, 480), 1.6), (const Size(360, 565), 1.6), (const Size(412, 700), 1.0), (const Size(412, 700), 1.6), (const Size(800, 1050), 1.0)]) {
        _preparer();
        await _montrer(t, const Scaffold(body: EcranJouer()), texte: texte);
        t.view.physicalSize = taille * 2;
        await t.pump(const Duration(milliseconds: 100));
        expect(t.takeException(), isNull, reason: '$l $taille ×$texte');
        expect(find.byType(Scrollable), findsNothing, reason: '$l $taille ×$texte : rien ne défile');
        expect(t.getSize(find.byType(CarteCollectionJouer)).height, greaterThan(110), reason: '$l $taille ×$texte');
        expect(t.getRect(find.byIcon(Icons.play_arrow_rounded)).bottom, lessThan(taille.height), reason: '$l $taille : le gros bouton est visible');
      }
    }
    // téléphone couché : on peut glisser, rien n'est écrasé
    await _montrer(t, const Scaffold(body: EcranJouer()));
    t.view.physicalSize = const Size(800, 300) * 2;
    await t.pump(const Duration(milliseconds: 100));
    expect(t.takeException(), isNull);
    expect(find.byType(Scrollable), findsWidgets);
  });

  testWidgets('textes agrandis dans les réglages du téléphone : rien ne casse', (t) async {
    for (final l in ['fr', 'de', 'ru', 'ar']) {
      etat.changerLangue(l);
      for (final e in [const EcranCollection(musee: true), const EcranLots(lot: 2), const Scaffold(body: SingleChildScrollView(child: LigneMusee()))]) {
        _preparer();
        await _montrer(t, e, texte: 1.6);
        expect(t.takeException(), isNull, reason: '${e.runtimeType} en $l');
      }
    }
    await t.pump(const Duration(seconds: 5));
  });

  testWidgets('récolter, ouvrir un emplacement, poser et retirer une carte', (t) async {
    _preparer();
    final avant = cartes.poussiere, attendu = cartes.col.musee.reserve.floor();
    expect(attendu, greaterThan(5));
    await _montrer(t, const EcranCollection(musee: true));
    final reste = cartes.col.musee.reserve - attendu; // la fraction de poussière n'est pas perdue
    await t.tap(find.text('Récolter $attendu'));
    await _attendre(t);
    expect(cartes.poussiere, avant + attendu);
    expect(find.text('Récolter'), findsOneWidget);

    // salle 2 : 5e emplacement occupé, 6e libre, 7e à ouvrir
    await t.tap(find.bySemanticsLabel('Salle 2'));
    await _attendre(t);
    await t.tap(find.bySemanticsLabel('Ouvrir un emplacement').first);
    await _attendre(t);
    await t.tap(find.text('Ouvrir').last);
    await _attendre(t);
    expect(cartes.col.musee.ouverts, 7);
    expect(cartes.poussiere, avant + attendu - prixEmplacements[3]);

    await t.tap(find.bySemanticsLabel('Poser une carte').first);
    await _attendre(t);
    await t.tap(find.text('Remplir avec mes meilleures cartes'));
    await _attendre(t);
    expect(cartes.col.musee.nombre, 7);

    // une heure plus tard, la réserve a monté toute seule
    maintenant = maintenant.add(const Duration(hours: 1));
    await t.pump(const Duration(seconds: 1));
    expect(cartes.col.musee.reserve, closeTo(reste + cartes.col.museeParJour / 24, .01));

    await t.tap(find.bySemanticsLabel('Salle 1'));
    await _attendre(t);
    final zone = t.getRect(find.byType(PageView));
    await t.tapAt(Offset(zone.center.dx - 45, zone.top + zone.height * .32));
    await _attendre(t);
    await t.tap(find.text('Retirer'));
    await _attendre(t);
    expect(cartes.col.musee.places[0], isNull);
  });

  testWidgets('sans assez de poussière, un lot ne s’achète pas', (t) async {
    _preparer(poussiere: 90);
    await _montrer(t, const EcranLots(lot: 0));
    expect(find.text('Il te manque 10 ✦'), findsOneWidget);
    await t.tap(find.text('Il te manque 10 ✦'));
    await _attendre(t);
    expect((cartes.poussiere, cartes.col.total), (90, 16));
  });

  testWidgets('une carte précise s’achète depuis sa fiche', (t) async {
    _preparer(poussiere: 850);
    final c = CarteCollection({'q': 'zz', 'fr': 'Carte choisie', 'n': 1, 'lq': ['fr']}, 'matiere', 5);
    await _montrer(t, EcranFicheCarte(carte: c));
    await t.tap(find.text('Acheter pour 800 ✦'));
    await _attendre(t);
    expect((cartes.poussiere, cartes.col.cartes.containsKey('zz')), (50, true));
    expect(find.text('Elle est dans ta collection !'), findsOneWidget);
    expect(find.textContaining('Acheter pour'), findsNothing);
  });
}
