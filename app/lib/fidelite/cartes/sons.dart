// Les sons de l'ouverture des pochettes (23/12/2026, demande de Maxime) : la déchirure, puis une harpe et un petit orchestre
// selon la rareté. Aucun bruit de carte (retournement, rangement) : Maxime ne veut que la musique. Fabriqués par app/sons/fabriquer_sons.py (gratuits, libres de droits). On peut les couper avec le haut-parleur en haut de l'écran d'ouverture ; le choix est gardé.
//
// Ils sont lus avec le volume « jeux et musique » du téléphone, sans jamais arrêter la musique que la personne écoute.
// Un souci de son (appareil, navigateur) ne doit jamais gêner l'ouverture : toutes les erreurs sont ignorées.

import 'dart:async';

import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

class Sons {
  Sons._();
  static final Sons instance = Sons._();

  /// Pour les essais et les vidéos : reçoit chaque son (« -nom » quand il est arrêté) à la place du haut-parleur.
  static void Function(String nom, double volume)? temoin;

  /// Le choix de la personne.
  final ValueNotifier<bool> actif = ValueNotifier(true);

  /// Morceaux de déchirure différents : jamais deux fois le même de suite, sinon l'oreille entend une machine.
  static const crans = 6;

  /// Combien de fois un même son peut se chevaucher.
  static final Map<String, int> _nombre = {
    'ouvre': 1, 'poussiere': 2, //
    for (var k = 0; k < crans; k++) 'cran_$k': 2,
    for (var r = 3; r <= 10; r++) 'montee_$r': 1,
    for (var r = 0; r <= 10; r++) 'revele_$r': r < 5 ? 2 : 1,
  };
  static Iterable<String> get noms => _nombre.keys;

  final Map<String, List<AudioPlayer>> _voix = {};
  final Map<String, int> _tour = {};
  Future<void>? _preparation;

  /// Charge les sons en mémoire, une fois, pendant l'écran d'attente de la première pochette.
  Future<void> preparer() => _preparation ??= _preparer();

  Future<void> _preparer() async {
    try {
      actif.value = (await SharedPreferences.getInstance()).getBool('sons_cartes') ?? true;
      if (temoin != null) return;
      await AudioPlayer.global.setAudioContext(AudioContext(
        android: const AudioContextAndroid(
            contentType: AndroidContentType.sonification, usageType: AndroidUsageType.game, audioFocus: AndroidAudioFocus.none),
        iOS: AudioContextIOS(category: AVAudioSessionCategory.ambient),
      ));
      for (final MapEntry(key: nom, value: n) in _nombre.entries) {
        for (var k = 0; k < n; k++) {
          final j = AudioPlayer();
          await j.setPlayerMode(PlayerMode.lowLatency); // gardé en mémoire : part tout de suite
          await j.setReleaseMode(ReleaseMode.stop);
          await j.setSource(AssetSource('sons/$nom.mp3'));
          (_voix[nom] ??= []).add(j);
        }
      }
    } catch (e) {
      debugPrint('Sons indisponibles : $e');
    }
  }

  void jouer(String nom, {double volume = 1}) {
    if (!actif.value) return;
    if (temoin case final f?) return f(nom, volume);
    final l = _voix[nom];
    if (l == null) return;
    final k = _tour[nom] = ((_tour[nom] ?? -1) + 1) % l.length;
    unawaited(_lancer(l[k], volume));
  }

  Future<void> _lancer(AudioPlayer j, double volume) async {
    try {
      await j.stop();
      await j.setVolume(volume);
      await j.resume();
    } catch (_) {}
  }

  void arreter(String nom) {
    if (temoin case final f?) return f('-$nom', 0);
    for (final j in _voix[nom] ?? const <AudioPlayer>[]) {
      unawaited(j.stop().catchError((_) {}));
    }
  }

  /// L'écran se ferme, ou la personne coupe le son : plus rien.
  void silence() => _voix.keys.forEach(arreter);

  Future<void> basculer() async {
    actif.value = !actif.value;
    if (!actif.value) silence();
    await (await SharedPreferences.getInstance()).setBool('sons_cartes', actif.value);
  }
}
