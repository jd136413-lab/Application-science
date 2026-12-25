// « Mon musée » (22/12/2026, idée 6 choisie par Maxime) : des cartes exposées qui rapportent de la poussière d'étoile, plus
// elles sont rares plus elles rapportent. Au début 3 emplacements, les autres s'achètent avec la poussière.
// La poussière tombe en continu ; la réserve est pleine en un jour, puis attend la récolte (Maxime, 23/12).
//
// Équilibrage (simulé sur 4 ans, voir docs/claude/08-fidelisation.md), « un jeu sur la durée » (Maxime, 23/12) : quelqu'un
// qui joue presque tous les jours remplit la 1re salle le 3e jour, la 3e en 6 semaines, la 5e en 8 mois et la 6e en 21 mois,
// s'il n'achète aucune carte.
//
// Ce fichier ne contient que les règles : l'écran est dans ecran_musee.dart.

import 'dart:math' as math;

import 'collection.dart';

/// Poussière par jour d'une carte exposée, de Commune (0) à Supernova (10).
const List<int> gainMusee = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20];

/// 6 salles de 4 tableaux ; les 3 premiers emplacements sont offerts.
const int sallesMusee = 6, parSalle = 4, emplacementsOfferts = 3;
const int emplacementsMusee = sallesMusee * parSalle;

/// Prix des emplacements suivants (du 4e au 24e).
const List<int> prixEmplacements = [
  20, 40, 80, 130, 190, 270, 380, 540, 760, 1050, 1450, 2000, 2800, 3900, 5400, 7500, 10000, 13500, 18000, 24000, 32000 //
];

/// Une salle de 4 cartes de la même catégorie rapporte 20 % de plus.
const double bonusSalle = .2;

/// La réserve garde un jour de poussière.
const Duration dureeReserve = Duration(days: 1);

/// Une carte exposée : son identifiant, depuis quand, et la poussière qu'elle a déjà donnée.
class Exposee {
  final String id;
  final String depuis; // 2026-12-23
  double rapporte;
  Exposee(this.id, this.depuis, [this.rapporte = 0]);
}

class Musee {
  int ouverts = emplacementsOfferts;
  final List<Exposee?> places = List.filled(emplacementsMusee, null);

  /// Poussière en attente de récolte (avec sa fraction) et heure du dernier calcul.
  double reserve = 0;
  DateTime? calcul;

  /// Le prix du prochain emplacement, ou null quand tout est ouvert.
  int? get prixSuivant => ouverts < emplacementsMusee ? prixEmplacements[ouverts - emplacementsOfferts] : null;

  int get nombre => places.where((x) => x != null).length;
  bool expose(String id) => places.any((x) => x?.id == id);

  List<Exposee?> salle(int s) => places.sublist(s * parSalle, (s + 1) * parSalle);
}

/// Une salle complète d'une seule catégorie : cette catégorie, sinon null.
String? categorieSalle(Iterable<CarteCollection?> cartes) {
  final l = cartes.toList();
  if (l.length < parSalle || l.any((c) => c == null)) return null;
  final a = l.first!.album;
  return l.every((c) => c!.album == a) ? a : null;
}

double gainSalle(Iterable<CarteCollection?> cartes) {
  final somme = cartes.fold<int>(0, (s, c) => s + (c == null ? 0 : gainMusee[c.rarete]));
  return somme * (categorieSalle(cartes) == null ? 1 : 1 + bonusSalle);
}

/// Le musée d'une collection : les cartes exposées sont toujours des cartes possédées.
extension MuseeCollection on Collection {
  CarteCollection? carteExposee(int rang) {
    final x = musee.places[rang];
    return x == null ? null : cartes[x.id]?.carte;
  }

  List<CarteCollection?> cartesSalle(int s) => [for (var k = 0; k < parSalle; k++) carteExposee(s * parSalle + k)];

  /// Poussière par jour de tout le musée.
  double get museeParJour => [for (var s = 0; s < sallesMusee; s++) gainSalle(cartesSalle(s))].fold(0, (a, b) => a + b);

