// Onglet « Passé » (28/12/2026) : la page d'un événement s'assemble selon ce qu'il y a à montrer. Une quarantaine de cas
// très différents (test/donnees/bilans_varies.json, relus aussi par agent/test_bilans.py ; certains sont inventés) doivent
// tenir à l'écran partout : petit téléphone, grande écriture, thème sombre, texte plus long, écriture de droite à gauche.
//
// Pour regarder les pages : IMAGES=/dossier POLICES=/dossier/ttf flutter test test/passe_test.dart
// CAS=/fichier.json : d'autres pages que celles du fichier (les vraies, avant de les publier).
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:novum/a_venir.dart';
import 'package:novum/etat.dart';
import 'package:novum/langues.dart';
import 'package:novum/modele.dart' show traductionsAgent;
import 'package:novum/passe/bilan.dart';
import 'package:novum/passe/dessins.dart';
import 'package:novum/passe/morceaux.dart';
import 'package:novum/passe/passe.dart';
import 'package:novum/reglages.dart';
import 'package:shared_preferences/shared_preferences.dart';

final _images = Platform.environment['IMAGES'], _dossierPolices = Platform.environment['POLICES'];

Future<void> _polices() async {
  final roboto = File('${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/Roboto-Bold.ttf');
  for (final nom in ['Figtree', 'BricolageGrotesque', 'BeVietnamPro', 'Onest', 'Vazirmatn', 'Mukta', 'HindSiliguri']) {
    for (final g in ['regular', '500', '600', '700', '800']) {
      final vraie = File('$_dossierPolices/${nom}_$g.ttf');
      final f = _dossierPolices != null && vraie.existsSync() ? vraie : roboto;
      if (!f.existsSync()) return;
      await (FontLoader('${nom}_$g')..addFont(Future.value(ByteData.sublistView(f.readAsBytesSync())))).load();
    }
  }
  final icones = File('${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf');
  if (icones.existsSync()) {
    await (FontLoader('MaterialIcons')..addFont(Future.value(ByteData.sublistView(icones.readAsBytesSync())))).load();
  }
}

final List<Map<String, dynamic>> _cas =
    [for (final x in jsonDecode(File(Platform.environment['CAS'] ?? 'test/donnees/bilans_varies.json').readAsStringSync()) as List) Map<String, dynamic>.from(x as Map)];

Evenement _evenement(Map<String, dynamic> c, {String? statut}) => Evenement.depuisJson({
      'id': c['cas'],
      'title': 'Titre d’avant : ${c['cas']}',
      'type': c['type'],
      'family': c['family'],
      'feed': c['feed'],
      'event_date': c['bilan']?['date'] ?? c['event_date'],
      'event_end': c['bilan']?['fin'],
      'precision': c['bilan']?['precision'] ?? 'jour',
      'source_url': 'https://exemple.org',
      'source_name': 'Exemple',
      'statut': statut ?? 'prevu',
      'blocs': [
        {'cle': 'chapo', 'texte': 'Ce qui était prévu.'},
        if (c['bilan'] != null) c['bilan'],
      ],
    });

Iterable<String> _textes(Object? x) sync* {
  if (x is String) yield x;
  if (x is List) for (final y in x) yield* _textes(y);
  if (x is Map) for (final y in x.values) yield* _textes(y);
}

final _cle = GlobalKey();

Future<void> _montrer(WidgetTester t, Widget ecran, {double l = 360, double h = 2600, bool sombre = false, double texte = 1, bool rtl = false}) async {
  t.view
    ..physicalSize = Size(l * 2, h * 2)
    ..devicePixelRatio = 2;
  addTearDown(t.view.reset);
  await t.pumpWidget(RepaintBoundary(
    key: _cle,
    child: MaterialApp(
        key: UniqueKey(),
        debugShowCheckedModeBanner: false,
        theme: ThemeData(brightness: sombre ? Brightness.dark : Brightness.light, scaffoldBackgroundColor: sombre ? paletteSombre.fond : paletteClaire.fond),
        builder: (context, enfant) => MediaQuery(
            data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(texte), disableAnimations: true),
            child: Directionality(textDirection: rtl ? TextDirection.rtl : TextDirection.ltr, child: enfant!)),
        home: ecran),
  ));
  await t.pump(const Duration(milliseconds: 300));
}

