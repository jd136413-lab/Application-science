// Une vraie photo pour chacun des 118 éléments (choix de Maxime du 22/12/2026, photos libres de Wikimedia Commons).
// L'auteur et la licence sont lus une fois sur Commons puis gardés sur l'appareil ; une photo qui n'existe plus ou
// n'est pas libre laisse la place à la suivante de la liste.

import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../../memoire.dart' show enteteImages;
import '../elements.dart';

/// Fichiers de Commons, du préféré au remplaçant.
const Map<int, List<String>> photosElements = {
  1: ['Hydrogen discharge tube cropped.jpg', 'M42 - The Orion Nebula.jpg', 'Orion nebula.jpg'],
  2: ['Colourful helium balloons (2013) - 2.jpg', 'Helium discharge tube.jpg'],
  3: ['Lithium paraffin.jpg', 'Limetal.JPG', 'Lithium element.jpg'],
  4: ['Be-140g.jpg', 'James Webb Primary Mirror.jpg', 'James Webb Space Telescope Mirror37.jpg'],
  5: ['Boron R105.jpg', 'Boron.jpg', 'Boron (B).jpg'],
  6: ['Rough diamond.jpg', 'Diamond and graphite.jpg', 'Graphite-and-diamond-with-scale.jpg'],
  7: ['Liquidnitrogen.jpg', 'Liquid nitrogen dsc04496.jpg', 'Liquid nitrogen.jpg'],
  8: ['Liquid oxygen in a beaker 4.jpg', 'Liquid oxygen in a beaker (cropped and retouched).jpg'],
  9: ['Fluorite crystal polychrome.jpg', 'Liquid fluorine tighter crop.jpg', 'Liquid fluorine.jpg'],
  10: ['Neon discharge tube.jpg', 'Neon Open Sign.jpg', 'NeTube.jpg'],
  11: ['Sodium (11 Na).jpg', 'Large Sodium Explosion.jpg', 'Sodium sample.jpg'],
  12: ['Magnesium crystals.jpg', 'Magnesium Sparks.jpg', 'Magnesium ribbon burning.jpg', 'CSIRO ScienceImage 2893 Crystalised magnesium.jpg'],
  13: ['Aluminium-4.jpg', 'Aluminium chunk.JPG'],
  14: ['12-inch silicon wafer.jpg', 'Multicrystalline silicon wafer with thin film iridescence.jpg', 'Silicon.jpg'],
  15: ['PhosphComby.jpg', 'Violet phosphorus.jpg', 'Weißer Phosphor.JPG'],
  16: ['Sulphur-Aragonite-227693.jpg', 'Kawah-Ijen Indonesia Ijen-Baskets-with-native-sulfur-01.jpg', 'Sulphur-Calcite-Aragonite-258267.jpg', 'Sulfur-sample.jpg'],
  17: ['Chlorine ampoule.jpg', 'Chlorine liquid in an ampoule.jpg', 'Chlorine (17 Cl).jpg'],
  18: ['Argon-glow.jpg', 'Argon discharge tube.jpg', 'ArTube.jpg', 'Argon ice 1.jpg'],
  19: ['Potassium & water 39.jpg', 'Purified potassium metal in a glass ampoule showing dendritic crystals.jpg', 'Potassium.JPG'],
  20: ['Calcium unter Argon Schutzgasatmosphäre.jpg', 'Calcium 1.jpg', 'Calcium sample.jpg'],
  21: ['Scandium sublimed dendritic and 1cm3 cube.jpg', 'Scandium (21 Sc).jpg'],
  22: ['Titan-crystal bar.JPG', 'Titanium crystal bar.jpg'],
  23: ['Vanadium etched.jpg', 'Vanadium crystal bar and 1cm3 cube.jpg', 'Vanadium-bar.jpg'],
  24: ['Chromium crystals and 1cm3 cube.jpg'],
  25: ['Mangan 1-crop.jpg', 'Mangan 1.jpg', 'Manganese electrolytic and 1cm3 cube.jpg'],
  26: ['Widmanstatten IronMet.JPG', 'Iron electrolytic and 1cm3 cube.jpg', 'TolucaMeteorite.jpg'],
  27: ['Cobalt Blue.JPG', 'Kobalt electrolytic and 1cm3 cube.jpg'],
  28: ['Nickel chunk.jpg', 'Nickel electrolytic and 1cm3 cube.jpg'],
  29: ['NatCopper.jpg', 'Native copper.jpg', 'Cuivre Michigan.jpg'],
  30: ['Zinc fragment sublimed and 1cm3 cube.jpg'],
  31: ['Gallium crystals.jpg', 'Solid gallium (Ga).jpg', 'Liquid gallium.png'],
  32: ['Polycrystalline-germanium.jpg', 'Ultrapure chunk of polycrystalline germanium, 12 grams.jpg', 'Cube of Germanium (5828204117).jpg'],
  33: ['Arsen 1a.jpg', 'Arsenic (33 As).jpg'],
  34: ['SeBlackRed.jpg', 'Selenium (34 Se).jpg'],
  35: ['Bromine vial in acrylic cube.jpg', 'Bromine-ampoule.jpg', 'Bromine (Element - 35) 2.jpg'],
  36: ['Krypton discharge tube.jpg'],
  37: ['Rb5.JPG', 'Rubidium (37 Rb).jpg', 'Rubidium-vial.jpg'],
  38: ['Strontium destilled crystals.jpg'],
  39: ['Yttrium sublimed dendritic and 1cm3 cube.jpg', 'Yttrium sublimed dendritic.jpg'],
  40: ['Zirconium crystal bar and 1cm3 cube.jpg'],
  41: ['Niobium crystals and 1cm3 cube.jpg'],
  42: ['Molybdenum crystaline fragment and 1cm3 cube.jpg'],
  43: ['Technetium-sample-cropped.jpg', 'Technetium-sample.jpg', 'First technetium-99m generator - 1958.jpg'],
  44: ['Ruthenium a half bar.jpg'],
  45: ['Rhodium powder pressed melted.jpg', 'Rhodium 78g sample.jpg'],
  46: ['Palladium crystals.jpg', 'Palladium (46 Pd).jpg', 'Palladium.jpg'],
  47: ['Silver crystal.jpg', 'Melting 950-silver..jpg'],
  48: ['Cadmium-crystal bar.jpg', 'Cadmium (Element - 48) 1.jpg'],
  49: ['Indium.jpg', 'Indium (49 In).jpg'],
  50: ['Sn-Alpha-Beta.jpg'],
  51: ['Antimony-4.jpg'],
  52: ['Tellurium crystal.jpg', 'Tellurium crystals.jpg', 'Tellurium2.jpg'],
  53: ['Iodine-evaporating.jpg', 'Iodine evaporating (cropped).jpg', 'Iodine vapour.jpg', 'Iodine Crystals.jpg'],
  54: ['Xenon discharge tube.jpg', 'Ion Engine Test Firing - GPN-2000-000482.jpg'],
  55: ['CsCrystals.JPG', 'Cesium.jpg', 'Caesium (55 Cs).jpg'],
  56: ['Barium unter Argon Schutzgas Atmosphäre.jpg'],
  57: ['Lanthanum-2.jpg', 'Lanthanum element.jpg'],
  58: ['Cerium2.jpg'],
  59: ['Praseodymium.jpg'],
  60: ['NeoCube.jpg', 'Neodymium magnet balls 1140975.jpg', 'Neodymium magnet lifting spheres.jpg', 'Neodymium2.jpg'],
  61: ['Promethium-147 solution.jpg', 'Promethium (Element - 61) 1.jpg'],
  62: ['Samarium-2.jpg'],
  63: ['Europium (III) Hydroxide under UV light.jpg', 'Eu-Block.jpg', 'Europium.jpg'],
  64: ['Gadolinium-4.jpg', 'Gadolinium.jpg'],
  65: ['Terbium-2.jpg', 'Terbium element.jpg'],
  66: ['Dy chips.jpg'],
  67: ['Holmium2.jpg', 'Holmium.jpg', 'Holmium piece.jpg'],
  68: ['Erbium (68 Er).jpg', 'Erbium-crop.jpg', 'Erbium (Element - 68).jpg'],
  69: ['Thulium sublimed dendritic and 1cm3 cube.jpg'],
  70: ['Ytterbium-3.jpg', 'Ytterbium (70 Yb).jpg', 'Ytterbium element.jpg'],
  71: ['Lutetium sublimed dendritic and 1cm3 cube.jpg', 'Lu,71.jpg'],
  72: ['Hf-crystal bar.jpg', 'Hafnium crystal.jpg'],
  73: ['Tantalum single crystal and 1cm3 cube.jpg'],
  74: ['Wolfram evaporated crystals and 1cm3 cube.jpg'],
  75: ['Rhenium single crystal bar and 1cm3 cube.jpg'],
  76: ['Osmium crystals.jpg', 'Osmium-crystals 2.jpg'],
  77: ['Iridium-2.jpg'],
  78: ['Platinum crystals.jpg', 'Platinum (Russia) 2 (16715067064).jpg'],
  79: ['Gold-crystals.jpg', 'Gold nugget (Australia) 1 (16847082298).jpg'],
  80: ['Pouring liquid mercury bionerd.jpg'],
  81: ['Thallium pieces in ampoule.jpg'],
  82: ['Lead electrolytic and 1cm3 cube.jpg'],
  83: ['Bi-crystal.jpg', 'Wismut Kristall und 1cm3 Wuerfel.jpg', 'Bismuth crystal artificial.jpg', 'Bismuth In Hand.jpg'],
  84: ['Marie Curie in her laboratory.jpg', 'Marie Curie-Laboratory.jpg'],
  85: ['Glow from a sample of astatine (cropped).jpg', 'First Image of Astatine - English Label (cropped more).jpg'],
  86: ['Radon water apparatus P1120815.JPG', 'Radon source bottle.jpg'],
  87: ['Francium-87.jpg', 'Marguerite Perey - portrait.jpg'],
  88: ['Radium Dial.jpg', 'Radium Dial UV.jpg', 'Undark luminous paint.jpg', 'Radium226.jpg'],
  89: ['17 mCi Ac-225(NO3)3 at ORNL by Dr Andrew R Burgoyne.jpg', 'Actinium sample (31481701837).png'],
  90: ['Thorium-1.jpg', 'Small (3 cm) ampule of Thorium.jpg', 'Thorium (90 Th).jpg', 'Thorium sample 0.1g.jpg'],
  91: ['Protactinium-233.jpg'],
  92: ['U glass with black light.jpg', 'Uranium glass in UV.JPG', 'Uranium glass beads, UV light.jpg', 'HEUraniumC.jpg'],
  93: ['Np sphere.jpg', 'Neptunium2.jpg', 'Neptune Full.jpg'],
  94: ['Plutonium pellet.jpg', 'Radioisotope thermoelectric generator plutonium pellet.jpg', 'Plutonium ring.jpg'],
  95: ['Americium button hd.jpg', 'Americium microscope.jpg'],
  96: ['Curium self-glow radiation.jpg', 'Curium.jpg'],
  97: ['Berkelium.jpg', 'Berkelium metal.jpg'],
  98: ['Californium.jpg'],
  99: ['Einsteinium.jpg', 'Einsteinium production (50922874107).jpg', 'Albert Einstein Head.jpg'],
  100: ['Enrico Fermi 1943-49.jpg', 'Enrico Fermi at the blackboard.jpg'],
  101: ['Dmitri Mendeleev 1890s.jpg', 'Dmitri Mendeleev portrait - 51375353343.jpg'],
  102: ['AlfredNobel adjusted.jpg', 'Alfred Nobel (1915).jpg'],
  103: ['60-Inch Cyclotron - August 1938 (14698783193).jpg', 'Ernest Orlando Lawrence.jpg', 'Berkeley 60-inch cyclotron.jpg'],
  104: ['Sir Ernest Rutherford LCCN2014716719 - restoration1.jpg'],
  105: ['Tenzor Dubna Mosaic.JPG', 'City Hall Dubna.JPG', 'Dubna, Lake Lebyazhye, lighthouse on the Moscow Canal (22914505421).jpg'],
  106: ['Glenn Seaborg - 1964.jpg', 'Seaborg in lab - restoration.jpg', 'Chemist Glenn Seaborg (14678590682).jpg'],
  107: ['Niels Bohr.jpg', 'Niels Bohr Portrait.jpg', 'Portrait of Niels Bohr in 1927.jpg'],
  108: ['2008-Z6-Targetkammer GSI-Darmstadt.JPG', 'GSI, Darmstadt, Juli 2015 (20).JPG'],
  109: ['Lise Meitner (1878-1968), lecturing at Catholic University, Washington, D.C., 1946.jpg', 'Lise Meitner12.jpg', 'Lise Meitner (cropped).jpg'],
  110: ['Darmstadt-Mathildenhoehe mit Hochzeitsturm 2005-05-08a.jpg', 'Mathildenhöhe, Darmstadt.jpg', 'GSI, Darmstadt, Juli 2015 (4).JPG'],
  111: ['First medical X-ray by Wilhelm Röntgen of his wife Anna Bertha Ludwig\'s hand - 18951222.jpg', 'Roentgen2.jpg', 'Wilhelm Conrad Röntgen (1888-1900), 88374 p.jpg'],
  112: ['Nikolaus Kopernikus.jpg', 'Copernicus - Heliocentric Solar System.JPG', 'Nikolaus Kopernikus MOT.jpg'],
  113: ['RIKEN Cyclotron Accelerator.jpg', 'Riken src.jpg'],
  114: ['RUSMARKA-1660.jpg'],
  115: ['Saint Basil\'s Cathedral Moscow at winter night from the Red Square.jpg', 'Catedral de San Basilio, Moscú, Rusia, 2016-10-03, DD 05-06 HDR.jpg', 'Basiliuskathedrale.jpg'],
  116: ['Worker inside the target chamber of the National Ignition Facility.jpg', 'National Ignition Facility\'s target chamber.jpg'],
  117: ['High Flux Isotope Reactor Gamma Blue Glow.jpg', 'HFIR Refueling July 2015 (19963344882).jpg'],
  118: ['Yuri Oganessian.jpg', 'Yuri Oganesyan.png'],
};

