// Ordre des cartes dans l'écran « Toutes les cartes » (21/12/2026) : à partir de l'index du million (nombre de cartes
// par catégorie et par rareté), on sait dans quel morceau et à quel rang se trouve la carte n° i, sans rien télécharger.

import 'cartes_reseau.dart';
import 'collection.dart';

/// Un morceau de cartes qui se suivent : [debut] = rang de sa 1re carte dans la liste affichée.
class Segment {
  final String album;
  final int rarete, morceau, debut, taille;
  const Segment(this.album, this.rarete, this.morceau, this.debut, this.taille);
}

/// Nombre de cartes par morceau (robot, .github/scripts/cartes_robot.py).
const int tailleMorceau = 2000;

class Catalogue {
  final List<Segment> segments = [];
  int total = 0;

  /// [album] ou [rarete] null = tout. Dans une rareté : catégorie par catégorie, les plus célèbres d'abord.
  Catalogue(IndexCartes idx, {String? album, int? rarete, bool raresDabord = true}) {
    final raretes = rarete != null ? [rarete] : [for (var r = 0; r <= rareteMega; r++) raresDabord ? rareteMega - r : r];
    for (final r in raretes) {
      if (r == rareteMega) {
        // les 118 éléments sont dans l'appli : toujours là, même avant que le robot les publie
        if (album == null || album == albumElements) _ajouter(albumElements, r, 118);
        continue;
      }
      for (final a in album != null ? [album] : albums) {
        _ajouter(a, r, idx.cartesDe(a, r));
      }
    }
  }

  void _ajouter(String album, int rarete, int n) {
    for (var k = 0; k * tailleMorceau < n; k++) {
      final reste = n - k * tailleMorceau;
      final t = reste < tailleMorceau ? reste : tailleMorceau;
      segments.add(Segment(album, rarete, k, total, t));
      total += t;
    }
  }

  /// Morceau et rang dans ce morceau de la carte n° [i] (0 à total − 1).
  (Segment, int) localiser(int i) {
    var bas = 0, haut = segments.length - 1;
    while (bas < haut) {
      final m = (bas + haut + 1) ~/ 2;
      if (segments[m].debut <= i) {
        bas = m;
      } else {
        haut = m - 1;
      }
    }
    return (segments[bas], i - segments[bas].debut);
  }
}
