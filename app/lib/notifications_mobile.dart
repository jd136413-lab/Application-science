// Version Android / iPhone des notifications, avec Firebase Cloud Messaging.
//
// Fonctionnement :
// - Le téléphone s'abonne à des « sujets » selon Réglages → Notifications :
//   un sujet par famille et par niveau d'importance (ex. n_space_4).
// - Quand l'agent ajoute une avancée, il envoie un message sur le sujet
//   correspondant. Seuls les téléphones abonnés le reçoivent.
// - Le téléphone affiche lui-même les notifications, au plus UNE par fil
//   (Sciences, Technologies) : seulement les titres (maquette 92, 15/11) ;
//   une avancée = titre + note, plusieurs = « n nouvelles avancées » et la liste des titres
//   dessous (maquette 28 D). Si la notification du fil est encore affichée
//   à l'arrivée suivante, elle est mise à jour, les nouvelles en tête.
//
// Sans configuration Firebase à la compilation, tout est désactivé.

import 'memoire.dart' show enteteImages;
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' as ui show PlatformDispatcher, instantiateImageCodec, ImageByteFormat;

import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:flutter/foundation.dart' show FlutterError;
import 'package:in_app_review/in_app_review.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:google_mlkit_translation/google_mlkit_translation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:timezone/data/latest_all.dart' as tz_donnees;
import 'package:timezone/timezone.dart' as tz;

import 'langues.dart' show languesDisponibles;
import 'navigation.dart';
import 'reglages.dart';
import 'textes_traduits.dart';

/// Vrai si la compilation a reçu la configuration Firebase (secret GitHub).
const bool notificationsPossibles = bool.fromEnvironment('NOTIFICATIONS');

const String _canal = 'nouvelles_avancees';
/// Une notification par fil : ces numéros la remplacent à chaque mise à jour.
const Map<String, int> _idParFil = {'science': 201, 'tech': 202};
final _local = FlutterLocalNotificationsPlugin();

// ------------------------------------------------------------------ démarrage

Future<void> initialiserNotifications() async {
  if (!notificationsPossibles) return;
  try {
    await Firebase.initializeApp();
    // Rapports de plantage (Firebase Crashlytics) : visibles dans la console Firebase.
    FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;
    ui.PlatformDispatcher.instance.onError = (erreur, pile) {
      FirebaseCrashlytics.instance.recordError(erreur, pile, fatal: true);
      return true;
    };
    FirebaseMessaging.onBackgroundMessage(_messageEnArrierePlan);
    await _preparerAffichage(onTouche: (r) => _touche(r.payload, r.actionId));
    FirebaseMessaging.onMessage.listen((m) => _afficher(m.data));
    // App lancée en touchant une notification
    final lancement = await _local.getNotificationAppLaunchDetails();
    if (lancement?.didNotificationLaunchApp ?? false) {
      _touche(lancement!.notificationResponse?.payload, lancement.notificationResponse?.actionId);
    }
  } catch (_) {
    // Les notifications ne doivent jamais empêcher l'app de fonctionner.
  }
}

/// Fenêtre officielle Google Play « Noter l'app » (Google décide s'il l'affiche).
Future<bool> demanderAvis() async {
  try {
    final avis = InAppReview.instance;
    if (await avis.isAvailable()) {
      await avis.requestReview();
      return true;
    }
  } catch (_) {}
  return false;
}

