// La carte « Affiche » (22/12/2026) : elle se dessine sans déborder pour toutes les catégories, raretés et tailles, et
// n'écrit que ce qu'on sait.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/infos_cartes.dart';
import 'package:novum/fidelite/cartes/visuel_carte.dart';

final _cartes = [
  CarteCollection({'q': 'a', 'fr': 'Geai des chênes', 'sc': 'Garrulus glandarius', 'g': 'Aves'}, 'vivant', 9),
  CarteCollection({'q': 'b', 'fr': 'Prosthechea à feuilles de poivrier des montagnes du Chiapas et du Guatemala'}, 'vivant', 0),
  CarteCollection({'q': 'c', 'fr': 'Marie Curie', 'y': 1867, 'y2': 1934, 'p': 'chimiste', 'pays': [['Q142', 'France', 'France']]}, 'savants', 8),
  CarteCollection({'q': 'd', 'fr': 'Saturne', 't': 'planète', 'dia': 116460}, 'ciel', 7),
  CarteCollection({'q': 'e', 'fr': 'Caféine', 'fo': 'C8H10N4O2'}, 'matiere', 5),
  CarteCollection({'q': 'f', 'fr': 'Pénicilline', 'y': 1928, 'p': 'Alexander Fleming'}, 'decouvertes', 3),
  CarteCollection({'q': 'el:79', 'fr': 'Or', 'z': 79}, albumElements, rareteMega),
];

void main() {
  GoogleFonts.config.allowRuntimeFetching = false;

  test('résumé : seulement les infos connues, deux au plus', () {
    expect(resumeCarte(_cartes[1]).$2, isEmpty);
    expect(resumeCarte(_cartes[2]).$2, ['1867 – 1934', 'France']);
    expect(resumeCarte(_cartes[5]).$2, ['1928', 'Alexander Fleming']);
    expect(resumeCarte(_cartes[6]).$2.first, 'Au · 79');
    for (final c in _cartes) {
      expect(resumeCarte(c).$2.length, lessThanOrEqualTo(2));
    }
  });

  testWidgets('la carte tient dans son cadre, de la vignette à la fiche', (t) async {
    final erreurs = <String>[];
    final avant = FlutterError.onError;
    FlutterError.onError = (e) => erreurs.add('${e.exception}');
    for (final c in _cartes) {
      for (final l in [36.0, 68.0, 104.0, 270.0]) {
        await t.pumpWidget(MaterialApp(
          home: Material(child: Center(child: l == 270 ? GrandeCarte(carte: c, largeur: l) : VisuelCarte(carte: c, largeur: l, vignette: true, exemplaires: 3, badge: 'NOUVEAU'))),
        ));
        await t.pump(const Duration(milliseconds: 300));
      }
    }
    await t.pumpWidget(const SizedBox());
    FlutterError.onError = avant;
    expect(erreurs.where((e) => e.contains('overflow')), isEmpty);
  });
}
