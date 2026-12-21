// Page d'essai des reflets (22/12/2026), sur le site seulement : jouer/index.html?demo=reflets. Une vraie carte par
// rareté, à incliner du doigt ou à la souris. Absente de l'appli Android.

import 'package:flutter/material.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'ecrans_cartes.dart' show nomRarete, couleurRarete;
import 'visuel_carte.dart';

String _inat(int n, [String e = 'jpg']) => 'https://inaturalist-open-data.s3.amazonaws.com/photos/$n/large.$e';
CarteCollection _v(int r, String fr, String sc, String g, String img, String? cr, {List<String>? fam}) =>
    CarteCollection({'q': 'demo$r$fr', 'fr': fr, 'sc': sc, 'g': g, 'img': img, 'cr': cr, if (fam != null) 'fam': ['', ...fam], 'n': 1}, 'vivant', r);

final List<CarteCollection> cartesDemo = [
  CarteCollection({'q': 'demo79', 'fr': 'Or', 'z': 79, 'n': 79, 'img': 'c:Gold-crystals.jpg'}, albumElements, rareteMega),
  _v(9, 'Geai des chênes', 'Garrulus glandarius', 'Aves', _inat(168146456), '(c) Luc Viatour, CC BY-SA', fam: ['Corvidae', 'Corvidés', 'crows']),
  CarteCollection({'q': 'demo193', 'fr': 'Saturne', 'img': 'c:8423 20181 1saturn2016.jpg', 't': 'planète extérieure', 'dia': 116460, 'n': 9}, 'ciel', 9),
  CarteCollection({
    'q': 'demo7186', 'fr': 'Marie Curie', 'img': 'c:Marie Curie (1900) (cropped).jpg', 'y': 1867, 'y2': 1934, 'p': 'chimiste', 'n': 4, //
    'pays': [['', 'France', 'France']],
  }, 'savants', 9),
  _v(8, 'Écureuil roux', 'Sciurus vulgaris', 'Mammalia', _inat(462357539), '(c) Rhododendrites, CC BY-SA', fam: ['Sciuridae', 'Sciuridés', 'squirrels']),
  CarteCollection({'q': 'demo13957', 'fr': 'Galaxie du Tourbillon', 'img': 'c:M51 Hubble Remix.jpg', 'y': 1773, 't': 'galaxie en interaction', 'n': 145}, 'ciel', 7),
  _v(6, 'Bihoreau malais', 'Gorsachius melanolophus', 'Aves', _inat(60995427, 'jpeg'), null, fam: ['Ardeidae', 'Ardéidés', 'herons']),
  _v(5, 'Faisan de Lady Amherst', 'Chrysolophus amherstiae', 'Aves', _inat(67441066), '(c) Henry Koh, CC BY', fam: ['Phasianidae', 'Phasianidés', 'pheasants']),
  _v(4, 'Paradisier rouge', 'Paradisaea rubra', 'Aves', _inat(3232017), '(c) Nigel Voaden, CC BY'),
  CarteCollection({'q': 'democaf', 'fr': 'Caféine', 'fo': 'C8H10N4O2', 't': 'stimulant', 'n': 12, 'mol': 'C,966,892;N,734,842;C,557,1000;N,352,881;C,403,649;C,639,625;C,736,409;O,972,385;N,597,216;C,695,0;C,361,240;O,223,48;N,264,456;C,28,480|0-1;1-2;2=3;3-4;4=5;5-6;6=7;6-8;8-9;8-10;10=11;10-12;12-13;5-1;12-4'}, 'matiere', 3),
  _v(2, 'Cyanelle bleue', 'Cyanella hyacinthoides', 'Plantae', _inat(12158718), '(c) magriet b, CC BY-SA'),
  _v(1, 'Crevette ligubam du nord', 'Penaeus setiferus', 'Animalia', _inat(43966917), '(c) Smithsonian, CC BY'),
  _v(0, 'Piade', 'Paguristes eremita', 'Animalia', _inat(4907959), '(c) Julien Renoult, CC BY'),
];

class DemoReflets extends StatelessWidget {
  const DemoReflets({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: LayoutBuilder(builder: (context, c) {
          final colonnes = (c.maxWidth / 340).floor().clamp(1, 4);
          return CustomScrollView(slivers: [
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 22, 16, 6),
                child: Column(children: [
                  Text('Les reflets, rareté par rareté', textAlign: TextAlign.center, style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 6),
                  Text('Passe la souris ou glisse le doigt sur une carte. Touche-la pour voir la photo en grand.',
                      textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.35)),
                ]),
              ),
            ),
            SliverGrid.builder(
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: colonnes, mainAxisExtent: 470),
              itemCount: cartesDemo.length,
              itemBuilder: (context, i) => Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                GrandeCarte(carte: cartesDemo[i], largeur: 270),
                const SizedBox(height: 26),
                Text(nomRarete(cartesDemo[i].rarete), style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: couleurRarete(cartesDemo[i].rarete))),
              ]),
            ),
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 20, 16, 40),
                child: Column(children: [
                  Text('Dans la collection', style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 14),
                  Wrap(alignment: WrapAlignment.center, spacing: 4, runSpacing: 6, children: [for (final c in cartesDemo) VisuelCarte(carte: c, largeur: 104, vignette: true)]),
                ]),
              ),
            ),
          ]);
        }),
      ),
    );
  }
}
