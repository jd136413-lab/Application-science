// Tests des réglages des widgets de l'écran d'accueil (lib/fidelite/widgets_accueil.dart, ecran_widgets.dart).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/widgets_accueil.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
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

  test('mode de couleurs : auto suit le téléphone', () {
    expect(modeWidget(ReglagesWidget(), Brightness.light), 'clair');
    expect(modeWidget(ReglagesWidget(), Brightness.dark), 'sombre');
    expect(modeWidget(ReglagesWidget(theme: 'sombre'), Brightness.light), 'sombre');
    expect(modeWidget(ReglagesWidget(theme: 'clair'), Brightness.dark), 'clair');
    expect(modeWidget(ReglagesWidget(theme: 'couleur'), Brightness.dark), 'couleur');
  });

  test('style : dégradé du domaine, texte lisible, tout est envoyé à Android', () {
    const violet = Color(0xFF5B4CF0);
    final couleur = StyleWidget.de('couleur', violet);
    expect(couleur.degrade[1], violet); // le milieu du dégradé : la couleur du domaine elle-même
    expect(couleur.texte, Colors.white);
    final clair = StyleWidget.de('clair', violet);
    expect(clair.degrade.last, Colors.white); // fond blanc, une touche de la couleur du domaine dans le coin
    expect(clair.texte.computeLuminance(), lessThan(0.1));
    final sombre = StyleWidget.de('sombre', violet);
    expect(sombre.texte.computeLuminance(), greaterThan(0.8));
    for (final m in modesWidget) {
      final j = StyleWidget.de(m, violet).versJson();
      expect((j['degrade'] as List).length, 3);
      // Clés lues par WidgetsNovaSTEM.kt (classe Style et tuiles des jeux).
      for (final cle in ['filigrane', 'texte', 'discret', 'surface', 'etoile_vide', 'pastille', 'sur_pastille', 'voile',
        'piste', 'serie', 'a_jouer', 'sur_a_jouer', 'tuile_chiffre', 'tuile_quiz', 'fond_chiffre', 'fond_quiz',
        'encre_chiffre', 'encre_quiz']) {
        expect(j[cle], isA<int>(), reason: '$m : $cle');
      }
    }
    // En mode couleur, l'icône d'un jeu est de sa couleur sur fond blanc ; sinon blanche sur sa couleur.
    expect(couleur.fondIcone(couleur.chiffre), Colors.white);
    expect(clair.encreIcone(clair.chiffre), Colors.white);
  });

  test('réglage du tableau périodique : gardé, vrai par défaut', () {
    expect(ReglagesWidget().tableau, true);
    expect(ReglagesWidget.depuis({'tableau': false}).tableau, false);
    expect(ReglagesWidget.depuis({'tableau': 'non'}).tableau, true);
  });

  test('prochain élément : part de la barre de poussière entre 0 et 1 ; pochettes en attente', () {
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 30, 60, 4, 118).part, 0.5);
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 90, 60, 4, 118).part, 1);
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 0, 0, 4, 118).part, 1);
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 30, 50, 4, 118).encore, contains('20'));
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 30, 50, 4, 118, 2).titre, contains('2'));
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 30, 50, 4, 118, 2).titre, isNot(contains('Bore')));
    expect(const TableauWidget('B', 'Bore', 5, Colors.green, 30, 50, 4, 118).titre, contains('Bore'));
  });
}
