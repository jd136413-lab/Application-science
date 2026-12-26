// 26/12/2026 : problèmes trouvés dans la 1.0.99 : pochette fermée pendant le chargement, démarrage raté, titres coupés.
import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/ecrans_cartes.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';
import 'package:novum/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

CarteCollection _c(String id, int r) => CarteCollection({'q': id, 'fr': 'carte $id', 'n': 1}, 'vivant', r);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('prevoir annonce exactement ce que ranger fera, sans rien toucher', () {
    final c = Collection()..ranger([_c('Q1', 3)], DateTime(2026, 12, 21));
    final tirees = [_c('Q9', 9), _c('Q1', 3), _c('Q2', 0), _c('Q2', 0), _c('Q4', 1)];
    final avant = c.versTexte(), prevu = c.prevoir(tirees);
    expect(c.versTexte(), avant);
    final fait = c.ranger(tirees, DateTime(2026, 12, 22));
    expect([for (final x in prevu.cartes) x.id], [for (final x in fait.cartes) x.id]);
    expect(prevu.nouvelles, fait.nouvelles);
    expect(prevu.nouvelles.where((n) => n).length, 3);
    expect(prevu.poussiere, fait.poussiere);
  });

  test('pochette fermée pendant le chargement : ni perdue, ni gratuite', () async {
    final e = EtatCartes();
    e.col
      ..pochettesEnAttente = 1
      ..pochettesBonus = 0;
    var tirages = 0;
    final reseau = Completer<void>();
    e.tirage = () async {
      final n = ++tirages;
      await reseau.future;
      return [for (var i = 0; i < 5; i++) _c('T$n-$i', i)];
    };
    // trois fois « Ouvrir » puis la croix, avant que les cartes arrivent
    final trois = [for (var i = 0; i < 3; i++) e.preparerPochette()];
    reseau.complete();
    final o = (await Future.wait(trois)).last;
    expect((tirages, e.col.total, e.col.pochettesAOuvrir), (1, 0, 1));
    e.ouvrirPochette(o);
    e.ouvrirPochette(o); // une seule fois
    expect((e.col.total, e.col.pochettesAOuvrir, e.col.pochettesOuvertes), (5, 0, 1));
    expect(e.preparerPochette, throwsStateError);
  });

  test('sans réseau, la pochette attend et un nouveau tirage est possible', () async {
    final e = EtatCartes();
    e.tirage = () async => throw 'réseau';
    await expectLater(e.preparerPochette(), throwsA('réseau'));
    e.tirage = () async => [for (var i = 0; i < 5; i++) _c('Q$i', i)];
    expect((await e.preparerPochette()).cartes.length, 5);
    expect(e.col.pochettesAOuvrir, 3);
  });

  testWidgets('démarrage raté : « Réessayer » relance', (t) async {
    await t.pumpWidget(const AppNovaStem()); // sans les secrets de la base, le démarrage échoue
    await t.pumpAndSettle();
    expect(find.byType(FilledButton), findsOneWidget);
    await t.tap(find.byType(FilledButton));
    await t.pumpAndSettle();
    expect(find.byType(FilledButton), findsOneWidget);
    expect(t.takeException(), isNull);
  });

  testWidgets('un titre rétrécit plutôt que d’être coupé au milieu d’un mot', (t) async {
    const style = TextStyle(fontSize: 13);
    double taille(double largeur) => tailleSansCoupure('Les découvertes', style, largeur, const TextScaler.linear(1.3), TextDirection.ltr);
    expect(taille(1000), 13);
    expect(taille(100), lessThan(13));
    final p = TextPainter(
        text: TextSpan(text: 'découvertes', style: style.copyWith(fontSize: taille(100))), textScaler: const TextScaler.linear(1.3), textDirection: TextDirection.ltr)
      ..layout();
    expect(p.width, lessThanOrEqualTo(100));
  });
}
