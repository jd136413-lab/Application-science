// Les 118 éléments du tableau périodique des découvertes (maquette 129, 19/12/2026).
// Données fixes : numéro atomique, symbole, nom (français, anglais), à quoi il sert (une phrase courte).
// Les autres langues : elements_traduits.dart (fabriqué par app/traductions/generer.py). La place dans le tableau (ligne, colonne) est calculée.

import 'package:flutter/material.dart';

import '../etat.dart';
import 'elements_traduits.dart';

/// Famille chimique (couleur de la case).
enum Categorie {
  alcalin,
  alcalinoTerreux,
  transition,
  pauvre,
  metalloide,
  nonMetal,
  halogene,
  gazNoble,
  lanthanide,
  actinide,
  superlourd,
}

/// Nom affiché de chaque famille chimique (traduit avec tr()).
const Map<Categorie, String> nomsCategories = {
  Categorie.alcalin: 'Métaux alcalins',
  Categorie.alcalinoTerreux: 'Alcalino-terreux',
  Categorie.transition: 'Métaux de transition',
  Categorie.pauvre: 'Métaux pauvres',
  Categorie.metalloide: 'Métalloïdes',
  Categorie.nonMetal: 'Non-métaux',
  Categorie.halogene: 'Halogènes',
  Categorie.gazNoble: 'Gaz nobles',
  Categorie.lanthanide: 'Lanthanides',
  Categorie.actinide: 'Actinides',
  Categorie.superlourd: 'Superlourds',
};

/// Couleur de chaque famille chimique (accordées aux couleurs des domaines de l'appli).
const Map<Categorie, Color> couleursCategories = {
  Categorie.alcalin: Color(0xFFF0466B),
  Categorie.alcalinoTerreux: Color(0xFFFF7A1A),
  Categorie.transition: Color(0xFF1E8FE0),
  Categorie.pauvre: Color(0xFF12A37F),
  Categorie.metalloide: Color(0xFFB5653A),
  Categorie.nonMetal: Color(0xFFE5B21F),
  Categorie.halogene: Color(0xFFC24CF0),
  Categorie.gazNoble: Color(0xFF5B4CF0),
  Categorie.lanthanide: Color(0xFFE0569B),
  Categorie.actinide: Color(0xFF9B3D8F),
  Categorie.superlourd: Color(0xFF5E6B8A),
};

/// Familles dont le texte doit être foncé sur la case pleine (couleurs claires).
const Set<Categorie> categoriesClaires = {Categorie.alcalinoTerreux, Categorie.nonMetal};

class ElementChimique {
  final int z;
  final String symbole, nomFr, nomEn, usageFr, usageEn;
  const ElementChimique(this.z, this.symbole, this.nomFr, this.nomEn, this.usageFr, this.usageEn);

  String get nom => etat.langue == 'fr' ? nomFr : nomsElements[etat.langue]?[z - 1] ?? nomEn;
  String get usage => etat.langue == 'fr' ? usageFr : usagesElements[etat.langue]?[z - 1] ?? usageEn;

  /// Nom écrit au milieu d'une phrase : sans majuscule, sauf en allemand.
  String get nomDansPhrase => etat.langue == 'de'
      ? nom
      : etat.langue == 'tr'
          ? nom.replaceAll('İ', 'i').toLowerCase()
          : nom.toLowerCase();

  Categorie get categorie => categorieDe(z);
  Color get couleur => couleursCategories[categorie]!;

  /// Place dans le tableau : (ligne 0 à 8, colonne 0 à 17). Lignes 7 et 8 : lanthanides et actinides.
  (int, int) get place => placeDe(z);
}

Categorie categorieDe(int z) {
  const alcalins = {3, 11, 19, 37, 55, 87};
  const alcalinoTerreux = {4, 12, 20, 38, 56, 88};
  const gazNobles = {2, 10, 18, 36, 54, 86};
  const halogenes = {9, 17, 35, 53, 85};
  const nonMetaux = {1, 6, 7, 8, 15, 16, 34};
  const metalloides = {5, 14, 32, 33, 51, 52};
  const pauvres = {13, 31, 49, 50, 81, 82, 83, 84};
  if (z >= 104) return Categorie.superlourd;
  if (z >= 57 && z <= 71) return Categorie.lanthanide;
  if (z >= 89 && z <= 103) return Categorie.actinide;
  if (alcalins.contains(z)) return Categorie.alcalin;
  if (alcalinoTerreux.contains(z)) return Categorie.alcalinoTerreux;
  if (gazNobles.contains(z)) return Categorie.gazNoble;
  if (halogenes.contains(z)) return Categorie.halogene;
  if (nonMetaux.contains(z)) return Categorie.nonMetal;
  if (metalloides.contains(z)) return Categorie.metalloide;
  if (pauvres.contains(z)) return Categorie.pauvre;
  return Categorie.transition;
}

