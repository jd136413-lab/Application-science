// Photos des 118 éléments (22/12/2026) : liste complète, licences libres seulement, lien écrit quand ce n'est pas l'élément.
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/photos_elements.dart';
import 'package:novum/fidelite/elements.dart';

Map _page(String f, String licence, {List<String> categories = const [], String mime = 'image/jpeg'}) => {
      'title': 'File:$f',
      'categories': [for (final c in categories) {'title': c}],
      'imageinfo': [
        {'mime': mime, 'width': 1200, 'extmetadata': {'Artist': {'value': '<a href="x">Ana</a>'}, 'LicenseShortName': {'value': licence}}}
      ],
    };

void main() {
  test('les 118 éléments ont au moins une photo choisie', () {
    for (final e in elements) {
      expect(photosElements[e.z], isNotEmpty, reason: e.nomFr);
    }
    expect([for (var z = 100; z <= 118; z++) if (!liensElements.containsKey(z)) z], isEmpty);
  });

  test('seules les photos libres sont gardées', () {
    final l = photosLibres({
      'query': {
        'redirects': [{'from': 'File:Ancien.jpg', 'to': 'File:a.jpg'}],
        'pages': [
          _page('a.jpg', 'CC BY-SA 3.0'),
          _page('b.jpg', 'CC BY-NC-ND 3.0'),
          _page('c.jpg', 'CC BY-NC-ND 3.0', categories: ['Category:FAL']),
          _page('d.gif', 'CC0', mime: 'image/gif'),
          {'title': 'File:e.jpg', 'missing': true},
        ],
      }
    });
    expect(l.keys, unorderedEquals(['a.jpg', 'c.jpg', 'Ancien.jpg']));
    expect(l['a.jpg']!.credit, 'Ana, CC BY-SA 3.0, Wikimedia Commons');
  });

  test('la carte dit quand la photo n’est pas l’élément', () {
    final or = <String, Object?>{'q': 'el:79', 'img': 'c:vieille.jpg'}, bohrium = <String, Object?>{'q': 'el:107', 'img': 'c:vieille.jpg'};
    expect(poserPhotoElement(or, 79, (fichier: 'Or.jpg', credit: 'Ana, CC0')), isTrue);
    expect(poserPhotoElement(or, 79, (fichier: 'Or.jpg', credit: 'Ana, CC0')), isFalse);
    expect(CarteCollection(or, albumElements, rareteMega).lienImage('fr'), isNull);
    poserPhotoElement(bohrium, 107, (fichier: 'Niels Bohr.jpg', credit: 'Ana, CC0'));
    final c = CarteCollection(bohrium, albumElements, rareteMega);
    expect(c.lienImage('fr'), ('nom', 'Niels Bohr'));
    expect(c.credit, 'Ana, CC0');
    expect(c.image, contains('Niels_Bohr.jpg'));
  });

  test('polonium : Marie Curie est nommée, un échantillon ne l’est pas', () {
    final a = <String, Object?>{'q': 'el:84'}, b = <String, Object?>{'q': 'el:84'};
    poserPhotoElement(a, 84, (fichier: 'Marie Curie in her laboratory.jpg', credit: 'x'));
    poserPhotoElement(b, 84, (fichier: 'Polonium (84 Po).jpg', credit: 'x'));
    expect(CarteCollection(a, albumElements, rareteMega).lienImage('fr')!.$1, 'decouvreur');
    expect(CarteCollection(b, albumElements, rareteMega).lienImage('fr'), isNull);
  });
}
