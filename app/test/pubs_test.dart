// Pubs : AdMob remplace tout seul l'annonce d'un bandeau affiché (toutes les 30 à 60 s) et rappelle alors
// « annonce chargée » ou « échec ». Avant le 23/12/2026, la même annonce repartait dans la réserve et se retrouvait à deux
// endroits : « Erreur d'affichage : This AdWidget is already in the Widget tree ».
// À lancer avec des identifiants inventés (sinon les essais sont sautés) :
//   flutter test test/pubs_test.dart --dart-define=ADMOB_ACCUEIL=a --dart-define=ADMOB_LISTE=b --dart-define=ADMOB_BANDEAU=c
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: implementation_imports
import 'package:google_mobile_ads/src/ad_instance_manager.dart' show instanceManager;
import 'package:google_mobile_ads/google_mobile_ads.dart' show AdWidget;
import 'package:intl/date_symbol_data_local.dart';
import 'package:novum/a_venir.dart';
import 'package:novum/passe/passe.dart';
import 'package:novum/pubs_commun.dart';
import 'package:novum/pubs_mobile.dart';
import 'package:novum/stats.dart' show appareilDeTest;
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  testWidgets('Pubs : une annonce renouvelée par AdMob ne sert jamais à deux endroits', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final chargees = <int>[]; // annonces demandées à Google
    final liberees = <int>[];
    final messager = tester.binding.defaultBinaryMessenger;
    messager.setMockMethodCallHandler(SystemChannels.platform_views, (appel) async {
      if (appel.method == 'create') return 1;
      if (appel.method == 'resize') return {'width': 360.0, 'height': 60.0};
      return null;
    });
    messager.setMockMethodCallHandler(instanceManager.channel, (appel) async {
      if (appel.method == 'loadBannerAd') chargees.add(appel.arguments['adId'] as int);
      if (appel.method == 'disposeAd') liberees.add(appel.arguments['adId'] as int);
      if (appel.method.startsWith('AdSize#')) return 60;
      return null;
    });
    Future<void> evenement(int id, String nom, [Map<String, Object?> plus = const {}]) async {
      await messager.handlePlatformMessage(
          instanceManager.channel.name,
          instanceManager.channel.codec.encodeMethodCall(MethodCall('onAdEvent', {'adId': id, 'eventName': nom, ...plus})),
          (_) {});
      await tester.pump();
    }

    Widget ecran(int n) => MaterialApp(
        home: Scaffold(body: Column(children: [for (var i = 0; i < n; i++) BandeauPub(key: ValueKey(i), jeux: true)])));
    preparerPubsJeux();
    demarrerPubsPourEssai();
    await tester.pumpWidget(ecran(1));
    await tester.pump();
    expect(chargees, isNotEmpty);
    final premieres = [...chargees];
    for (final id in premieres) {
      await evenement(id, 'onAdLoaded');
    }
    expect(find.byType(AdWidget), findsOneWidget);
    expect(tester.takeException(), isNull);

    // une minute passe : Google renouvelle toutes les annonces, y compris celle qui est affichée
    for (var tour = 0; tour < 3; tour++) {
      for (final id in premieres) {
        await evenement(id, 'onAdLoaded');
      }
    }
    // d'autres écrans s'ouvrent, chacun avec son bandeau
    for (var n = 2; n <= 6; n++) {
      await tester.pumpWidget(ecran(n));
      await tester.pump();
      await tester.pump();
      expect(tester.takeException(), isNull, reason: '$n bandeaux');
      expect(find.byType(AdWidget), findsNWidgets(n - 1), reason: 'l’annonce renouvelée ne sert pas une 2e fois');
      await evenement(chargees.last, 'onAdLoaded');
      expect(find.byType(AdWidget), findsNWidgets(n));
    }
    // un renouvellement raté ne détruit pas l'annonce affichée
    final avant = liberees.length;
    for (final id in premieres) {
      if (liberees.contains(id)) continue;
      await evenement(id, 'onAdFailedToLoad', {'loadAdError': null});
    }
    expect(tester.takeException(), isNull);
    expect(liberees.length, avant);
    await tester.pumpWidget(const SizedBox());
    await tester.pump(const Duration(minutes: 20));
  }, skip: !pubsConfigurees);

  // 27/12/2026 : avant, 8 annonces étaient demandées à chaque ouverture, et un bandeau en retard ne s'affichait jamais.
  testWidgets('Pubs : une annonce demandée seulement pour une place qui attend, et affichée même en retard', (tester) async {
    SharedPreferences.setMockInitialValues({});
    final chargees = <int>[];
    final messager = tester.binding.defaultBinaryMessenger;
    messager.setMockMethodCallHandler(SystemChannels.platform_views, (appel) async {
      if (appel.method == 'create') return 1;
      if (appel.method == 'resize') return {'width': 360.0, 'height': 60.0};
      return null;
    });
    messager.setMockMethodCallHandler(instanceManager.channel, (appel) async {
      if (appel.method == 'loadBannerAd') chargees.add(appel.arguments['adId'] as int);
      if (appel.method.startsWith('AdSize#')) return 60;
      return null;
    });
    demarrerPubsPourEssai();
    await tester.pump();
    expect(chargees, isEmpty, reason: 'aucune place à l’écran : aucune demande');

    // une fiche s'ouvre : une seule demande, et la place du bandeau est déjà gardée
    await tester.pumpWidget(const MaterialApp(home: Scaffold(body: Column(children: [BandeauPub()]))));
    await tester.pump();
    await tester.pump();
    expect(chargees, hasLength(1));
    final avant = tester.getSize(find.byType(BandeauPub)).height;
    expect(avant, greaterThan(0));
    expect(find.byType(AdWidget), findsNothing);

    // l'annonce arrive en retard : elle s'affiche, rien ne bouge, rien d'autre n'est demandé
    await messager.handlePlatformMessage(
        instanceManager.channel.name,
        instanceManager.channel.codec.encodeMethodCall(MethodCall('onAdEvent', {'adId': chargees.single, 'eventName': 'onAdLoaded'})),
        (_) {});
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(find.byType(AdWidget), findsOneWidget);
    expect(tester.getSize(find.byType(BandeauPub)).height, avant);
    expect(chargees, hasLength(1));

    // une liste approche de son annonce : une seule demande, même si on le signale plusieurs fois
    pubListeApproche(5, 7); // liste trop courte : pas d'annonce prévue
    pubListeApproche(5, 20);
    pubListeApproche(5, 20);
    await tester.pump();
    await tester.pump();
    expect(chargees, hasLength(2));
    await tester.pumpWidget(const SizedBox());
    await tester.pump(const Duration(minutes: 20));
  }, skip: !pubsConfigurees);

  for (final passe in [false, true]) {
    testWidgets('Pubs : ${passe ? 'Passé' : 'À venir'}, une annonce toutes les 8 cartes', (tester) async {
      SharedPreferences.setMockInitialValues({});
      await initializeDateFormatting();
      tester.view
        ..physicalSize = const Size(400, 9000)
        ..devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(instanceManager.channel, (appel) async => appel.method.startsWith('AdSize#') ? 60 : null);
      Evenement evenement(int i) => Evenement.depuisJson({
            'id': '$i', 'title': 'Événement $i', 'type': 'lancement', 'family': 'space', 'feed': 'science', 'statut': 'prevu',
            'event_date': aujourdhuiParis().add(Duration(days: passe ? -1 - i % 5 : 1 + i)).toIso8601String().substring(0, 10),
          });
      final l = [for (var i = 0; i < 20; i++) evenement(i)];
      evenementsPasses.liste = passe ? l : [];
      evenementsAVenir.liste = passe ? [] : l;
      pubsPretes.value = true;
      await tester.pumpWidget(MaterialApp(home: Scaffold(body: passe ? const VuePasse() : const VueAVenir())));
      for (var i = 0; i < 6; i++) {
        await tester.pump(const Duration(milliseconds: 300));
      }
      final cartes = passe ? find.byType(CartePassee) : find.byType(LigneEvenement, skipOffstage: false);
      expect(find.byType(PubEvenement), findsNWidgets(2)); // après la 8e et la 16e
      double haut(Finder f) => tester.getTopLeft(f).dy;
      final pub = haut(find.byType(PubEvenement).first);
      final avant = [for (var i = 0; i < cartes.evaluate().length; i++) haut(cartes.at(i))].where((y) => y < pub).length;
      expect(avant, 8);
      pubsPretes.value = false; // « Retirer les annonces » ou pubs pas prêtes : plus rien
      await tester.pumpWidget(const SizedBox());
      await tester.pump(const Duration(minutes: 20));
    }, skip: !pubsConfigurees);
  }

  testWidgets('Pubs : aucune sur un téléphone-robot de Google', (tester) async {
    SharedPreferences.setMockInitialValues({});
    pubsPretes.value = false;
    var appels = 0;
    final messager = tester.binding.defaultBinaryMessenger;
    messager.setMockMethodCallHandler(const MethodChannel('novastem/appareil'), (appel) async => true);
    messager.setMockMethodCallHandler(instanceManager.channel, (appel) async {
      appels++;
      return null;
    });
    await preparerPubsPourEssai();
    expect(appareilDeTest, isTrue);
    expect(pubsPretes.value, isFalse);
    expect(appels, 0);
    appareilDeTest = false;
  }, skip: !pubsConfigurees);
}
