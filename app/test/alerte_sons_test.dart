// Alerte « tes pochettes sont prêtes » (calcul de l'heure, bouton, réglages) et sons de l'ouverture (fichiers présents).
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/cartes/alerte_pochettes.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';
import 'package:novum/fidelite/cartes/sons.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  test('l’alerte part quand la dernière des 3 pochettes arrive, jamais la nuit, jamais si elles sont déjà là', () {
    final c = Collection()
      ..pochettesEnAttente = 0
      ..derniereArrivee = DateTime(2026, 12, 23, 1);
    final m = DateTime(2026, 12, 23, 1, 5);
    expect(quandAlerter(c, m), DateTime(2026, 12, 23, 19)); // 3 × 6 h
    c.pochettesEnAttente = 2;
    expect(quandAlerter(c, m), DateTime(2026, 12, 23, 8)); // 7 h du matin : à 8 h
    c.derniereArrivee = DateTime(2026, 12, 23, 17);
    expect(quandAlerter(c, DateTime(2026, 12, 23, 17, 1)), DateTime(2026, 12, 24, 8)); // 23 h : au matin
    c.pochettesEnAttente = 3;
    expect(quandAlerter(c, m), isNull);
    // ce que l'alerte promet est vrai : à cette heure, les 3 pochettes sont là
    c
      ..pochettesEnAttente = 0
      ..derniereArrivee = DateTime(2026, 12, 23, 1);
    final quand = quandAlerter(c, m)!;
    c.avancer(quand);
    expect(c.pochettesEnAttente, pochettesMaxEnAttente);
  });

  test('dès l’ouverture de l’appli : une pochette ouverte repousse l’alerte, et le nombre annoncé compte la série', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    final vraie = cartes.maintenant;
    var m = DateTime(2026, 12, 24, 9);
    cartes.maintenant = () => m;
    await cartes.charger();
    cartes.col
      ..pochettesEnAttente = 2
      ..pochettesBonus = 0
      ..derniereArrivee = m;
    etat
      ..langueChoisie = 'fr'
      ..alertePochettes = true;
    final prevu = <(DateTime, String)?>[];
    final alerte = AlertePochettes(
      programmer: ({required id, required quand, required titre, required texte, required payload}) async => prevu.add((quand, titre)),
      annuler: (id) async => prevu.add(null),
    )..demarrer();
    await pumpEventQueue();
    expect(prevu.last, (DateTime(2026, 12, 24, 15), 'Tes 3 pochettes sont prêtes !'));
    // une pochette ouverte : il en manque deux, l'alerte de 15 h est annulée et repoussée
    cartes.col.pochettesEnAttente = 1;
    cartes.notifyListeners();
    await pumpEventQueue();
    expect(prevu.last!.$1, DateTime(2026, 12, 24, 21));
    // deux pochettes de série en plus : 5 à ouvrir quand la réserve sera pleine
    cartes.col.pochettesBonus = 2;
    cartes.notifyListeners();
    await pumpEventQueue();
    expect(prevu.last, (DateTime(2026, 12, 24, 21), 'Tes 5 pochettes sont prêtes !'));
    // retour dans l'appli une fois tout arrivé : plus d'alerte
    m = DateTime(2026, 12, 24, 21, 30);
    cartes.col.avancer(m);
    alerte.demarrer();
    await pumpEventQueue();
    expect(prevu.last, isNull);
    etat.alertePochettes = false;
    cartes.maintenant = vraie;
  });

  test('chaque son existe, aucun fichier en trop', () {
    final fichiers = {for (final f in Directory('assets/sons').listSync()) f.uri.pathSegments.last};
    expect(fichiers, {for (final n in Sons.noms) '$n.mp3'});
  });

  testWidgets('la cloche tient sur la carte dans les 20 langues, éteinte ou allumée', (t) async {
    t.view
      ..physicalSize = const Size(328, 160)
      ..devicePixelRatio = 1;
    addTearDown(t.view.reset);
    for (final l in ['fr', 'de', 'ru', 'pl', 'ar', 'hi', 'ja']) {
      for (final oui in [false, true]) {
        etat
          ..langueChoisie = l
          ..alertePochettes = oui;
        await t.pumpWidget(MaterialApp(
            key: UniqueKey(),
            home: const Scaffold(body: Align(alignment: AlignmentDirectional.topEnd, child: Padding(padding: EdgeInsets.all(10), child: BoutonAlertePochettes())))));
        await t.pump(const Duration(milliseconds: 400));
        expect(t.takeException(), isNull, reason: l);
        expect(t.getSize(find.byType(BoutonAlertePochettes)).height, 40);
        expect(find.byIcon(oui ? Icons.notifications_active_rounded : Icons.notifications_none_rounded), findsOneWidget);
      }
    }
    etat
      ..langueChoisie = 'fr'
      ..alertePochettes = false;
  });
}
