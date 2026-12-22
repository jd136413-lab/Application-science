// Page d'essai « une vraie photo pour chaque élément » (22/12/2026), sur le site seulement : jouer/index.html?demo=elements.
// Maxime juge les 118 cartes (bien / moins bien) puis copie son avis pour le donner à Claude.
// Les photos viennent de Wikimedia Commons ; l'adresse, l'auteur et la licence sont lus en direct, et une photo sans
// licence libre n'est jamais montrée.

import 'dart:convert';
import 'dart:ui' show PointerDeviceKind;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import '../elements.dart';
import 'collection.dart';
import 'visuel_carte.dart';

/// Pour chaque élément, les photos à essayer dans l'ordre : « fichier de Commons|ce qu'on voit ».
/// La première qui existe et qui est libre va sur la carte, les autres restent proposées dessous.
/// À partir du fermium (100), personne n'a jamais pu photographier l'élément : on montre la personne ou le lieu
/// qui lui a donné son nom, et la légende le dit.
const Map<int, List<String>> _photos = {
  1: ['M42 - The Orion Nebula.jpg|La nébuleuse d’Orion, un nuage d’hydrogène', 'Orion nebula.jpg|La nébuleuse d’Orion, un nuage d’hydrogène', 'Hydrogen discharge tube cropped.jpg|Tube d’hydrogène allumé'],
  2: ['Helium discharge tube.jpg|Tube d’hélium allumé', 'Colourful helium balloons (2013) - 2.jpg|Ballons gonflés à l’hélium'],
  3: ['Lithium paraffin.jpg|Lithium protégé par de la paraffine', 'Limetal.JPG', 'Lithium element.jpg'],
  4: ['James Webb Primary Mirror.jpg|Le miroir en béryllium du télescope James-Webb', 'James Webb Space Telescope Mirror37.jpg|Le miroir en béryllium du télescope James-Webb', 'Be-140g.jpg'],
  5: ['Boron R105.jpg', 'Boron.jpg', 'Boron (B).jpg'],
  6: ['Rough diamond.jpg|Un diamant brut, du carbone pur', 'Diamond and graphite.jpg|Diamant et graphite : deux formes du carbone', 'Graphite-and-diamond-with-scale.jpg|Graphite et diamant : deux formes du carbone'],
  7: ['Liquidnitrogen.jpg|Azote liquide', 'Liquid nitrogen dsc04496.jpg|Azote liquide', 'Liquid nitrogen.jpg|Azote liquide'],
  8: ['Liquid oxygen in a beaker 4.jpg|Oxygène liquide, naturellement bleu', 'Liquid oxygen in a beaker (cropped and retouched).jpg|Oxygène liquide, naturellement bleu'],
  9: ['Fluorite crystal polychrome.jpg|Fluorite, le minéral du fluor', 'Liquid fluorine tighter crop.jpg|Fluor liquide', 'Liquid fluorine.jpg|Fluor liquide'],
  10: ['Neon Open Sign.jpg|Enseigne au néon', 'Neon discharge tube.jpg|Tube de néon allumé', 'NeTube.jpg|Tube de néon allumé'],
  11: ['Sodium (11 Na).jpg', 'Large Sodium Explosion.jpg|Le sodium explose au contact de l’eau', 'Sodium sample.jpg'],
  12: ['Magnesium Sparks.jpg|Étincelles de magnésium', 'Magnesium ribbon burning.jpg|Ruban de magnésium qui brûle', 'Magnesium crystals.jpg|Cristaux de magnésium', 'CSIRO ScienceImage 2893 Crystalised magnesium.jpg|Cristaux de magnésium'],
  13: ['Aluminium-4.jpg', 'Aluminium chunk.JPG'],
  14: ['12-inch silicon wafer.jpg|Plaque de silicium pour fabriquer des puces', 'Multicrystalline silicon wafer with thin film iridescence.jpg|Plaque de silicium aux reflets colorés', 'Silicon.jpg'],
  15: ['PhosphComby.jpg|Les formes du phosphore : blanc, rouge, violet', 'Violet phosphorus.jpg|Phosphore violet', 'Weißer Phosphor.JPG|Phosphore blanc'],
  16: ['Sulphur-Aragonite-227693.jpg|Cristaux de soufre sur de l’aragonite', 'Kawah-Ijen Indonesia Ijen-Baskets-with-native-sulfur-01.jpg|Soufre récolté au volcan Kawah Ijen', 'Sulphur-Calcite-Aragonite-258267.jpg|Cristaux de soufre', 'Sulfur-sample.jpg'],
  17: ['Chlorine ampoule.jpg|Chlore gazeux dans une ampoule', 'Chlorine liquid in an ampoule.jpg|Chlore liquide dans une ampoule', 'Chlorine (17 Cl).jpg'],
  18: ['Argon-glow.jpg|Argon allumé par l’électricité', 'Argon discharge tube.jpg|Tube d’argon allumé', 'ArTube.jpg|Tube d’argon allumé', 'Argon ice 1.jpg|Glace d’argon'],
  19: ['Potassium & water 39.jpg|Le potassium s’enflamme au contact de l’eau', 'Purified potassium metal in a glass ampoule showing dendritic crystals.jpg|Cristaux de potassium dans une ampoule', 'Potassium.JPG'],
  20: ['Calcium unter Argon Schutzgasatmosphäre.jpg|Calcium protégé par de l’argon', 'Calcium 1.jpg', 'Calcium sample.jpg'],
  21: ['Scandium sublimed dendritic and 1cm3 cube.jpg|Cristaux de scandium et cube de 1 cm³', 'Scandium (21 Sc).jpg'],
  22: ['Titan-crystal bar.JPG|Barreau de cristaux de titane', 'Titanium crystal bar.jpg|Barreau de cristaux de titane'],
  23: ['Vanadium etched.jpg|Vanadium attaqué à l’acide', 'Vanadium crystal bar and 1cm3 cube.jpg|Barreau de vanadium et cube de 1 cm³', 'Vanadium-bar.jpg|Barreau de vanadium'],
  24: ['Chromium crystals and 1cm3 cube.jpg|Cristaux de chrome et cube de 1 cm³'],
  25: ['Mangan 1-crop.jpg', 'Mangan 1.jpg', 'Manganese electrolytic and 1cm3 cube.jpg|Manganèse et cube de 1 cm³'],
  26: ['Widmanstatten IronMet.JPG|L’intérieur d’une météorite de fer', 'Iron electrolytic and 1cm3 cube.jpg|Fer pur et cube de 1 cm³', 'TolucaMeteorite.jpg|Une météorite de fer'],
  27: ['Cobalt Blue.JPG|Pigment bleu de cobalt', 'Kobalt electrolytic and 1cm3 cube.jpg|Cobalt pur et cube de 1 cm³'],
  28: ['Nickel chunk.jpg', 'Nickel electrolytic and 1cm3 cube.jpg|Nickel pur et cube de 1 cm³'],
  29: ['NatCopper.jpg|Cuivre trouvé dans la nature', 'Native copper.jpg|Cuivre trouvé dans la nature', 'Cuivre Michigan.jpg|Cuivre du Michigan'],
  30: ['Zinc fragment sublimed and 1cm3 cube.jpg|Cristaux de zinc et cube de 1 cm³'],
  31: ['Gallium crystals.jpg|Cristaux de gallium', 'Solid gallium (Ga).jpg', 'Liquid gallium.png|Gallium liquide'],
  32: ['Polycrystalline-germanium.jpg|Cristaux de germanium', 'Ultrapure chunk of polycrystalline germanium, 12 grams.jpg|Germanium très pur', 'Cube of Germanium (5828204117).jpg|Cube de germanium'],
  33: ['Arsen 1a.jpg', 'Arsenic (33 As).jpg'],
  34: ['SeBlackRed.jpg|Sélénium noir, gris et rouge', 'Selenium (34 Se).jpg'],
  35: ['Bromine vial in acrylic cube.jpg|Brome liquide et sa vapeur orange', 'Bromine-ampoule.jpg|Brome dans une ampoule', 'Bromine (Element - 35) 2.jpg'],
  36: ['Krypton discharge tube.jpg|Tube de krypton allumé'],
  37: ['Rb5.JPG', 'Rubidium (37 Rb).jpg', 'Rubidium-vial.jpg'],
  38: ['Strontium destilled crystals.jpg|Cristaux de strontium'],
  39: ['Yttrium sublimed dendritic and 1cm3 cube.jpg|Cristaux d’yttrium et cube de 1 cm³', 'Yttrium sublimed dendritic.jpg|Cristaux d’yttrium'],
  40: ['Zirconium crystal bar and 1cm3 cube.jpg|Barreau de zirconium et cube de 1 cm³'],
  41: ['Niobium crystals and 1cm3 cube.jpg|Cristaux de niobium et cube de 1 cm³'],
  42: ['Molybdenum crystaline fragment and 1cm3 cube.jpg|Molybdène et cube de 1 cm³'],
  43: ['Technetium-sample-cropped.jpg', 'Technetium-sample.jpg', 'First technetium-99m generator - 1958.jpg|Le premier générateur de technétium, 1958'],
  44: ['Ruthenium a half bar.jpg|Moitié d’un lingot de ruthénium'],
  45: ['Rhodium powder pressed melted.jpg|Rhodium en poudre, pressé et fondu', 'Rhodium 78g sample.jpg'],
  46: ['Palladium crystals.jpg|Cristaux de palladium', 'Palladium (46 Pd).jpg', 'Palladium.jpg'],
  47: ['Silver crystal.jpg|Cristal d’argent', 'Melting 950-silver..jpg|Argent en train de fondre'],
  48: ['Cadmium-crystal bar.jpg|Barreau de cristaux de cadmium', 'Cadmium (Element - 48) 1.jpg'],
  49: ['Indium.jpg', 'Indium (49 In).jpg'],
  50: ['Sn-Alpha-Beta.jpg|Les deux formes de l’étain'],
  51: ['Antimony-4.jpg'],
  52: ['Tellurium crystal.jpg|Cristal de tellure', 'Tellurium crystals.jpg|Cristaux de tellure', 'Tellurium2.jpg'],
  53: ['Iodine-evaporating.jpg|L’iode devient une vapeur violette', 'Iodine evaporating (cropped).jpg|L’iode devient une vapeur violette', 'Iodine vapour.jpg|Vapeur d’iode', 'Iodine Crystals.jpg|Cristaux d’iode'],
  54: ['Xenon discharge tube.jpg|Tube de xénon allumé', 'Ion Engine Test Firing - GPN-2000-000482.jpg|Essai d’un moteur ionique de la NASA'],
  55: ['CsCrystals.JPG|Cristaux de césium', 'Cesium.jpg', 'Caesium (55 Cs).jpg'],
  56: ['Barium unter Argon Schutzgas Atmosphäre.jpg|Baryum protégé par de l’argon'],
  57: ['Lanthanum-2.jpg', 'Lanthanum element.jpg'],
  58: ['Cerium2.jpg'],
  59: ['Praseodymium.jpg'],
  60: ['NeoCube.jpg|Billes aimantées au néodyme', 'Neodymium magnet balls 1140975.jpg|Billes aimantées au néodyme', 'Neodymium magnet lifting spheres.jpg|Un petit aimant au néodyme soulève des billes', 'Neodymium2.jpg'],
  61: ['Promethium-147 solution.jpg|Solution de prométhium', 'Promethium (Element - 61) 1.jpg'],
  62: ['Samarium-2.jpg'],
  63: ['Europium (III) Hydroxide under UV light.jpg|Un composé d’europium sous lumière ultraviolette', 'Eu-Block.jpg', 'Europium.jpg'],
  64: ['Gadolinium-4.jpg', 'Gadolinium.jpg'],
  65: ['Terbium-2.jpg', 'Terbium element.jpg'],
  66: ['Dy chips.jpg|Copeaux de dysprosium'],
  67: ['Holmium2.jpg', 'Holmium.jpg', 'Holmium piece.jpg'],
  68: ['Erbium-crop.jpg', 'Erbium (Element - 68).jpg'],
  69: ['Thulium sublimed dendritic and 1cm3 cube.jpg|Cristaux de thulium et cube de 1 cm³'],
  70: ['Ytterbium-3.jpg', 'Ytterbium (70 Yb).jpg', 'Ytterbium element.jpg'],
  71: ['Lutetium sublimed dendritic and 1cm3 cube.jpg|Cristaux de lutécium et cube de 1 cm³', 'Lu,71.jpg'],
  72: ['Hf-crystal bar.jpg|Barreau de cristaux d’hafnium', 'Hafnium crystal.jpg|Cristaux d’hafnium'],
  73: ['Tantalum single crystal and 1cm3 cube.jpg|Cristal de tantale et cube de 1 cm³'],
  74: ['Wolfram evaporated crystals and 1cm3 cube.jpg|Cristaux de tungstène et cube de 1 cm³'],
  75: ['Rhenium single crystal bar and 1cm3 cube.jpg|Barreau de rhénium et cube de 1 cm³'],
  76: ['Osmium crystals.jpg|Cristaux d’osmium', 'Osmium-crystals 2.jpg|Cristaux d’osmium'],
  77: ['Iridium-2.jpg'],
  78: ['Platinum crystals.jpg|Cristaux de platine', 'Platinum (Russia) 2 (16715067064).jpg|Pépite de platine de Russie'],
  79: ['Gold-crystals.jpg|Cristaux d’or', 'Gold nugget (Australia) 1 (16847082298).jpg|Pépite d’or d’Australie'],
  80: ['Pouring liquid mercury bionerd.jpg|Mercure liquide que l’on verse'],
  81: ['Thallium pieces in ampoule.jpg|Morceaux de thallium dans une ampoule'],
  82: ['Lead electrolytic and 1cm3 cube.jpg|Cristaux de plomb et cube de 1 cm³'],
  83: ['Bi-crystal.jpg|Cristal de bismuth', 'Wismut Kristall und 1cm3 Wuerfel.jpg|Cristal de bismuth et cube de 1 cm³', 'Bismuth crystal artificial.jpg|Cristal de bismuth', 'Bismuth In Hand.jpg|Cristal de bismuth dans la main'],
  84: ['Marie Curie in her laboratory.jpg|Marie Curie, qui a découvert le polonium', 'Marie Curie-Laboratory.jpg|Marie Curie, qui a découvert le polonium'],
  85: ['Glow from a sample of astatine (cropped).jpg|Lueur d’un échantillon d’astate', 'First Image of Astatine - English Label (cropped more).jpg|La première image de l’astate'],
  86: ['Radon water apparatus P1120815.JPG|Ancien appareil à eau au radon', 'Radon source bottle.jpg|Ancienne bouteille à radon'],
  87: ['Francium-87.jpg', 'Marguerite Perey - portrait.jpg|Marguerite Perey, qui a découvert le francium'],
  88: ['Radium Dial.jpg|Cadran peint au radium', 'Radium Dial UV.jpg|Cadran peint au radium, sous lumière ultraviolette', 'Undark luminous paint.jpg|Ancienne peinture lumineuse au radium', 'Radium226.jpg'],
  89: ['17 mCi Ac-225(NO3)3 at ORNL by Dr Andrew R Burgoyne.jpg|Un composé d’actinium', 'Actinium sample (31481701837).png'],
  90: ['Thorium-1.jpg', 'Small (3 cm) ampule of Thorium.jpg|Petite ampoule de thorium', 'Thorium (90 Th).jpg', 'Thorium sample 0.1g.jpg'],
  91: ['Protactinium-233.jpg'],
  92: ['U glass with black light.jpg|Verre à l’uranium sous lumière noire', 'Uranium glass in UV.JPG|Verre à l’uranium sous lumière noire', 'Uranium glass beads, UV light.jpg|Perles de verre à l’uranium sous lumière noire', 'HEUraniumC.jpg|Uranium métallique'],
  93: ['Np sphere.jpg|Sphère de neptunium', 'Neptunium2.jpg', 'Neptune Full.jpg|La planète Neptune, qui lui a donné son nom'],
  94: ['Plutonium pellet.jpg|Pastille de plutonium', 'Radioisotope thermoelectric generator plutonium pellet.jpg|Pastille de plutonium', 'Plutonium ring.jpg|Anneau de plutonium'],
  95: ['Americium button hd.jpg|Américium d’un détecteur de fumée', 'Americium microscope.jpg|Américium vu au microscope'],
  96: ['Curium self-glow radiation.jpg|Le curium brille tout seul', 'Curium.jpg'],
  97: ['Berkelium.jpg', 'Berkelium metal.jpg'],
  98: ['Californium.jpg'],
  99: ['Einsteinium.jpg', 'Einsteinium production (50922874107).jpg|Production d’einsteinium', 'Albert Einstein Head.jpg|Albert Einstein, qui lui a donné son nom'],
  100: ['Enrico Fermi 1943-49.jpg|Enrico Fermi, qui lui a donné son nom', 'Enrico Fermi at the blackboard.jpg|Enrico Fermi, qui lui a donné son nom'],
  101: ['Dmitri Mendeleev 1890s.jpg|Dmitri Mendeleïev, l’inventeur du tableau', 'Dmitri Mendeleev portrait - 51375353343.jpg|Dmitri Mendeleïev, l’inventeur du tableau'],
  102: ['AlfredNobel adjusted.jpg|Alfred Nobel, qui lui a donné son nom', 'Alfred Nobel (1915).jpg|Alfred Nobel, qui lui a donné son nom'],
  103: ['60-Inch Cyclotron - August 1938 (14698783193).jpg|Un cyclotron de Berkeley, l’invention d’Ernest Lawrence', 'Ernest Orlando Lawrence.jpg|Ernest Lawrence, qui lui a donné son nom', 'Berkeley 60-inch cyclotron.jpg|Un cyclotron de Berkeley, l’invention d’Ernest Lawrence'],
  104: ['Sir Ernest Rutherford LCCN2014716719 - restoration1.jpg|Ernest Rutherford, qui lui a donné son nom'],
  105: ['Tenzor Dubna Mosaic.JPG|Mosaïque à Doubna, la ville qui lui a donné son nom', 'City Hall Dubna.JPG|La mairie de Doubna, la ville qui lui a donné son nom', 'Dubna, Lake Lebyazhye, lighthouse on the Moscow Canal (22914505421).jpg|Doubna, la ville qui lui a donné son nom'],
  106: ['Glenn Seaborg - 1964.jpg|Glenn Seaborg, qui lui a donné son nom', 'Seaborg in lab - restoration.jpg|Glenn Seaborg, qui lui a donné son nom', 'Chemist Glenn Seaborg (14678590682).jpg|Glenn Seaborg, qui lui a donné son nom'],
  107: ['Niels Bohr.jpg|Niels Bohr, qui lui a donné son nom', 'Niels Bohr Portrait.jpg|Niels Bohr, qui lui a donné son nom', 'Portrait of Niels Bohr in 1927.jpg|Niels Bohr, qui lui a donné son nom'],
  108: ['2008-Z6-Targetkammer GSI-Darmstadt.JPG|Au laboratoire GSI, en Hesse, la région qui lui a donné son nom', 'GSI, Darmstadt, Juli 2015 (20).JPG|Le laboratoire GSI, en Hesse, la région qui lui a donné son nom'],
  109: ['Lise Meitner (1878-1968), lecturing at Catholic University, Washington, D.C., 1946.jpg|Lise Meitner, qui lui a donné son nom', 'Lise Meitner12.jpg|Lise Meitner, qui lui a donné son nom', 'Lise Meitner (cropped).jpg|Lise Meitner, qui lui a donné son nom'],
  110: ['Darmstadt-Mathildenhoehe mit Hochzeitsturm 2005-05-08a.jpg|Darmstadt, la ville qui lui a donné son nom', 'Mathildenhöhe, Darmstadt.jpg|Darmstadt, la ville qui lui a donné son nom', 'GSI, Darmstadt, Juli 2015 (4).JPG|Le laboratoire GSI de Darmstadt, où il a été créé'],
  111: ['First medical X-ray by Wilhelm Röntgen of his wife Anna Bertha Ludwig\'s hand - 18951222.jpg|La première radiographie, faite par Wilhelm Röntgen', 'Roentgen2.jpg|Wilhelm Röntgen, qui lui a donné son nom', 'Wilhelm Conrad Röntgen (1888-1900), 88374 p.jpg|Wilhelm Röntgen, qui lui a donné son nom'],
  112: ['Nikolaus Kopernikus.jpg|Nicolas Copernic, qui lui a donné son nom', 'Copernicus - Heliocentric Solar System.JPG|Le Système solaire selon Copernic', 'Nikolaus Kopernikus MOT.jpg|Nicolas Copernic, qui lui a donné son nom'],
  113: ['RIKEN Cyclotron Accelerator.jpg|Un accélérateur du RIKEN, le laboratoire japonais qui l’a créé', 'Riken src.jpg|Un accélérateur du RIKEN, le laboratoire japonais qui l’a créé'],
  114: ['RUSMARKA-1660.jpg|Timbre de Gueorgui Fliorov, dont le laboratoire lui a donné son nom'],
  115: ['Saint Basil\'s Cathedral Moscow at winter night from the Red Square.jpg|Moscou, dont la région lui a donné son nom', 'Catedral de San Basilio, Moscú, Rusia, 2016-10-03, DD 05-06 HDR.jpg|Moscou, dont la région lui a donné son nom', 'Basiliuskathedrale.jpg|Moscou, dont la région lui a donné son nom'],
  116: ['Worker inside the target chamber of the National Ignition Facility.jpg|Au laboratoire de Livermore, qui lui a donné son nom', 'National Ignition Facility\'s target chamber.jpg|Au laboratoire de Livermore, qui lui a donné son nom'],
  117: ['High Flux Isotope Reactor Gamma Blue Glow.jpg|Réacteur d’Oak Ridge, dans le Tennessee, qui lui a donné son nom', 'HFIR Refueling July 2015 (19963344882).jpg|Réacteur d’Oak Ridge, dans le Tennessee, qui lui a donné son nom'],
  118: ['Yuri Oganessian.jpg|Iouri Oganessian, qui lui a donné son nom', 'Yuri Oganesyan.png|Iouri Oganessian, qui lui a donné son nom'],
};

