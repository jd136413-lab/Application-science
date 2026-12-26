// Aucune carte en anglais quand on n'est pas en anglais (demande de Maxime, 22/12/2026).
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/cartes_reseau.dart';
import 'package:novum/fidelite/cartes/collection.dart';

CarteCollection carte(Map<String, Object?> d, [String album = 'vivant']) => CarteCollection({'q': 'Q1', ...d}, album, 0);

void main() {
  test('le nom français relu par le robot passe avant celui lu en ligne', () {
    expect(carte({'fr': 'Tyrannosaure', 'ln': {'fr': 'Tyrannosaurus rex'}}).nom('fr'), 'Tyrannosaure');
  });

  test('une espèce sans nom dans la langue montre son nom scientifique, jamais le nom anglais', () {
    final c = carte({'sc': 'Pagurus prideaux', 'en': 'Prideaux’s hermit crab', 'we': 'Hermit crab'});
    for (final l in ['fr', 'es', 'ja']) {
      expect(c.nom(l), 'Pagurus prideaux');
    }
    expect(c.nom('en'), 'Prideaux’s hermit crab');
  });

  test('la description n’est jamais dans une autre langue', () {
    final c = carte({'d': 'étoile double', 'de': 'binary star'}, 'ciel');
    expect([c.description('fr'), c.description('en'), c.description('es')], ['étoile double', 'binary star', null]);
    expect(carte({'de': 'binary star'}, 'ciel').description('fr'), null);
  });

  group('iNaturalist', () {
    Map espece(List<List<String>>? noms, String prefere) => {
          'preferred_common_name': prefere,
          'english_common_name': 'Red Squirrel',
          if (noms != null) 'names': [for (final n in noms) {'locale': n[0], 'name': n[1], 'is_valid': true}],
        };

    test('prend le nom de la langue', () {
      expect(nomEspece(espece([['en', 'Red Squirrel'], ['fr', 'Écureuil roux']], 'Écureuil roux'), 'fr'), 'Écureuil roux');
      expect(nomEspece(espece([['zh-CN', '欧亚红松鼠']], 'Red Squirrel'), 'zh'), '欧亚红松鼠');
    });
    test('refuse le nom anglais donné à défaut', () {
      expect(nomEspece(espece([['en', 'Red Squirrel'], ['sci', 'Sciurus vulgaris']], 'Red Squirrel'), 'fr'), null);
      expect(nomEspece(espece(null, 'Red Squirrel'), 'fr'), null);
      expect(nomEspece(espece(null, 'Eurasian Squirrel'), 'fr', anglais: ['Eurasian squirrel']), null);
      expect(nomEspece(espece(null, 'Red Squirrel'), 'en'), 'Red Squirrel');
    });
  });

  test('reconnaît un résumé en anglais', () {
    expect(sembleAnglais('The red squirrel is a species of tree squirrel in the genus Sciurus.'), true);
    expect(sembleAnglais('L’écureuil roux est une espèce de rongeurs arboricoles de la famille des Sciuridés.'), false);
  });

  test('les cartes gagnées avec un nom anglais sont repérées', () {
    expect(carte({'en': 'calcium acetate'}, 'matiere').nomAnglais, true);
    expect(carte({'fr': 'zinc citrate', 'en': 'zinc citrate'}, 'matiere').nomAnglais, true);
    expect(carte({'fr': 'ibuprofen', 'en': 'ibuprofen', 'wf': 'Ibuprofen'}, 'matiere').nomAnglais, false);
    expect(carte({'fr': 'citrate de zinc', 'en': 'zinc citrate'}, 'matiere').nomAnglais, false);
    expect(carte({'en': 'NAME Mouse'}, 'ciel').nomAnglais, true);
    expect(carte({'en': 'Marie Curie'}, 'savants').nomAnglais, false);
  });

  test('une carte retirée du jeu est échangée, avec sa date', () {
    final col = Collection();
    final a = CarteCollection({'q': 'Q1', 'en': 'Epitaph'}, 'decouvertes', 2), b = CarteCollection({'q': 'Q2', 'fr': 'Zèbre'}, 'vivant', 2);
    col.cartes['Q1'] = Possedee(a, '2026-12-21T10:00');
    col.remplacer(a, b);
    expect(col.cartes.keys, ['Q2']);
    expect(col.cartes['Q2']!.depuis, '2026-12-21T10:00');
  });

  test('relire les noms : les champs lus en ligne sont oubliés, pas ceux du robot', () {
    final c = carte({'sc': 'Sciurus vulgaris', 'fr': 'Écureuil roux', 'ln': {'fr': 'Red Squirrel'}, 'lq': ['fr'], 'r_fr': 'The…', 'w_fr': 'x'});
    c.oublierLangues();
    expect(c.d.keys.toSet(), {'q', 'sc', 'fr'});
  });

  test('un élément prend le nom et l’usage relus dans l’appli, pas ceux lus en ligne', () {
    final or = CarteCollection({'q': 'el:79', 'z': 79, 'fr': 'Or', 'en': 'Gold', 'd': 'Ne rouille jamais', 'ln': {'es': 'oro (metal)'}}, albumElements, rareteMega);
    expect([or.nom('fr'), or.nom('en'), or.nom('es'), or.nom('de'), or.nom('zh')], ['Or', 'Gold', 'Oro', 'Gold', '金']);
    expect(or.description('de'), 'Rostet nie');
  });

  test('une description toute simple est traduite dans l’appli', () {
    final c = carte({'d': "astéroïde de la ceinture principale d'astéroïdes", 'de': 'asteroid'}, 'ciel');
    expect(c.description('es'), 'Asteroide entre Marte y Júpiter');
    expect(c.description('fr'), 'astéroïde de la ceinture principale d’astéroïdes');
  });

  test('portugais du Brésil et chinois simplifié d’abord', () {
    expect(languesWikidata('pt'), ['pt-br', 'pt', 'mul']);
    expect(languesWikidata('zh').first, 'zh-hans');
    expect(languesWikidata('ru'), ['ru']);
    final e = {
      'preferred_common_name': '赤狐',
      'names': [for (final n in [['zh-TW', '紅狐'], ['zh-CN', '赤狐']]) {'locale': n[0], 'name': n[1], 'is_valid': true}],
    };
    expect(nomEspece(e, 'zh'), '赤狐');
  });
}
