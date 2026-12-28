// Disposition du 29/12/2026 : quatre boutons en bas (Actualités, Événements, Jouer, Réglages), deux gros onglets en haut,
// et peu d'icônes à côté de la flamme. Tout doit tenir sur un petit téléphone, en grande écriture et dans chaque langue.
//
// Pour regarder : IMAGES=/dossier POLICES=/dossier/ttf flutter test test/disposition_onglets_test.dart
// (CAS=/fichier.json : les vrais résumés au lieu des cas inventés)
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:novum/a_venir.dart';
import 'package:novum/accueil_magazine.dart';
import 'package:novum/carte.dart' show CarteAvancee;
import 'package:novum/coquille.dart';
import 'package:novum/etat.dart';
import 'package:novum/evenements.dart';
import 'package:novum/favoris.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/serie.dart';
import 'package:novum/fils.dart';
import 'package:novum/langues.dart';
import 'package:novum/modele.dart';
import 'package:novum/navigation.dart';
import 'package:novum/onglets.dart';
import 'package:novum/passe/passe.dart';
import 'package:novum/recherche.dart';
import 'package:novum/reglages.dart';
import 'package:shared_preferences/shared_preferences.dart';

final _images = Platform.environment['IMAGES'], _dossierPolices = Platform.environment['POLICES'];
final _cle = GlobalKey();

Future<void> _polices() async {
  final dossier = '${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts';
  final roboto = File('$dossier/Roboto-Bold.ttf');
  for (final nom in ['Figtree', 'BricolageGrotesque', 'Fraunces', 'BeVietnamPro', 'Onest', 'Vazirmatn', 'Mukta', 'HindSiliguri']) {
    for (final g in ['regular', '500', '600', '700', '800']) {
      final vraie = File('$_dossierPolices/${nom}_$g.ttf');
      final f = _dossierPolices != null && vraie.existsSync() ? vraie : roboto;
      if (!f.existsSync()) return;
      await (FontLoader('${nom}_$g')..addFont(Future.value(ByteData.sublistView(f.readAsBytesSync())))).load();
    }
  }
  final icones = File('$dossier/MaterialIcons-Regular.otf');
  if (icones.existsSync()) await (FontLoader('MaterialIcons')..addFont(Future.value(ByteData.sublistView(icones.readAsBytesSync())))).load();
}

Future<void> _montrer(WidgetTester t, {double l = 360, double h = 740, bool sombre = false, double texte = 1, bool rtl = false}) async {
  t.view
    ..physicalSize = Size(l * 2, h * 2)
    ..devicePixelRatio = 2;
  addTearDown(t.view.reset);
  await t.pumpWidget(RepaintBoundary(
    key: _cle,
    child: MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(brightness: sombre ? Brightness.dark : Brightness.light, scaffoldBackgroundColor: sombre ? paletteSombre.fond : paletteClaire.fond),
      builder: (context, enfant) => MediaQuery(
          data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(texte), disableAnimations: true),
          child: Directionality(textDirection: rtl ? TextDirection.rtl : TextDirection.ltr, child: enfant!)),
      home: Coquille(key: UniqueKey()),
    ),
  ));
  await _attendre(t);
}

Future<void> _attendre(WidgetTester t) async {
  for (var i = 0; i < 6; i++) {
    await t.pump(const Duration(milliseconds: 250));
  }
}

Future<void> _image(WidgetTester t, String nom) async {
  if (_images == null) return;
  filsAvancees.horsLigne.clear(); // pas de réseau dans les tests : sans le bandeau, l'image est celle de tous les jours
  evenementsAVenir.horsLigne = evenementsPasses.horsLigne = false;
  (_cle.currentContext! as Element).visitChildren(_reconstruire);
  await t.pump(const Duration(milliseconds: 50));
  await t.runAsync(() async {
    final i = await (_cle.currentContext!.findRenderObject()! as RenderRepaintBoundary).toImage(pixelRatio: 2);
    final o = await i.toByteData(format: ui.ImageByteFormat.png);
    File('$_images/$nom.png').writeAsBytesSync(o!.buffer.asUint8List());
  });
}

void _reconstruire(Element e) {
  e.markNeedsBuild();
  e.visitChildren(_reconstruire);
}

Finder _bas(String texte) => find.descendant(of: find.byType(NavigationBar), matching: find.text(texte));
Finder _haut(String texte) => find.descendant(of: find.byType(OngletsHaut), matching: find.text(texte));

