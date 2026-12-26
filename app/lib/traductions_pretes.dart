// Traductions des fiches et des rendez-vous préparées à l'avance (26/12/2026), pour les langues autres que le français et
// l'anglais. Un robot gratuit (agent/langues/, workflow langues.yml) traduit chaque nouveau texte dès sa publication et le
// range dans un petit fichier par langue. L'appli télécharge seulement le fichier de sa langue et le garde : les textes
// s'affichent traduits tout de suite, même sans réseau. S'il en manque un, le téléphone le traduit lui-même (ML Kit).

import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

/// Branche « traductions » du dépôt : <langue>.json, 5 minutes de mémoire chez GitHub.
const String adresseTraductions = 'https://raw.githubusercontent.com/jd136413-lab/Application-science/traductions/';

/// Repère d'un texte français dans le fichier. À garder pareil dans agent/langues/traduire.py.
String cleTexte(String francais) => md5.convert(utf8.encode(francais.trim())).toString().substring(0, 12);

Map<String, String> _lire(String json) {
  final t = (jsonDecode(json) as Map)['textes'] as Map;
  return {for (final e in t.entries) '${e.key}': '${e.value}'};
}

class TraductionsPretes extends ChangeNotifier {
  String _langue = '';
  Map<String, String> _textes = const {};
  DateTime? _demande;

  /// Pour les tests : lit une adresse avec son repère de version.
  Future<http.Response> Function(Uri, Map<String, String>) telecharger = (u, h) => http.get(u, headers: h);

  /// Des traductions sont là pour cette langue.
  bool pour(String langue) => langue == _langue && _textes.isNotEmpty;

  String? lire(String francais, String langue) {
    if (!pour(langue) || francais.trim().isEmpty) return null;
    final t = _textes[cleTexte(francais)];
    final i = t == null ? francais.indexOf(' : ') : -1;
    if (i < 1) return t;
    // « mot : définition » du vocabulaire : les deux morceaux sont traduits à part
    final mot = _textes[cleTexte(francais.substring(0, i))], definition = _textes[cleTexte(francais.substring(i + 3))];
    return mot == null || definition == null ? null : '$mot${const {'zh', 'ja'}.contains(langue) ? '：' : ': '}$definition';
  }

  Future<File?> _fichier(String nom) async {
    if (kIsWeb) return null; // le navigateur garde lui-même le fichier
    final d = Directory('${(await getApplicationSupportDirectory()).path}/langues');
    await d.create(recursive: true);
    return File('${d.path}/$nom');
  }

  @visibleForTesting
  void mettre(String langue, Map<String, String> textes) {
    _langue = langue;
    _textes = textes;
    notifyListeners();
  }

  /// Fichier gardé d'abord (aucune attente), puis la version du jour s'il y en a une nouvelle. À rappeler au retour
  /// dans l'appli : rien n'est demandé plus d'une fois par demi-heure. Renvoie vrai si la langue est servie.
  Future<bool> charger(String langue) async {
    if (langue == 'fr' || langue == 'en') return true;
    File? garde, version;
    if (langue != _langue) {
      _langue = langue;
      _textes = const {};
      _demande = null;
    }
    try {
      garde = await _fichier('$langue.json');
      version = await _fichier('$langue.version');
      if (_textes.isEmpty && garde != null && await garde.exists()) {
        final t = await compute(_lire, await garde.readAsString());
        if (langue != _langue) return false; // langue changée entre-temps
        _textes = t;
        notifyListeners();
      }
    } catch (_) {} // fichier abîmé : on le retélécharge
    final d = _demande;
    if (d != null && DateTime.now().difference(d) < const Duration(minutes: 30)) return pour(langue);
    _demande = DateTime.now();
    try {
      final etag = _textes.isNotEmpty && version != null && await version.exists() ? await version.readAsString() : null;
      final r = await telecharger(Uri.parse('$adresseTraductions$langue.json'), {if (etag != null) 'If-None-Match': etag})
          .timeout(const Duration(seconds: 30));
      if (r.statusCode != 200) return pour(langue); // 304 : rien de nouveau
      final corps = utf8.decode(r.bodyBytes);
      final t = await compute(_lire, corps);
      if (langue != _langue) return false;
      _textes = t;
      notifyListeners();
      if (garde != null) {
        await garde.writeAsString(corps);
        final e = r.headers['etag'];
        if (e != null) await version?.writeAsString(e);
      }
    } catch (_) {
      _demande = null; // pas de réseau : on redemandera au prochain passage
    }
    return pour(langue);
  }
}

final traductionsPretes = TraductionsPretes();
