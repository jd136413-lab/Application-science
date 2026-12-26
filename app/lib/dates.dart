// Dates écrites comme on les écrit dans chaque langue (26/12/2026) : « 25 décembre », « December 25 »,
// « 25 de diciembre », « 25. Dezember », « 12月25日 ». Ne jamais écrire un ordre à la main (« d MMMM ») ailleurs.

import 'package:intl/intl.dart' show DateFormat;

import 'etat.dart';
import 'langues.dart';

/// À appeler après initializeDateFormatting : chiffres 0-9 partout, comme dans le reste de l'appli.
void reglerDates() {
  for (final l in const ['ar', 'bn', 'hi', 'ur']) {
    DateFormat.useNativeDigitsByDefaultFor(l, false);
  }
}

/// « lundi » à « dimanche » en une lettre ou deux : L M M J V S D, 一 二 三…, T2 T3… CN.
List<String> initialesSemaine() {
  final n = DateFormat.E(etat.langue).dateSymbols.STANDALONENARROWWEEKDAYS; // dimanche d'abord
  return [...n.skip(1), n.first];
}

/// Une heure donnée par une source (« 18:30 »), écrite dans la langue ; en français, « 18 h » quand elle est ronde.
String heureDuTexte(String hhmm) {
  final m = RegExp(r'^(\d{1,2}):(\d{2})').firstMatch(hhmm);
  if (m == null) return hhmm;
  final t = heureEcrite(DateTime(2026, 1, 1, int.parse(m[1]!), int.parse(m[2]!)));
  return etat.langue == 'fr' ? t.replaceAll(' h 00', ' h') : t;
}

String _ecrire(DateFormat f, DateTime d) => f.format(d).replaceAll('\u202F', '\u00A0').replaceAll('ʼ', '’');

/// « 25 décembre » ; [court] : « 25 déc. »
String dateJourMois(DateTime d, {bool court = false}) =>
    _ecrire(court ? DateFormat.MMMd(etat.langue) : DateFormat.MMMMd(etat.langue), d);

/// « vendredi 25 décembre » ; [court] : « ven. 25 déc. »
String dateAvecJour(DateTime d, {bool court = false}) =>
    _ecrire(court ? DateFormat.MMMEd(etat.langue) : DateFormat.MMMMEEEEd(etat.langue), d);

/// « 25 décembre 2026 »
String dateComplete(DateTime d) => _ecrire(DateFormat.yMMMMd(etat.langue), d);

/// « décembre 2026 »
String moisAnnee(DateTime d) => _ecrire(DateFormat.yMMMM(etat.langue), d);

/// « décembre » tout seul ; [court] : « déc. »
String moisSeul(DateTime d, {bool court = false}) => _ecrire(DateFormat(court ? 'LLL' : 'LLLL', etat.langue), d);

/// « vendredi »
String jourSemaine(DateTime d) => _ecrire(DateFormat('EEEE', etat.langue), d);

/// « 14 h 00 » en français, « 2:00 PM » en anglais, « 14:00 » en allemand…
String heureEcrite(DateTime d) => switch (etat.langue) {
      'fr' => '${d.hour} h ${d.minute.toString().padLeft(2, '0')}',
      'ur' => _ecrire(DateFormat.Hm(etat.langue), d), // « 2:05 p » n'est pas compréhensible
      _ => _ecrire(DateFormat.jm(etat.langue), d),
    };

/// « Du 3 au 5 décembre », « December 3 to 5 », « 12月3日〜5日 » : le mois n'est écrit qu'une fois s'il ne change pas.
String dateIntervalle(DateTime debut, DateTime fin, {bool court = false}) {
  final langue = etat.langue;
  final memeMois = debut.month == fin.month && debut.year == fin.year;
  String entier(DateTime d) => dateJourMois(d, court: court);
  String jour(DateTime d) => _ecrire(DateFormat.d(langue), d);
  if (!memeMois) return trv('Du {debut} au {fin}', {'debut': entier(debut), 'fin': entier(fin)});
  final moisDevant = const {'en', 'zh', 'ja', 'ko'}.contains(langue);
  final seul = langue == 'de' ? '${jour(debut)}.' : jour(debut);
  return trv('Du {debut} au {fin}', moisDevant ? {'debut': entier(debut), 'fin': jour(fin)} : {'debut': seul, 'fin': entier(fin)});
}

/// « D’ici fin décembre » (avec l'année si ce n'est pas celle en cours).
String dateAvantFin(DateTime d) {
  final langue = etat.langue;
  // « D'ici fin janvier » se comprend sans l'année quand c'est pour bientôt
  final annee = d.year != DateTime.now().year && d.difference(DateTime.now()).inDays > 300;
  final asie = const {'zh', 'ja', 'ko', 'vi'}.contains(langue);
  final deAnnee = langue == 'es' || langue == 'pt' ? ' de' : '';
  // « до конца марта » : le mois comme dans « 25 марта » (en russe, en ukrainien et en polonais, il change de fin)
  final nom = const {'pl', 'ru', 'uk'}.contains(langue) ? _ecrire(DateFormat('d MMMM', langue), d).split(' ').last : moisSeul(d);
  final mois = asie && annee ? moisAnnee(d) : '$nom${annee ? '$deAnnee ${d.year}' : ''}';
  return trv('D’ici fin {mois}', {'mois': mois});
}
