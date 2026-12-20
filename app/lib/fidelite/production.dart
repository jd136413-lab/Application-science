// Production mondiale de chaque élément, par an (carte d'un élément du tableau, maquette 146 F, 20/12/2026).
//
// Demande de Maxime : remplacer « Dans 1 tonne de roche » par quelque chose de plus représentatif et pas enfantin.
// Il a choisi l'option F : ce que l'humanité produit en un an, et la taille du cube que ça ferait.
// Chiffres : ordres de grandeur arrondis (USGS Mineral Commodity Summaries, tableau « annual production of
// elements » de Compound Interest, AIE pour l'hydrogène). Ils sont affichés avec « ≈ ».
// Masse volumique en t/m³ : celle du solide, ou du liquide pour les gaz (le cube est alors « liquéfié »).

import 'dart:math';

import 'package:intl/intl.dart';

import '../etat.dart';
import '../langues.dart';
import 'elements.dart';
import 'raretes.dart';

/// Production d'un élément : tonnes par an, masse volumique, gaz (cube liquéfié), chiffre du minerai.
class Production {
  final double tonnes;
  final double densite;
  final bool gaz;
  final bool minerai;
  const Production(this.tonnes, this.densite, {this.gaz = false, this.minerai = false});
}

const Map<String, Production> productions = {
  'H': Production(97e6, 0.071, gaz: true),
  'He': Production(30000, 0.125, gaz: true),
  'Li': Production(240000, 0.534),
  'Be': Production(260, 1.85),
  'B': Production(3.5e6, 1.7, minerai: true),
  'C': Production(1.6e6, 2.2),
  'N': Production(140e6, 0.807, gaz: true),
  'O': Production(380e6, 1.141, gaz: true),
  'F': Production(17000, 1.505, gaz: true),
  'Na': Production(100000, 0.97),
  'Mg': Production(1e6, 1.74),
  'Al': Production(72e6, 2.70),
  'Si': Production(8.9e6, 2.33),
  'P': Production(910000, 1.82),
  'S': Production(80e6, 2.07),
  'Cl': Production(95e6, 1.56, gaz: true),
  'Ar': Production(700000, 1.40, gaz: true),
  'K': Production(35e6, 0.89),
  'Ca': Production(24000, 1.55),
  'Ti': Production(300000, 4.51),
  'V': Production(100000, 6.0),
  'Cr': Production(44e6, 4.5, minerai: true),
  'Mn': Production(20e6, 7.21),
  'Fe': Production(1.5e9, 7.87),
  'Co': Production(290000, 8.90),
  'Ni': Production(3.7e6, 8.91),
  'Cu': Production(23e6, 8.96),
  'Zn': Production(12e6, 7.14),
  'Ga': Production(760, 5.91),
  'Ge': Production(120, 5.32),
  'As': Production(35000, 5.73),
  'Se': Production(2800, 4.81),
  'Br': Production(390000, 3.10),
  'Sr': Production(260000, 3.96, minerai: true),
  'Y': Production(7000, 4.47),
  'Zr': Production(1.5e6, 4.6, minerai: true),
  'Nb': Production(100000, 8.57),
  'Mo': Production(260000, 10.28),
  'Ru': Production(35, 12.45),
  'Rh': Production(30, 12.41),
  'Pd': Production(190, 12.02),
  'Ag': Production(25000, 10.49),
  'Cd': Production(25000, 8.65),
  'In': Production(1000, 7.31),
  'Sn': Production(300000, 7.29),
  'Sb': Production(100000, 6.69),
  'Te': Production(500, 6.24),
  'I': Production(33000, 4.93),
  'Ba': Production(9.5e6, 4.5, minerai: true),
  'Ta': Production(2100, 16.69),
  'W': Production(81000, 19.25),
  'Re': Production(60, 21.02),
  'Os': Production(0.5, 22.59),
  'Ir': Production(7, 22.56),
  'Pt': Production(170, 21.45),
  'Au': Production(3300, 19.3),
  'Hg': Production(3000, 13.53),
  'Tl': Production(10, 11.85),
  'Pb': Production(4.3e6, 11.34),
  'Bi': Production(16000, 9.78),
  'Po': Production(0.0001, 9.2),
  'U': Production(60000, 19.05),
  'Pu': Production(70, 19.8),
  'Cf': Production(2.75e-7, 15.1),
};

