// « En bref » des cartes : l'essentiel en grand (définition nettoyée + ce qui rend la carte intéressante), puis une suite qui complète.
// Textes écrits à la manière des débuts d'articles Wikipédia, avec leurs pièges.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/etat.dart';
import 'package:novum/fidelite/cartes/en_bref.dart';

const exemples = <(String, String, String)>[
  ('fr', 'Sirius', 'Sirius, également appelée Alpha Canis Majoris (α Canis Majoris/α CMa) par la désignation de Bayer, est l’étoile principale de la constellation du Grand Chien. Vue de la Terre, Sirius est l’étoile la plus brillante du ciel après le Soleil. Elle fait partie de la catégorie des étoiles blanches. Du fait de sa déclinaison, Sirius n’est jamais haute au-dessus de l’horizon depuis les latitudes tempérées de l’hémisphère nord. Dans l’Égypte ancienne, l’étoile était associée à la déesse Isis. Le nom Sirius vient du grec et signifie « ardente ».'),
  ('fr', 'Ida Tacke', 'Ida Tacke (née le à Wesel morte le à Bad Neuenahr) est une chimiste allemande. Elle est également connue sous son nom de femme mariée, Ida Noddack. On l’a surnommée la « Marie Curie allemande ». Avec son futur époux Walter Noddack et Otto Berg, elle découvre en 1925 le rhénium, élément de numéro atomique 75. Elle a, par ailleurs, dès 1934, émis l’hypothèse de la fission nucléaire. Ida Tacke est née en 1896, à Lackhausen.'),
  ('fr', 'Pic vert', 'Le Pic vert (Picus viridis), aussi connu sous le nom vernaculaire de Pivert, est une espèce d’oiseaux de l’ordre des Piciformes et de la famille des Picidae. Il est commun à très commun dans une grande partie de l’Europe de l’Ouest. Comme son nom l’indique, il est surtout vert, avec un croupion jaune visible en vol. Il porte une calotte rouge, avec la face noire. Il se reconnaît à son vol ondulant et à son cri, un long ricanement. Il ne se confond guère qu’avec le Pic de Sharpe.'),
  ('fr', 'Albert Einstein', 'Albert Einstein (prononcé en allemand [ˈalbɐt ˈaɪnʃtaɪn]) né le 14 mars 1879 à Ulm, dans le Wurtemberg (Empire allemand), et mort le 18 avril 1955 à Princeton, dans le New Jersey (États-Unis), est un physicien théoricien. Il fut successivement allemand, apatride, suisse et américain. Il publie sa théorie de la relativité restreinte en 1905 et sa théorie de la gravitation, dite relativité générale, en 1915. Il reçoit le prix Nobel de physique de 1921 pour son explication de l’effet photoélectrique. Son travail est notamment connu du grand public pour l’équation E = mc2.'),
  ('fr', 'Caféine', 'La caféine est un alcaloïde de la famille des méthylxanthines, présent dans de nombreux aliments, qui agit comme stimulant psychotrope et comme léger diurétique. La caféine a été isolée pour la première fois en 1819 par le chimiste allemand Friedlieb Ferdinand Runge. La caféine est un métabolite secondaire présent dans les graines, où elle agit comme un insecticide naturel. En revanche, chez les mammifères, la caféine stimule le système nerveux central. Des boissons très populaires contiennent de la caféine, comme le café, le thé et le maté.'),
  ('fr', 'Véga', 'Véga, également appelée Alpha Lyrae (α Lyrae / α Lyr) selon la désignation de Bayer, est l’étoile la plus brillante de la constellation de la Lyre. Vue depuis la Terre, il s’agit de la cinquième étoile la plus brillante du ciel. C’est une étoile relativement proche du Soleil, à 25 années-lumière. Du fait de ses propriétés, Véga a été très étudiée. Elle fut par exemple la première étoile autre que le Soleil à avoir été photographiée.'),
  ('fr', 'Sphinx aveugle', 'Paonias excaecata est une espèce de lépidoptères de la famille des Sphingidae, sous-famille des Smerinthinae, tribu des Smerinthini, et du genre Paonias. L’espèce a été décrite par James Edward Smith en 1797. L’envergure varie de 55 à 95 mm. Les ailes postérieures portent un ocelle bleu qui effraie les prédateurs.'),
  ('fr', '(4179) Toutatis', '(4179) Toutatis est un astéroïde géocroiseur. Il a été découvert le 4 janvier 1989 par Christian Pollas à Caussols. Il doit son nom au dieu gaulois Toutatis. Son orbite est chaotique. Il est passé à 1,5 million de kilomètres de la Terre en 2004.'),
  ('fr', 'Astéroïde', '(12345) Exemple est un astéroïde de la ceinture principale.'),
  ('fr', 'Marie Curie', 'Marie Curie, née Maria Salomea Skłodowska le 7 novembre 1867 à Varsovie, dans le royaume de Pologne, et morte le 4 juillet 1934 à Passy, est une physicienne et chimiste polonaise, naturalisée française par son mariage. En 1903, les époux Curie partagent avec Henri Becquerel le prix Nobel de physique. En 1911, elle obtient le prix Nobel de chimie pour ses travaux sur le polonium et le radium. Elle est la première femme à avoir reçu le prix Nobel et la seule personne à en avoir reçu deux dans deux domaines scientifiques distincts.'),
  ('fr', 'Pénicilline', 'La pénicilline est une toxine synthétisée par certaines espèces de moisissures du genre Penicillium et qui est inoffensive pour l’homme. Les pénicillines sont des antibiotiques bêta-lactamines. Elles sont utilisées dans le traitement d’infections bactériennes. Elle a été découverte le 3 septembre 1928 par Alexander Fleming.'),
  ('fr', 'Or', 'L’or est l’élément chimique de numéro atomique 79, de symbole Au. Ce symbole, choisi par Berzelius, est formé des deux premières lettres du mot latin aurum. Il s’agit d’un métal précieux très recherché. L’or est utilisé en bijouterie et en électronique. Il se présente sous forme de pépites.'),
  ('fr', 'Théorème', 'En mathématiques, un théorème est une assertion démontrée. Il en existe des milliers.'),
  ('fr', 'Vassili', 'V. I. Vernadski (en russe : Владимир Иванович Вернадский), né le 12 mars 1863 à Saint-Pétersbourg et mort le 6 janvier 1945 à Moscou, est un minéralogiste et chimiste russe puis soviétique. Il est l’un des fondateurs de la géochimie. Il a popularisé la notion de biosphère.'),
  ('fr', 'Éclipse', 'Une éclipse a été observée vers 585 av. J.-C. par Thalès. Elle dura six minutes. Dr. Smith l’a étudiée.'),
  ('en', 'Marie Curie', 'Maria Salomea Skłodowska-Curie (Polish: [ˈmarja]; 7 November 1867 – 4 July 1934), known simply as Marie Curie, was a Polish and naturalised-French physicist and chemist. She was the first woman to win a Nobel Prize. She was born in Warsaw. Her husband, Pierre Curie, was a co-winner of her first Nobel Prize.'),
  ('en', 'Emperor penguin', 'The emperor penguin (Aptenodytes forsteri) is the tallest and heaviest of all living penguin species and is endemic to Antarctica. The male and female are similar in plumage and size, reaching 100 cm in length. This species feeds mostly on fish. Its diet consists primarily of krill.'),
  ('es', 'Lince ibérico', 'El lince ibérico (Lynx pardinus) es una especie de mamífero carnívoro de la familia Felidae. Es endémico de la península ibérica. Es el felino más amenazado del mundo.'),
  ('de', 'Uhu', 'Der Uhu (Bubo bubo) ist eine Vogelart aus der Gattung der Uhus. Der Uhu ist die größte rezente Eulenart. Uhus haben einen massigen Körper.'),
  ('ja', '東京', 'ワシミミズク（Bubo bubo）は、フクロウ科の鳥。世界最大級のフクロウである。夜行性。'),
  ('fr', 'Jean Exemple', 'Jean Exemple, né le 3 mai 1950 à Paris, où son père est un ingénieur réputé, est un physicien français. Sa fille Anne est chimiste. Elle a découvert le composé X en 1999. Il travaille à Lyon.'),
  ('fr', 'Vitamine C', 'La vitamine C est une vitamine hydrosoluble. Le scorbut est dû à un manque de vitamine C. Elle est utilisée comme antioxydant dans les aliments.'),
  ('fr', 'Mercure', 'Mercure peut désigner : le dieu Mercure, la planète Mercure.'),
  ('fr', 'Baleine bleue', 'La Baleine bleue (Balaenoptera musculus), appelée aussi Rorqual bleu, est une espèce de cétacés de la famille des Balaenopteridae. Pouvant dépasser 30 mètres de longueur et 170 tonnes, elle est le plus gros animal vivant de notre époque. Longue et mince, elle peut prendre diverses teintes de gris-bleu. Il existe au moins trois sous-espèces.'),
  ('fr', 'Vaccination', 'La vaccination est l’administration d’un agent antigénique dans le but de stimuler le système immunitaire. Le premier vaccin fut mis au point contre la variole par Edward Jenner en 1796. En 1980, la variole est déclarée éradiquée.'),
  ('fr', 'Quartz', 'Le quartz est une espèce minérale du groupe des silicates, sous-groupe des tectosilicates, composée de dioxyde de silicium, ou silice, de formule chimique SiO2, avec des traces de différents éléments. Il se présente sous forme de grands cristaux incolores, colorés ou fumés. Le quartz représente 12 % de la lithosphère.'),
  ('ar', 'بومة', 'البومة النسارية (Bubo bubo) نوع من الطيور. تعيش في أوروبا وآسيا. وهي من أكبر أنواع البوم.'),
];