/// Notification (ou un de ses boutons) touchée. Contenu « grp|fil|idVedette|nombre » :
/// une seule avancée → son détail. Plusieurs (26/11, Maxime : on arrivait dans « À découvrir », qui
/// exclut justement les domaines suivis) : « Voir les N » → la liste des avancées notifiées de ses
/// domaines ; la notification elle-même ou « Lire » → la même liste, avec l'avancée vedette ouverte
/// par-dessus (le retour mène aux autres avancées de la notification).
void _touche(String? contenu, [String? action]) {
  if (contenu == null || contenu.isEmpty) return;
  if (contenu.startsWith('grp|')) {
    final m = contenu.split('|');
    if (m.length == 4) {
      final seule = (int.tryParse(m[3]) ?? 1) <= 1;
      contenu = seule
          ? m[2]
          : action == 'voir'
              ? '$payloadSuivis:${m[1]}'
              : '$payloadSuivis:${m[1]}:${m[2]}';
    }
  }
  demandeOuverture.value = null; // pour qu'une 2e fois le même contenu soit vu
  demandeOuverture.value = contenu;
}

Future<void> _preparerAffichage({void Function(NotificationResponse)? onTouche}) async {
  await _local.initialize(
    const InitializationSettings(
      android: AndroidInitializationSettings('ic_notification'),
      iOS: DarwinInitializationSettings(
        requestAlertPermission: false,
        requestBadgePermission: false,
        requestSoundPermission: false,
      ),
    ),
    onDidReceiveNotificationResponse: onTouche,
  );
}

/// Demande l'autorisation d'afficher des notifications. Renvoie vrai si accordée.
Future<bool> demanderAutorisation() async {
  if (!notificationsPossibles) return false;
  try {
    final r = await FirebaseMessaging.instance.requestPermission();
    final android = _local.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    final ok = await android?.requestNotificationsPermission();
    if (ok != null) return ok;
    return r.authorizationStatus == AuthorizationStatus.authorized ||
        r.authorizationStatus == AuthorizationStatus.provisional;
  } catch (_) {
    return false;
  }
}

// ------------------------------------------------------------------ abonnements

bool _synchroEnCours = false;
Set<String>? _enAttente;

/// S'abonne / se désabonne pour que le téléphone suive exactement [voulus].
Future<void> synchroniserSujets(Set<String> voulus) async {
  if (!notificationsPossibles) return;
  if (_synchroEnCours) {
    _enAttente = voulus; // on refera la synchro avec le dernier choix
    return;
  }
  _synchroEnCours = true;
  try {
    final prefs = await SharedPreferences.getInstance();
    final actuels = (prefs.getStringList('notif_sujets_abonnes') ?? []).toSet();
    final fm = FirebaseMessaging.instance;
    for (final s in actuels.difference(voulus)) {
      try {
        await fm.unsubscribeFromTopic(s);
        actuels.remove(s);
      } catch (_) {}
    }
    for (final s in voulus.difference(actuels)) {
      try {
        await fm.subscribeToTopic(s);
        actuels.add(s);
      } catch (_) {}
    }
    await prefs.setStringList('notif_sujets_abonnes', actuels.toList());
  } catch (_) {
  } finally {
    _synchroEnCours = false;
    final suite = _enAttente;
    _enAttente = null;
    if (suite != null) await synchroniserSujets(suite);
  }
}

// ------------------------------------------------------------------ réception

/// Appelé par Android quand l'app est fermée ou en arrière-plan.
@pragma('vm:entry-point')
Future<void> _messageEnArrierePlan(RemoteMessage m) async {
  await Firebase.initializeApp();
  await _preparerAffichage();
  await _afficher(m.data);
}

String _langue(SharedPreferences prefs) {
  final choisie = prefs.getString('langue') ?? '';
  if (languesDisponibles.containsKey(choisie)) return choisie;
  for (final l in ui.PlatformDispatcher.instance.locales) {
    if (languesDisponibles.containsKey(l.languageCode)) return l.languageCode;
  }
  return 'en';
}

String _tr(String francais, String langue, {int? n}) {
  final t = langue == 'fr' ? francais : (textesTraduits[langue]?[francais] ?? francais);
  return n == null ? t : t.replaceAll('{n}', '$n');
}