/// Les 15 lanthanides (sauf le prométhium) : on les extrait ensemble, on donne le total des terres rares.
const double totalTerresRares = 390000;

String _nb(double v) {
  // deux chiffres significatifs : 3 300, 240 000, 1,5, 0,28
  final num arrondi = v >= 100 ? double.parse(v.toStringAsPrecision(2)).round() : double.parse(v.toStringAsPrecision(2));
  return NumberFormat.decimalPattern(etat.langue).format(arrondi);
}

/// Quantité lisible : « ≈ 3 300 t », « ≈ 23 millions de t », « ≈ 1,5 milliard de t », « ≈ 500 kg », « ≈ 0,28 g ».
String texteTonnes(double t) {
  if (t >= 2e9) return '≈ ${trv('{v} milliards de t', {'v': _nb(t / 1e9)})}';
  if (t >= 1e9) return '≈ ${trv('{v} milliard de t', {'v': _nb(t / 1e9)})}';
  if (t >= 1e6) return '≈ ${trv('{v} millions de t', {'v': _nb(t / 1e6)})}';
  if (t >= 1) return '≈ ${_nb(t)} t';
  if (t >= 0.001) return '≈ ${_nb(t * 1000)} kg';
  return '≈ ${_nb(t * 1e6)} g';
}

/// Côté du cube : « 5,6 m », « 77 m », « 2,6 mm ».
String texteCote(Production p) {
  final m = pow(p.tonnes / p.densite, 1 / 3).toDouble();
  final f = NumberFormat.decimalPattern(etat.langue);
  if (m >= 10) return '${f.format(m.round())} m';
  if (m >= 1) return '${f.format(double.parse(m.toStringAsFixed(1)))} m';
  if (m >= 0.01) return '${f.format(double.parse((m * 100).toStringAsPrecision(2)))} cm';
  return '${f.format(double.parse((m * 1000).toStringAsPrecision(2)))} mm';
}

/// Ce que la carte affiche : la valeur en gros, une phrase dessous, et si un cube peut être dessiné.
class TexteProduction {
  final String valeur;
  final String phrase;
  final bool cube;
  const TexteProduction(this.valeur, this.phrase, this.cube);
}

TexteProduction texteProduction(ElementChimique e) {
  final p = productions[e.symbole];
  if (p != null) {
    var phrase = p.gaz
        ? trv('Liquéfiée, une année de production tiendrait dans un cube de {c} de côté.', {'c': texteCote(p)})
        : trv('Une année de production tient dans un cube de {c} de côté.', {'c': texteCote(p)});
    if (p.minerai) phrase += ' ${tr('Chiffre du minerai extrait.')}';
    if (e.symbole == 'C') phrase += ' ${tr('Chiffre du graphite naturel (sans le charbon).')}';
    return TexteProduction(texteTonnes(p.tonnes), phrase, true);
  }
  final r = rareteDe(e.z);
  if (e.categorie == Categorie.lanthanide && e.symbole != 'Pm') {
    return TexteProduction(texteTonnes(totalTerresRares),
        tr('C’est le total des terres rares : on les extrait ensemble, dans les mêmes minerais.'), false);
  }
  if (e.z >= 99) return TexteProduction(tr('Quelques atomes'), tr('Fabriqué en laboratoire, quelques atomes à la fois.'), false);
  if (r == Rarete.artificiel || (r == Rarete.fugace && e.z >= 93) || e.symbole == 'Tc' || e.symbole == 'Pm') {
    return TexteProduction(tr('Très peu'), tr('Fabriqué seulement dans les réacteurs nucléaires ou les laboratoires.'), false);
  }
  if (r == Rarete.fugace) return TexteProduction(tr('Presque rien'), tr('Il se désintègre trop vite pour qu’on en produise.'), false);
  return TexteProduction(tr('Très peu'), tr('On n’en récupère que de petites quantités, en même temps que d’autres produits.'), false);
}

/// Ligne « Pour comparer » : le fer (ou l'or sur la carte du fer).
String texteComparaison(ElementChimique e) => e.symbole == 'Fe'
    ? trv('Pour comparer, l’or : {v} par an', {'v': texteTonnes(productions['Au']!.tonnes)})
    : trv('Pour comparer, le fer : {v} par an', {'v': texteTonnes(productions['Fe']!.tonnes)});
