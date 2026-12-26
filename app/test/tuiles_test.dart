// Interface « Grandes tuiles » (22/12/2026) : toutes les questions des deux jeux, en français et en anglais, tiennent
// à l'écran d'un petit téléphone (360 × 640, bandeau de pub compris) sans défiler ni couper un texte.
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/jeux/ecran_jeux.dart';
import 'package:novum/fidelite/jeux/jeux_logique.dart';
import 'package:novum/fidelite/jeux/tuiles.dart';
import 'package:novum/langues.dart';
import 'package:intl/date_symbol_data_local.dart';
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

/// Pub simulée (60 points) sous un téléphone de 640 de haut.
Future<void> _montrer(WidgetTester t, Widget ecran, {double texte = 1}) => t.pumpWidget(MaterialApp(
    key: UniqueKey(),
    home: MediaQuery(
        data: MediaQueryData(size: const Size(360, 580), textScaler: TextScaler.linear(texte)), child: ecran)));

/// Chaque texte a toute sa place : dans sa tuile, dans l'écran, rien de coupé.
void _rienDeCoupe(WidgetTester t, String quoi, {double min = 11}) {
  expect(t.takeException(), isNull, reason: quoi);
  expect(find.byType(Scrollable).evaluate(), isEmpty, reason: '$quoi : rien ne défile');
  for (final e in find.byType(TuileReponse).evaluate()) {
    final tuile = e.renderObject! as RenderBox;
    void voir(Element x) {
      final r = x.renderObject;
      if (r is RenderParagraph) {
        final place = r.localToGlobal(Offset.zero, ancestor: tuile) & r.size;
        expect(place.top >= 0 && place.bottom <= tuile.size.height && place.left >= 0 && place.right <= tuile.size.width, isTrue,
            reason: '$quoi : « ${r.text.toPlainText()} » dépasse de sa tuile');
        expect(r.computeMaxIntrinsicHeight(r.size.width), lessThanOrEqualTo(r.size.height + .5), reason: '$quoi : texte coupé');
      }
      x.visitChildren(voir);
    }

    e.visitChildren(voir);
    expect((e.widget as TuileReponse).taille, greaterThanOrEqualTo(min), reason: '$quoi : réponses trop petites');
  }
  for (final e in find.byType(QuestionEnGrand).evaluate()) {
    final r = find.descendant(of: find.byElementPredicate((x) => x == e), matching: find.byType(RichText)).evaluate().first.renderObject! as RenderParagraph;
    expect(r.computeMaxIntrinsicHeight(r.size.width), lessThanOrEqualTo(r.size.height + .5), reason: '$quoi : question coupée');
    expect(r.text.style!.fontSize, greaterThanOrEqualTo(min + 2), reason: '$quoi : question trop petite');
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await initializeDateFormatting();
    await _polices();
    await jeux.assurerCharge(lire: (c) => File(c).readAsString());
  });
  tearDown(() {
    jeux.chiffre.clear();
    jeux.quiz.clear();
    etat.langueChoisie = 'fr';
  });

  for (final langue in ['fr', 'en']) {
    for (final resultat in [false, true]) {
      testWidgets('toutes les questions tiennent à l’écran ($langue, ${resultat ? 'résultats' : 'questions'})', (t) async {
        t.view.physicalSize = const Size(360, 580);
        t.view.devicePixelRatio = 1;
        addTearDown(t.view.reset);
        etat.langueChoisie = langue;
        jeux.maintenant = () => DateTime(2027, 5, 1, 10);
        final toutes = jeux.donnees!;
        for (var i = 0; i < toutes.quiz.length; i += resultat ? 6 : 1) {
          final q = toutes.quiz[i], c = i < toutes.chiffres.length ? toutes.chiffres[i] : null;
          jeux.donnees = DonneesJeux([if (c != null) c], {'x': [q]}); // la seule question qui reste
          jeux.chiffre.clear();
          jeux.quiz.clear();
          if (resultat) jeux.quiz[jeux.aujourdhui] = ReponseQuiz(q.id, (q.texte(langue).bonne + 1) % 4, false);
          await _montrer(t, const EcranJeux(onglet: 1));
          await t.pump(const Duration(seconds: 1));
          _rienDeCoupe(t, '${q.id} $langue');
          if (c != null) {
            if (resultat) jeux.chiffre[jeux.aujourdhui] = PartieChiffre(c.id, c.reponse, 100);
            await _montrer(t, const EcranJeux());
            await t.pump(const Duration(seconds: 2));
            _rienDeCoupe(t, '${c.id} $langue');
          }
        }
        jeux.donnees = toutes;
        jeux.arreterTemps();
      });
    }
  }

  // Les questions traduites à l'avance : les plus longues de chaque langue (NOMBRE=60 pour en voir plus, LANGUES=de,ru).
  final choisies = Platform.environment['LANGUES']?.split(',') ?? languesDisponibles.keys.where((l) => l != 'fr' && l != 'en').toList();
  for (final langue in choisies) {
    testWidgets('les questions les plus longues tiennent à l’écran ($langue)', (t) async {
      t.view.physicalSize = const Size(360, 580);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      etat.langueChoisie = langue;
      await t.runAsync(() => TraductionsJeux.charger(langue, lire: (c) => File(c).readAsString()));
      jeux.maintenant = () => DateTime(2027, 5, 1, 10);
      final toutes = jeux.donnees!, n = int.parse(Platform.environment['NOMBRE'] ?? '6');
      int mot(String x) => x.split(' ').fold(0, (m, w) => w.length > m ? w.length : m);
      final quiz = [...toutes.quiz], chiffres = [...toutes.chiffres]
        ..sort((a, b) => b.texte(langue).question.length + b.texte(langue).explication.length - a.texte(langue).question.length - a.texte(langue).explication.length);
      final cas = <QuestionQuiz>{
        ...(quiz..sort((a, b) => b.texte(langue).question.length - a.texte(langue).question.length)).take(n),
        ...(quiz..sort((a, b) => b.texte(langue).choix.join().length - a.texte(langue).choix.join().length)).take(n),
        ...(quiz..sort((a, b) => mot(b.texte(langue).choix.join(' ')) - mot(a.texte(langue).choix.join(' ')))).take(n),
        ...(quiz..sort((a, b) => b.texte(langue).explication.length - a.texte(langue).explication.length)).take(n),
      }.toList();
      for (var i = 0; i < cas.length; i++) {
        final q = cas[i], c = i < n ? chiffres[i] : null;
        jeux.donnees = DonneesJeux([if (c != null) c], {'x': [q]});
        for (final resultat in [false, true]) {
          jeux.chiffre.clear();
          jeux.quiz.clear();
          if (resultat) {
            jeux.quiz[jeux.aujourdhui] = ReponseQuiz(q.id, (q.texte(langue).bonne + 1) % 4, false);
            if (c != null) jeux.chiffre[jeux.aujourdhui] = PartieChiffre(c.id, c.reponse, 100);
          }
          await _montrer(t, const EcranJeux(onglet: 1));
          await t.pump(const Duration(seconds: 1));
          _rienDeCoupe(t, '${q.id} $langue');
          if (c == null) continue;
          await _montrer(t, const EcranJeux());
          await t.pump(const Duration(seconds: 2));
          _rienDeCoupe(t, '${c.id} $langue');
        }
      }
      jeux.donnees = toutes;
      jeux.arreterTemps();
    });
  }

  testWidgets('les 20 langues et la grande écriture du téléphone', (t) async {
    t.view.physicalSize = const Size(360, 580);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    final jour = DateTime(2027, 11, 18, 10);
    jeux.maintenant = () => jour;
    for (final code in languesDisponibles.keys) {
      etat.langueChoisie = code;
      for (final texte in [1.0, 1.3, 2.0]) {
        for (final fini in [false, true]) {
          jeux.chiffre.clear();
          jeux.quiz.clear();
          if (fini) {
            jeux.chiffre[jeux.aujourdhui] = PartieChiffre(jeux.chiffreDuJour!.id, 1, 0);
            jeux.quiz[jeux.aujourdhui] = ReponseQuiz(jeux.quizDuJour!.id, 0, true);
          }
          for (final onglet in [0, 1]) {
            await _montrer(t, EcranJeux(onglet: onglet), texte: texte);
            await t.pump(const Duration(seconds: 2));
            _rienDeCoupe(t, '$code ×$texte jeu $onglet', min: 7);
          }
        }
      }
    }
    jeux.arreterTemps();
  });
}
