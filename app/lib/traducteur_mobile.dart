// Version Android / iPhone : traduction hors ligne avec Google ML Kit.
// La première fois qu'une langue est utilisée, son modèle (~30 Mo) est
// téléchargé ; ensuite tout se fait sur le téléphone, sans réseau.
//
// ML Kit passe toujours par l'anglais : du français vers l'arabe, il traduit deux fois et demande deux modèles. On
// part donc du texte anglais (écrit par l'agent) dès qu'il existe : une seule passe, un seul modèle, moins d'erreurs.

import 'dart:async';

import 'package:google_mlkit_translation/google_mlkit_translation.dart';

const bool traductionArticlesPossible = true;

final _gestionnaire = OnDeviceTranslatorModelManager();
final Map<String, Future<OnDeviceTranslator?>> _traducteurs = {}; // « de>vers »
final Map<String, String> _cache = {}; // « langue|texte » → traduction

TranslateLanguage? _langueMlKit(String code) {
  for (final l in TranslateLanguage.values) {
    if (l.bcpCode == code) return l;
  }
  return null;
}

/// Prépare (une seule fois) le traducteur d'une langue vers une autre. [wifi] : ses modèles ne se téléchargent qu'en Wi-Fi.
Future<OnDeviceTranslator?> _traducteur(String de, String vers, {bool wifi = false}) {
  final cle = '$de>$vers';
  return _traducteurs[cle] ??= () async {
    final source = _langueMlKit(de), cible = _langueMlKit(vers);
    if (source == null || cible == null) return null;
    try {
      for (final l in [source, cible]) {
        if (l == TranslateLanguage.english) continue; // toujours là, fourni avec ML Kit
        if (await _gestionnaire.isModelDownloaded(l.bcpCode)) continue;
        if (!await _gestionnaire.downloadModel(l.bcpCode, isWifiRequired: wifi)) throw StateError('modèle absent');
      }
      return OnDeviceTranslator(sourceLanguage: source, targetLanguage: cible);
    } catch (_) {
      unawaited(_traducteurs.remove(cle)); // on réessaiera plus tard (pas de réseau…)
      return null;
    }
  }();
}

/// Télécharge à l'avance le modèle de [langue] (au démarrage ou au choix de la
/// langue), pour que les premiers articles soient vite traduits.
Future<void> preparerTraduction(String langue) async {
  if (langue == 'fr' || langue == 'en') return;
  await _traducteur('en', langue);
}

/// Traduit un texte français dans [langue], en partant de sa version anglaise si on l'a. En cas de souci : le texte d'origine.
Future<String> traduireArticle(String texte, String langue, {String? anglais}) async {
  if (langue == 'fr' || texte.trim().isEmpty) return texte;
  final aTraduire = anglais == null || anglais.trim().isEmpty ? texte : anglais;
  final de = identical(aTraduire, texte) ? 'fr' : 'en';
  if (de == langue) return aTraduire;
  final cle = '$langue|$texte';
  final deja = _cache[cle];
  if (deja != null) return deja;
  final t = await _traducteur(de, langue);
  if (t == null) return texte;
  try {
    final resultat = await t.translateText(aTraduire);
    if (resultat.trim().isEmpty) return texte;
    _cache[cle] = resultat;
    return resultat;
  } catch (_) {
    return texte;
  }
}

/// Traduit [texte] de la langue [de] vers la langue [vers], ou null si ce n'est pas possible maintenant. Les
/// dictionnaires qui manquent se téléchargent en Wi-Fi seulement, pendant ce temps l'écran s'en passe.
Future<String?> traduireVers(String texte, {required String de, required String vers}) async {
  final t = await _traducteur(de, vers, wifi: true);
  if (t == null) return null;
  try {
    // paragraphe par paragraphe : la traduction garde les retours à la ligne
    final r = [for (final p in texte.split('\n')) p.trim().isEmpty ? '' : await t.translateText(p)].join('\n').trim();
    return r.isEmpty ? null : r;
  } catch (_) {
    return null;
  }
}