/// Traduit un texte français si le modèle de langue est déjà sur le téléphone
/// (jamais de téléchargement ici). Sinon : le texte français.
Future<String> _traduire(String texte, String langue) async {
  if (langue == 'fr' || texte.trim().isEmpty) return texte;
  try {
    TranslateLanguage? cible;
    for (final l in TranslateLanguage.values) {
      if (l.bcpCode == langue) cible = l;
    }
    if (cible == null) return texte;
    final g = OnDeviceTranslatorModelManager();
    if (!await g.isModelDownloaded(TranslateLanguage.french.bcpCode) ||
        !await g.isModelDownloaded(cible.bcpCode)) {
      return texte;
    }
    final t = OnDeviceTranslator(sourceLanguage: TranslateLanguage.french, targetLanguage: cible);
    final r = await t.translateText(texte).timeout(const Duration(seconds: 5));
    await t.close();
    return r.trim().isEmpty ? texte : r;
  } catch (_) {
    return texte;
  }
}

/// Télécharge la photo libre de l'avancée et la réduit (720 px de large) pour
/// la notification. Null en cas de souci : la notification part sans photo.
// ignore: unused_element
Future<Uint8List?> _photo(String adresse) async { // plus utilisée depuis la maquette 92 (gardée pour plus tard)
  if (!adresse.startsWith('https://')) return null;
  final client = HttpClient()
    ..connectionTimeout = const Duration(seconds: 6)
    ..userAgent = enteteImages['User-Agent'];
  try {
    final req = await client.getUrl(Uri.parse(adresse)).timeout(const Duration(seconds: 6));
    final rep = await req.close().timeout(const Duration(seconds: 8));
    if (rep.statusCode != 200 || rep.contentLength > 12 * 1024 * 1024) return null;
    final morceaux = BytesBuilder(copy: false);
    await for (final m in rep.timeout(const Duration(seconds: 10))) {
      morceaux.add(m);
      if (morceaux.length > 12 * 1024 * 1024) return null;
    }
    final codec = await ui.instantiateImageCodec(morceaux.takeBytes(), targetWidth: 720);
    final image = (await codec.getNextFrame()).image;
    final png = await image.toByteData(format: ui.ImageByteFormat.png);
    return png?.buffer.asUint8List();
  } catch (_) {
    return null;
  } finally {
    client.close(force: true);
  }
}

/// Les messages arrivent l'un après l'autre (une avancée par message) : on les
/// traite dans l'ordre pour ne jamais perdre une avancée du regroupement.
Future<void> _file = Future.value();

Future<void> _afficher(Map<String, dynamic> data) {
  _file = _file
      .then((_) => data['type'] == 'admin'
          ? _afficherAdmin(data)
          : data['type'] == 'arrive'
          ? _afficherArrive(data)
          : data['type'] == 'changement'
              ? _afficherChangement(data)
              : _afficherUne(data))
      .catchError((_) {});
  return _file;
}

