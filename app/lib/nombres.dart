// Écriture des nombres dans les 20 langues (26/12/2026) : séparateurs, grands nombres en mots, pluriels.
//
// Chaque langue compte à sa façon : « 384 400 » en français, « 384.400 » en allemand, « 3,84,400 » en hindi ;
// au-dessus du million, « 210万 » en japonais et non « 2,1 百万 », « 21 लाख » en hindi, « 2,1 millones de km »
// en espagnol. Tout passe par ici.

import 'package:intl/intl.dart' show NumberFormat;

/// Langue des séparateurs. Le bengali garde les chiffres 0-9, comme le reste de l'appli.
String _format(String langue) => langue == 'bn' ? 'en_IN' : langue;

/// [v] avec les séparateurs de la langue et au plus [decimales] décimales (zéros inutiles retirés).
String nombreEcrit(num v, String langue, {int decimales = 0}) {
  final f = NumberFormat.decimalPattern(_format(langue))
    ..minimumFractionDigits = 0
    ..maximumFractionDigits = decimales.clamp(0, 12);
  // espace insécable simple : l'espace fine (U+202F) n'existe pas dans toutes les polices
  return f.format(v).replaceAll('\u202F', '\u00A0').replaceAll('\u200E', '');
}

/// Mots des grands nombres, du plus grand au plus petit. « un || plusieurs » : singulier et pluriel ;
/// en arabe, « autres || de 3 à 10 ».
const Map<String, List<(double, String)>> _grands = {
  'fr': [(1e18, 'milliard de milliards || milliards de milliards'), (1e15, 'million de milliards || millions de milliards'),
    (1e9, 'milliard || milliards'), (1e6, 'million || millions')],
  'en': [(1e18, 'quintillion'), (1e15, 'quadrillion'), (1e12, 'trillion'), (1e9, 'billion'), (1e6, 'million')],
  'es': [(1e18, 'trillón || trillones'), (1e15, 'mil billones'), (1e12, 'billón || billones'), (1e9, 'mil millones'), (1e6, 'millón || millones')],
  'pt': [(1e18, 'quintilhão || quintilhões'), (1e15, 'quatrilhão || quatrilhões'), (1e12, 'trilhão || trilhões'), (1e9, 'bilhão || bilhões'),
    (1e6, 'milhão || milhões')],
  'de': [(1e18, 'Trillion || Trillionen'), (1e15, 'Billiarde || Billiarden'), (1e12, 'Billion || Billionen'), (1e9, 'Milliarde || Milliarden'),
    (1e6, 'Million || Millionen')],
  'it': [(1e18, 'miliardo di miliardi || miliardi di miliardi'), (1e15, 'milione di miliardi || milioni di miliardi'),
    (1e9, 'miliardo || miliardi'), (1e6, 'milione || milioni')],
  'nl': [(1e18, 'triljoen'), (1e15, 'biljard'), (1e12, 'biljoen'), (1e9, 'miljard'), (1e6, 'miljoen')],
  'pl': [(1e18, 'trylionów'), (1e15, 'biliardów'), (1e12, 'bln'), (1e9, 'mld'), (1e6, 'mln')],
  'ru': [(1e18, 'квинтлн'), (1e15, 'квадрлн'), (1e12, 'трлн'), (1e9, 'млрд'), (1e6, 'млн')],
  'uk': [(1e18, 'квінтлн'), (1e15, 'квадрлн'), (1e12, 'трлн'), (1e9, 'млрд'), (1e6, 'млн')],
  'tr': [(1e18, 'kentilyon'), (1e15, 'katrilyon'), (1e12, 'trilyon'), (1e9, 'milyar'), (1e6, 'milyon')],
  'ar': [(1e18, 'كوينتليون'), (1e15, 'كوادريليون'), (1e12, 'تريليون || تريليونات'), (1e9, 'مليار || مليارات'), (1e6, 'مليون || ملايين')],
  'hi': [(1e18, 'अरब अरब'), (1e12, 'लाख करोड़'), (1e9, 'अरब'), (1e7, 'करोड़'), (1e5, 'लाख')],
  'bn': [(1e14, 'কোটি কোটি'), (1e12, 'লাখ কোটি'), (1e7, 'কোটি'), (1e5, 'লাখ')],
  'ur': [(1e18, 'ارب ارب'), (1e11, 'کھرب'), (1e9, 'ارب'), (1e7, 'کروڑ'), (1e5, 'لاکھ')],
  'zh': [(1e16, '亿亿'), (1e12, '万亿'), (1e8, '亿'), (1e4, '万')],
  'ja': [(1e16, '京'), (1e12, '兆'), (1e8, '億'), (1e4, '万')],
  'ko': [(1e16, '경'), (1e12, '조'), (1e8, '억'), (1e4, '만')],
  'id': [(1e18, 'kuintiliun'), (1e15, 'kuadriliun'), (1e12, 'triliun'), (1e9, 'miliar'), (1e6, 'juta')],
  'vi': [(1e18, 'tỷ tỷ'), (1e15, 'triệu tỷ'), (1e12, 'nghìn tỷ'), (1e9, 'tỷ'), (1e6, 'triệu')],
};