class _PhotoLibre {
  final String fichier, adresse, auteur, licence, quoi;
  const _PhotoLibre(this.fichier, this.adresse, this.auteur, this.licence, [this.quoi = '']);
  _PhotoLibre avec(String quoi) => _PhotoLibre(fichier, adresse, auteur, licence, quoi);

  /// Version légère pour la petite vignette.
  String get vignette => adresse.replaceFirst('/960px-', '/250px-');
}

String _nu(Object? s) => '${s ?? ''}'.replaceAll(RegExp('<[^>]*>'), ' ').replaceAll('&amp;', '&').replaceAll(RegExp(r'\s+'), ' ').trim();

/// Interroge Commons et rend les photos libres, rangées par nom de fichier demandé.
Future<Map<String, _PhotoLibre>> _lire(Map<String, String> demande) async {
  final u = Uri.https('commons.wikimedia.org', '/w/api.php', {
    'action': 'query', 'format': 'json', 'formatversion': '2', 'origin': '*', 'prop': 'imageinfo|categories', //
    'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': '960', 'iiextmetadatafilter': 'LicenseShortName|Artist',
    // des photos à double licence n'annoncent que la plus stricte : la catégorie dit si une licence libre existe aussi
    'clcategories': 'Category:FAL|Category:GFDL', 'cllimit': 'max', ...demande,
  });
  final q = ((jsonDecode(utf8.decode((await http.get(u)).bodyBytes)) as Map)['query'] as Map?) ?? const {};
  final sortie = <String, _PhotoLibre>{};
  for (final p in ((q['pages'] as List?) ?? const []).cast<Map>()) {
    final ii = ((p['imageinfo'] as List?) ?? const []).firstOrNull as Map?;
    if (ii == null || !const ['image/jpeg', 'image/png'].contains(ii['mime']) || ((ii['width'] as num?) ?? 0) < 300) continue;
    final meta = (ii['extmetadata'] as Map?) ?? const {};
    var licence = _nu((meta['LicenseShortName'] as Map?)?['value']);
    final l = licence.toLowerCase();
    final libre = (l.startsWith('cc') || l.contains('public domain') || l.contains('gfdl') || l.contains('fal')) && !l.contains('nc') && !l.contains('nd');
    if (!libre) {
      final categories = {for (final c in ((p['categories'] as List?) ?? const []).cast<Map>()) '${c['title']}'};
      if (categories.contains('Category:FAL')) {
        licence = 'Licence Art Libre';
      } else if (categories.contains('Category:GFDL')) {
        licence = 'GFDL';
      } else {
        continue;
      }
    }
    final auteur = _nu((meta['Artist'] as Map?)?['value']), titre = '${p['title']}'.replaceFirst('File:', '');
    sortie[titre] = _PhotoLibre(titre, '${ii['thumburl'] ?? ii['url']}', auteur.length > 60 ? '${auteur.substring(0, 58)}…' : auteur, licence);
  }
  // fichiers renommés depuis : on les retrouve aussi sous leur ancien nom
  for (final r in ((q['redirects'] as List?) ?? const []).cast<Map>()) {
    final p = sortie['${r['to']}'.replaceFirst('File:', '')];
    if (p != null) sortie['${r['from']}'.replaceFirst('File:', '')] = p;
  }
  return sortie;
}