/// La photo montre la personne ou le lieu lié à l'élément, et la carte écrit toujours ce que c'est (sorte de lien, nom
/// français, nom anglais). Toujours vrai à partir du fermium (100), jamais photographié ; avant, seulement si le
/// fichier retenu porte le nom de la personne.
const Map<int, (String, String, String)> liensElements = {
  84: ('decouvreur', 'Marie Curie', 'Marie Curie'),
  87: ('decouvreur', 'Marguerite Perey', 'Marguerite Perey'),
  99: ('nom', 'Albert Einstein', 'Albert Einstein'),
  100: ('nom', 'Enrico Fermi', 'Enrico Fermi'),
  101: ('nom', 'Dmitri Mendeleïev', 'Dmitri Mendeleev'),
  102: ('nom', 'Alfred Nobel', 'Alfred Nobel'),
  103: ('nom', 'Ernest Lawrence', 'Ernest Lawrence'),
  104: ('nom', 'Ernest Rutherford', 'Ernest Rutherford'),
  105: ('nom', 'Doubna', 'Dubna'),
  106: ('nom', 'Glenn Seaborg', 'Glenn Seaborg'),
  107: ('nom', 'Niels Bohr', 'Niels Bohr'),
  108: ('trouve', 'le GSI, en Allemagne', 'GSI, Germany'),
  109: ('nom', 'Lise Meitner', 'Lise Meitner'),
  110: ('nom', 'Darmstadt', 'Darmstadt'),
  111: ('nom', 'Wilhelm Röntgen', 'Wilhelm Röntgen'),
  112: ('nom', 'Nicolas Copernic', 'Nicolaus Copernicus'),
  113: ('trouve', 'le RIKEN, au Japon', 'RIKEN, Japan'),
  114: ('nom', 'Gueorgui Fliorov', 'Georgy Flyorov'),
  115: ('nom', 'Moscou', 'Moscow'),
  116: ('nom', 'Livermore', 'Livermore'),
  117: ('nom', 'Tennessee', 'Tennessee'),
  118: ('nom', 'Iouri Oganessian', 'Yuri Oganessian'),
};