  /// Ce que tous les tableaux ont donné depuis le dernier calcul, dans la limite d'un jour de réserve.
  void museeAvancer(DateTime maintenant) {
    final avant = musee.calcul;
    musee.calcul = maintenant;
    if (avant == null) return;
    final ecoule = maintenant.difference(avant);
    final parJour = museeParJour;
    if (parJour <= 0 || ecoule <= Duration.zero) return; // horloge reculée : rien
    final plein = parJour * dureeReserve.inSeconds / Duration.secondsPerDay;
    // une carte retirée baisse la limite, jamais ce qui est déjà gagné
    final ajout = math.min(parJour * ecoule.inMilliseconds / Duration.millisecondsPerDay, math.max(0.0, plein - musee.reserve));
    if (ajout <= 0) return;
    musee.reserve += ajout;
    for (var s = 0; s < sallesMusee; s++) {
      final bonus = categorieSalle(cartesSalle(s)) == null ? 1 : 1 + bonusSalle;
      for (var k = s * parSalle; k < (s + 1) * parSalle; k++) {
        final c = carteExposee(k);
        if (c != null) musee.places[k]!.rapporte += ajout * gainMusee[c.rarete] * bonus / parJour;
      }
    }
  }

  /// Temps avant que la réserve soit pleine (zéro : pleine ; null : rien n'est exposé).
  Duration? get museeAvantPlein {
    final parJour = museeParJour;
    if (parJour <= 0) return null;
    final reste = parJour * dureeReserve.inSeconds / Duration.secondsPerDay - musee.reserve;
    return reste <= 0 ? Duration.zero : Duration(seconds: (reste / parJour * Duration.secondsPerDay).ceil());
  }

  /// Remplissage de la réserve, de 0 à 1.
  double get museeRemplie {
    final plein = museeParJour * dureeReserve.inSeconds / Duration.secondsPerDay;
    return plein <= 0 ? (musee.reserve >= 1 ? 1 : 0) : (musee.reserve / plein).clamp(0.0, 1.0);
  }

  /// Ramasse la poussière entière ; la fraction reste dans la réserve.
  int museeRecolter(DateTime maintenant) {
    museeAvancer(maintenant);
    final n = (musee.reserve + 1e-6).floor();
    musee.reserve = math.max(0, musee.reserve - n);
    poussiere += n;
    return n;
  }

  /// Ouvre l'emplacement suivant. Faux s'il n'y a pas assez de poussière ou si tout est ouvert.
  bool museeOuvrir() {
    final prix = musee.prixSuivant;
    if (prix == null || poussiere < prix) return false;
    poussiere -= prix;
    musee.ouverts++;
    return true;
  }

  /// Expose une carte ; déjà exposée ailleurs, elle change de place (les deux tableaux s'échangent).
  bool museePoser(int rang, String id, DateTime maintenant) {
    if (rang < 0 || rang >= musee.ouverts || !cartes.containsKey(id)) return false;
    museeAvancer(maintenant);
    final ailleurs = musee.places.indexWhere((x) => x?.id == id);
    if (ailleurs == rang) return true;
    final x = ailleurs >= 0 ? musee.places[ailleurs]! : Exposee(id, _jour(maintenant));
    if (ailleurs >= 0) musee.places[ailleurs] = musee.places[rang];
    musee.places[rang] = x;
    return true;
  }

  void museeRetirer(int rang, DateTime maintenant) {
    museeAvancer(maintenant);
    musee.places[rang] = null;
  }

  /// La carte libre qui rapporterait le plus (à égalité, la plus célèbre).
  List<Possedee> museeLibres([String? album]) => cartes.values
      .where((p) => !musee.expose(p.carte.id) && (album == null || p.carte.album == album))
      .toList()
    ..sort((a, b) => b.carte.rarete != a.carte.rarete ? b.carte.rarete.compareTo(a.carte.rarete) : a.carte.numero.compareTo(b.carte.numero));