class DemoElements extends StatefulWidget {
  const DemoElements({super.key});

  @override
  State<DemoElements> createState() => _DemoElementsState();
}

class _DemoElementsState extends State<DemoElements> {
  static const _cle = 'demo_elements_avis';

  Map<int, List<_PhotoLibre>>? _parElement;
  bool _panne = false;

  /// Photo affichée (sinon la première) et avis (true = bien, false = moins bien), par numéro atomique.
  final Map<int, String> _choisie = {};
  final Map<int, bool> _avis = {};
  final Set<int> _cherche = {};

  @override
  void initState() {
    super.initState();
    _charger();
  }

  Future<void> _charger() async {
    try {
      final gardes = jsonDecode((await SharedPreferences.getInstance()).getString(_cle) ?? '{}') as Map;
      for (final MapEntry(:key, :value) in ((gardes['avis'] as Map?) ?? const {}).entries) {
        _avis[int.parse('$key')] = value == true;
      }
      for (final MapEntry(:key, :value) in ((gardes['photos'] as Map?) ?? const {}).entries) {
        _choisie[int.parse('$key')] = '$value';
      }
    } catch (_) {}
    try {
      final candidates = {
        for (final e in elements)
          e.z: [
            for (final s in _photos[e.z]!) (s.split('|').first, s.contains('|') ? s.split('|').last : ''),
            if (e.z < 100) ...[('${e.nomEn} (${e.z} ${e.symbole}).jpg', ''), ('${e.nomEn} (Element - ${e.z}).jpg', ''), ('${e.nomEn} (Element - ${e.z}) 1.jpg', '')],
          ]
      };
      final noms = {for (final l in candidates.values) for (final (f, _) in l) f}.toList(), lues = <String, _PhotoLibre>{};
      await Future.wait([
        for (var i = 0; i < noms.length; i += 40) _lire({'redirects': '1', 'titles': noms.skip(i).take(40).map((f) => 'File:$f').join('|')}).then(lues.addAll),
      ]);
      final sortie = <int, List<_PhotoLibre>>{};
      candidates.forEach((z, l) {
        final vues = <String>{};
        sortie[z] = [
          for (final (f, quoi) in l)
            if (lues[f] case final p? when vues.add(p.fichier)) p.avec(quoi)
        ].take(4).toList();
      });
      if (mounted) setState(() => _parElement = sortie);
      await Future.wait([
        for (final e in elements)
          if (sortie[e.z]!.isEmpty || (_choisie[e.z] != null && !sortie[e.z]!.any((p) => p.fichier == _choisie[e.z]))) _chercher(e)
      ]);
    } catch (_) {
      if (mounted && _parElement == null) setState(() => _panne = true);
    }
  }

