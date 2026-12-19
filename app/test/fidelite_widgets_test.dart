// Tests des réglages des widgets de l'écran d'accueil (lib/fidelite/widgets_accueil.dart, ecran_widgets.dart).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/ecran_widgets.dart';
import 'package:novum/fidelite/widgets_accueil.dart';

void main() {
  test('réglages : aller-retour JSON', () {
    final r = ReglagesWidget(fil: 'tech', domaines: ['computing'], importanceMin: 4, theme: 'couleur', opacite: 70,
        coins: 24, texte: 115, image: false, ouvrir: 'accueil', jeux: 'quiz');
    final r2 = ReglagesWidget.depuis(r.versJson());
    expect(r2.versJson(), r.versJson());
  });

  test('réglages : valeurs inconnues ou abîmées → valeurs par défaut', () {
    final r = ReglagesWidget.depuis({
      'fil': 'cuisine', 'domaines': ['space', 'inconnu', 3], 'importance_min': 9, 'theme': 'rose',
      'opacite': 250, 'coins': 13, 'texte': 'grand', 'image': 'oui', 'ouvrir': 'ailleurs',
    });
    expect(r.fil, 'les_deux');
    expect(r.domaines, ['space']);
    expect(r.importanceMin, 1);
    expect(r.theme, 'auto');
    expect(r.opacite, 100);
    expect(r.coins, 16);
    expect(r.texte, 100);
    expect(r.image, true);
    expect(r.ouvrir, 'fiche');
    expect(ReglagesWidget.depuis(null).versJson(), ReglagesWidget().versJson());
  });

  test('couleurs : auto suit le téléphone, couleur prend celle du domaine', () {
    final auto = ReglagesWidget();
    expect(CouleursWidget.de(auto, Brightness.light).fond, const Color(0xFFFFFFFF));
    expect(CouleursWidget.de(auto, Brightness.dark).fond, const Color(0xFF1A1A22));
    final sombre = ReglagesWidget(theme: 'sombre');
    expect(CouleursWidget.de(sombre, Brightness.light).fond, const Color(0xFF1A1A22));
    final couleur = ReglagesWidget(theme: 'couleur');
    final c = CouleursWidget.de(couleur, Brightness.light, accent: const Color(0xFF5B4CF0), encre: Colors.white);
    expect(c.fond, const Color(0xFF5B4CF0));
    expect(c.texte, Colors.white);
    // Sans couleur de domaine (aucune fiche) : retour au thème du téléphone.
    expect(CouleursWidget.de(couleur, Brightness.dark).fond, const Color(0xFF1A1A22));
  });

  test('couleur du domaine lisible : éclaircie sur fond sombre, foncée sur fond clair', () {
    final sombre = CouleursWidget.de(ReglagesWidget(theme: 'sombre'), Brightness.light);
    final clair = CouleursWidget.de(ReglagesWidget(theme: 'clair'), Brightness.light);
    const violet = Color(0xFF5B4CF0), jaune = Color(0xFFF2C230);
    expect(sombre.lisible(violet), isNot(violet));
    expect(clair.lisible(violet), violet);
    expect(clair.lisible(jaune), isNot(jaune));
  });
}
