// Cartes sans photo : molécule dessinée, objet du ciel dessiné, image liée réservée aux éléments.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/cartes_reseau.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/dessins.dart';

CarteCollection carte(String album, Map<String, Object?> d) => CarteCollection({'q': 'Q1', 'fr': 'essai', ...d}, album, 0);

void main() {
  test('molécule : atomes et liaisons lus, données abîmées ignorées', () {
    final m = Molecule.lire('C,0,500;O,1000,500;N,3,4|0=1;1-2;1-9')!;
    expect(m.atomes.length, 3);
    expect(m.atomes[1].$1, 'O');
    expect(m.liaisons, [(0, 1, 2), (1, 2, 1)]); // l'atome 9 n'existe pas
    expect(Molecule.lire('C,0'), isNull);
    expect(Molecule.lire(''), isNull);
    expect(Molecule.lire(null), isNull);
  });

  test('image liée (université, observatoire, espèce voisine) : jamais montrée, sauf sur les cartes d’éléments', () {
    final liee = {'im2': 'c:Universite.jpg', 'cr2': '© A', 'li': ['genre', null, 'renard roux', 'red fox']};
    final c = carte('savants', {...liee});
    expect(c.image, isNull);
    expect(c.vignette, isNull);
    expect(c.imageSecours, isNull);
    expect(c.lienImage('fr'), isNull);
    expect(c.credit, isNull);
    c.d['img'] = 'c:Vrai.jpg';
    expect(c.image, contains('Vrai.jpg'));
    expect(c.credit, 'Wikimedia Commons');
    final e = carte(albumElements, {'img': '', ...liee});
    expect(e.image, contains('Universite.jpg'));
    expect(e.lienImage('fr'), ('genre', 'Renard roux'));
    expect(e.credit, '© A');
  });

  test('une photo retirée par le robot disparaît d’une carte déjà gagnée', () {
    final d = <String, Object?>{'q': 'Q1', 'fr': 'Jean', 'img': 'c:Ville.jpg', 'cr': 'x', 'ln': {'de': 'Hans'}, 'r_fr': 'lu', 'mk': 2};
    poserDonnees(d, {'q': 'Q1', 'fr': 'Jean Dupont'});
    expect(d, {'q': 'Q1', 'fr': 'Jean Dupont', 'ln': {'de': 'Hans'}, 'r_fr': 'lu', 'mk': 2});
  });

  test('adresse directe des images Commons', () {
    expect(adresseCommons('Albert Einstein Head.jpg', 500),
        'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/Albert_Einstein_Head.jpg/500px-Albert_Einstein_Head.jpg');
    expect(adresseCommons('Water.svg', 500), endsWith('/500px-Water.svg.png'));
    expect(carte('vivant', {'img': 'c:A.jpg'}).vignette, contains('/500px-'));
    expect(carte('vivant', {'img': 'https://x/large.jpg'}).imageSecours, isNull);
  });

  test('genre du dessin d’après le type de l’objet', () {
    expect(genreCiel(carte('ciel', {'t': 'astéroïde'})), GenreCiel.asteroide);
    expect(genreCiel(carte('ciel', {'t': 'satellite naturel de Saturne'})), GenreCiel.planete);
    expect(genreCiel(carte('ciel', {'t': 'satellite de télécommunications'})), GenreCiel.satellite);
    expect(genreCiel(carte('ciel', {'t': 'groupe de galaxies'})), GenreCiel.groupe);
    expect(genreCiel(carte('ciel', {'t': 'binaire à éclipses'})), GenreCiel.etoileDouble);
    expect(genreCiel(carte('ciel', {})), GenreCiel.etoile);
  });

  testWidgets('tous les dessins du ciel se peignent sans erreur', (t) async {
    for (final g in GenreCiel.values) {
      for (var graine = 0; graine < 6; graine++) {
        await t.pumpWidget(Center(child: SizedBox(width: 90, height: 122, child: CustomPaint(painter: PeintreCiel(g, graine, 'étoile'), size: Size.infinite))));
        expect(t.takeException(), isNull);
      }
    }
  });
}
