// Les lots de cartes (23/12/2026, demande de Maxime : « acheter en gros des cartes par catégorie »), payés uniquement avec
// la poussière gagnée en jouant. Partie LOGIQUE, testée dans test/lots_test.dart ; l'écran est ecran_lots.dart.
//
// Équilibrage : une carte coûte 20 poussières à l'unité (le prix d'une Commune fabriquée), et jusqu'à 25 % de moins en
// gros. Fabriquer reste le plus court chemin vers UNE carte rare, un lot rapporte surtout beaucoup de cartes. Les raretés
// suivent la même courbe que les pochettes. Les cartes Supernova (éléments) ne sortent que des pochettes normales.

import 'dart:math' as math;

import 'collection.dart';

class Lot {
  final int cartes, prix;

  /// Le lot contient au moins une carte de cette rareté (null : pas de promesse).
  final int? garantie;
  const Lot(this.cartes, this.prix, [this.garantie]);

  /// Ce qu'on économise par rapport au petit lot, en %.
  int get remise => (100 - 100 * prix * lots.first.cartes / (lots.first.prix * cartes)).round();
}

const List<Lot> lots = [Lot(5, 100), Lot(25, 450, 4), Lot(50, 800, 5), Lot(100, 1500, 6)];

/// Les raretés des cartes d'un lot, de la plus commune à la plus rare. Si rien n'atteint la rareté promise, la carte la
/// plus commune est remplacée.
List<int> raretesLot(Lot lot, math.Random hasard) {
  final r = [for (var i = 0; i < lot.cartes; i++) rareteTiree(hasard.nextDouble())]..sort();
  if (lot.garantie case final g? when r.last < g) {
    r[0] = g;
    r.sort();
  }
  return r;
}

extension LotsCollection on Collection {
  bool peutAcheter(Lot lot) => poussiere >= lot.prix;

  /// Paie le lot et range ses cartes, la plus rare en dernier. null s'il manque de la poussière.
  Ouverture? acheterLot(Lot lot, List<CarteCollection> tirees, DateTime maintenant) {
    if (!peutAcheter(lot)) return null;
    poussiere -= lot.prix;
    return ajouter(tirees, maintenant);
  }
}