Future<void> _afficherUne(Map<String, dynamic> data) async {
  final id = data['id']?.toString() ?? '';
  final titre = data['titre']?.toString() ?? '';
  final fil = data['fil']?.toString() == 'tech' ? 'tech' : 'science';
  if (id.isEmpty || titre.isEmpty) return;
  final prefs = await SharedPreferences.getInstance();
  await prefs.reload(); // valeurs écrites par l'app pendant qu'elle tournait
  if (!(prefs.getBool('notif_actives') ?? false)) return;
  final langue = _langue(prefs);
  final idNotif = _idParFil[fil]!;
  final cle = 'notif_grp_$fil';

  // La notification de ce fil est-elle encore affichée ? Si oui, on complète
  // sa liste ; sinon, on repart de zéro.
  var encoreLa = false;
  try {
    final actives = await _local.getActiveNotifications();
    encoreLa = actives.any((n) => n.id == idNotif);
    // Notification de la nuit repoussée au matin (voir _montrer) : on la complète aussi.
    if (!encoreLa) encoreLa = (await _local.pendingNotificationRequests()).any((n) => n.id == idNotif);
  } catch (_) {}
  final liste = <Map<String, dynamic>>[];
  if (encoreLa) {
    try {
      for (final x in jsonDecode(prefs.getString(cle) ?? '[]') as List) {
        liste.add(Map<String, dynamic>.from(x as Map));
      }
    } catch (_) {}
  }
  liste.removeWhere((x) => x['id'] == id);
  // Traduction faite par l'agent (titre_en, resume_en…) : utilisée telle quelle.
  final titreTraduit = data['titre_$langue']?.toString() ?? '';
  final dejaTraduit = langue != 'fr' && titreTraduit.isNotEmpty;
  liste.add({
    'id': id,
    'titre': dejaTraduit ? titreTraduit : titre,
    'tr': dejaTraduit,
    'imp': (int.tryParse(data['importance']?.toString() ?? '') ?? 1).clamp(1, 5),
    'resume': dejaTraduit ? (data['resume_$langue']?.toString() ?? '') : (data['resume']?.toString() ?? ''),
    'image': data['image']?.toString() ?? '',
    'lot': data['lot']?.toString() ?? '',
  });
  // Les nouvelles arrivées en tête, puis de la plus importante à la moins importante.
  liste.sort((a, b) {
    final l = (b['lot'] as String).compareTo(a['lot'] as String);
    return l != 0 ? l : (b['imp'] as int).compareTo(a['imp'] as int);
  });
  if (liste.length > 8) liste.removeRange(8, liste.length);
  await prefs.setString(cle, jsonEncode(liste));

  final vedette = liste.first;
  final nb = liste.length;
  final imp = vedette['imp'] as int;
  final etoiles = '★' * imp;
  final mot = _tr(motsImportance[imp], langue);
  final nomFil = _tr(fil == 'tech' ? texteTechnologies : texteSciences, langue);
  // Déjà traduit par l'agent ('tr') : tel quel ; sinon traduction du téléphone.
  Future<String> texte(Map<String, dynamic> a, String champ) async =>
      a['tr'] == true ? a[champ] as String : await _traduire(a[champ] as String, langue);
  // Maquette 92 (15/11, choix A + C) : seulement les titres, jamais le résumé,
  // pour donner envie d'ouvrir l'app.
  final titreV = await texte(vedette, 'titre');
  final lignesTitres = [
    for (final a in liste) '${'★' * (a['imp'] as int)} ${a == vedette ? titreV : await texte(a, 'titre')}'
  ];
  final String titreNotif;
  final String corps;
  final StyleInformation style;
  if (nb == 1) {
    // A · le titre, et dessous la note (★★★ Important).
    // Le titre d'une notification Android tient sur une ligne : une fois dépliée, le titre
    // COMPLET est dans le texte (sur plusieurs lignes si besoin) et la note passe en en-tête.
    titreNotif = titreV;
    corps = '$etoiles $mot';
    style = BigTextStyleInformation(titreV, contentTitle: '$etoiles $mot');
  } else {
    // C · une seule notification par fil : « 3 nouvelles avancées » et la liste des titres.
    // Texte long plutôt que liste (InboxStyle coupe chaque ligne) : chaque titre en entier.
    titreNotif = _tr('{n} nouvelles avancées', langue, n: nb);
    corps = lignesTitres.first;
    style = BigTextStyleInformation(lignesTitres.join('\n'), contentTitle: titreNotif);
  }

  final details = NotificationDetails(
    android: AndroidNotificationDetails(
      _canal,
      _tr('Nouvelles avancées', langue),
      importance: Importance.high,
      priority: Priority.high,
      color: logoEncreRose,
      // Mention IA (AI Act, art. 50), discrète, à côté du nom du fil (11/12).
      subText: '$nomFil · ${_tr('textes par IA', langue)}',
      styleInformation: style,
      onlyAlertOnce: false,
      actions: [
        AndroidNotificationAction('lire', _tr('Lire', langue), showsUserInterface: true),
        if (nb > 1) AndroidNotificationAction('voir', _tr('Voir les {n}', langue, n: nb), showsUserInterface: true),
      ],
    ),
    iOS: DarwinNotificationDetails(threadIdentifier: 'novastem_$fil'),
  );

  await _montrer(idNotif, titreNotif, corps, details, 'grp|$fil|${vedette['id']}|$nb');
}

