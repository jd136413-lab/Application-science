// Infos affichées sur la fiche d'une carte (choix de Maxime du 21/12/2026, 18 h 50, document « Titres des infos ») :
//   vivant      V1 nom scientifique, V3 famille, V4 grand groupe + combien sur Terre (estimation et son année)
//   savants     S1 métier, S2 sa vie, S3 il y a combien de temps, S4 pays, S5 né(e) à
//   éléments    E1 numéro et symbole, E2 famille, E3 à quoi il sert, E4 production (bloc à part), E6 connu depuis
//   ciel        C1 type, C2 découvert en, C3 découvert par, C4 il y a combien de temps, C7 taille, C8 distance,
//               C11 numéro officiel
//   matière     M1 formule, M2 fait de (on touche un élément), M3 atomes par molécule, M4 masse d'une molécule, M5 type
//   découvertes D1 année, D2 il y a combien de temps, D3 époque, D4 par, D5 type — les titres changent selon la
//               découverte (« Inventé par », « Énoncé par », « Découvert par »).
// + « À savoir » : seulement les infos vraiment importantes, propres à chaque carte (prix Nobel, espèce menacée,
//   visible à l'œil nu, radioactif…). Une ligne n'apparaît que si l'info est connue : jamais de case vide.
// Les infos famille, pays, lieu de naissance, taille, distance, population et prix viennent du robot gratuit des
// cartes (étape « infos », .github/scripts/cartes_enrichir.py, branche cartes/enrichir).


import '../../etat.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../elements.dart';
import '../raretes.dart' show texteAnneeDecouverte, rareteDe, Rarete;
import 'collection.dart';
import 'noms_auteurs.dart';
import 'pays_savants.dart';

String get _langue => etat.langue;
String _nb(num n) => nombreEcrit(n, _langue);
String _an(int a) => a < 0 ? trv('{a} av. J.-C.', {'a': _nb(-a)}) : '$a';

/// Une ligne de la fiche : titre, valeur ; [elements] = numéros atomiques à toucher (ligne « Fait de »).
class InfoCarte {
  final String titre, valeur;
  final List<int> elements;
  const InfoCarte(this.titre, this.valeur, {this.elements = const []});
}

// ------------------------------------------------------------------ noms lus en ligne (famille, pays, lieu)

/// Référence vers un autre élément Wikidata gardée par le robot : [Q…, nom français, nom anglais] (+ nom scientifique
/// en 2e place pour une famille : [Q…, scientifique, français, anglais]). Le nom dans les autres langues est lu en
/// ligne à l'ouverture de la fiche (traduireCartes) et gardé dans d['lx'][langue][Q…].
String? nomReference(CarteCollection c, Object? ref) {
  if (ref is! List || ref.isEmpty) return null;
  final q = ref[0] as String?;
  final lu = ((c.d['lx'] as Map?)?[_langue] as Map?)?[q] as String?;
  if (lu != null && lu.isNotEmpty) return lu;
  final famille = ref.length >= 4;
  final fr = ref.length > (famille ? 2 : 1) ? ref[famille ? 2 : 1] as String? : null;
  final en = ref.length > (famille ? 3 : 2) ? ref[famille ? 3 : 2] as String? : null;
  final sc = famille ? ref[1] as String? : null;
  if (!famille && en != null && _langue != 'fr' && _langue != 'en') {
    final ici = paysDansLangue(en, _langue);
    if (ici != null) return ici;
  }
  final n = _langue == 'fr' ? (fr ?? sc ?? en) : (en ?? sc ?? fr);
  return (n == null || n.isEmpty) ? null : n[0].enMajuscules + n.substring(1);
}

/// Identifiants Wikidata des références d'une carte (pour lire leurs noms dans la langue).
List<String> referencesDe(CarteCollection c) => [
      for (final k in ['fam', 'lieu'])
        if (c.d[k] is List && (c.d[k] as List).isNotEmpty) (c.d[k] as List)[0] as String,
      for (final r in (c.d['pays'] as List?) ?? const [])
        if (r is List && r.isNotEmpty) r[0] as String,
    ];

// ------------------------------------------------------------------ formules chimiques