  /// Cherche d'autres photos libres de l'élément directement sur Commons.
  Future<void> _chercher(ElementChimique e) async {
    if (!mounted || !_cherche.add(e.z)) return;
    setState(() {});
    try {
      final trouvees = await _lire({'generator': 'search', 'gsrnamespace': '6', 'gsrlimit': '20', 'gsrsearch': 'intitle:"${e.nomEn}" filetype:bitmap'});
      final liste = _parElement![e.z]!, vues = {for (final p in liste) p.fichier};
      liste.addAll(trouvees.values.where((p) => vues.add(p.fichier)).take(8));
    } catch (_) {
      _cherche.remove(e.z); // on pourra réessayer
    }
    if (mounted) setState(() {});
  }

  Future<void> _garder() async => (await SharedPreferences.getInstance()).setString(
      _cle, jsonEncode({'avis': {for (final a in _avis.entries) '${a.key}': a.value}, 'photos': {for (final c in _choisie.entries) '${c.key}': c.value}}));

  int _rang(int z) {
    final i = _parElement![z]!.indexWhere((p) => p.fichier == _choisie[z]);
    return i < 0 ? 0 : i;
  }

  static String _lettre(int i) => String.fromCharCode(65 + i);

  String _texteAvis() {
    String ligne(bool bien) => [
          for (final e in elements)
            if (_avis[e.z] == bien) '${e.z} ${e.nomFr}${_rang(e.z) > 0 ? ' photo ${_lettre(_rang(e.z))}' : ''}'
        ].join(', ');
    final details = [
      for (final e in elements)
        if (_rang(e.z) > 0) '${e.z} ${_lettre(_rang(e.z))} : ${_parElement![e.z]![_rang(e.z)].fichier}'
    ];
    final reste = [for (final e in elements) if (_avis[e.z] == null) '${e.z}'];
    return [
      'Mon avis sur les photos des éléments',
      'Bien : ${ligne(true)}',
      'Moins bien : ${ligne(false)}',
      if (reste.isNotEmpty) 'Pas encore jugés : ${reste.join(', ')}',
      if (details.isNotEmpty) 'Photos changées :\n${details.join('\n')}',
    ].join('\n');
  }