/// 11/12 (étude « nouvel utilisateur ») : les nouvelles avancées partent à 8 h 30 et 18 h 30 heure de
/// Paris, donc en pleine nuit pour un Américain ou un Asiatique. Entre 22 h et 8 h à l'heure du
/// téléphone, la notification n'est pas montrée tout de suite : elle est programmée pour 8 h.
Future<void> _montrer(int id, String titre, String corps, NotificationDetails details, String payload) async {
  final n = DateTime.now();
  if (n.hour >= 8 && n.hour < 22) {
    await _local.show(id, titre, corps, details, payload: payload);
    return;
  }
  final matin = n.hour >= 22 ? DateTime(n.year, n.month, n.day + 1, 8) : DateTime(n.year, n.month, n.day, 8);
  if (!_fuseauxPrets) {
    tz_donnees.initializeTimeZones();
    _fuseauxPrets = true;
  }
  await _local.zonedSchedule(id, titre, corps, tz.TZDateTime.from(matin.toUtc(), tz.UTC), details,
      androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle, payload: payload);
}


// ------------------------------------------------------------------ rappels « À venir »

bool _fuseauxPrets = false;

/// Programme une notification sur le téléphone (onglet « À venir », « Me le rappeler »).
/// Rien n'est envoyé par internet : c'est le téléphone qui se réveille à l'heure dite.
Future<bool> programmerRappel({
  required int id,
  required DateTime quandUtc,
  required String titre,
  required String texte,
  required String payload,
}) async {
  if (!notificationsPossibles) return false;
  try {
    if (!_fuseauxPrets) {
      tz_donnees.initializeTimeZones();
      _fuseauxPrets = true;
    }
    final langue = _langue(await SharedPreferences.getInstance());
    await _local.zonedSchedule(
      id,
      titre,
      texte,
      tz.TZDateTime.from(quandUtc.toUtc(), tz.UTC),
      NotificationDetails(
        android: AndroidNotificationDetails(
          'rappels_a_venir',
          _tr('Rappels « À venir »', langue),
          importance: Importance.high,
          priority: Priority.high,
          color: logoEncreRose,
        ),
        iOS: const DarwinNotificationDetails(),
      ),
      androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle,
      payload: payload,
    );
    return true;
  } catch (_) {
    return false;
  }
}

/// Rendez-vous quotidien (fidelite/rendez_vous.dart, 19/12/2026) : notification locale à l'heure
/// choisie, sur son propre canal « Rendez-vous quotidien » (réglable à part dans Android).
/// [quand] : heure locale du téléphone. Toucher la notification ouvre l'accueil.
Future<bool> programmerRendezVous({
  required int id,
  required DateTime quand,
  required String titre,
  required String texte,
}) async {
  if (!notificationsPossibles) return false;
  try {
    if (!_fuseauxPrets) {
      tz_donnees.initializeTimeZones();
      _fuseauxPrets = true;
    }
    final langue = _langue(await SharedPreferences.getInstance());
    await _local.zonedSchedule(
      id,
      titre,
      texte,
      tz.TZDateTime.from(quand.toUtc(), tz.UTC),
      NotificationDetails(
        android: AndroidNotificationDetails(
          'rendez_vous',
          _tr('Rendez-vous quotidien', langue),
          channelDescription: _tr('Ta dose de science, à l’heure que tu as choisie', langue),
          importance: Importance.defaultImportance,
          priority: Priority.defaultPriority,
          color: logoEncreBleue,
          styleInformation: BigTextStyleInformation(texte),
        ),
        iOS: const DarwinNotificationDetails(),
      ),
      androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle,
      payload: 'rdv',
    );
    return true;
  } catch (_) {
    return false;
  }
}