/// Écriture des chiffres devant le mot : 3 chiffres utiles (1,25 · 12,5 · 125).
String _court(double x, String langue) => nombreEcrit(x, langue, decimales: x.abs() < 10 ? 2 : (x.abs() < 100 ? 1 : 0));

/// [v] coupé en (nombre, mot) : (« 1,2 », « million »). Mot vide sous le million : à écrire en chiffres.
(String, String) grandEnMots(double v, String langue, {String Function(double x, String langue) ecrire = _court}) {
  if (v.abs() < 1e6) return ('', '');
  for (final (seuil, mots) in _grands[langue] ?? _grands['en']!) {
    if (v.abs() < seuil) continue;
    final x = v / seuil;
    final formes = mots.split(' || ');
    final a = x.abs();
    final forme = formes.length == 1
        ? 0
        : switch (langue) {
            'fr' => a >= 2 ? 1 : 0,
            'ar' => a == a.roundToDouble() && a >= 3 && a <= 10 ? 1 : 0,
            _ => a == 1 ? 0 : 1,
          };
    return (ecrire(x, langue), formes[forme]);
  }
  return ('', '');
}

/// Mots proposés pour écrire vite un grand nombre (mille, millions…), du plus petit au plus grand.
List<(double, String)> multiplicateurs(String langue) {
  final mille = switch (langue) {
    'fr' => 'mille',
    'en' => 'thousand',
    'es' || 'pt' => 'mil',
    'de' => 'Tausend',
    'it' => 'mila',
    'nl' => 'duizend',
    'pl' => 'tys.',
    'ru' => 'тыс.',
    'uk' => 'тис.',
    'tr' => 'bin',
    'ar' => 'ألف',
    'hi' => 'हज़ार',
    'bn' => 'হাজার',
    'ur' => 'ہزار',
    'id' => 'ribu',
    'vi' => 'nghìn',
    _ => '',
  };
  return [
    if (mille.isNotEmpty) (1e3, mille),
    if (langue == 'fr') ...const [(1e6, 'millions'), (1e9, 'milliards'), (1e12, 'mille milliards')] else
      for (final (seuil, mots) in (_grands[langue] ?? _grands['en']!).reversed)
        if (seuil <= 1e12) (seuil, mots.split(' || ')[langue == 'ar' ? 0 : mots.split(' || ').length - 1]),
  ];
}

