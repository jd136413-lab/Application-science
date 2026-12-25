// L'heure sûre (25/12/2026, demande de Maxime : « fais en sorte qu'on ne puisse pas changer l'heure du téléphone »).
//
// Avant, avancer l'heure du téléphone donnait des pochettes, de la poussière et de nouvelles questions. Maintenant :
//  - la vraie heure vient d'internet : la date que chaque serveur écrit dans l'en-tête de sa réponse (Supabase, ou le site
//    lui-même sur la version web). Une seule petite requête à l'ouverture et de temps en temps au retour, sans rien envoyer ;
//  - entre deux, elle avance avec le temps écoulé depuis l'allumage du téléphone, que le réglage de l'heure ne change pas ;
//  - sans internet, l'appli continue donc à compter juste. Après un redémarrage sans internet, elle repart de la dernière
//    heure connue : elle peut être en retard, jamais en avance, et se rattrape à la connexion suivante.
//
// L'heure du téléphone n'est lue qu'une fois : au tout premier lancement, en attendant la réponse d'internet.
// Les notifications, elles, sont posées à l'heure du téléphone : [versTelephone].

import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../donnees.dart' show supabaseCle, supabaseUrl;
import '../reglages.dart' show lienWeb;
import 'uptime_vide.dart' if (dart.library.ffi) 'uptime_telephone.dart' as systeme;

/// « Fri, 25 Dec 2026 22:11:00 GMT » (la date des réponses d'internet) ; null si elle est illisible.
DateTime? lireDateHttp(String? s) {
  final m = RegExp(r'(\d{1,2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT').firstMatch(s ?? '');
  if (m == null) return null;
  final mois = const ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].indexOf(m[2]!) + 1;
  if (mois == 0) return null;
  int n(int k) => int.parse(m[k]!);
  return DateTime.utc(n(3), mois, n(1), n(4), n(5), n(6));
}

class HeureSure extends ChangeNotifier {
  static const _cle = 'heure_sure';

  /// Remplaçables dans les tests : l'heure du téléphone, le temps depuis son allumage, l'heure d'internet.
  final DateTime Function() telephone;
  final Duration? Function() allumage;
  final Future<DateTime?> Function() internet;
  HeureSure({this.telephone = DateTime.now, this.allumage = systeme.depuisDemarrage, this.internet = heureInternet});

  final Stopwatch _chrono = Stopwatch()..start(); // sur le site : à la place du temps depuis l'allumage
  Duration get _ecoule => allumage() ?? _chrono.elapsed;

  DateTime? _base; // une heure connue (UTC)…
  Duration _repere = Duration.zero; // … et le temps écoulé à ce moment-là
  Duration? _derniereSynchro;
  Timer? _essais;
  Future<bool>? _enCours;

  /// L'heure vient d'internet depuis l'ouverture de l'appli.
  bool get verifiee => _derniereSynchro != null;

  /// L'heure à utiliser pour tout ce qui fait gagner quelque chose (heure locale).
  DateTime maintenant() => _base == null ? telephone() : _base!.add(_ecoule - _repere).toLocal();

  /// Relit la dernière heure connue, puis demande la vraie à internet.
  Future<void> charger() async {
    var douteuse = true;
    try {
      final p = (await SharedPreferences.getInstance()).getStringList(_cle);
      if (p != null) {
        final garde = Duration(milliseconds: int.parse(p[1]));
        final ici = allumage();
        _base = DateTime.fromMillisecondsSinceEpoch(int.parse(p[0]), isUtc: true);
        // téléphone rallumé depuis (ou site rouvert) : le temps passé éteint est inconnu, on repart de la dernière heure
        douteuse = ici == null || ici < garde;
        _repere = douteuse ? _ecoule : garde;
      }
    } catch (_) {}
    if (_base == null) _poser(telephone());
    unawaited(garder());
    final synchro = synchroniser();
    // heure peut-être en retard : on laisse un instant à internet, sans bloquer l'ouverture
    if (douteuse) await synchro.timeout(const Duration(milliseconds: 1500), onTimeout: () => false);
    _essais ??= Timer.periodic(const Duration(minutes: 1), (t) {
      if (!verifiee) unawaited(synchroniser());
      unawaited(garder());
    });
  }

  void _poser(DateTime t) {
    _base = t.toUtc();
    _repere = _ecoule;
  }

  /// Au retour dans l'appli : une nouvelle vérification si la dernière date un peu.
  Future<void> auRetour() async {
    final d = _derniereSynchro, delai = allumage() == null ? const Duration(minutes: 1) : const Duration(hours: 6);
    if (d == null || _ecoule - d > delai) await synchroniser();
  }

  /// Demande l'heure à internet. Faux s'il n'y a pas de réseau.
  Future<bool> synchroniser() => _enCours ??= _synchroniser().whenComplete(() => _enCours = null);

  Future<bool> _synchroniser() async {
    final avant = _ecoule;
    DateTime? t;
    try {
      t = await internet();
    } catch (_) {}
    if (t == null || t.isBefore(DateTime.utc(2026, 12, 25))) return false;
    final attente = _ecoule - avant;
    if (attente > const Duration(seconds: 20)) return false; // réponse trop lente (appli mise en veille) : à refaire
    final vraie = t.add(attente ~/ 2);
    _derniereSynchro = _ecoule;
    final ecart = vraie.difference(maintenant()).abs();
    if (ecart > const Duration(seconds: 3)) {
      _poser(vraie);
      await garder();
      notifyListeners();
    }
    return true;
  }

  /// Garde l'heure sur le téléphone (aussi à chaque enregistrement de la collection : elle ne peut pas revenir en arrière).
  Future<void> garder() async {
    if (_base == null) return;
    try {
      final e = _ecoule, t = _base!.add(e - _repere);
      await (await SharedPreferences.getInstance()).setStringList(_cle, ['${t.millisecondsSinceEpoch}', '${e.inMilliseconds}']);
    } catch (_) {}
  }

  /// L'instant [t] à l'heure du téléphone, pour une notification : elle sonne au bon moment même si l'heure est mal réglée.
  DateTime versTelephone(DateTime t) {
    if (_base == null) return t;
    final ecart = telephone().difference(maintenant());
    return ecart.abs() < const Duration(seconds: 30) ? t : t.add(ecart);
  }

  @override
  void dispose() {
    _essais?.cancel();
    super.dispose();
  }
}

/// L'heure écrite par un serveur que l'appli utilise déjà.
Future<DateTime?> heureInternet() async {
  // une adresse jamais vue à chaque fois : la réponse ne peut pas être une vieille copie
  final hasard = 'h=${DateTime.now().microsecondsSinceEpoch}';
  final adresses = [
    if (kIsWeb) Uri.base.resolve('version.json?$hasard') else ...[
      if (supabaseUrl.isNotEmpty) Uri.parse('$supabaseUrl/auth/v1/health'),
      Uri.parse('$lienWeb/version.json?$hasard'),
    ],
  ];
  for (final a in adresses) {
    try {
      final r = await http.head(a, headers: {if (!kIsWeb && '$a'.startsWith(supabaseUrl)) 'apikey': supabaseCle}).timeout(const Duration(seconds: 6));
      final t = lireDateHttp(r.headers['date']);
      if (t != null) return t;
    } catch (_) {} // pas de réseau, ou ce serveur ne répond pas : le suivant
  }
  return null;
}

final heureSure = HeureSure();
