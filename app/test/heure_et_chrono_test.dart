// 25/12/2026 : changer l'heure du téléphone ne fait rien gagner, 30 secondes par question, et la collection ne se perd pas.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/cartes/cartes_reseau.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/etat_cartes.dart';
import 'package:novum/fidelite/cartes/musee.dart';
import 'package:novum/fidelite/heure_sure.dart';
import 'package:novum/fidelite/jeux/ecran_jeux.dart';
import 'package:novum/fidelite/jeux/jeux_logique.dart';
import 'package:novum/fidelite/journal.dart';
import 'package:novum/fidelite/uptime_telephone.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Un faux téléphone : son heure réglable, le temps depuis l'allumage, et internet (null : pas de réseau).
class _Telephone {
  DateTime vrai = DateTime.utc(2026, 12, 26, 9);
  Duration decalage = Duration.zero, allumage = const Duration(hours: 5);
  bool reseau = true;

  HeureSure appli() => HeureSure(
      telephone: () => vrai.add(decalage).toLocal(), allumage: () => allumage, internet: () async => reseau ? vrai : null);

  void passer(Duration d) {
    vrai = vrai.add(d);
    allumage += d;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => SharedPreferences.setMockInitialValues({}));

  group('l’heure sûre', () {
    test('la date des serveurs', () {
      expect(lireDateHttp('Fri, 25 Dec 2026 22:11:05 GMT'), DateTime.utc(2026, 12, 25, 22, 11, 5));
      expect(lireDateHttp('n’importe quoi'), isNull);
      expect(lireDateHttp(null), isNull);
    });

    test('le temps depuis l’allumage est lu dans le système et avance', () async {
      final a = depuisDemarrage()!;
      await Future<void>.delayed(const Duration(milliseconds: 30));
      expect(depuisDemarrage()! - a, greaterThanOrEqualTo(const Duration(milliseconds: 25)));
      final systeme = double.parse(File('/proc/uptime').readAsStringSync().split(' ').first);
      expect(a.inSeconds, closeTo(systeme, 5));
    });

    test('avancer l’heure du téléphone, avec ou sans internet, appli ouverte ou fermée', () async {
      final t = _Telephone();
      var h = t.appli();
      await h.charger();
      expect(h.maintenant().difference(t.vrai).inSeconds, 0);
      t.decalage = const Duration(days: 3);
      expect(h.maintenant().difference(t.vrai).inSeconds, 0, reason: 'appli ouverte');
      await h.garder();
      t.reseau = false;
      t.passer(const Duration(hours: 2));
      h = t.appli();
      await h.charger();
      expect(h.maintenant().difference(t.vrai).inSeconds, 0, reason: 'mode avion, appli rouverte : 2 vraies heures ont passé');
      // redémarrage en mode avion : jamais en avance
      await h.garder();
      t.vrai = t.vrai.add(const Duration(hours: 5));
      t.allumage = const Duration(minutes: 1);
      h = t.appli();
      await h.charger();
      expect(h.maintenant().isAfter(t.vrai), isFalse);
      expect(t.vrai.difference(h.maintenant()).inHours, lessThanOrEqualTo(5));
      // internet revient : l'heure juste
      t.reseau = true;
      await h.synchroniser();
      expect(h.maintenant().difference(t.vrai).inSeconds, 0);
    });

    test('la notification sonne au bon moment sur un téléphone mal réglé', () async {
      final t = _Telephone()..decalage = const Duration(hours: 4);
      final h = t.appli();
      await h.charger();
      await h.synchroniser();
      final quand = h.maintenant().add(const Duration(hours: 1));
      expect(h.versTelephone(quand).difference(t.vrai).inMinutes, 5 * 60);
      t.decalage = Duration.zero;
      expect(h.versTelephone(quand), quand);
    });
  });

  test('une heure gardée dans le futur ne bloque plus les pochettes, et le fuseau horaire ne change rien', () {
    final m = DateTime(2026, 12, 26, 9);
    final c = Collection()
      ..pochettesEnAttente = 0
      ..derniereArrivee = DateTime(2027, 6, 1);
    c.avancer(m);
    expect(c.pochettesEnAttente, 0);
    c.avancer(m.add(const Duration(hours: 6)));
    expect(c.pochettesEnAttente, 1);
    c.museeAvancer(m);
    final j = jsonDecode(c.versTexte()) as Map;
    expect(j['da'], endsWith('Z'));
    expect((j['mu'] as Map)['c'], endsWith('Z'));
    final relue = Collection.depuisTexte(c.versTexte());
    expect(relue.derniereArrivee, c.derniereArrivee);
    expect(relue.derniereArrivee!.isUtc, isFalse);
  });

  test('une récompense par jour, même en passant d’un fuseau à l’autre', () {
    expect(jourNouveau('2026-12-26', ''), isTrue);
    expect(jourNouveau('2026-12-26', '2026-12-26'), isFalse);
    expect(jourNouveau('2026-12-26', '2026-12-27'), isFalse, reason: 'retour à la veille');
    expect(jourNouveau('2026-12-27', '2026-12-26'), isTrue);
    expect(jourNouveau('2026-12-26', '2027-06-01'), isTrue, reason: 'ancien téléphone très en avance');
  });

