// Raretés et fiches éducatives des 118 éléments (tableau périodique « pochettes », 20/12/2026).
//
// Demande de Maxime : « plus de rareté [...] un côté plus éducation pour chaque élément ». La rareté du jeu
// est la VRAIE rareté sur Terre : abondance dans la croûte terrestre (grammes par tonne de roche, valeurs
// moyennes usuelles des tables de référence), radioactifs qui disparaissent, éléments faits en laboratoire.
//
//   Commun      ≥ 100 g par tonne (fer, oxygène, silicium…)          21 éléments
//   Peu commun  10 à 100 g par tonne (cuivre, plomb, lithium…)       16
//   Rare        1 à 10 g par tonne (étain, uranium, tungstène…)      22
//   Très rare   moins de 1 g par tonne (or, argent, platine…)        24
//   Fugace      radioactifs, présents à l'état de traces (radium…)   11
//   Artificiel  fabriqués seulement en laboratoire (Z 95 à 118)      24

import 'package:flutter/material.dart';

import '../etat.dart';
import '../langues.dart';
import '../nombres.dart';
import 'elements.dart';

enum Rarete { commun, peuCommun, rare, tresRare, fugace, artificiel }

/// Rareté de chaque élément, dans l'ordre des numéros atomiques (0 = commun … 5 = artificiel).
const String _raretes =
    '0312101003000000020010000011111223231010124333333233332011214222222232322233333331344444424244555555555555555555555555';

Rarete rareteDe(int z) => Rarete.values[int.parse(_raretes[z - 1])];

/// Nom de la rareté (français, traduit avec tr()).
String nomRarete(Rarete r) => switch (r) {
      Rarete.commun => 'Commun',
      Rarete.peuCommun => 'Peu commun',
      Rarete.rare => 'Rare',
      Rarete.tresRare => 'Très rare',
      Rarete.fugace => 'Fugace',
      Rarete.artificiel => 'Artificiel',
    };

const Map<Rarete, Color> couleursRaretes = {
  Rarete.commun: Color(0xFF8E8C99),
  Rarete.peuCommun: Color(0xFF12A37F),
  Rarete.rare: Color(0xFF1E8FE0),
  Rarete.tresRare: Color(0xFF8A4CF0),
  Rarete.fugace: Color(0xFFF0466B),
  Rarete.artificiel: Color(0xFFC98A00),
};

/// Exemples et explication courte de chaque rareté (« Comment ça marche ? »).
String exemplesRarete(Rarete r) => switch (r) {
      Rarete.commun => 'Fer, oxygène, silicium : plus de 100 g dans 1 tonne de roche',
      Rarete.peuCommun => 'Cuivre, plomb, lithium : 10 à 100 g par tonne',
      Rarete.rare => 'Étain, uranium, tungstène : 1 à 10 g par tonne',
      Rarete.tresRare => 'Or, argent, platine : moins de 1 g par tonne',
      Rarete.fugace => 'Radium, polonium : radioactifs, ils disparaissent',
      Rarete.artificiel => 'Faits en laboratoire, quelques atomes à la fois',
    };

/// « Pourquoi si rare ? » (ou si commun), écrit sur la carte de l'élément.
String pourquoiRarete(Rarete r) => switch (r) {
      Rarete.commun =>
        'C’est l’un des éléments les plus abondants de la croûte terrestre : on en trouve presque partout autour de nous.',
      Rarete.peuCommun =>
        'On en trouve un peu partout, mais en petites quantités : il faut des mines pour le récolter.',
      Rarete.rare => 'Il est dispersé dans les roches : on ne l’extrait que de quelques gisements dans le monde.',
      Rarete.tresRare =>
        'Moins d’un gramme par tonne de roche : il faut traiter des montagnes de minerai pour en obtenir un peu.',
      Rarete.fugace =>
        'Il est radioactif : ses atomes se transforment peu à peu en d’autres éléments. Il n’en reste que des traces.',
      Rarete.artificiel =>
        'Il n’existe pas dans la nature. Les scientifiques le fabriquent en laboratoire, souvent quelques atomes qui disparaissent en un instant.',
    };