Bref _b(String nom) {
  final (l, n, t) = exemples.firstWhere((e) => e.$2 == nom);
  return resumerEnBref(t, langue: l, nom: n);
}

void main() {
  test('l’essentiel dit ce que c’est, puis pourquoi ça compte', () {
    for (final (nom, attendu) in const [
      ('Sirius', 'Sirius est l’étoile principale de la constellation du Grand Chien. Vue de la Terre, Sirius est l’étoile la plus brillante du ciel après le Soleil.'),
      ('Ida Tacke', 'Ida Tacke est une chimiste allemande. Avec son futur époux Walter Noddack et Otto Berg, elle découvre en 1925 le rhénium, élément de numéro atomique 75.'),
      ('Pic vert', 'Le Pic vert est une espèce d’oiseaux. Il se reconnaît à son vol ondulant et à son cri, un long ricanement.'),
      ('Sphinx aveugle', 'Paonias excaecata est une espèce de lépidoptères. L’envergure varie de 55 à 95 mm.'),
      ('Baleine bleue', 'La Baleine bleue est une espèce de cétacés. Pouvant dépasser 30 mètres de longueur et 170 tonnes, elle est le plus gros animal vivant de notre époque.'),
      ('Uhu', 'Der Uhu ist eine Vogelart aus der Gattung der Uhus. Der Uhu ist die größte rezente Eulenart.'),
      ('Lince ibérico', 'El lince ibérico es una especie de mamífero carnívoro de la familia Felidae. Es el felino más amenazado del mundo.'),
      ('東京', 'ワシミミズクは、フクロウ科の鳥。世界最大級のフクロウである。'),
    ]) {
      expect(_b(nom).essentiel, attendu, reason: nom);
    }
    expect(_b('Marie Curie').essentiel, contains('la première femme à avoir reçu le prix Nobel'));
    expect(_b('Albert Einstein').essentiel, startsWith('Albert Einstein est un physicien théoricien. Il publie sa théorie'));
    expect(_b('Vaccination').essentiel, contains('Edward Jenner'));
  });

  test('la suite complète : rien de répété, rien de perdu, toujours dans l’ordre', () {
    for (final (l, n, t) in exemples) {
      final b = resumerEnBref(t, langue: l, nom: n), suite = b.suite.join(' ');
      if (b.essentiel.isEmpty) continue;
      expect(b.essentiel.length, lessThanOrEqualTo(300), reason: n);
      for (final x in phrasesDe(b.essentiel)) {
        expect(suite.contains(x), isFalse, reason: '$n répète : $x');
      }
      var place = -1;
      for (final x in phrasesDe(t).skip(1)) {
        expect(b.essentiel.contains(x) || suite.contains(x), isTrue, reason: '$n a perdu : $x');
        if (!suite.contains(x)) continue;
        expect(suite.indexOf(x), greaterThan(place), reason: n);
        place = suite.indexOf(x);
      }
    }
  });

  test('jamais de contresens', () {
    // la phrase « où son père est un ingénieur » ne doit pas faire de la carte un ingénieur ; « elle » est la fille
    expect(_b('Jean Exemple').essentiel, endsWith('est un physicien français.'));
    expect(_b('Jean Exemple').essentiel, isNot(contains('composé X')));
    // une page « Mercure peut désigner… » n'est pas la carte
    expect(_b('Mercure').essentiel, isEmpty);
    // une phrase qui commence par « Ce symbole » reste à sa place
    expect(_b('Or').essentiel, isNot(contains('Ce symbole')));
  });

  test('les phrases sont coupées au bon endroit', () {
    expect(phrasesDe('V. I. Vernadski est né en 1863. Il est mort vers 40 av. J.-C. selon Dr. Smith. Vraiment ? Oui.').length, 4);
    expect(phrasesDe('C’est la vitamine C. Elle est utile.').length, 2);
    expect(sansParentheses('Le Pic (Picus (viridis)) , vert'), 'Le Pic, vert');
    expect(sansParentheses('Jamais (fermée'), 'Jamais (fermée');
  });

  testWidgets('« Lire la suite » ouvre et referme ; un texte court n’a pas de bouton', (tester) async {
    etat.langueChoisie = 'fr';
    Future<void> montrer(String nom) => tester.pumpWidget(MaterialApp(
        home: Scaffold(body: SingleChildScrollView(child: SizedBox(width: 340, child: CadreEnBref(key: ValueKey(nom), texte: exemples.firstWhere((e) => e.$2 == nom).$3, couleur: Colors.teal, nom: nom))))));
    await montrer('Sirius');
    expect(find.textContaining('Vue de la Terre'), findsOneWidget);
    await tester.tap(find.text('Lire la suite'));
    await tester.pumpAndSettle();
    expect(find.textContaining('déesse Isis'), findsOneWidget);
    await tester.ensureVisible(find.text('Voir moins'));
    await tester.tap(find.text('Voir moins'));
    await tester.pumpAndSettle();
    expect(find.text('Lire la suite'), findsOneWidget);
    await montrer('Théorème');
    expect(find.text('Lire la suite'), findsNothing);
    expect(find.textContaining('milliers'), findsOneWidget);
    await montrer('Astéroïde');
    expect(find.text('Lire la suite'), findsNothing);
    expect(tester.takeException(), isNull);
  });
}