/// Masse atomique de chaque élément (g par mole), dans l'ordre des numéros atomiques (IUPAC ; nombre de masse de
/// l'isotope le plus stable pour les éléments sans masse standard).
const List<double> massesAtomiques = [
  1.008, 4.0026, 6.94, 9.0122, 10.81, 12.011, 14.007, 15.999, 18.998, 20.180, // 1-10
  22.990, 24.305, 26.982, 28.085, 30.974, 32.06, 35.45, 39.95, 39.098, 40.078, // 11-20
  44.956, 47.867, 50.942, 51.996, 54.938, 55.845, 58.933, 58.693, 63.546, 65.38, // 21-30
  69.723, 72.630, 74.922, 78.971, 79.904, 83.798, 85.468, 87.62, 88.906, 91.224, // 31-40
  92.906, 95.95, 98, 101.07, 102.91, 106.42, 107.87, 112.41, 114.82, 118.71, // 41-50
  121.76, 127.60, 126.90, 131.29, 132.91, 137.33, 138.91, 140.12, 140.91, 144.24, // 51-60
  145, 150.36, 151.96, 157.25, 158.93, 162.50, 164.93, 167.26, 168.93, 173.05, // 61-70
  174.97, 178.49, 180.95, 183.84, 186.21, 190.23, 192.22, 195.08, 196.97, 200.59, // 71-80
  204.38, 207.2, 208.98, 209, 210, 222, 223, 226, 227, 232.04, // 81-90
  231.04, 238.03, 237, 244, 243, 247, 247, 251, 252, 257, // 91-100
  258, 259, 266, 267, 268, 269, 270, 269, 278, 281, // 101-110
  282, 285, 286, 289, 290, 293, 294, 294, // 111-118
];

final Map<String, int> _zParSymbole = {for (final e in elements) e.symbole: e.z, 'D': 1, 'T': 1};

const _indices = '₀₁₂₃₄₅₆₇₈₉';
const _exposants = '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻';

/// Composition d'une formule : numéro atomique → nombre d'atomes. null si la formule n'est pas une vraie molécule
/// (polymère « n », « x », groupe « R », caractère inconnu).
Map<int, int>? composition(String formule) {
  var f = formule.trim();
  for (var i = 0; i < 10; i++) {
    f = f.replaceAll(_indices[i], '$i');
  }
  // charges (exposants, + et − en fin) : on les retire
  f = f.split('').where((ch) => !_exposants.contains(ch)).join().replaceAll(RegExp(r'[+\-−]+$'), '');
  f = f.replaceAll(' ', '').replaceAll('[', '(').replaceAll(']', ')').replaceAll('{', '(').replaceAll('}', ')');
  if (f.isEmpty) return null;
  final total = <int, int>{};
  for (final partie in f.split(RegExp(r'[·•∙⋅.*]'))) {
    if (partie.isEmpty) continue;
    final m = RegExp(r'^(\d+)(.*)$').firstMatch(partie);
    final fois = m == null ? 1 : int.parse(m.group(1)!);
    final c = _lire(m == null ? partie : m.group(2)!);
    if (c == null) return null;
    c.forEach((z, n) => total[z] = (total[z] ?? 0) + n * fois);
  }
  return total.isEmpty ? null : total;
}

Map<int, int>? _lire(String s) {
  final pile = <Map<int, int>>[{}];
  var i = 0;
  int nombreApres() {
    final m = RegExp(r'^\d+').firstMatch(s.substring(i));
    if (m == null) return 1;
    i += m.group(0)!.length;
    return int.parse(m.group(0)!);
  }

  while (i < s.length) {
    final ch = s[i];
    if (ch == '(') {
      pile.add({});
      i++;
    } else if (ch == ')') {
      if (pile.length < 2) return null;
      i++;
      final n = nombreApres();
      final g = pile.removeLast();
      g.forEach((z, k) => pile.last[z] = (pile.last[z] ?? 0) + k * n);
    } else if (RegExp(r'[A-Z]').hasMatch(ch)) {
      var sym = ch;
      i++;
      if (i < s.length && RegExp(r'[a-z]').hasMatch(s[i])) {
        // symbole à 2 lettres s'il existe (Cl), sinon 1 lettre (C) suivie d'autre chose
        if (_zParSymbole.containsKey(sym + s[i])) {
          sym += s[i];
          i++;
        }
      }
      final z = _zParSymbole[sym];
      if (z == null) return null;
      final n = nombreApres();
      pile.last[z] = (pile.last[z] ?? 0) + n;
    } else {
      return null; // n, x, R, lettre minuscule seule… : pas une molécule précise
    }
  }
  return pile.length == 1 && pile.first.isNotEmpty ? pile.first : null;
}