/// Nombre tapé par la personne : « 1 234,5 », « 1.234,5 », « 1,234.5 », chiffres arabes, hindis ou bengalis compris.
double? nombreTape(String texte, String langue) {
  final b = StringBuffer();
  for (final c in texte.runes) {
    final debut = const [0x660, 0x6F0, 0x966, 0x9E6].where((d) => c >= d && c < d + 10).firstOrNull;
    b.writeCharCode(debut != null ? 0x30 + c - debut : (c == 0x66B ? 0x2C : (c == 0x2212 ? 0x2D : c)));
  }
  var t = b.toString().replaceAll(RegExp(r'[\s\u00A0\u202F\u066C]'), '');
  final point = t.lastIndexOf('.'), virgule = t.lastIndexOf(',');
  if (point >= 0 && virgule >= 0) {
    t = point > virgule ? t.replaceAll(',', '') : t.replaceAll('.', '').replaceAll(',', '.');
  } else {
    // un seul signe : des milliers si la langue l'emploie ainsi (« 1,234 » en anglais, « 1.234 » en allemand)
    final milliers = nombreEcrit(1234567, langue).replaceAll(RegExp(r'\d'), '');
    final s = milliers.startsWith('.') ? r'\.' : (milliers.startsWith(',') ? ',' : '');
    if (s.isNotEmpty && RegExp('^-?[1-9]\\d{0,2}($s\\d{2,3})*$s\\d{3}\$').hasMatch(t)) t = t.replaceAll(RegExp(s), '');
    t = t.replaceAll(',', '.');
  }
  return double.tryParse(t);
}

/// « 1,2 million », « 210万 » : le mot collé au nombre en chinois, en japonais et en coréen.
String collerMot(String nombre, String mot, String langue) {
  if (mot.isEmpty) return nombre;
  return const {'zh', 'ja', 'ko'}.contains(langue) ? '$nombre$mot' : '$nombre $mot';
}

/// « 71 % », « 71% », « %71 » en turc.
String pourcentEcrit(String nombre, String langue) => switch (langue) {
      'fr' || 'es' || 'de' || 'ru' || 'uk' => '$nombre\u00A0%',
      'tr' => '%$nombre',
      _ => '$nombre%',
    };

/// Le nombre et ce que l'on compte : « 384 400 km », « 3,1 milliards de paires de bases », « 38万km ».
String avecUnite(String nombre, String mot, String unite, String langue) {
  final n = collerMot(nombre, mot, langue);
  if (unite.isEmpty) return n;
  if (unite == '%') return mot.isEmpty ? pourcentEcrit(nombre, langue) : '$n %';
  if ((langue == 'zh' || langue == 'ja') && (mot.isNotEmpty || unite.codeUnitAt(0) > 0x2E7F)) return '$n$unite';
  if (mot.isEmpty) return '$n\u00A0$unite';
  return '$n ${RegExp(r'^[A-Za-zÀ-ÿœŒ]').hasMatch(unite) ? liaison(unite, langue) : ''}$unite';
}

/// Le petit mot entre « millions » et ce que l'on compte : « 2 millions de km », « 1 million d’espèces »,
/// « 2 millones de km », « 2 milioni di km ». Rien dans les autres langues.
String liaison(String suite, String langue) => switch (langue) {
      'fr' => RegExp(r'^[aeiouyàâéèêëîïôöûüœAEIOUYÉÈÊÎŒ]').hasMatch(suite) ? 'd’' : 'de ',
      'es' || 'pt' => 'de ',
      'it' => 'di ',
      _ => '',
    };

/// Numéro de la forme à prendre pour [v] dans [langue], parmi [formes] (voir traductions/generer.py) :
/// 2 formes (un, plusieurs), 3 (un, quelques-uns, beaucoup) ou 4 (un, deux, de 3 à 10, plus).
int formePluriel(num v, String langue, int formes) {
  final entier = v == v.roundToDouble();
  final n = v.abs().round();
  switch (formes) {
    case 2:
      return v.abs() == 1 || (langue == 'hi' && v == 0) ? 0 : 1;
    case 3:
      if (!entier) return 1; // « 1,5 карточки »
      final u = n % 10, d = n % 100;
      if (langue == 'pl' ? n == 1 : u == 1 && d != 11) return 0;
      return u >= 2 && u <= 4 && (d < 12 || d > 14) ? 1 : 2;
    case 4:
      if (!entier) return 3;
      if (n == 1 || n == 2) return n - 1;
      return n % 100 >= 3 && n % 100 <= 10 ? 2 : 3;
    default:
      return 0;
  }
}

