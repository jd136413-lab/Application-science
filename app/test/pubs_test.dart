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
import 'package:novum/pubs_commun.dart';
import 'package:novum/pubs_mobile.dart';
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

    preparerPubsJeux();
    demarrerPubsPourEssai();
    await tester.pump();
    expect(chargees, isNotEmpty);
    final premieres = [...chargees];
    for (final id in premieres) {
      await evenement(id, 'onAdLoaded');
    }

    Widget ecran(int n) => MaterialApp(
        home: Scaffold(body: Column(children: [for (var i = 0; i < n; i++) BandeauPub(key: ValueKey(i), jeux: true)])));
    await tester.pumpWidget(ecran(1));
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
      expect(tester.takeException(), isNull, reason: '$n bandeaux');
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
}