/// « Tes pochettes sont prêtes » (fidelite/cartes/alerte_pochettes.dart, 23/12/2026) : programmée dans le téléphone, sur
/// son propre canal « Pochettes prêtes » (réglable à part dans Android).
Future<void> programmerAlertePochettes({
  required int id,
  required DateTime quand,
  required String titre,
  required String texte,
  required String payload,
}) async {
  if (!notificationsPossibles) return;
  try {
    if (!_fuseauxPrets) {
      tz_donnees.initializeTimeZones();
      _fuseauxPrets = true;
    }
    final langue = _langue(await SharedPreferences.getInstance());
    await _local.zonedSchedule(
      id,
      titre,
      texte,
      tz.TZDateTime.from(quand.toUtc(), tz.UTC),
      NotificationDetails(
        android: AndroidNotificationDetails(
          'pochettes',
          _tr('Pochettes prêtes', langue),
          importance: Importance.high,
          priority: Priority.high,
          color: logoEncreRose,
        ),
        iOS: const DarwinNotificationDetails(),
      ),
      androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle,
      payload: payload,
    );
  } catch (_) {}
}

/// Le téléphone autorise-t-il les notifications de l'appli ? null si on ne sait pas.
Future<bool?> notificationsAutorisees() async {
  if (!notificationsPossibles) return null;
  try {
    return await _local
        .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
        ?.areNotificationsEnabled();
  } catch (_) {
    return null;
  }
}

Future<void> annulerRappel(int id) async {
  if (!notificationsPossibles) return;
  try {
    await _local.cancel(id);
  } catch (_) {}
}


// ------------------------------------------------------------------ « C'est arrivé » (À venir, maquette 72)

/// Numéro stable de la notification de rappel d'un événement (même calcul que a_venir.dart).
int idRappelEvenement(String id) {
  final hex = id.replaceAll('-', '');
  return 900000 + ((int.tryParse(hex.length >= 5 ? hex.substring(0, 5) : hex, radix: 16) ?? 0) & 0x7ffff);
}

/// L'agent a publié la fiche d'un événement suivi : on prévient, on annule le message de secours.
Future<void> _afficherArrive(Map<String, dynamic> data) async {
  final id = data['id']?.toString() ?? '';
  final evt = data['evt']?.toString() ?? '';
  if (id.isEmpty) return;
  final prefs = await SharedPreferences.getInstance();
  final langue = _langue(prefs);
  final traduit = data['titre_$langue']?.toString() ?? '';
  final titre = langue != 'fr' && traduit.isNotEmpty ? traduit : (data['titre']?.toString() ?? '');
  final imp = (int.tryParse(data['importance']?.toString() ?? '') ?? 1).clamp(1, 5);
  if (evt.isNotEmpty) {
    try {
      await _local.cancel(idRappelEvenement(evt));
    } catch (_) {}
  }
  final texte = '$titre\n${'★' * imp} ${_tr(motsImportance[imp], langue)} · ${_tr('Lire ce qu’il apporte vraiment', langue)}';
  await _local.show(
    idRappelEvenement(evt.isEmpty ? id : evt) + 1,
    _tr('C’est arrivé', langue),
    texte,
    NotificationDetails(
      android: AndroidNotificationDetails(
        'rappels_a_venir',
        _tr('Rappels « À venir »', langue),
        importance: Importance.high,
        priority: Priority.high,
        color: logoEncreRose,
        styleInformation: BigTextStyleInformation(texte),
      ),
      iOS: const DarwinNotificationDetails(),
    ),
    payload: id, // ouvre la fiche de l'avancée
  );
}