/// Formule écrite avec de vrais petits chiffres (H2O → H₂O) si elle n'en a pas déjà.
String formuleJolie(String f) {
  if (f.split('').any(_indices.contains)) return f;
  return f.replaceAllMapped(RegExp(r'(?<=[A-Za-z\)\]])(\d+)'), (m) => m.group(1)!.split('').map((d) => _indices[int.parse(d)]).join());
}

/// Masse d'une molécule, en grammes par mole.
double masseMolaire(Map<int, int> comp) => comp.entries.fold(0.0, (s, e) => s + massesAtomiques[e.key - 1] * e.value);

// ------------------------------------------------------------------ époques, durées, distances

/// Les 8 époques de la frise des découvertes (planche 150).
String epoque(int annee) => tr(switch (annee) {
      < -3000 => 'Préhistoire',
      < 500 => 'Antiquité',
      < 1450 => 'Moyen Âge',
      < 1700 => 'Renaissance',
      < 1800 => 'Siècle des Lumières',
      < 1900 => 'XIXe siècle',
      < 2000 => 'XXe siècle',
      _ => 'XXIe siècle',
    });

int _ilYa(int annee) => DateTime.now().year - annee;

String _ilYaTexte(String modele, int annee) {
  final n = _ilYa(annee);
  if (n <= 0) return tr('cette année');
  return trv(modele, {'n': _nb(n)});
}

/// Grand nombre lisible : 3 500 ; 2,1 millions ; 4 milliards.
/// [suite] : ce que l'on compte, écrit juste après (« 2,1 millions de km »).
String grandNombre(num n, {String suite = ''}) {
  final (nombre, mot) = grandEnMots(n.toDouble(), _langue, ecrire: (x, _) => _deux(x));
  if (mot.isEmpty) return _nb(n.round());
  return '${collerMot(nombre, mot, _langue)}${suite.isEmpty ? '' : ' ${liaison(suite, _langue)}'.trimRight()}';
}

/// « {n} km » avec un nombre de n'importe quelle taille : 384 400 km ; 2,1 millions de km.
String _compte(String modele, num n) {
  final suite = modele.replaceFirst('{n}', '').trim();
  return trv(modele, {'n': grandNombre(n, suite: suite)}).replaceAll('d’ ', 'd’');
}

String _taille(num km) {
  final String v;
  if (km >= 1) {
    v = _compte('{n} km de diamètre', km);
  } else {
    v = trv('{n} m de diamètre', {'n': _nb((km * 1000).round())});
  }
  if (km >= 25000) return '$v (${_compte('{n} fois la Terre', km / 12742)})';
  return v;
}

String _deux(num v) => nombreEcrit(v >= 100 ? v.roundToDouble() : double.parse(v.toStringAsPrecision(2)), _langue, decimales: 6);

String _distance(num al) {
  if (al < 0.01) {
    return _compte('{n} km', al * 9.4607e12);
  }
  if (al < 10) return trv('{n} années-lumière', {'n': _deux(al)});
  return _compte('{n} années-lumière', al);
}

/// Numéro officiel d'un astéroïde ou d'une planète naine, lu dans son nom : « (433) Éros » → 433.
int? numeroOfficiel(CarteCollection c) {
  for (final n in [c.d['fr'], c.d['en']]) {
    final m = RegExp(r'^\((\d+)\)').firstMatch((n as String?) ?? '');
    if (m != null) return int.parse(m.group(1)!);
  }
  return null;
}

/// Sorte de découverte, d'après son type (Wikidata, en français) : pour écrire « Inventé par », « Énoncé par »…
enum SorteDecouverte { invention, idee, decouverte }