/// Grammes par tonne de croûte terrestre (absent : fugace ou artificiel, presque rien ou rien).
const Map<String, double> grammesParTonne = {
  'H': 1400,
  'He': 0.008,
  'Li': 20,
  'Be': 2.8,
  'B': 10,
  'C': 200,
  'N': 19,
  'O': 461000,
  'F': 585,
  'Ne': 0.005,
  'Na': 23600,
  'Mg': 23300,
  'Al': 82300,
  'Si': 282000,
  'P': 1050,
  'S': 350,
  'Cl': 145,
  'Ar': 3.5,
  'K': 20900,
  'Ca': 41500,
  'Sc': 22,
  'Ti': 5650,
  'V': 120,
  'Cr': 102,
  'Mn': 950,
  'Fe': 56300,
  'Co': 25,
  'Ni': 84,
  'Cu': 60,
  'Zn': 70,
  'Ga': 19,
  'Ge': 1.5,
  'As': 1.8,
  'Se': 0.05,
  'Br': 2.4,
  'Kr': 0.0001,
  'Rb': 90,
  'Sr': 370,
  'Y': 33,
  'Zr': 165,
  'Nb': 20,
  'Mo': 1.2,
  'Tc': 0,
  'Ru': 0.001,
  'Rh': 0.001,
  'Pd': 0.015,
  'Ag': 0.075,
  'Cd': 0.15,
  'In': 0.25,
  'Sn': 2.3,
  'Sb': 0.2,
  'Te': 0.001,
  'I': 0.45,
  'Xe': 3e-05,
  'Cs': 3,
  'Ba': 425,
  'La': 39,
  'Ce': 66.5,
  'Pr': 9.2,
  'Nd': 41.5,
  'Pm': 0,
  'Sm': 7,
  'Eu': 2,
  'Gd': 6.2,
  'Tb': 1.2,
  'Dy': 5.2,
  'Ho': 1.3,
  'Er': 3.5,
  'Tm': 0.52,
  'Yb': 3.2,
  'Lu': 0.8,
  'Hf': 3,
  'Ta': 2,
  'W': 1.25,
  'Re': 0.0007,
  'Os': 0.0015,
  'Ir': 0.001,
  'Pt': 0.005,
  'Au': 0.004,
  'Hg': 0.085,
  'Tl': 0.85,
  'Pb': 14,
  'Bi': 0.0085
};

/// Année de découverte (0 : connu depuis l'Antiquité).
const List<int> anneesDecouverte = [
  1766,
  1868,
  1817,
  1798,
  1808,
  0,
  1772,
  1774,
  1886,
  1898,
  1807,
  1755,
  1825,
  1824,
  1669,
  0,
  1774,
  1894,
  1807,
  1808,
  1879,
  1791,
  1801,
  1797,
  1774,
  0,
  1735,
  1751,
  0,
  1746,
  1875,
  1886,
  1250,
  1817,
  1826,
  1898,
  1861,
  1790,
  1794,
  1789,
  1801,
  1778,
  1937,
  1844,
  1804,
  1803,
  0,
  1817,
  1863,
  0,
  0,
  1782,
  1811,
  1898,
  1860,
  1772,
  1839,
  1803,
  1885,
  1885,
  1945,
  1879,
  1901,
  1880,
  1843,
  1886,
  1878,
  1843,
  1879,
  1878,
  1907,
  1923,
  1802,
  1783,
  1925,
  1803,
  1803,
  1748,
  0,
  0,
  1861,
  0,
  1753,
  1898,
  1940,
  1899,
  1939,
  1898,
  1899,
  1829,
  1913,
  1789,
  1940,
  1940,
  1944,
  1944,
  1949,
  1950,
  1952,
  1952,
  1955,
  1958,
  1961,
  1964,
  1967,
  1974,
  1981,
  1984,
  1982,
  1994,
  1994,
  1996,
  2004,
  1999,
  2003,
  2000,
  2010,
  2002
];

int anneeDecouverte(int z) => anneesDecouverte[z - 1];

/// « 1774 », ou « Antiquité ».
String texteAnneeDecouverte(int z) => anneeDecouverte(z) == 0 ? tr('Antiquité') : '${anneeDecouverte(z)}';

/// Quantité dans une tonne de roche, lisible : « 56 kg », « 60 g », « 1,5 g », « 4 mg », « 30 µg ».
/// Fugace : « Presque rien » ; artificiel : « Aucun ».
String texteQuantite(ElementChimique e) {
  final r = rareteDe(e.z);
  if (r == Rarete.artificiel) return tr('Aucun');
  final g = grammesParTonne[e.symbole];
  if (r == Rarete.fugace || g == null || g <= 0) return tr('Presque rien');
  String nb(double v) {
    final deux = v >= 10 ? v.roundToDouble() : double.parse(v.toStringAsPrecision(2));
    return nombreEcrit(deux, etat.langue, decimales: 6);
  }

  if (g >= 1000) return trv('{n} kg', {'n': nb(g / 1000)});
  if (g >= 1) return trv('{n} g', {'n': nb(g)});
  if (g >= 0.001) return trv('{n} mg', {'n': nb(g * 1000)});
  return trv('{n} µg', {'n': nb(g * 1e6)});
}