/// Mode administrateur : nouvelles propositions des lecteurs (propositions_notif.py).
Future<void> _afficherAdmin(Map<String, dynamic> data) async {
  final titre = data['titre']?.toString() ?? 'Nouvelle proposition';
  final texte = data['texte']?.toString() ?? '';
  await _local.show(
    290,
    titre,
    texte,
    NotificationDetails(
      android: AndroidNotificationDetails(
        'administration',
        'Administration',
        importance: Importance.defaultImportance,
        color: logoEncreBleue,
        styleInformation: BigTextStyleInformation(texte),
      ),
      iOS: const DarwinNotificationDetails(),
    ),
  );
}

/// Un événement suivi est reporté, avancé, annulé ou enfin daté (maquette 79) : on prévient,
/// et on retire l'ancien rappel ; l'app le reprogrammera à la bonne date à la prochaine ouverture.
Future<void> _afficherChangement(Map<String, dynamic> data) async {
  final evt = data['evt']?.toString() ?? '';
  if (evt.isEmpty) return;
  final prefs = await SharedPreferences.getInstance();
  final langue = _langue(prefs);
  final nature = data['nature']?.toString() ?? '';
  try {
    await _local.cancel(idRappelEvenement(evt));
  } catch (_) {}
  String quand = '';
  final utc = DateTime.tryParse(data['utc']?.toString() ?? '');
  final jour = DateTime.tryParse(data['date']?.toString() ?? '');
  String deux(int x) => x.toString().padLeft(2, '0');
  if (utc != null) {
    final l = utc.toLocal();
    quand = '${deux(l.day)}/${deux(l.month)} · ${deux(l.hour)}:${deux(l.minute)}';
  } else if (jour != null) {
    quand = data['precision'] == 'jour' ? '${deux(jour.day)}/${deux(jour.month)}/${jour.year}' : '${deux(jour.month)}/${jour.year}';
  }
  final titreNotif = _tr(
      switch (nature) {
        'annule' => 'Annulé',
        'avance' => 'Date avancée',
        'precise' => 'La date est connue',
        _ => 'Reporté',
      },
      langue);
  final traduit = data['titre_$langue']?.toString() ?? '';
  final titreEvt = langue != 'fr' && traduit.isNotEmpty ? traduit : (data['titre']?.toString() ?? '');
  final texte = '$titreEvt${nature != 'annule' && quand.isNotEmpty ? '\n→ $quand' : ''}';
  await _local.show(
    idRappelEvenement(evt) + 2,
    titreNotif,
    texte,
    NotificationDetails(
      android: AndroidNotificationDetails(
        'rappels_a_venir',
        _tr('Rappels « À venir »', langue),
        importance: Importance.high,
        priority: Priority.high,
        color: logoEncreRose,
        styleInformation: BigTextStyleInformation(texte),
      ),
      iOS: const DarwinNotificationDetails(),
    ),
    payload: 'avenir:$evt',
  );
}

/// « Me le rappeler » : le téléphone s'abonne au sujet de cet événement (sans identifiant).
Future<void> abonnerEvenement(String id) async {
  if (!notificationsPossibles) return;
  try {
    await FirebaseMessaging.instance.subscribeToTopic('evt_$id');
  } catch (_) {}
}

/// Mode administrateur : abonnement au sujet réservé (nouvelles propositions des lecteurs).
Future<void> abonnerSujetAdmin(String sujet, bool oui) async {
  if (!notificationsPossibles || sujet.isEmpty) return;
  try {
    if (oui) {
      await FirebaseMessaging.instance.subscribeToTopic(sujet);
    } else {
      await FirebaseMessaging.instance.unsubscribeFromTopic(sujet);
    }
  } catch (_) {}
}

Future<void> desabonnerEvenement(String id) async {
  if (!notificationsPossibles) return;
  try {
    await FirebaseMessaging.instance.unsubscribeFromTopic('evt_$id');
  } catch (_) {}
}