/// Les types des cartes « Découvertes » forment une liste fermée (robot « Vérifier les cartes ») ; tout le reste (site,
/// fossile, particule, maladie…) est une découverte.
SorteDecouverte sorteDecouverte(String? type) => switch (type) {
      'Invention' || 'Informatique' || 'Algorithme' || 'Méthode' || 'Instrument de musique' || 'Écriture ou langue' ||
      'Unité de mesure' || 'Carte' =>
        SorteDecouverte.invention,
      'Théorème' || 'Théorie' || 'Loi ou principe' || 'Conjecture' || 'Paradoxe' || 'Idée' => SorteDecouverte.idee,
      _ => _sorteAncienne(type),
    };

/// Cartes déjà gagnées avant la vérification du 22/12/2026 : leur type est un mot libre (« machine à vapeur »).
SorteDecouverte _sorteAncienne(String? type) {
  final t = type ?? '';
  if (t.isEmpty || t[0] != t[0].toLowerCase()) return SorteDecouverte.decouverte; // liste fermée : avec une majuscule
  const inventions = ['invention', 'machine', 'appareil', 'instrument', 'outil', 'dispositif', 'véhicule', 'moteur',
    'technologie', 'technique', 'logiciel', 'langage', 'procédé', 'arme', 'avion', 'ordinateur', 'jeu', 'produit'];
  const idees = ['théorème', 'loi', 'conjecture', 'théorie', 'équation', 'principe', 'modèle', 'formule', 'constante',
    'lemme', 'hypothèse', 'paradoxe', 'algorithme', 'problème', 'méthode', 'effet', 'concept'];
  if (inventions.any(t.contains)) return SorteDecouverte.invention;
  if (idees.any(t.contains)) return SorteDecouverte.idee;
  return SorteDecouverte.decouverte;
}

// ------------------------------------------------------------------ types et métiers dans la langue de l'appli

String _maj(String s) => s.isEmpty ? s : s[0].enMajuscules + s.substring(1);

/// Type d'une carte (« Théorème », « Exoplanète »…) dans la langue de l'appli.
String? typeCarte(CarteCollection c) {
  final t = c.d['t'] as String?;
  // « Carte » seul se confond avec les cartes à collectionner : on écrit « Carte géographique »
  return t == null || t.isEmpty ? null : tr(t == 'Carte' ? 'Carte géographique' : t);
}

/// Métier d'un savant (« physicienne et chimiste ») dans la langue de l'appli, accordé quand la langue le demande.
String? metierCarte(CarteCollection c) {
  final p = c.d['p'] as String?;
  if (p == null || p.isEmpty) return null;
  if (_langue == 'fr') return _maj(p);
  final femme = c.d['sx'] == 'f';
  return _maj(enumeration([
    for (final m in p.split(' et ')) accordMetier(tr(metierMasculin(m)), _langue, femme: femme),
  ], _langue));
}

/// « chercheuse » → « chercheur » : les traductions sont rangées au masculin.
String metierMasculin(String m) {
  const autres = {
    'physicienne théoricienne': 'physicien théoricien', 'chirurgienne-dentiste': 'chirurgien-dentiste',
    'infirmière': 'infirmier', 'ingénieure': 'ingénieur', 'chercheuse': 'chercheur',
  };
  if (autres[m] != null) return autres[m]!;
  if (m.endsWith('ienne')) return m.substring(0, m.length - 2);
  if (m.endsWith('trice')) return '${m.substring(0, m.length - 5)}teur';
  return m;
}