/// Photo retenue : nom du fichier et crédit « auteur, licence ».
typedef PhotoElement = ({String fichier, String credit});

/// Change si les listes ci-dessus changent : l'appareil relit alors Commons.
const String _cle = 'photos_elements_1';

Map<int, PhotoElement>? _retenues;
Future<Map<int, PhotoElement>>? _enCours;
DateTime? _essai; // dernière lecture de Commons, réussie ou non

/// Les photos retenues, par numéro atomique. Sans réseau : celles déjà connues.
Future<Map<int, PhotoElement>> lirePhotosElements() async {
  if (_retenues case final r? when r.length == elements.length) return r;
  // réseau coupé ou photo introuvable : pas de nouvelle demande avant 1 min (les 118 cartes s'affichent sans attendre)
  if ((_retenues, _essai) case (final r?, final t?) when _enCours == null && DateTime.now().difference(t).inSeconds < 60) return r;
  return _enCours ??= _chercher().whenComplete(() {
    _enCours = null;
    _essai = DateTime.now();
  });
}

Future<Map<int, PhotoElement>> _chercher() async {
  final prefs = await SharedPreferences.getInstance();
  final r = _retenues ??= {};
  try {
    (jsonDecode(prefs.getString(_cle) ?? '{}') as Map).forEach((z, l) => r[int.parse('$z')] = (fichier: '${(l as List)[0]}', credit: '${l[1]}'));
  } catch (_) {}
  if (r.length == elements.length) return r;
  final avant = r.length;
  try {
    // d'abord la liste choisie, puis les noms habituels des échantillons, enfin une recherche
    await _retenir(r, (e) => photosElements[e.z]!);
    await _retenir(r, (e) => e.z < 100 ? ['${e.nomEn} (${e.z} ${e.symbole}).jpg', '${e.nomEn} (Element - ${e.z}).jpg', '${e.nomEn} (Element - ${e.z}) 1.jpg'] : const []);
    await Future.wait([
      for (final e in elements)
        if (e.z < 100 && !r.containsKey(e.z))
          _lire({'generator': 'search', 'gsrnamespace': '6', 'gsrlimit': '20', 'gsrsearch': 'intitle:"${e.nomEn}" filetype:bitmap'}).then((l) {
            if (l.isNotEmpty) r[e.z] = l.values.first;
          })
    ]);
  } catch (_) {} // pas de réseau : on réessaiera à la prochaine demande
  if (r.length > avant) {
    await prefs.setString(_cle, jsonEncode({for (final MapEntry(key: z, value: p) in r.entries) '$z': [p.fichier, p.credit]}));
  }
  return r;
}