/// Nombre lu dans un texte déjà écrit (« 1 234 », « 12.500 », « 1,5 ») ; suivi d'un mot (« 2 millions »),
/// il compte comme « beaucoup ». null : pas de nombre.
num? nombreLu(String texte) {
  final t = texte.replaceAll(RegExp(r'[\s\u00A0\u202F\u200E]'), '');
  final m = RegExp(r'^-?\d[\d.,]*').firstMatch(t);
  if (m == null) return t.startsWith('∞') ? 1000000 : null;
  if (m.end < t.length) return 1000000;
  final c = m[0]!;
  if (RegExp(r'^-?[1-9]\d{0,2}([.,]\d{2,3})*[.,]\d{3}$').hasMatch(c)) return num.parse(c.replaceAll(RegExp(r'[.,]'), ''));
  return num.tryParse(c.replaceAll(',', '.')) ?? 1000000;
}

/// La bonne forme d'une traduction « un || plusieurs » pour [n] (la dernière quand le nombre est inconnu).
String choisirForme(String texte, num? n, String langue) {
  if (!texte.contains(' || ')) return texte;
  final formes = texte.split(' || ');
  return formes[n == null ? formes.length - 1 : formePluriel(n, langue, formes.length)];
}

/// Mots énumérés : « a, b » ; la virgule de l'arabe et de l'ourdou (،) ou le « 、 » du chinois et du japonais.
String enumeration(Iterable<String> mots, String langue) =>
    mots.join(switch (langue) { 'ar' || 'ur' => '، ', 'zh' || 'ja' => '、', _ => ', ' });

/// « +40 », « −10 % » : dans une écriture de droite à gauche, le signe passerait de l'autre côté du nombre.
String avecSigne(String signe, String nombre, String langue) =>
    langue == 'ar' || langue == 'ur' ? '\u200E$signe$nombre\u200E' : '$signe$nombre';

/// « 3 h 05 », « 12 min », à la manière de chaque langue (« 3 Std. 05 Min. », « 3時間5分 »).
String dureeEcrite(int heures, int minutes, String langue) {
  final (h, m) = switch (langue) {
    'en' => ('h', 'min'),
    'de' => ('Std.', 'Min.'),
    'nl' => ('u', 'min'),
    'pl' => ('godz.', 'min'),
    'ru' => ('ч', 'мин'),
    'uk' => ('год', 'хв'),
    'tr' => ('sa.', 'dk.'),
    'ar' => ('س', 'د'),
    'hi' => ('घंटे', 'मिनट'),
    'bn' => ('ঘণ্টা', 'মিনিট'),
    'ur' => ('گھنٹے', 'منٹ'),
    'zh' => ('小时', '分钟'),
    'ja' => ('時間', '分'),
    'ko' => ('시간', '분'),
    'id' => ('jam', 'mnt'),
    'vi' => ('giờ', 'phút'),
    _ => ('h', 'min'),
  };
  if (langue == 'zh' || langue == 'ja' || langue == 'ko') {
    final entre = langue == 'ko' ? ' ' : '';
    return heures == 0 ? '$minutes$m' : (minutes == 0 ? '$heures$h' : '$heures$h$entre$minutes$m');
  }
  if (heures == 0) return '$minutes\u00A0$m';
  if (langue == 'fr') return '$heures\u00A0h\u00A0${minutes.toString().padLeft(2, '0')}';
  return minutes == 0 ? '$heures\u00A0$h' : '$heures\u00A0$h $minutes\u00A0$m';
}

/// Coréen : sans cela, un mot est coupé n'importe où en fin de ligne (« 떨쳤습 / 니다 »). Un caractère invisible entre les
/// lettres d'un mot l'oblige à passer en entier à la ligne suivante, comme dans les livres coréens.
String motsEntiers(String coreen) => coreen.replaceAll(_dansUnMotCoreen, '\u2060');
final RegExp _dansUnMotCoreen = RegExp(r'(?<=[\uac00-\ud7a3])(?=[^\s\u2060])|(?<=[^\s\u2060])(?=[\uac00-\ud7a3])');