/// Féminin d'un métier en allemand, espagnol, portugais, italien et arabe ; les autres langues gardent un seul mot.
String accordMetier(String m, String langue, {required bool femme}) {
  if (!femme) return m;
  String fin(String mot, String retire, String ajoute) => mot.substring(0, mot.length - retire.length) + ajoute;
  switch (langue) {
    case 'de':
      if (m == 'Theoretischer Physiker') return 'Theoretische Physikerin';
      if (m.endsWith('arzt')) return fin(m, 'arzt', 'ärztin');
      if (m == 'Arzt') return 'Ärztin';
      return m.endsWith('e') ? fin(m, 'e', 'in') : '${m}in';
    case 'es' || 'pt' || 'it':
      return m.split(' ').map((mot) {
        if (mot == 'da' || mot == 'computação') return mot;
        if (mot.endsWith('ão')) return fin(mot, 'ão', 'ã');
        if (mot.endsWith('tore')) return fin(mot, 'tore', 'trice');
        if (mot.endsWith('iere') || mot.endsWith('nere')) return fin(mot, 'e', 'a');
        if (mot.endsWith('or')) return '${mot}a';
        return mot.endsWith('o') ? fin(mot, 'o', 'a') : mot;
      }).join(' ');
    case 'ar':
      final mots = m.split(' ');
      // l'adjectif s'accorde aussi : « طبيبة بيطرية »
      const adjectifs = {'معماري', 'نفسي', 'بيطري'};
      return ['${mots.first}ة', for (final x in mots.skip(1)) adjectifs.contains(x) ? '$xة' : x].join(' ');
    case 'ru':
      return m == 'медбрат' ? 'медсестра' : m;
    case 'uk':
      return m == 'медбрат' ? 'медсестра' : m;
    case 'pl':
      return m == 'pielęgniarz' ? 'pielęgniarka' : m;
    default:
      return m;
  }
}

/// Les auteurs d'une découverte : « Samuel Morse et Alfred Vail » ; hors du français, une simple virgule.
String? auteursCarte(CarteCollection c) {
  final p = c.d['p'] as String?;
  if (p == null || p.isEmpty) return null;
  if (_langue == 'fr') return _maj(p);
  return _maj(enumeration([for (final n in p.split(' et ')) nomsInternationaux[apostrophes(n)] ?? n], _langue));
}

// ------------------------------------------------------------------ les lignes de chaque catégorie

const Map<String, String> grandsGroupes = {
  'Aves': 'Oiseau', 'Mammalia': 'Mammifère', 'Reptilia': 'Reptile', 'Amphibia': 'Amphibien', 'Actinopterygii': 'Poisson',
  'Insecta': 'Insecte', 'Arachnida': 'Arachnide', 'Mollusca': 'Mollusque', 'Plantae': 'Plante', 'Fungi': 'Champignon',
  'Animalia': 'Autre animal', 'Protozoa': 'Être unicellulaire', 'Chromista': 'Algue ou être unicellulaire',
};

