// Série bienveillante avec Nova (maquette 122, 19/12/2026).
//
// Un jour compte si la personne lit une fiche OU joue un jeu du jour (journal : 'lecture',
// 'jeu_chiffre', 'quiz_jour'). Rien n'est jamais perdu par la faute d'un oubli isolé :
//  • un joker est gagné à chaque semaine complète (7 jours actifs d'affilée), 2 au plus ;
//  • un jour manqué utilise un joker tout seul : la série continue ;
//  • le jour en cours ne casse jamais la série (on a jusqu'à minuit) ;
//  • la série et le record ne s'affichent que pour encourager (jamais de « tu vas perdre »).
// Paliers fêtés sobrement : 3, 7, 30, 100 et 365 jours.

import 'package:flutter/material.dart';

import '../langues.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'journal.dart';

/// Actions du journal qui font compter une journée.
// 'vocabulaire' : le jeu a été supprimé le 23/12/2026, mais les jours où il a été joué comptent toujours.
const List<String> actionsActives = ['lecture', 'jeu_chiffre', 'quiz_jour', 'vocabulaire'];

/// Paliers de série fêtés.
const List<int> paliersSerie = [3, 7, 30, 100, 365];

/// Pochettes bonus gagnées chaque jour actif selon la série (demande de Maxime du 22/12) : 1 dès 3 jours, 2 dès 7,
/// 3 dès 30, 4 dès 100, 5 dès 365.
int pochettesPourSerie(int serie) => paliersSerie.where((p) => serie >= p).length;

/// « 2 pochettes bonus aujourd’hui grâce à ta série ! »
String texteBonusSerie(int n) =>
    n == 1 ? tr('1 pochette bonus aujourd’hui grâce à ta série !') : tr('{n} pochettes bonus aujourd’hui grâce à ta série !', n: n);

/// Jokers au plus en réserve.
const int jokersMax = 2;

/// Couleurs de la série (flamme orange, joker bleu).
const Color orangeSerie = Color(0xFFFF7A1A);
const Color bleuJoker = Color(0xFF3D7BFF);

class EtatSerie {
  /// Jours actifs d'affilée (les jours protégés par un joker ne comptent pas, mais ne cassent rien).
  final int serie;
  final int record;
  final int jokers;

  /// Jours sauvés par un joker (2026-12-17…).
  final Set<String> joursJoker;
  final Set<String> joursActifs;
  final bool aujourdhuiActif;

  /// Jours actifs depuis le 7e jour (pour la prochaine semaine complète, 0 à 6).
  final int versProchainJoker;

  const EtatSerie({
    this.serie = 0,
    this.record = 0,
    this.jokers = 0,
    this.joursJoker = const {},
    this.joursActifs = const {},
    this.aujourdhuiActif = false,
    this.versProchainJoker = 0,
  });

  /// Palier atteint exactement aujourd'hui (à fêter), sinon null.
  int? get palierDuJour => aujourdhuiActif && paliersSerie.contains(serie) ? serie : null;

  /// Prochain palier à atteindre (null au-delà de 365).
  int? get prochainPalier {
    for (final p in paliersSerie) {
      if (p > serie) return p;
    }
    return null;
  }
}

DateTime _jour(String k) {
  final m = k.split('-');
  return DateTime(int.parse(m[0]), int.parse(m[1]), int.parse(m[2]));
}

/// Calcule la série à partir des jours actifs (clés 2026-12-18) et de la date du jour.
EtatSerie calculerSerie(Set<String> actifs, DateTime maintenant, {int recordGarde = 0}) {
  final auj = DateTime(maintenant.year, maintenant.month, maintenant.day);
  final cleAuj = cleJour(auj);
  if (actifs.isEmpty) return EtatSerie(record: recordGarde);
  final premier = actifs.map(_jour).reduce((a, b) => a.isBefore(b) ? a : b);
  var serie = 0, record = recordGarde, jokers = 0, semaine = 0;
  final joursJoker = <String>{};
  // Jour par jour (DateTime(a, m, j + 1) : pas de souci d'heure d'été).
  for (var d = premier; !d.isAfter(auj); d = DateTime(d.year, d.month, d.day + 1)) {
    final k = cleJour(d);
    if (actifs.contains(k)) {
      serie++;
      semaine++;
      if (semaine == 7) {
        semaine = 0;
        if (jokers < jokersMax) jokers++;
      }
      if (serie > record) record = serie;
    } else if (k == cleAuj) {
      break; // la journée n'est pas finie : rien n'est perdu
    } else if (serie > 0 && jokers > 0) {
      jokers--;
      joursJoker.add(k);
    } else {
      serie = 0;
      semaine = 0;
    }
  }
  return EtatSerie(
    serie: serie,
    record: record,
    jokers: jokers,
    joursJoker: joursJoker,
    joursActifs: actifs,
    aujourdhuiActif: actifs.contains(cleAuj),
    versProchainJoker: semaine,
  );
}

/// Série actuelle d'après le journal du téléphone.
EtatSerie serieActuelle({int recordGarde = 0}) =>
    calculerSerie(journal.joursAvec(actionsActives), journal.maintenant(), recordGarde: recordGarde);

/// Petite pastille de l'en-tête de l'accueil : flamme + nombre. Cachée si la série est à 0.
/// Plus pâle tant qu'aujourd'hui ne compte pas encore (sans reproche : juste un signe discret).
class PastilleSerie extends StatelessWidget {
  final EtatSerie serie;
  final VoidCallback onTap;
  const PastilleSerie({super.key, required this.serie, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final sombre = estSombre(context);
    final actif = serie.aujourdhuiActif;
    final fond = sombre
        ? orangeSerie.withValues(alpha: actif ? 0.22 : 0.12)
        : (actif ? const Color(0xFFFFE8D6) : const Color(0xFFFFF3EA));
    final encre = sombre ? const Color(0xFFFFB27A) : const Color(0xFFB85000);
    return Semantics(
      button: true,
      label: tr('Série : {n} jours. Ouvrir Mon parcours', n: serie.serie),
      child: ExcludeSemantics(
        child: Material(
          color: fond,
          shape: const StadiumBorder(),
          child: InkWell(
            customBorder: const StadiumBorder(),
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsetsDirectional.fromSTEB(8, 5, 10, 5),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(Icons.local_fire_department_rounded,
                    size: 17, color: actif ? orangeSerie : orangeSerie.withValues(alpha: 0.55)),
                const SizedBox(width: 3),
                Text('${serie.serie}',
                    style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}