/// Place d'un élément dans la disposition classique à 18 colonnes.
(int, int) placeDe(int z) {
  if (z == 1) return (0, 0);
  if (z == 2) return (0, 17);
  if (z <= 18) {
    final ligne = z <= 10 ? 1 : 2;
    final i = z - (ligne == 1 ? 3 : 11); // 0 à 7
    return (ligne, i < 2 ? i : i + 10);
  }
  if (z <= 54) {
    final ligne = z <= 36 ? 3 : 4;
    return (ligne, z - (ligne == 3 ? 19 : 37));
  }
  final debut = z <= 86 ? 55 : 87;
  final ligne = z <= 86 ? 5 : 6;
  final i = z - debut;
  if (i < 2) return (ligne, i);
  if (i <= 16) return (ligne + 2, i + 1); // lanthanides / actinides : colonnes 3 à 17
  return (ligne, i - 14);
}

const List<ElementChimique> elements = [
  ElementChimique(1, 'H', 'Hydrogène', 'Hydrogen', 'Le carburant des étoiles', 'Fuel of the stars'),
  ElementChimique(2, 'He', 'Hélium', 'Helium', 'Ballons et appareils d’IRM', 'Balloons and MRI scanners'),
  ElementChimique(3, 'Li', 'Lithium', 'Lithium', 'Batteries des téléphones', 'Phone batteries'),
  ElementChimique(4, 'Be', 'Béryllium', 'Beryllium', 'Miroirs du télescope James-Webb', 'James Webb telescope mirrors'),
  ElementChimique(5, 'B', 'Bore', 'Boron', 'Verre qui résiste à la chaleur', 'Heat-resistant glass'),
  ElementChimique(6, 'C', 'Carbone', 'Carbon', 'La base du vivant', 'The basis of life'),
  ElementChimique(7, 'N', 'Azote', 'Nitrogen', '78 % de l’air', '78% of the air'),
  ElementChimique(8, 'O', 'Oxygène', 'Oxygen', 'L’air que l’on respire', 'The air we breathe'),
  ElementChimique(9, 'F', 'Fluor', 'Fluorine', 'Protège les dents (dentifrice)', 'Protects teeth (toothpaste)'),
  ElementChimique(10, 'Ne', 'Néon', 'Neon', 'Enseignes lumineuses', 'Glowing signs'),
  ElementChimique(11, 'Na', 'Sodium', 'Sodium', 'Le sel de cuisine', 'Table salt'),
  ElementChimique(12, 'Mg', 'Magnésium', 'Magnesium', 'Alliages très légers', 'Very light alloys'),
  ElementChimique(13, 'Al', 'Aluminium', 'Aluminium', 'Canettes et avions', 'Cans and aircraft'),
  ElementChimique(14, 'Si', 'Silicium', 'Silicon', 'Puces électroniques', 'Computer chips'),
  ElementChimique(15, 'P', 'Phosphore', 'Phosphorus', 'Engrais et ADN', 'Fertilisers and DNA'),
  ElementChimique(16, 'S', 'Soufre', 'Sulfur', 'Volcans et allumettes', 'Volcanoes and matches'),
  ElementChimique(17, 'Cl', 'Chlore', 'Chlorine', 'Eau des piscines', 'Swimming pool water'),
  ElementChimique(18, 'Ar', 'Argon', 'Argon', 'Ampoules et soudure', 'Light bulbs and welding'),
  ElementChimique(19, 'K', 'Potassium', 'Potassium', 'Bananes et engrais', 'Bananas and fertilisers'),
  ElementChimique(20, 'Ca', 'Calcium', 'Calcium', 'Os et coquillages', 'Bones and shells'),
  ElementChimique(21, 'Sc', 'Scandium', 'Scandium', 'Vélos de course légers', 'Light racing bikes'),
  ElementChimique(22, 'Ti', 'Titane', 'Titanium', 'Prothèses et avions', 'Implants and aircraft'),
  ElementChimique(23, 'V', 'Vanadium', 'Vanadium', 'Aciers pour outils', 'Tool steels'),
  ElementChimique(24, 'Cr', 'Chrome', 'Chromium', 'Acier inoxydable', 'Stainless steel'),
  ElementChimique(25, 'Mn', 'Manganèse', 'Manganese', 'Piles et acier', 'Batteries and steel'),
  ElementChimique(26, 'Fe', 'Fer', 'Iron', 'Acier et globules rouges', 'Steel and red blood cells'),
  ElementChimique(27, 'Co', 'Cobalt', 'Cobalt', 'Batteries et bleu de cobalt', 'Batteries and cobalt blue'),
  ElementChimique(28, 'Ni', 'Nickel', 'Nickel', 'Pièces de monnaie', 'Coins'),
  ElementChimique(29, 'Cu', 'Cuivre', 'Copper', 'Fils électriques', 'Electric wires'),
  ElementChimique(30, 'Zn', 'Zinc', 'Zinc', 'Protège l’acier de la rouille', 'Protects steel from rust'),
  ElementChimique(31, 'Ga', 'Gallium', 'Gallium', 'LED ; fond dans la main', 'LEDs; melts in your hand'),
  ElementChimique(32, 'Ge', 'Germanium', 'Germanium', 'Fibres optiques', 'Optical fibres'),
  ElementChimique(33, 'As', 'Arsenic', 'Arsenic', 'Un poison célèbre', 'A famous poison'),
  ElementChimique(34, 'Se', 'Sélénium', 'Selenium', 'Oligo-élément essentiel', 'Essential trace element'),
  ElementChimique(35, 'Br', 'Brome', 'Bromine', 'Liquide à température ambiante', 'Liquid at room temperature'),
  ElementChimique(36, 'Kr', 'Krypton', 'Krypton', 'Flashs photo', 'Photo flashes'),
  ElementChimique(37, 'Rb', 'Rubidium', 'Rubidium', 'Horloges atomiques', 'Atomic clocks'),
  ElementChimique(38, 'Sr', 'Strontium', 'Strontium', 'Le rouge des feux d’artifice', 'Red in fireworks'),
  ElementChimique(39, 'Y', 'Yttrium', 'Yttrium', 'LED blanches et lasers', 'White LEDs and lasers'),
  ElementChimique(40, 'Zr', 'Zirconium', 'Zirconium', 'Gaines du combustible nucléaire', 'Nuclear fuel cladding'),
  ElementChimique(41, 'Nb', 'Niobium', 'Niobium', 'Aimants supraconducteurs', 'Superconducting magnets'),
  ElementChimique(42, 'Mo', 'Molybdène', 'Molybdenum', 'Aciers très durs', 'Very hard steels'),
  ElementChimique(43, 'Tc', 'Technétium', 'Technetium', 'Imagerie médicale', 'Medical imaging'),
  ElementChimique(44, 'Ru', 'Ruthénium', 'Ruthenium', 'Contacts électriques', 'Electrical contacts'),
  ElementChimique(45, 'Rh', 'Rhodium', 'Rhodium', 'Pots catalytiques', 'Catalytic converters'),
  ElementChimique(46, 'Pd', 'Palladium', 'Palladium', 'Bijoux et catalyseurs', 'Jewellery and catalysts'),
  ElementChimique(47, 'Ag', 'Argent', 'Silver', 'Miroirs et bijoux', 'Mirrors and jewellery'),
  ElementChimique(48, 'Cd', 'Cadmium', 'Cadmium', 'Anciennes piles rechargeables', 'Old rechargeable batteries'),
  ElementChimique(49, 'In', 'Indium', 'Indium', 'Écrans tactiles', 'Touchscreens'),
  ElementChimique(50, 'Sn', 'Étain', 'Tin', 'Soudure électronique', 'Electronic solder'),
  ElementChimique(51, 'Sb', 'Antimoine', 'Antimony', 'Retardateurs de flamme', 'Flame retardants'),
  ElementChimique(52, 'Te', 'Tellure', 'Tellurium', 'Panneaux solaires', 'Solar panels'),
  ElementChimique(53, 'I', 'Iode', 'Iodine', 'Désinfectant', 'Disinfectant'),
  ElementChimique(54, 'Xe', 'Xénon', 'Xenon', 'Moteurs de satellites', 'Satellite thrusters'),
  ElementChimique(55, 'Cs', 'Césium', 'Caesium', 'Il définit la seconde', 'It defines the second'),
  ElementChimique(56, 'Ba', 'Baryum', 'Barium', 'Radios de l’estomac', 'Stomach X-rays'),
  ElementChimique(57, 'La', 'Lanthane', 'Lanthanum', 'Objectifs d’appareils photo', 'Camera lenses'),
  ElementChimique(58, 'Ce', 'Cérium', 'Cerium', 'Pierres à briquet', 'Lighter flints'),
  ElementChimique(59, 'Pr', 'Praséodyme', 'Praseodymium', 'Lunettes de soudeur', 'Welders’ goggles'),
  ElementChimique(60, 'Nd', 'Néodyme', 'Neodymium', 'Aimants très puissants', 'Very strong magnets'),
  ElementChimique(61, 'Pm', 'Prométhium', 'Promethium', 'Piles nucléaires', 'Nuclear batteries'),
  ElementChimique(62, 'Sm', 'Samarium', 'Samarium', 'Aimants qui résistent à la chaleur', 'Heat-resistant magnets'),
  ElementChimique(63, 'Eu', 'Europium', 'Europium', 'Encre anti-faux billets', 'Anti-forgery ink on banknotes'),
  ElementChimique(64, 'Gd', 'Gadolinium', 'Gadolinium', 'Produit de contraste pour l’IRM', 'MRI contrast agent'),
  ElementChimique(65, 'Tb', 'Terbium', 'Terbium', 'Lumière verte des écrans', 'Green light in screens'),
  ElementChimique(66, 'Dy', 'Dysprosium', 'Dysprosium', 'Moteurs de voitures électriques', 'Electric car motors'),
  ElementChimique(67, 'Ho', 'Holmium', 'Holmium', 'Lasers médicaux', 'Medical lasers'),
  ElementChimique(68, 'Er', 'Erbium', 'Erbium', 'Amplis des fibres optiques', 'Fibre-optic amplifiers'),
  ElementChimique(69, 'Tm', 'Thulium', 'Thulium', 'Radiographie portable', 'Portable X-ray devices'),
  ElementChimique(70, 'Yb', 'Ytterbium', 'Ytterbium', 'Horloges atomiques ultra-précises', 'Ultra-precise atomic clocks'),
  ElementChimique(71, 'Lu', 'Lutécium', 'Lutetium', 'Traitement de certains cancers', 'Treating some cancers'),
  ElementChimique(72, 'Hf', 'Hafnium', 'Hafnium', 'Barres de contrôle nucléaires', 'Nuclear control rods'),
  ElementChimique(73, 'Ta', 'Tantale', 'Tantalum', 'Condensateurs des téléphones', 'Phone capacitors'),
  ElementChimique(74, 'W', 'Tungstène', 'Tungsten', 'Filaments d’ampoules', 'Light bulb filaments'),
  ElementChimique(75, 'Re', 'Rhénium', 'Rhenium', 'Moteurs d’avions à réaction', 'Jet engines'),
  ElementChimique(76, 'Os', 'Osmium', 'Osmium', 'Le plus dense de tous', 'The densest of all'),
  ElementChimique(77, 'Ir', 'Iridium', 'Iridium', 'Trace de l’astéroïde des dinosaures', 'Trace of the dinosaur asteroid'),
  ElementChimique(78, 'Pt', 'Platine', 'Platinum', 'Bijoux et pots catalytiques', 'Jewellery and catalytic converters'),
  ElementChimique(79, 'Au', 'Or', 'Gold', 'Ne rouille jamais', 'Never rusts'),
  ElementChimique(80, 'Hg', 'Mercure', 'Mercury', 'Anciens thermomètres', 'Old thermometers'),
  ElementChimique(81, 'Tl', 'Thallium', 'Thallium', 'Un poison d’autrefois', 'A poison of old'),
  ElementChimique(82, 'Pb', 'Plomb', 'Lead', 'Protège des rayons X', 'Shields from X-rays'),
  ElementChimique(83, 'Bi', 'Bismuth', 'Bismuth', 'Cristaux aux reflets arc-en-ciel', 'Rainbow-coloured crystals'),
  ElementChimique(84, 'Po', 'Polonium', 'Polonium', 'Découvert par Marie Curie', 'Discovered by Marie Curie'),
  ElementChimique(85, 'At', 'Astate', 'Astatine', 'Le plus rare dans la nature', 'The rarest in nature'),
  ElementChimique(86, 'Rn', 'Radon', 'Radon', 'Gaz radioactif venu du sol', 'Radioactive gas from the ground'),
  ElementChimique(87, 'Fr', 'Francium', 'Francium', 'Découvert par Marguerite Perey', 'Discovered by Marguerite Perey'),
  ElementChimique(88, 'Ra', 'Radium', 'Radium', 'Isolé par Marie et Pierre Curie', 'Isolated by Marie and Pierre Curie'),
  ElementChimique(89, 'Ac', 'Actinium', 'Actinium', 'Brille en bleu dans le noir', 'Glows blue in the dark'),
  ElementChimique(90, 'Th', 'Thorium', 'Thorium', 'Un futur combustible nucléaire ?', 'A future nuclear fuel?'),
  ElementChimique(91, 'Pa', 'Protactinium', 'Protactinium', 'Date les sédiments marins', 'Dates ocean sediments'),
  ElementChimique(92, 'U', 'Uranium', 'Uranium', 'Combustible des centrales', 'Nuclear power fuel'),
  ElementChimique(93, 'Np', 'Neptunium', 'Neptunium', 'Nommé d’après Neptune', 'Named after Neptune'),
  ElementChimique(94, 'Pu', 'Plutonium', 'Plutonium', 'Alimente les sondes spatiales', 'Powers space probes'),
  ElementChimique(95, 'Am', 'Américium', 'Americium', 'Détecteurs de fumée', 'Smoke detectors'),
  ElementChimique(96, 'Cm', 'Curium', 'Curium', 'Hommage à Marie et Pierre Curie', 'Honours Marie and Pierre Curie'),
  ElementChimique(97, 'Bk', 'Berkélium', 'Berkelium', 'Nommé d’après Berkeley', 'Named after Berkeley'),
  ElementChimique(98, 'Cf', 'Californium', 'Californium', 'Démarre les réacteurs nucléaires', 'Starts nuclear reactors'),
  ElementChimique(99, 'Es', 'Einsteinium', 'Einsteinium', 'Trouvé après un essai de bombe H', 'Found after an H-bomb test'),
  ElementChimique(100, 'Fm', 'Fermium', 'Fermium', 'Hommage à Enrico Fermi', 'Honours Enrico Fermi'),
  ElementChimique(101, 'Md', 'Mendélévium', 'Mendelevium', 'Hommage à Mendeleïev', 'Honours Mendeleev'),
  ElementChimique(102, 'No', 'Nobélium', 'Nobelium', 'La case de notre logo', 'The square in our logo'),
  ElementChimique(103, 'Lr', 'Lawrencium', 'Lawrencium', 'Hommage à Ernest Lawrence', 'Honours Ernest Lawrence'),
  ElementChimique(104, 'Rf', 'Rutherfordium', 'Rutherfordium', 'Hommage à Ernest Rutherford', 'Honours Ernest Rutherford'),
  ElementChimique(105, 'Db', 'Dubnium', 'Dubnium', 'Nommé d’après Doubna', 'Named after Dubna'),
  ElementChimique(106, 'Sg', 'Seaborgium', 'Seaborgium', 'Hommage à Glenn Seaborg', 'Honours Glenn Seaborg'),
  ElementChimique(107, 'Bh', 'Bohrium', 'Bohrium', 'Hommage à Niels Bohr', 'Honours Niels Bohr'),
  ElementChimique(108, 'Hs', 'Hassium', 'Hassium', 'Nommé d’après la Hesse', 'Named after Hesse'),
  ElementChimique(109, 'Mt', 'Meitnérium', 'Meitnerium', 'Hommage à Lise Meitner', 'Honours Lise Meitner'),
  ElementChimique(110, 'Ds', 'Darmstadtium', 'Darmstadtium', 'Nommé d’après Darmstadt', 'Named after Darmstadt'),
  ElementChimique(111, 'Rg', 'Roentgenium', 'Roentgenium', 'Hommage à Röntgen (rayons X)', 'Honours Röntgen (X-rays)'),
  ElementChimique(112, 'Cn', 'Copernicium', 'Copernicium', 'Hommage à Copernic', 'Honours Copernicus'),
  ElementChimique(113, 'Nh', 'Nihonium', 'Nihonium', 'Premier élément trouvé au Japon', 'First element found in Japan'),
  ElementChimique(114, 'Fl', 'Flérovium', 'Flerovium', 'Nommé d’après le labo Flerov', 'Named after the Flerov lab'),
  ElementChimique(115, 'Mc', 'Moscovium', 'Moscovium', 'Nommé d’après Moscou', 'Named after Moscow'),
  ElementChimique(116, 'Lv', 'Livermorium', 'Livermorium', 'Nommé d’après Livermore', 'Named after Livermore'),
  ElementChimique(117, 'Ts', 'Tennesse', 'Tennessine', 'Nommé d’après le Tennessee', 'Named after Tennessee'),
  ElementChimique(118, 'Og', 'Oganesson', 'Oganesson', 'Le plus lourd connu', 'The heaviest known'),
];

/// Symbole → élément.
final Map<String, ElementChimique> parSymbole = {for (final e in elements) e.symbole: e};