List<InfoCarte> infosCarte(CarteCollection c) {
  final d = c.d;
  final z = c.z;
  if (z != null && z >= 1 && z <= 118) {
    final el = elements[z - 1];
    return [
      InfoCarte(tr('Numéro et symbole'), '${el.z} · ${el.symbole}'),
      InfoCarte(tr('Famille'), tr(nomsCategories[el.categorie]!)),
      InfoCarte(tr('À quoi il sert'), el.usage),
      InfoCarte(tr('Connu depuis'), texteAnneeDecouverte(el.z)),
    ];
  }
  final y = c.annee, p = c.album == 'savants' ? metierCarte(c) : auteursCarte(c), t = typeCarte(c);
  switch (c.album) {
    case 'vivant':
      final pop = (d['pop'] as num?);
      final popA = (d['popa'] as num?)?.toInt();
      return [
        if (c.nomScientifique != null) InfoCarte(tr('Nom scientifique'), c.nomScientifique!),
        if (nomReference(c, d['fam']) != null) InfoCarte(_langue == 'fr' ? 'Famille' : tr('Famille biologique'), nomReference(c, d['fam'])!),
        if (grandsGroupes[c.groupe] != null) InfoCarte(tr('Grand groupe'), tr(grandsGroupes[c.groupe]!)),
        if (pop != null && pop > 0)
          InfoCarte(tr('Combien sur Terre'),
              popA != null ? trv('environ {n} (estimation de {a})', {'n': grandNombre(pop), 'a': '$popA'}) : trv('environ {n}', {'n': grandNombre(pop)})),
      ];
    case 'savants':
      final fem = d['sx'] == 'f';
      final age = (d['age'] as num?)?.toInt();
      final y2 = c.anneeFin;
      final pays = [for (final r in (d['pays'] as List?) ?? const []) nomReference(c, r)].whereType<String>().toList();
      final lieu = nomReference(c, d['lieu']);
      return [
        if (p != null) InfoCarte(tr('Métier'), p),
        if (y != null)
          InfoCarte(
              tr('Sa vie'),
              y2 != null
                  ? '${_an(y)} – ${_an(y2)}${age != null ? ' (${trv('{n} ans', {'n': '$age'})})' : ''}'
                  : (fem ? trv('née en {a}', {'a': _an(y)}) : trv('né en {a}', {'a': _an(y)}))),
        if (y != null)
          InfoCarte(tr('Il y a combien de temps'),
              _ilYaTexte(d['sx'] == null ? 'naissance il y a {n} ans' : (fem ? 'née il y a {n} ans' : 'né il y a {n} ans'), y)),
        if (pays.isNotEmpty) InfoCarte(tr('Pays'), enumeration(pays.take(2), _langue)),
        if (lieu != null) InfoCarte(d['sx'] == null ? tr('Lieu de naissance') : (fem ? tr('Née à') : tr('Né à')), lieu),
      ];
    case 'ciel':
      final dia = d['dia'] as num?, dist = d['dist'] as num?;
      final numero = numeroOfficiel(c);
      return [
        if (t != null) InfoCarte(tr('Type'), t),
        if (y != null) InfoCarte(tr('Découvert en'), _an(y)),
        if (p != null) InfoCarte(tr('Découvert par'), p),
        if (y != null) InfoCarte(tr('Il y a combien de temps'), _ilYaTexte('découvert il y a {n} ans', y)),
        if (dia != null && dia > 0) InfoCarte(tr('Taille'), _taille(dia)),
        if (dist != null && dist > 0) InfoCarte(tr('Distance'), _distance(dist)),
        if (numero != null) InfoCarte(tr('Numéro officiel'), numero == 1 ? tr('n° 1 : le tout premier numéroté') : trv('n° {n}', {'n': _nb(numero)})),
      ];
    case 'matiere':
      final fo = d['fo'] as String?;
      final comp = fo == null ? null : composition(fo);
      final atomes = comp?.values.fold<int>(0, (s, n) => s + n);
      return [
        if (fo != null) InfoCarte(tr('Formule'), formuleJolie(fo)),
        if (comp != null)
          InfoCarte(tr('Fait de'), [for (final z in comp.keys) elements[z - 1].nomDansPhrase].join(' + '), elements: comp.keys.toList()),
        if (atomes != null) InfoCarte(tr('Atomes par molécule'), _nb(atomes)),
        if (comp != null)
          InfoCarte(tr('Masse d’une molécule'),
              trv('{n} g par mole', {'n': nombreEcrit(masseMolaire(comp), _langue, decimales: 2)})),
        if (t != null) InfoCarte(tr('Type'), t),
      ];
    default: // découvertes : les titres changent selon la sorte de découverte
      final sorte = sorteDecouverte(d['t'] as String?);
      return [
        if (y != null)
          InfoCarte(
              switch (sorte) {
                SorteDecouverte.invention => tr('Inventé en'),
                SorteDecouverte.idee => tr('Énoncé en'),
                SorteDecouverte.decouverte => tr('Année'),
              },
              _an(y)),
        if (y != null) InfoCarte(tr('Il y a combien de temps'), _ilYaTexte('il y a {n} ans', y)),
        if (y != null) InfoCarte(tr('Époque'), epoque(y)),
        if (p != null)
          InfoCarte(
              switch (sorte) {
                SorteDecouverte.invention => tr('Inventé par'),
                SorteDecouverte.idee => tr('Énoncé par'),
                SorteDecouverte.decouverte => tr('Découvert par'),
              },
              p),
        if (t != null) InfoCarte(tr('Type'), t),
      ];
  }
}

// ------------------------------------------------------------------ « À savoir » : seulement l'important

const Map<String, String> prixScientifiques = {
  'nobel-phy': 'Prix Nobel de physique',
  'nobel-chi': 'Prix Nobel de chimie',
  'nobel-med': 'Prix Nobel de médecine',
  'nobel-eco': 'Prix Nobel d’économie',
  'fields': 'Médaille Fields (mathématiques)',
  'turing': 'Prix Turing (informatique)',
  'abel': 'Prix Abel (mathématiques)',
};