  /// Remplit le musée avec les cartes qui rapportent le plus, bonus de salle compris. Faux si rien ne peut être mieux.
  bool museeRemplir(DateTime maintenant) {
    museeAvancer(maintenant);
    final meilleur = _meilleurPlan();
    final gain = [for (var s = 0; s < sallesMusee; s++) gainSalle(_tranche(meilleur, s))].fold<double>(0, (a, b) => a + b);
    if (gain <= museeParJour + .001) return false;
    final anciennes = {for (final x in musee.places) if (x != null) x.id: x};
    for (var k = 0; k < emplacementsMusee; k++) {
      final c = k < meilleur.length ? meilleur[k] : null;
      musee.places[k] = c == null ? null : anciennes[c.id] ?? Exposee(c.id, _jour(maintenant));
    }
    return true;
  }

  List<CarteCollection?> _tranche(List<CarteCollection> l, int s) =>
      [for (var k = s * parSalle; k < (s + 1) * parSalle; k++) k < l.length ? l[k] : null];

  /// Salle par salle : les 4 meilleures cartes d'une seule catégorie si le bonus en vaut la peine, sinon les 4 meilleures.
  /// Comparé au plan le plus simple (toutes les meilleures cartes, rangées par catégorie).
  List<CarteCollection> _meilleurPlan() {
    int tri(CarteCollection a, CarteCollection b) => b.rarete != a.rarete ? b.rarete.compareTo(a.rarete) : a.numero.compareTo(b.numero);
    double total(List<CarteCollection> l) =>
        [for (var s = 0; s < sallesMusee; s++) gainSalle(_tranche(l, s))].fold<double>(0, (a, b) => a + b);
    final toutes = [for (final p in cartes.values) p.carte]..sort(tri);
    final salles = musee.ouverts ~/ parSalle;

    List<CarteCollection> parBonus(List<CarteCollection> reserve) {
      final reste = [...reserve], plan = <CarteCollection>[];
      for (var s = 0; s < salles && reste.isNotEmpty; s++) {
        var choix = reste.take(parSalle).toList();
        for (final a in {for (final c in reste) c.album}) {
          final memes = reste.where((c) => c.album == a).take(parSalle).toList();
          if (gainSalle(memes) > gainSalle(choix)) choix = memes;
        }
        plan.addAll(choix);
        reste.removeWhere(choix.contains);
      }
      return [...plan, ...reste].take(musee.ouverts).toList();
    }

    final a = parBonus(toutes), b = parBonus(toutes.take(musee.ouverts).toList());
    return total(a) >= total(b) ? a : b;
  }
}

String _jour(DateTime d) => d.toIso8601String().substring(0, 10);

Map<String, Object?> museeVersJson(Musee m) => {
      'o': m.ouverts,
      'r': double.parse(m.reserve.toStringAsFixed(4)),
      'c': m.calcul?.toUtc().toIso8601String(),
      'p': [for (final x in m.places) x == null ? null : [x.id, x.depuis, double.parse(x.rapporte.toStringAsFixed(2))]],
    };

Musee museeDepuisJson(Object? j) {
  final m = Musee();
  if (j is! Map) return m;
  m.ouverts = ((j['o'] as num?)?.toInt() ?? emplacementsOfferts).clamp(emplacementsOfferts, emplacementsMusee);
  m.reserve = math.max(0, (j['r'] as num?)?.toDouble() ?? 0);
  final c = j['c'];
  m.calcul = c is String ? DateTime.tryParse(c) : null;
  final p = j['p'];
  if (p is List) {
    for (var k = 0; k < math.min(p.length, m.ouverts); k++) {
      final x = p[k];
      if (x is List && x.isNotEmpty) {
        m.places[k] = Exposee('${x[0]}', x.length > 1 ? '${x[1]}' : '', x.length > 2 ? (x[2] as num).toDouble() : 0);
      }
    }
  }
  return m;
}
