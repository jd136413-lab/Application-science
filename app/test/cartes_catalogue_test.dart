// Catalogue « Toutes les cartes » (21/12/2026) : total, ordre et position de chaque carte dans les morceaux.
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/cartes_reseau.dart';
import 'package:novum/fidelite/cartes/catalogue.dart';
import 'package:novum/fidelite/cartes/collection.dart';

void main() {
  final idx = IndexCartes('t', {
    'vivant': {0: (4500, 3), 9: (3, 1)},
    'savants': {0: (2000, 1), 9: (2, 1)},
  });

  test('tout : les 118 éléments en premier, puis des légendaires aux communes', () {
    final c = Catalogue(idx);
    expect(c.total, 4500 + 3 + 2000 + 2 + 118);
    expect(c.localiser(0).$1.album, albumElements);
    expect(c.localiser(117).$1.rarete, rareteMega);
    expect(c.localiser(118).$1.rarete, 9);
    expect(c.localiser(c.total - 1).$1.rarete, 0);
  });

  test('ordre inverse : communes d’abord, éléments à la fin', () {
    final c = Catalogue(idx, raresDabord: false);
    expect(c.localiser(0).$1.rarete, 0);
    expect(c.localiser(c.total - 1).$1.album, albumElements);
  });

  test('chaque carte a une place et une seule', () {
    final c = Catalogue(idx);
    final vus = <String>{};
    for (var i = 0; i < c.total; i++) {
      final (s, k) = c.localiser(i);
      expect(k, inInclusiveRange(0, s.taille - 1));
      expect(vus.add('${s.album} ${s.rarete} ${s.morceau} $k'), isTrue);
    }
    expect(vus.length, c.total);
  });

  test('filtres : catégorie et rareté', () {
    expect(Catalogue(idx, album: 'vivant').total, 4503);
    expect(Catalogue(idx, album: 'vivant', rarete: 9).total, 3);
    expect(Catalogue(idx, rarete: 0).total, 6500);
    expect(Catalogue(idx, album: albumElements).total, 118);
    expect(Catalogue(idx, album: albumElements, rarete: 3).total, 0);
    expect(Catalogue(idx, album: 'vivant', rarete: 0).localiser(4200).$1.morceau, 2);
  });
}
