// Langues de l'app et traduction des textes de l'interface.
//
// - Par défaut, l'app suit la langue du téléphone (si elle est dans la liste,
//   sinon l'anglais). On peut la forcer dans Réglages → Langue.
// - Les textes de l'interface sont traduits à l'avance (textes_traduits.dart).
// - Les titres et résumés des articles sont traduits sur le téléphone
//   (voir traducteur.dart).

import 'package:flutter/widgets.dart';

import 'etat.dart';
import 'nombres.dart';
import 'textes_traduits.dart';

/// Code de langue → nom de la langue écrit dans cette langue.
/// Pour ajouter une langue, il faut aussi ses traductions (traductions/interface.txt).
const Map<String, String> languesDisponibles = {
  'fr': 'Français',
  'en': 'English',
  'es': 'Español',
  'pt': 'Português',
  'de': 'Deutsch',
  'it': 'Italiano',
  'nl': 'Nederlands',
  'pl': 'Polski',
  'ru': 'Русский',
  'uk': 'Українська',
  'tr': 'Türkçe',
  'ar': 'العربية',
  'hi': 'हिन्दी',
  'bn': 'বাংলা',
  'ur': 'اردو',
  'zh': '中文',
  'ja': '日本語',
  'ko': '한국어',
  'id': 'Bahasa Indonesia',
  'vi': 'Tiếng Việt',
};

/// Langue du téléphone si l'app la connaît, sinon l'anglais.
String langueDuTelephone() {
  for (final l in WidgetsBinding.instance.platformDispatcher.locales) {
    if (languesDisponibles.containsKey(l.languageCode)) return l.languageCode;
  }
  return 'en';
}

/// Traduit un texte de l'interface (écrit en français dans le code).
/// {n} est remplacé par [n], et la bonne forme du pluriel est choisie. Si une traduction manque : le texte français.
String tr(String francais, {int? n}) => trPour(etat.langue, francais, n: n);

/// Comme tr, dans une langue donnée (notifications reçues appli fermée).
String trPour(String langue, String francais, {int? n}) {
  final texte = choisirForme(_traduction(francais, langue), n, langue);
  return n == null ? texte : texte.replaceAll('{n}', '$n');
}

/// Textes demandés sans traduction (vérifié par les tests : il ne doit y en avoir aucun).
final Set<String> textesSansTraduction = {};

String _traduction(String francais, String langue) {
  if (langue == 'fr') return francais;
  final t = textesTraduits[langue]?[francais];
  if (t == null) textesSansTraduction.add(francais);
  if (t != null && langue == 'ko') return _coreen[francais] ??= motsEntiers(t);
  return t ?? francais;
}

final Map<String, String> _coreen = {};

/// « Épique ! » avec la ponctuation de la langue : espace avant le point en français seulement, « ¡…! » en espagnol.
String exclame(String texte) => switch (etat.langue) {
      'fr' => '$texte\u00A0!',
      'es' => '¡$texte!',
      'zh' || 'ja' => '$texte！',
      _ => '$texte!',
    };

/// Comme tr, avec des valeurs nommées : trv('Du {debut} au {fin}', {'debut': …, 'fin': …}).
/// Le pluriel suit la première valeur qui est un nombre.
String trv(String francais, Map<String, String> valeurs) {
  var t = _traduction(francais, etat.langue);
  if (t.contains(' || ')) {
    num? n;
    for (final m in RegExp(r'\{(\w+)\}').allMatches(francais)) {
      n ??= nombreLu(valeurs[m[1]] ?? '');
    }
    t = choisirForme(t, n, etat.langue);
  }
  valeurs.forEach((k, v) => t = t.replaceAll('{$k}', v));
  return t;
}

extension Majuscules on String {
  /// Tout en majuscules, avec les règles du turc (i → İ, ı → I) quand l'appli est en turc.
  String get enMajuscules => (etat.langue == 'tr' ? replaceAll('i', 'İ') : this).toUpperCase();
}

/// Espace entre les lettres des petits titres : aucun pour les écritures dont les lettres se touchent (arabe, ourdou,
/// hindi, bengali), sinon les mots se cassent en morceaux.
double espaceLettres(double espace) => const {'ar', 'ur', 'hi', 'bn'}.contains(etat.langue) ? 0 : espace;