List<String> aSavoir(CarteCollection c) {
  final d = c.d;
  final z = c.z;
  if (z != null && z >= 1 && z <= 118) {
    return [
      if (rareteDe(z) == Rarete.artificiel) tr('Fabriqué par l’humain : il n’existe pas dans la nature.'),
      if (z == 43 || z == 61 || z >= 84) tr('Radioactif : ses atomes se transforment tout seuls en d’autres atomes.'),
    ];
  }
  switch (c.album) {
    case 'vivant':
      final u = d['uicn'] as String?;
      return [
        if (c.disparue || u == 'EX') tr('Espèce éteinte : elle n’existe plus sur Terre.')
        else if (u == 'EW') tr('Éteinte dans la nature : elle ne survit plus qu’en zoo ou en jardin botanique.')
        else if (u == 'CR') tr('En danger critique d’extinction (liste rouge de l’UICN).')
        else if (u == 'EN') tr('En danger d’extinction (liste rouge de l’UICN).')
        else if (u == 'VU') tr('Espèce vulnérable : menacée d’extinction (liste rouge de l’UICN).'),
      ];
    case 'savants':
      return [
        for (final pr in (d['prix'] as List?) ?? const [])
          if (pr is List && prixScientifiques[pr[0]] != null)
            pr.length > 1 && pr[1] != null ? '${tr(prixScientifiques[pr[0]]!)} ${pr[1]}' : tr(prixScientifiques[pr[0]]!),
      ];
    case 'ciel':
      final mag = d['mag'] as num?;
      return [
        if (mag != null && mag < 1) tr('Visible à l’œil nu : un des points les plus brillants du ciel.')
        else if (mag != null && mag < 6) tr('Visible à l’œil nu, loin des lumières de la ville.'),
      ];
    default:
      return const [];
  }
}

// ------------------------------------------------------------------ sur la carte elle-même (22/12/2026)

/// Ce qui s'écrit sous le nom, sur la grande carte : une ligne, puis deux infos courtes au plus. Rien d'inventé : une
/// info inconnue n'apparaît pas.
(String?, List<String>) resumeCarte(CarteCollection c) {
  final d = c.d, z = c.z, t = typeCarte(c);
  List<String> deux(List<String?> l) => l.whereType<String>().where((s) => s.trim().isNotEmpty).take(2).toList();
  if (z != null && z >= 1 && z <= 118) {
    final el = elements[z - 1];
    return (tr(nomsCategories[el.categorie]!), deux(['${el.symbole} · ${el.z}', texteAnneeDecouverte(el.z)]));
  }
  final y = c.annee, y2 = c.anneeFin;
  switch (c.album) {
    case 'vivant':
      final sc = c.nomScientifique;
      return (sc != null && sc != c.nom(_langue) ? sc : null,
          deux([grandsGroupes[c.groupe] == null ? null : tr(grandsGroupes[c.groupe]!), nomReference(c, d['fam'])]));
    case 'savants':
      final pays = [for (final r in (d['pays'] as List?) ?? const []) nomReference(c, r)].whereType<String>();
      return (metierCarte(c), deux([y == null ? null : (y2 == null ? _an(y) : '${_an(y)} – ${_an(y2)}'), pays.isEmpty ? null : pays.first]));
    case 'ciel':
      final dia = d['dia'] as num?, dist = d['dist'] as num?;
      return (t, deux([dia != null && dia >= 1 ? _compte('{n} km', dia) : null, dist != null && dist > 0 ? _distance(dist) : null, y == null ? null : _an(y)]));
    case 'matiere':
      final fo = d['fo'] as String?;
      final comp = fo == null ? null : composition(fo);
      return (t, deux([fo == null ? null : formuleJolie(fo), comp == null ? null : trv('{n} g/mol', {'n': nombreEcrit(masseMolaire(comp), _langue, decimales: 2)})]));
    default:
      return (t, deux([y == null ? null : _an(y), auteursCarte(c)]));
  }
}