Future<void> _image(WidgetTester t, String nom) async {
  if (_images == null) return;
  await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 60)));
  await t.pump(const Duration(milliseconds: 100));
  await t.runAsync(() async {
    final i = await (_cle.currentContext!.findRenderObject()! as RenderRepaintBoundary).toImage(pixelRatio: 1.5);
    final o = await i.toByteData(format: ui.ImageByteFormat.png);
    File('$_images/$nom.png').writeAsBytesSync(o!.buffer.asUint8List());
  });
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await initializeDateFormatting();
    await _polices();
  });
  tearDown(() => etat.changerLangue('fr'));

  test('les cas couvrent toutes les formes', () {
    final vues = {for (final c in _cas) for (final m in c['bilan']['morceaux'] as List) m['forme']};
    expect(vues, Morceau.formes);
    for (final c in _cas) {
      final b = _evenement(c).bilan!;
      expect(b.morceaux.length, (c['bilan']['morceaux'] as List).length, reason: c['cas'] as String);
      expect([for (final m in b.morceaux) m.forme], [for (final m in c['bilan']['morceaux'] as List) m['forme']], reason: c['cas'] as String);
      expect(dessins, contains(b.dessin));
    }
  });

  test('un morceau abîmé ou inconnu ne casse rien', () {
    expect(Morceau.lire(null), isNull);
    expect(Morceau.lire({'forme': 'etapes', 'items': 'rien'}), isNull);
    expect(Morceau.lire({'forme': 'parts', 'items': [{'t': 'pour', 'v': '22'}, {'t': 'contre', 'v': '5'}]})!.forme, 'fiche');
    expect(Morceau.lire({'forme': 'courbe', 'items': [{'t': '2020', 'n': 1}, {'t': '2021', 'n': 2}]})!.forme, 'fiche');
    expect(Morceau.lire({'forme': 'jauge', 'v': '7,6', 'n': 7.6, 'min': 0, 'max': 0})!.forme, 'chiffres');
    expect(Morceau.lire({'forme': 'hologramme', 'items': [{'t': 'a', 'v': 'b'}]})!.forme, 'fiche');
    expect(Morceau.lire({'forme': 'hologramme', 'd': 'Un texte.'})!.forme, 'texte');
    expect(Morceau.lire({'forme': 'hologramme'}), isNull);
    expect(Bilan.lire({'cle': 'bilan', 'titre': 'Sans résumé'}), isNull);
    expect(Bilan.dansBlocs([{'cle': 'bilan', 'titre': 'T', 'texte': 'R', 'morceaux': [3, null, {'forme': 4}], 'sources': 'x', 'date': 'hier'}])!.morceaux, isEmpty);
  });

  test('chaque couleur de domaine porte un texte blanc lisible', () {
    for (final f in familles.values) {
      expect(1.05 / (fondLisible(f.couleur).computeLuminance() + .05), greaterThan(4.5), reason: f.nom);
    }
  });

  test('ce qui va dans « Passé » et dans « À venir »', () {
    final auj = aujourdhuiParis();
    String j(int n) => auj.add(Duration(days: n)).toIso8601String().substring(0, 10);
    Evenement e(String id, String date, {String? fin, String statut = 'prevu', String precision = 'jour', String? fiche, Object? blocs}) =>
        Evenement.depuisJson({'id': id, 'title': id, 'type': 'evenement', 'family': 'space', 'event_date': date, 'event_end': fin, 'statut': statut,
          'precision': precision, 'advance_id': fiche, 'blocs': blocs});
    const bilan = [{'cle': 'bilan', 'titre': 'T', 'texte': 'R'}];
    final mois = '${auj.year}-${'${auj.month}'.padLeft(2, '0')}-01';
    final tous = [
      e('demain', j(1)), e('ce mois-ci', mois, precision: 'mois'), e('salon en cours', j(-9), fin: j(1)), e('annulé plus tard', j(5), statut: 'annule'),
      e('hier', j(-1)), e('hier avec résumé', j(-1), blocs: bilan), e('vieux sans rien', j(-30)), e('vieux avec résumé', j(-300), blocs: bilan),
      e('fusée partie', j(0), statut: 'lance'), e('fiche en avance', j(2), fiche: 'x'), e('résumé du jour', j(0), blocs: bilan),
      e('doublon', j(-3), blocs: [{'cle': 'bilan', 'masque': true}]), e('annulé', j(-20), statut: 'annule'),
    ];
    expect({for (final x in tous) if (!x.passe) x.id}, {'demain', 'ce mois-ci', 'salon en cours', 'annulé plus tard'});
    expect([for (final x in EvenementsPasses.trier([...tous, ...tous])) x.id],
        ['fiche en avance', 'fusée partie', 'résumé du jour', 'hier', 'hier avec résumé', 'annulé', 'vieux avec résumé']);
  });

  for (final (nom, l, sombre, texte, langue) in [
    ('clair', 390.0, false, 1.0, 'fr'),
    ('sombre-petit', 320.0, true, 1.0, 'fr'),
    ('grande-ecriture', 360.0, false, 1.7, 'fr'),
    ('allemand-long', 340.0, false, 1.15, 'de'),
    ('arabe', 360.0, true, 1.0, 'ar'),
  ]) {
    testWidgets('chaque page et chaque carte tiennent : $nom', (t) async {
      etat.changerLangue(langue);
      if (langue != 'fr') {
        // Textes 45 % plus longs qu'en français, ou dans une autre écriture (mots inventés : seule la place compte).
        final d = traductionsAgent.putIfAbsent(langue, () => {});
        for (final x in _textes([for (final c in _cas) c['bilan']])) {
          d[x] = langue == 'de'
              ? (x.length < 4 ? x : '$x ${x.substring(0, (x.length * .45).round())}')
              : x.replaceAllMapped(RegExp(r'\p{L}+', unicode: true), (m) => 'مرحبابكمفيالعالم'.substring(0, m[0]!.length.clamp(1, 15)));
        }
      }
      for (final (i, c) in _cas.indexed) {
        final e = _evenement(c);
        await _montrer(t, EcranBilan(evenement: e), l: l, h: texte > 1.5 ? 4200 : 2400, sombre: sombre, texte: texte, rtl: langue == 'ar');
        expect(t.takeException(), isNull, reason: 'page « ${c['cas']} »');
        // Écriture agrandie (réglage du téléphone) ou non, tout le résumé est là, sans « … ».
        expect(find.byType(VueMorceau), findsNWidgets(e.bilan!.morceaux.length), reason: 'page « ${c['cas']} »');
        await _image(t, '$nom-${'$i'.padLeft(2, '0')}');
      }
      await _montrer(t, Scaffold(body: ListView(padding: const EdgeInsets.all(16), children: [for (final c in _cas) Padding(padding: const EdgeInsets.only(bottom: 12), child: CartePassee(_evenement(c)))])),
          l: l, h: 12000, sombre: sombre, texte: texte, rtl: langue == 'ar');
      expect(t.takeException(), isNull, reason: 'cartes');
      await _image(t, '$nom-cartes');
    });
  }

  testWidgets('les textes fixes tiennent dans les 20 langues', (t) async {
    final hier = aujourdhuiParis().subtract(const Duration(days: 1)).toIso8601String().substring(0, 10);
    for (final langue in languesDisponibles.keys) {
      etat.changerLangue(langue);
      final rtl = langue == 'ar' || langue == 'ur';
      await _montrer(t, EcranBilan(evenement: _evenement(_cas.first)), l: 320, rtl: rtl);
      expect(t.takeException(), isNull, reason: 'page en $langue');
      await _montrer(t, Scaffold(body: ListView(children: [
        for (final s in ['prevu', 'lance', 'echec', 'annule']) CartePassee(_evenement({'cas': s, 'type': 'lancement', 'family': 'space', 'event_date': hier}, statut: s)),
      ])), l: 320, rtl: rtl);
      expect(t.takeException(), isNull, reason: 'cartes sans résumé en $langue');
    }
  });
}