  Future<void> _copier() async {
    final texte = _texteAvis();
    var copie = true;
    try {
      await Clipboard.setData(ClipboardData(text: texte));
    } catch (_) {
      copie = false;
    }
    if (!mounted) return;
    await showDialog<void>(
      context: context,
      builder: (c) => AlertDialog(
        title: Text(copie ? 'Avis copié. Colle-le dans le chat avec Claude.' : 'Sélectionne ce texte et copie-le dans le chat avec Claude.'),
        content: SingleChildScrollView(child: SelectableText(texte)),
        actions: [TextButton(onPressed: () => Navigator.pop(c), child: const Text('Fermer'))],
      ),
    );
  }

  Widget _case(ElementChimique e) {
    final p = palette(context), liste = _parElement![e.z]!;
    final rang = _rang(e.z), photo = liste.isEmpty ? null : liste[rang], avis = _avis[e.z];
    final carte = CarteCollection({
      'q': 'demo${e.z}${photo?.fichier}', 'fr': e.nomFr, 'en': e.nomEn, 'sym': e.symbole, 'z': e.z, 'n': e.z, //
      if (photo != null) ...{'img': photo.adresse, 'cr': '${photo.auteur}, ${photo.licence}'},
    }, albumElements, rareteMega);

    Widget bouton(bool bien, IconData icone, String mot, Color couleur) => FilledButton.icon(
          style: FilledButton.styleFrom(
            backgroundColor: avis == bien ? couleur : p.pastille,
            foregroundColor: avis == bien ? Colors.white : p.texte,
            padding: const EdgeInsets.symmetric(horizontal: 14),
          ),
          onPressed: () {
            setState(() => avis == bien ? _avis.remove(e.z) : _avis[e.z] = bien);
            _garder();
          },
          icon: Icon(icone, size: 18),
          label: Text(mot),
        );

    return Column(children: [
      const SizedBox(height: 22),
      GrandeCarte(carte: carte, largeur: 270),
      const SizedBox(height: 22),
      Text('${e.z} · ${e.nomFr}', style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: p.texte)),
      SizedBox(
        height: 54,
        width: 290,
        child: Text(
          photo == null ? (_cherche.contains(e.z) ? 'Pas de photo libre trouvée.' : 'Recherche d’une photo…') : [if (photo.quoi.isNotEmpty) photo.quoi, '${photo.auteur} · ${photo.licence}'].join('\n'),
          textAlign: TextAlign.center,
          maxLines: 3,
          overflow: TextOverflow.ellipsis,
          style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3),
        ),
      ),
      const SizedBox(height: 6),
      SizedBox(
        height: 50,
        width: 290,
        child: ScrollConfiguration(
          behavior: ScrollConfiguration.of(context).copyWith(dragDevices: PointerDeviceKind.values.toSet()), // glisser aussi à la souris
          child: ListView(scrollDirection: Axis.horizontal, children: [
          for (final (i, a) in liste.indexed)
            Padding(
              padding: const EdgeInsets.only(right: 7),
              child: Semantics(
                button: true,
                label: 'Photo ${_lettre(i)}',
                child: GestureDetector(
                  onTap: () {
                    setState(() => _choisie[e.z] = a.fichier);
                    _garder();
                  },
                  child: Container(
                    width: 50,
                    clipBehavior: Clip.antiAlias,
                    decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(10)),
                    foregroundDecoration: BoxDecoration(borderRadius: BorderRadius.circular(10), border: Border.all(color: i == rang ? p.texte : p.bordure, width: i == rang ? 2.5 : 1)),
                    child: Stack(fit: StackFit.expand, children: [
                      Image.network(a.vignette, fit: BoxFit.cover, errorBuilder: (x, y, z) => const SizedBox()),
                      Positioned(
                        left: 3,
                        bottom: 2,
                        child: Text(_lettre(i), style: police(policeTitres, taille: 13, graisse: FontWeight.w800, couleur: Colors.white).copyWith(shadows: const [Shadow(blurRadius: 4), Shadow(blurRadius: 2)])),
                      ),
                    ]),
                  ),
                ),
              ),
            ),
          if (!_cherche.contains(e.z))
            IconButton.filledTonal(
              tooltip: 'Chercher d’autres photos',
              style: IconButton.styleFrom(fixedSize: const Size(50, 50), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10))),
              onPressed: () => _chercher(e),
              icon: const Icon(Icons.search_rounded),
            ),
        ])),
      ),
      const SizedBox(height: 10),
      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
        bouton(true, Icons.thumb_up_rounded, 'Bien', const Color(0xFF12895F)),
        const SizedBox(width: 10),
        bouton(false, Icons.thumb_down_rounded, 'Moins bien', const Color(0xFFD03B3B)),
      ]),
    ]);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final bien = _avis.values.where((a) => a).length, moins = _avis.length - bien;
    Text discret(String t, [double taille = 14]) => Text(t, textAlign: TextAlign.center, style: police(policeTexte, taille: taille, couleur: p.texteDiscret, hauteur: 1.35));
    return Scaffold(
      backgroundColor: p.fond,
      bottomNavigationBar: _parElement == null
          ? null
          : Material(
              color: p.carte,
              elevation: 8,
              child: SafeArea(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  child: Wrap(alignment: WrapAlignment.center, crossAxisAlignment: WrapCrossAlignment.center, spacing: 18, runSpacing: 6, children: [
                    discret('$bien bien · $moins moins bien · ${elements.length - _avis.length} à juger'),
                    FilledButton.icon(onPressed: _avis.isEmpty ? null : _copier, icon: const Icon(Icons.copy_rounded, size: 18), label: const Text('Copier mon avis')),
                  ]),
                ),
              ),
            ),
      body: SafeArea(
        child: LayoutBuilder(builder: (context, c) {
          final colonnes = (c.maxWidth / 340).floor().clamp(1, 5);
          return CustomScrollView(slivers: [
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 22, 16, 6),
                child: Column(children: [
                  Text('Une vraie photo pour chaque élément', textAlign: TextAlign.center, style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 6),
                  discret('Touche « Bien » ou « Moins bien » sous chaque carte. Les petites images sont d’autres photos possibles : touche-les pour essayer, ou la loupe pour en chercher d’autres. À la fin, « Copier mon avis », puis colle-le dans le chat.'),
                  if (_parElement == null)
                    Padding(
                      padding: const EdgeInsets.all(60),
                      child: _panne ? discret('Les photos n’ont pas pu être lues. Recharge la page.') : const CircularProgressIndicator(),
                    ),
                ]),
              ),
            ),
            if (_parElement != null)
              SliverGrid.builder(
                gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: colonnes, mainAxisExtent: 655),
                itemCount: elements.length,
                itemBuilder: (context, i) => _case(elements[i]),
              ),
            const SliverToBoxAdapter(child: SizedBox(height: 40)),
          ]);
        }),
      ),
    );
  }
}