  group('la collection sur le téléphone', () {
    late Directory dossier;
    setUp(() {
      dossier = Directory.systemTemp.createTempSync('collection');
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dossier.path);
    });
    tearDown(() => dossier.deleteSync(recursive: true));
    Collection avec(int n) => Collection()
      ..poussiere = n
      ..extra['remplissage'] = 'x' * (n % 7 * 30000);

    test('beaucoup d’enregistrements au même instant : toujours lisible, le dernier gagne', () async {
      final e = EtatCartes()..maintenant = () => DateTime(2026, 12, 26, 9);
      await e.charger();
      for (var i = 1; i <= 60; i++) {
        e.col = avec(i);
        e.retenir();
        if (i % 3 == 0) await Future<void>.delayed(const Duration(milliseconds: 1));
        for (final f in dossier.listSync().whereType<File>().where((f) => f.path.endsWith('.json'))) {
          expect(() => jsonDecode(f.readAsStringSync()), returnsNormally);
        }
      }
      await Future<void>.delayed(const Duration(milliseconds: 300));
      expect((await chargerCollection()).poussiere, 60);
      e.dispose();
    });

    test('fichier abîmé : la copie d’avant est reprise', () async {
      await sauverCollection(avec(5));
      await sauverCollection(avec(6));
      final f = File('${dossier.path}/cartes_collection.json');
      f.writeAsStringSync(f.readAsStringSync().substring(0, 20));
      expect((await chargerCollection()).poussiere, 5);
      f.deleteSync(); // appli coupée entre les deux noms de fichier
      expect((await chargerCollection()).poussiere, 5);
    });
  });

  group('30 secondes par question', () {
    var m = DateTime(2026, 12, 26, 9);
    Future<void> ouvrirAppli() async {
      jeux.chiffre.clear();
      jeux.vider();
      await jeux.assurerCharge(lire: (c) => File(c).readAsString());
    }

    setUp(() async {
      await initializeDateFormatting();
      etat.langueChoisie = 'fr';
      m = DateTime(2026, 12, 26, 9);
      jeux.maintenant = journal.maintenant = () => m;
      await ouvrirAppli();
    });
    tearDown(jeux.vider);

    Future<void> montrer(WidgetTester t, int onglet) async {
      t.view.physicalSize = const Size(360, 640);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      await t.pumpWidget(MaterialApp(home: EcranJeux(onglet: onglet)));
      await t.pump();
      await t.pump();
    }

    Future<void> attendre(WidgetTester t, int secondes) async {
      for (var i = 0; i < secondes; i++) {
        m = m.add(const Duration(seconds: 1));
        await t.pump(const Duration(seconds: 1));
      }
    }

    testWidgets('quiz : le temps baisse, puis la question compte comme jouée', (t) async {
      await montrer(t, 1);
      expect(find.text('30'), findsOneWidget);
      await attendre(t, 12);
      expect(find.text('18'), findsOneWidget);
      expect(jeux.reponseDuJour, isNull);
      await attendre(t, 19);
      expect(jeux.reponseDuJour!.juste, isFalse);
      await attendre(t, 3);
      expect(find.textContaining('Temps écoulé ! Voici l’histoire.', findRichText: true), findsOneWidget);
      expect(t.takeException(), isNull);
    });

    testWidgets('quiz : une réponse à temps arrête le compte', (t) async {
      await montrer(t, 1);
      await attendre(t, 10);
      jeux.repondreQuiz(jeux.quizDuJour!, jeux.quizDuJour!.texte('fr').bonne, 'fr');
      await attendre(t, 40);
      expect(jeux.reponseDuJour!.juste, isTrue);
    });

    testWidgets('juste chiffre : sans toucher, 0 point ; le nombre choisi, lui, est validé', (t) async {
      await montrer(t, 0);
      await attendre(t, 33);
      expect(jeux.partieDuJour!.sansReponse, isTrue);
      expect(jeux.partieDuJour!.points, 0);
      expect(find.text('Temps écoulé !'), findsOneWidget);
      expect(t.takeException(), isNull);
      m = m.add(const Duration(days: 1));
      await montrer(t, 0);
      await t.pump();
      await attendre(t, 2);
      await t.tap(find.byIcon(Icons.add_rounded));
      await attendre(t, 31);
      expect(jeux.partieDuJour!.sansReponse, isFalse);
      expect(jeux.partieDuJour!.proposition, isNot(0));
    });

    testWidgets('juste chiffre : la feuille du nombre exact se ferme, le nombre écrit compte', (t) async {
      await montrer(t, 0);
      final q = jeux.chiffreDuJour!;
      await t.tap(find.text('Écrire un nombre exact'));
      await attendre(t, 2);
      final v = q.reponse.abs() < 1e6 ? q.reponse.toStringAsFixed(2) : q.borneBasse.ceil().toString();
      await t.enterText(find.byType(TextField), v);
      await attendre(t, 31);
      expect(find.byType(TextField), findsNothing);
      expect(jeux.partieDuJour!.sansReponse, isFalse);
      expect(jeux.partieDuJour!.proposition, closeTo(double.parse(v), .01));
      expect(find.byType(EcranJeux), findsOneWidget);
    });

    testWidgets('quitter l’écran n’arrête pas le temps', (t) async {
      await montrer(t, 1);
      await attendre(t, 5);
      await t.pumpWidget(const SizedBox());
      await attendre(t, 26);
      expect(jeux.reponseDuJour, isNotNull);
    });

    test('appli fermée pendant la question : elle compte pour ce jour-là, la suivante attend demain', () async {
      final q = jeux.quizDuJour!;
      jeux.ouvrirQuestion(MemoireJeux.jeuQuiz, q.id);
      await pumpEventQueue();
      m = m.add(const Duration(seconds: 10));
      await ouvrirAppli();
      expect(jeux.reponseDuJour, isNull, reason: 'il reste 20 secondes');
      expect(jeux.tempsRestant(MemoireJeux.jeuQuiz).$1.inSeconds, 20);
      await pumpEventQueue();
      m = DateTime(2026, 12, 27, 9);
      await ouvrirAppli();
      expect(jeux.quiz['2026-12-26']!.id, q.id);
      expect(jeux.reponseDuJour, isNull);
      expect(jeux.quizDuJour!.id, isNot(q.id));
    });
  });
}