Future<void> _fin(WidgetTester t) async {
  await t.pumpWidget(const SizedBox());
  await t.pump(const Duration(seconds: 1));
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    final auj = DateTime.now();
    SharedPreferences.setMockInitialValues({});
    await initializeDateFormatting();
    await _polices();
    await cartes.charger(); // son minuteur vit autant que l'appli : créé ici, il ne compte pas pour un test
    final d = jsonDecode(File('test/donnees/disposition.json').readAsStringSync()) as Map;
    for (final fil in ['science', 'tech']) {
      filsAvancees.fils[fil] = [
        for (final a in d['avancees'] as List)
          if (a['feed'] == fil) Avancee.depuisJson({...Map<String, dynamic>.from(a as Map), 'created_at': auj.toIso8601String(), 'published_at': auj.toIso8601String()})
      ];
    }
    // Les dates suivent le jour du test : toujours à venir.
    var n = 1;
    evenementsAVenir.liste = [
      for (final e in d['evenements'] as List)
        Evenement.depuisJson({...Map<String, dynamic>.from(e as Map), 'event_date': auj.add(Duration(days: n += 2)).toIso8601String().substring(0, 10), 'event_end': null, 'precision': 'jour'})
    ];
    final cas = jsonDecode(File(Platform.environment['CAS'] ?? 'test/donnees/bilans_varies.json').readAsStringSync()) as List;
    evenementsPasses.liste = [
      for (final (i, c) in cas.take(12).indexed)
        Evenement.depuisJson({
          'id': c['cas'], 'title': c['bilan']['titre'], 'type': c['type'], 'family': c['family'], 'feed': i.isEven ? 'science' : 'tech',
          'event_date': auj.subtract(Duration(days: i + 1)).toIso8601String().substring(0, 10), 'precision': 'jour', 'source_url': 'https://exemple.org', 'source_name': 'Exemple', 'statut': 'prevu',
          'blocs': [{...Map<String, dynamic>.from(c['bilan'] as Map), 'date': auj.subtract(Duration(days: i + 1)).toIso8601String().substring(0, 10), 'fin': '', 'precision': 'jour'}],
        })
    ];
  });
  setUp(() {
    etat.changerLangue('fr');
    // Douze jours de lecture d'affilée : la flamme est affichée, avec un nombre à deux chiffres.
    final m = journal.maintenant();
    for (var i = 0; i < 12; i++) {
      journal.parJour[cleJour(DateTime(m.year, m.month, m.day - i))] = {'lecture': 1};
    }
  });

  testWidgets('quatre boutons en bas, et chacun de ses onglets', (t) async {
    await _montrer(t);
    expect(find.byType(NavigationDestination), findsNWidgets(4));
    expect(_bas('Favoris'), findsNothing);
    expect(find.byType(PastilleSerie).hitTestable(), findsOneWidget);
    await _image(t, 'fr_1_actualites');
    await t.tap(_haut('Technologies'));
    await _attendre(t);
    await _image(t, 'fr_2_technologies');
    await t.tap(_bas('Événements'));
    await _attendre(t);
    expect(find.byType(LigneEvenement).hitTestable(), findsWidgets);
    await _image(t, 'fr_3_a_venir');
    await t.tap(_haut('Passé'));
    await _attendre(t);
    expect(find.byType(CartePassee).hitTestable(), findsWidgets);
    await _image(t, 'fr_4_passe');
    await _fin(t);
  });

  testWidgets('le filtre vaut pour À venir et Passé', (t) async {
    debugDisableShadows = _images == null;
    await _montrer(t, h: 1600);
    await t.tap(_bas('Événements'));
    await _attendre(t);
    await t.tap(find.byType(BoutonFiltre));
    await _attendre(t);
    await _image(t, 'fr_5_filtre');
    await t.tap(find.descendant(of: find.byType(PopupMenuItem<String>), matching: find.text('Sciences')));
    await _attendre(t);
    expect([for (final w in t.widgetList<LigneEvenement>(find.byType(LigneEvenement))) w.e.fil], everyElement('science'));
    await t.tap(_haut('Passé'));
    await _attendre(t);
    expect([for (final w in t.widgetList<CartePassee>(find.byType(CartePassee))) w.e.fil], everyElement('science'));
    await _fin(t);
    debugDisableShadows = true;
  });

  testWidgets('Favoris s’ouvre par le marque-page, et on revient', (t) async {
    await _montrer(t);
    await t.tap(_bas('Actualités'));
    await _attendre(t);
    await t.tap(find.byTooltip('Favoris'));
    await _attendre(t);
    expect(find.byType(EcranFavoris), findsOneWidget);
    await _image(t, 'fr_6_favoris');
    await t.tap(find.byType(BackButton));
    await _attendre(t);
    expect(find.byType(EcranFavoris), findsNothing);
    await _fin(t);
  });

  testWidgets('un événement se garde depuis sa page, et se retrouve dans Favoris', (t) async {
    await _montrer(t);
    await t.tap(_bas('Événements'));
    await _attendre(t);
    final e = t.widget<LigneEvenement>(find.byType(LigneEvenement).first).e;
    await t.tap(find.byType(LigneEvenement).first);
    await _attendre(t);
    await t.tap(find.byTooltip('Ajouter aux favoris'));
    await _attendre(t);
    expect(etat.estEvenementFavori(e.id), isTrue);
    await _image(t, 'fr_7_page');
    await t.tap(find.byTooltip('Retour'));
    await _attendre(t);
    // Un événement passé, par un appui long sur sa carte.
    await t.tap(_haut('Passé'));
    await _attendre(t);
    final f = t.widget<CartePassee>(find.byType(CartePassee).first).e;
    await t.longPress(find.byType(CartePassee).first);
    await _attendre(t);
    expect(etat.estEvenementFavori(f.id), isTrue);
    await t.pump(const Duration(seconds: 6));
    await t.tap(find.byType(CartePassee).first);
    await _attendre(t);
    await _image(t, 'fr_8_page_passee');
    await t.tap(find.byTooltip('Retour'));
    await _attendre(t);
    await t.tap(find.byTooltip('Favoris'));
    await _attendre(t);
    expect(find.text('2 événements gardés sur ce téléphone'), findsOneWidget);
    expect(find.descendant(of: find.byType(EcranFavoris), matching: find.byType(LigneEvenement)), findsOneWidget);
    expect(find.descendant(of: find.byType(EcranFavoris), matching: find.byType(CartePassee)), findsOneWidget);
    await _image(t, 'fr_9_favoris');
    await t.tap(find.byType(BackButton));
    await _attendre(t);
    etat.basculerEvenementFavori(e.id, e.brut);
    etat.basculerEvenementFavori(f.id, f.brut);
    expect(etat.evenementsFavoris, isEmpty);
    await _fin(t);
  });

  test('un événement gardé suit sa nouvelle date, puis passe dans « Passé »', () {
    String jour(int n) => aujourdhuiParis().add(Duration(days: n)).toIso8601String().substring(0, 10);
    final ligne = {'id': 'x1', 'title': 'Essai', 'type': 'lancement', 'family': 'space', 'feed': 'science', 'event_date': jour(3), 'statut': 'prevu'};
    etat.basculerEvenementFavori('x1', ligne);
    expect(evenementsGardes().aVenir.single.jours, 3);
    etat.mettreAJourEvenementsFavoris([{...ligne, 'event_date': jour(8)}, {...ligne, 'id': 'autre'}]);
    expect(evenementsGardes().aVenir.single.jours, 8);
    etat.mettreAJourEvenementsFavoris([{...ligne, 'event_date': jour(-2)}]);
    expect(evenementsGardes().aVenir, isEmpty);
    expect(evenementsGardes().passes.single.id, 'x1');
    etat.basculerEvenementFavori('x1', ligne);
    expect(etat.evenementsFavoris, isEmpty);
  });

  testWidgets('les événements gardés sont relus à l’ouverture suivante', (t) async {
    final e = evenementsPasses.liste!.first;
    final avant = EtatApp();
    await avant.charger();
    avant.basculerEvenementFavori(e.id, e.brut);
    final apres = EtatApp();
    await apres.charger();
    final relu = Evenement.depuisJson(apres.evenementsFavoris.single);
    expect((relu.id, relu.bilan?.titre), (e.id, e.bilan?.titre));
    avant.basculerEvenementFavori(e.id, e.brut);
    await t.pump(const Duration(seconds: 5));
  });

  testWidgets('la recherche des événements ne montre que des événements, à venir et passés', (t) async {
    await _montrer(t, h: 1600);
    await t.tap(_bas('Événements'));
    await _attendre(t);
    await t.tap(find.byTooltip('Rechercher'));
    await _attendre(t);
    expect(find.text('Rechercher un événement'), findsOneWidget);
    await _image(t, 'fr_10_recherche');
    final a = evenementsAVenir.prochains().first, b = evenementsPasses.visibles().first;
    for (final e in [a, b]) {
      final titre = e.bilan?.titre ?? e.titre;
      // Le mot le plus long du titre, sans accent ni majuscule.
      final mot = sansAccents((titre.split(RegExp(r"[^\p{L}]+", unicode: true))..sort((x, y) => y.length - x.length)).first);
      await t.enterText(find.byType(TextField), mot);
      await _attendre(t);
      final trouves = [
        for (final w in t.widgetList<LigneEvenement>(find.byType(LigneEvenement))) w.e.id,
        for (final w in t.widgetList<CartePassee>(find.byType(CartePassee))) w.e.id,
      ];
      expect(trouves, contains(e.id), reason: mot);
      expect(find.byType(CarteAvancee), findsNothing);
    }
    await t.enterText(find.byType(TextField), 'satellites');
    await _attendre(t);
    expect([for (final w in t.widgetList<LigneEvenement>(find.byType(LigneEvenement))) w.e.titre], contains(contains('satellite météo')));
    await _image(t, 'fr_11_resultats');
    await t.enterText(find.byType(TextField), 'zzzzzz');
    await _attendre(t);
    expect(find.text('Aucun événement trouvé'), findsOneWidget);
    // Par domaine : tous ses événements, puis on enlève le filtre.
    await t.enterText(find.byType(TextField), '');
    await _attendre(t);
    await t.tap(find.widgetWithText(InputChip, tr(a.fam.nom)));
    await _attendre(t);
    final vus = [
      for (final w in t.widgetList<LigneEvenement>(find.byType(LigneEvenement))) w.e.famille,
      for (final w in t.widgetList<CartePassee>(find.byType(CartePassee))) w.e.famille,
    ];
    expect(vus, isNotEmpty);
    expect(vus, everyElement(a.famille));
    await _image(t, 'fr_12_domaine');
    await t.tap(find.byIcon(Icons.close_rounded));
    await _attendre(t);
    expect(find.text('PAR DOMAINE'), findsOneWidget);
    await t.tap(find.text('Annuler'));
    await _attendre(t);
    await _fin(t);
  });

  testWidgets('la recherche des Actualités montre toujours les avancées et les événements', (t) async {
    await _montrer(t, h: 3000);
    await t.tap(_bas('Actualités'));
    await _attendre(t);
    await t.tap(find.byTooltip('Rechercher'));
    await _attendre(t);
    expect(find.text('Rechercher une avancée'), findsOneWidget);
    await t.enterText(find.byType(TextField), 'de');
    await _attendre(t);
    expect(find.byType(CarteAvancee), findsWidgets);
    expect(find.byType(LigneEvenement), findsWidgets);
    await t.tap(find.text('Annuler'));
    await _attendre(t);
    await _fin(t);
  });

  testWidgets('« Tout voir » de la rubrique À venir mène aux Événements, avec le même filtre', (t) async {
    await _montrer(t);
    filDemande = 'tech';
    demandeOngletEvenements.value++;
    await _attendre(t);
    expect(find.byType(EcranEvenements).hitTestable(), findsOneWidget);
    expect(t.widget<BoutonFiltre>(find.byType(BoutonFiltre)).fil, 'tech');
    await _fin(t);
  });

  testWidgets('« Personnaliser l’accueil » reste accessible en bas du fil', (t) async {
    await _montrer(t, h: 6000);
    await t.tap(_bas('Actualités'));
    await _attendre(t);
    expect(find.descendant(of: find.byType(EcranMagazine), matching: find.text('Personnaliser l’accueil')), findsOneWidget);
    await _fin(t);
  });

  for (final langue in languesDisponibles.keys) {
    testWidgets('rien ne déborde : $langue', (t) async {
      etat.changerLangue(langue);
      final rtl = langue == 'ar' || langue == 'ur';
      for (final (l, texte, sombre) in [(320.0, 1.0, false), (360.0, 1.0, true), (320.0, 1.3, false)]) {
        await _montrer(t, l: l, texte: texte, sombre: sombre, rtl: rtl);
        await t.tap(_bas(tr(texteOngletActualites)));
        await _attendre(t);
        final nom = '${langue}_${l.toInt()}_${(texte * 10).toInt()}${sombre ? '_sombre' : ''}';
        if (['de', 'ar', 'fr', 'nl'].contains(langue)) await _image(t, '${nom}_a');
        await t.tap(_bas(tr(texteOngletEvenements)));
        await _attendre(t);
        if (['de', 'ar', 'fr', 'nl'].contains(langue)) await _image(t, '${nom}_e');
        final gardes = [evenementsAVenir.prochains().first, evenementsPasses.visibles().first];
        for (final e in gardes) {
          etat.basculerEvenementFavori(e.id, e.brut);
        }
        await t.tap(find.byTooltip(tr('Rechercher')));
        await _attendre(t);
        expect(find.byType(EcranRechercheMag), findsOneWidget);
        if (['de', 'ar', 'fr', 'nl'].contains(langue)) await _image(t, '${nom}_r');
        await t.tap(find.text(tr(texteAnnuler)));
        await _attendre(t);
        await t.tap(find.byTooltip(tr(texteOngletFavoris)));
        await _attendre(t);
        expect(find.byType(EcranFavoris), findsOneWidget);
        if (['de', 'ar', 'fr', 'nl'].contains(langue)) await _image(t, '${nom}_f');
        for (final e in gardes) {
          etat.basculerEvenementFavori(e.id, e.brut);
        }
        await _attendre(t); // l'écran vide tient aussi
        await t.tap(find.byType(BackButton));
        await _attendre(t);
      }
      await _fin(t);
    });
  }
}