Future<void> _retenir(Map<int, PhotoElement> r, List<String> Function(ElementChimique) candidats) async {
  final aFaire = {for (final e in elements) if (!r.containsKey(e.z)) e.z: candidats(e)};
  final noms = {for (final l in aFaire.values) ...l}.toList(), lues = <String, PhotoElement>{};
  await Future.wait([
    for (var i = 0; i < noms.length; i += 40) _lire({'redirects': '1', 'titles': noms.skip(i).take(40).map((f) => 'File:$f').join('|')}).then(lues.addAll),
  ]);
  aFaire.forEach((z, l) {
    final f = l.where(lues.containsKey).firstOrNull;
    if (f != null) r[z] = lues[f]!;
  });
}

String _nu(Object? s) => '${s ?? ''}'.replaceAll(RegExp('<[^>]*>'), ' ').replaceAll('&amp;', '&').replaceAll(RegExp(r'\s+'), ' ').trim();

/// Interroge Commons et rend les photos libres, rangées par nom de fichier demandé.
Future<Map<String, PhotoElement>> _lire(Map<String, String> demande) async {
  final u = Uri.https('commons.wikimedia.org', '/w/api.php', {
    'action': 'query', 'format': 'json', 'formatversion': '2', 'origin': '*', 'prop': 'imageinfo|categories', //
    'iiprop': 'size|mime|extmetadata', 'iiextmetadatafilter': 'LicenseShortName|Artist',
    // des photos à double licence n'annoncent que la plus stricte : la catégorie dit si une licence libre existe aussi
    'clcategories': 'Category:FAL|Category:GFDL', 'cllimit': 'max', ...demande,
  });
  final rep = await http.get(u, headers: enteteImages).timeout(const Duration(seconds: 10));
  return photosLibres(jsonDecode(utf8.decode(rep.bodyBytes)) as Map);
}

