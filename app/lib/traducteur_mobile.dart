// Version Android / iPhone : traduction hors ligne avec Google ML Kit.
// La première fois qu'une langue est utilisée, son modèle (~30 Mo) est
// téléchargé ; ensuite tout se fait sur le téléphone, sans réseau.

import 'package:google_mlkit_translation/google_mlkit_translation.dart';

const bool traductionArticlesPossible = true;

final _gestionnaire = OnDeviceTranslatorModelManager();
final Map<String, Future<OnDeviceTranslator?>> _traducteurs = {};
final Map<String, String> _cache = {}; // « langue|texte » → traduction

TranslateLanguage? _langueMlKit(String code) {
  for (final l in TranslateLanguage.values) {
    if (l.bcpCode == code) return l;
  }
  return null;
}

/// Prépare (une seule fois par langue) le traducteur français → langue.
Future<OnDeviceTranslator?> _traducteur(String langue) {
  return _traducteurs.putIfAbsent(langue, () async {
    final cible = _langueMlKit(langue);
    if (cible == null) return null;
    try {
      for (final code in [TranslateLanguage.french.bcpCode, cible.bcpCode]) {
        if (!await _gestionnaire.isModelDownloaded(code)) {
          await _gestionnaire.downloadModel(code, isWifiRequired: false);
        }
      }
      return OnDeviceTranslator(sourceLanguage: TranslateLanguage.french, targetLanguage: cible);
    } catch (_) {
      _traducteurs.remove(langue); // on réessaiera plus tard (pas de réseau…)
      return null;
    }
  });
}

/// Télécharge à l'avance le modèle de [langue] (au démarrage ou au choix de la
/// langue), pour que les premiers articles ne restent pas en français.
Future<void> preparerTraduction(String langue) async {
  if (langue == 'fr') return;
  await _traducteur(langue);
}

/// Traduit un texte français dans [langue]. En cas de souci : le texte d'origine.
Future<String> traduireArticle(String texte, String langue) async {
  if (langue == 'fr' || texte.trim().isEmpty) return texte;
  final cle = '$langue|$texte';
  final deja = _cache[cle];
  if (deja != null) return deja;
  final t = await _traducteur(langue);
  if (t == null) return texte;
  try {
    final resultat = await t.translateText(texte);
    if (resultat.trim().isEmpty) return texte;
    _cache[cle] = resultat;
    return resultat;
  } catch (_) {
    return texte;
  }
}

final Map<String, Future<OnDeviceTranslator?>> _depuis = {};

/// Traduit [texte] de la langue [de] vers la langue [vers], ou null si ce n'est pas possible maintenant. Les
/// dictionnaires qui manquent se téléchargent en Wi-Fi seulement, pendant ce temps l'écran s'en passe.
Future<String?> traduireVers(String texte, {required String de, required String vers}) async {
  final source = _langueMlKit(de), cible = _langueMlKit(vers);
  if (source == null || cible == null) return null;
  final cle = '$de>$vers';
  try {
    final t = await (_depuis[cle] ??= () async {
      for (final l in [source, cible]) {
        if (!await _gestionnaire.isModelDownloaded(l.bcpCode) && !await _gestionnaire.downloadModel(l.bcpCode, isWifiRequired: true)) return null;
      }
      return OnDeviceTranslator(sourceLanguage: source, targetLanguage: cible);
    }());
    if (t == null) {
      _depuis.remove(cle);
      return null;
    }
    // paragraphe par paragraphe : la traduction garde les retours à la ligne
    final r = [for (final p in texte.split('\n')) p.trim().isEmpty ? '' : await t.translateText(p)].join('\n').trim();
    return r.isEmpty ? null : r;
  } catch (_) {
    _depuis.remove(cle);
    return null;
  }
}