/// Les photos libres d'une réponse de Commons (jpeg ou png, au moins 300 pixels de large).
Map<String, PhotoElement> photosLibres(Map reponse) {
  final q = (reponse['query'] as Map?) ?? const {};
  final sortie = <String, PhotoElement>{};
  String nom(Object? titre) => '$titre'.replaceFirst('File:', '');
  for (final p in ((q['pages'] as List?) ?? const []).cast<Map>()) {
    final ii = ((p['imageinfo'] as List?) ?? const []).firstOrNull as Map?;
    if (ii == null || !const ['image/jpeg', 'image/png'].contains(ii['mime']) || ((ii['width'] as num?) ?? 0) < 300) continue;
    final meta = (ii['extmetadata'] as Map?) ?? const {};
    var licence = _nu((meta['LicenseShortName'] as Map?)?['value']);
    final l = licence.toLowerCase();
    final libre = (l.startsWith('cc') || l.contains('public domain') || l.contains('gfdl') || l.contains('fal')) && !l.contains('nc') && !l.contains('nd');
    if (!libre) {
      final categories = {for (final c in ((p['categories'] as List?) ?? const []).cast<Map>()) c['title']};
      if (categories.contains('Category:FAL')) {
        licence = 'Free Art License';
      } else if (categories.contains('Category:GFDL')) {
        licence = 'GFDL';
      } else {
        continue;
      }
    }
    final auteur = _nu((meta['Artist'] as Map?)?['value']);
    sortie[nom(p['title'])] = (fichier: nom(p['title']), credit: [if (auteur.isNotEmpty) auteur.length > 60 ? '${auteur.substring(0, 58)}…' : auteur, licence, 'Wikimedia Commons'].join(', '));
  }
  // fichiers renommés depuis : on les retrouve aussi sous leur ancien nom
  for (final r in ((q['redirects'] as List?) ?? const []).cast<Map>()) {
    final p = sortie[nom(r['to'])];
    if (p != null) sortie[nom(r['from'])] = p;
  }
  return sortie;
}

/// Pose la photo retenue sur les données d'une carte d'élément. Rend true si quelque chose a changé.
bool poserPhotoElement(Map<String, Object?> d, int z, PhotoElement? p) {
  if (p == null) return false;
  final image = 'c:${p.fichier}';
  final l = liensElements[z], lien = l != null && (z >= 100 || p.fichier.contains(l.$2.split(' ').last)) ? l : null;
  final voulu = lien == null ? {'img': image, 'cr': p.credit} : {'img': '', 'im2': image, 'cr2': p.credit, 'li': [lien.$1, '', lien.$2, lien.$3]};
  if (voulu.entries.every((e) => '${d[e.key]}' == '${e.value}')) return false;
  d.addAll(voulu);
  return true;
}
