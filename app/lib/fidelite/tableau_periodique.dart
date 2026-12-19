// Tableau périodique des découvertes (maquette 129, demande de Maxime du 18/12/2026 :
// « innove en faisant quelque chose qui prend vraiment longtemps à être totalement complété »).
//
// Une collection de 118 éléments, chacun avec 3 niveaux : découvert → étudié → maîtrisé.
// Tout est calculé et gardé sur le téléphone. Il faut environ deux ans et demi de visites
// presque quotidiennes pour tout maîtriser (simulation dans test/fidelite_habitude_test.dart),
// mais chaque visite fait avancer quelque chose : on n'est jamais bloqué.
//
// Les règles (expliquées dans l'appli, « Comment ça marche ») :
//  • Une « rencontre » = un point d'expérience donné à UN élément.
//    - chaque fiche lue (une seule fois par fiche) : 1 rencontre (2 pour une fiche 4 ou 5 étoiles) ;
//      elle va d'abord à un élément cité dans la fiche (« lithium », « néodyme »…), sinon elle fait
//      découvrir le prochain élément du tableau ;
//    - les « 3 du jour » terminées et chaque jeu du jour joué : 1 rencontre, qui fait progresser
//      un élément déjà découvert (étudier, puis maîtriser).
//  • 4 façons de découvrir un élément (« voies ») :
//    - Lecture (70 éléments naturels) : par les rencontres, dans l'ordre du tableau ;
//    - Gaz nobles (He, Ne, Ar, Kr, Xe) : la fidélité, 3, 7, 30, 100 et 365 jours actifs (jamais perdus) ;
//    - Rares (14, dont l'or et le platine) : des « éclats » gagnés en lisant des fiches importantes
//      (3 étoiles : 1 éclat, 4 étoiles : 2, 5 étoiles : 4) ;
//    - Fusion (29 éléments artificiels, du technétium à l'oganesson) : on fusionne deux éléments
//      déjà découverts, comme dans les vrais laboratoires (calcium + californium = oganesson),
//      au plus une fusion par semaine.

import 'package:intl/intl.dart';

import '../etat.dart';
import 'elements.dart';

/// Nombre de jours entre deux clés de jour (2026-12-19), sans souci d'heure d'été.
int ecartJours(String de, String a) {
  DateTime lire(String k) {
    final m = k.split('-');
    return DateTime.utc(int.parse(m[0]), int.parse(m[1]), int.parse(m[2]));
  }

  return lire(a).difference(lire(de)).inDays;
}

/// « 0,4 % », « 29 % » : avancement écrit dans la langue de l'appli (une décimale sous 10 %).
String texteAvancement(double fraction) {
  final v = fraction * 100;
  final f = NumberFormat.decimalPatternDigits(locale: etat.langue, decimalDigits: v < 10 ? 1 : 0);
  return '${f.format(v)} %';
}

/// Façon de découvrir un élément.
enum Voie { lecture, noble, rare, fusion }

enum Niveau { verrouille, decouvert, etudie, maitrise }

/// Gaz nobles : nombre de jours actifs (au total, jamais perdus) pour les découvrir.
const Map<String, int> joursNobles = {'He': 3, 'Ne': 7, 'Ar': 30, 'Kr': 100, 'Xe': 365};

/// Éléments rares, dans l'ordre où les éclats les révèlent.
const List<String> elementsRares = ['Ru', 'Rh', 'Pd', 'Te', 'Re', 'Os', 'Ir', 'Pt', 'Au', 'Po', 'Rn', 'Fr', 'Ra', 'Pa'];

/// Fusions : élément obtenu → (premier noyau, second noyau). Les numéros atomiques s'additionnent,
/// et ce sont pour la plupart les réactions réellement utilisées pour créer ces éléments.
const Map<String, (String, String)> fusions = {
  'Tc': ('Mo', 'H'),
  'Pm': ('Nd', 'H'),
  'At': ('Bi', 'He'),
  'Np': ('U', 'H'),
  'Pu': ('U', 'He'),
  'Am': ('Pu', 'H'),
  'Cm': ('Pu', 'He'),
  'Bk': ('Am', 'He'),
  'Cf': ('Cm', 'He'),
  'Es': ('U', 'N'),
  'Fm': ('U', 'O'),
  'Md': ('Es', 'He'),
  'No': ('Cm', 'C'),
  'Lr': ('Cf', 'B'),
  'Rf': ('Cf', 'C'),
  'Db': ('Cf', 'N'),
  'Sg': ('Cf', 'O'),
  'Bh': ('Bi', 'Cr'),
  'Hs': ('Pb', 'Fe'),
  'Mt': ('Bi', 'Fe'),
  'Ds': ('Pb', 'Ni'),
  'Rg': ('Bi', 'Ni'),
  'Cn': ('Pb', 'Zn'),
  'Nh': ('Bi', 'Zn'),
  'Fl': ('Pu', 'Ca'),
  'Mc': ('Am', 'Ca'),
  'Lv': ('Cm', 'Ca'),
  'Ts': ('Bk', 'Ca'),
  'Og': ('Cf', 'Ca'),
};

/// Jours d'attente entre deux fusions.
const int joursEntreFusions = 7;

Voie voieDe(String s) {
  if (joursNobles.containsKey(s)) return Voie.noble;
  if (fusions.containsKey(s)) return Voie.fusion;
  if (elementsRares.contains(s)) return Voie.rare;
  return Voie.lecture;
}

/// Rencontres nécessaires (cumulées) pour chaque niveau. Plus l'atome est lourd, plus c'est long.
int seuilDecouvert(ElementChimique e) => voieDe(e.symbole) == Voie.lecture ? 1 + e.z ~/ 12 : 1;
int seuilEtudie(ElementChimique e) => seuilDecouvert(e) + 5;
int seuilMaitrise(ElementChimique e) => seuilEtudie(e) + 18 + e.z ~/ 6;

/// Éclats cumulés pour révéler le rare n° [i] (0 = le premier) : 1, puis 2 de plus, puis 3…
int eclatsPourRare(int i) => (i + 1) * (i + 2) ~/ 2;

/// Éclats donnés par une fiche selon son importance (1 à 5 étoiles).
int eclatsFiche(int importance) => importance >= 5 ? 4 : importance == 4 ? 2 : importance == 3 ? 1 : 0;

/// Ce qui vient de se passer (pour la petite célébration).
class EvenementTableau {
  final String symbole;
  final Niveau niveau;
  const EvenementTableau(this.symbole, this.niveau);
  ElementChimique get element => parSymbole[symbole]!;
  @override
  String toString() => '$symbole:${niveau.name}';
}

/// Éléments cités par leur nom dans un texte français. Quelques noms sont ignorés car ils ont un
/// autre sens courant (« or », « argent », « mercure » la planète, « chrome » le navigateur).
Set<String> elementsCites(String texte) {
  final t = _simplifier(texte);
  final res = <String>{};
  for (final (sym, motif) in _motifs) {
    if (motif.hasMatch(t)) res.add(sym);
  }
  return res;
}

final List<(String, RegExp)> _motifs = [
  for (final e in elements)
    if (!const {'Au', 'Ag', 'Hg', 'Cr'}.contains(e.symbole))
      (e.symbole, RegExp('(?<![a-z])${RegExp.escape(_simplifier(e.nomFr))}s?(?![a-z])')),
];

String _simplifier(String s) {
  const de = 'àâäáãåçéèêëíìîïñóòôöõúùûüýÿœæ’';
  const vers = 'aaaaaaceeeeiiiinooooouuuuyyoa\'';
  final b = StringBuffer();
  for (final c in s.toLowerCase().runes) {
    final ch = String.fromCharCode(c);
    final i = de.indexOf(ch);
    b.write(i >= 0 ? vers[i] : ch);
  }
  return b.toString();
}

class Tableau {
  /// Rencontres de chaque élément (symbole → nombre). 0 ou absent = pas encore découvert.
  final Map<String, int> rencontres = {};

  /// Jour de découverte de chaque élément (2026-12-19).
  final Map<String, String> decouvertLe = {};

  /// Éclats gagnés depuis le début (fiches importantes).
  int eclats = 0;

  /// Jours actifs au total (le plus grand nombre vu : ne baisse jamais).
  int joursActifs = 0;

  /// Jour de la dernière fusion.
  String? derniereFusion;

  /// Fiches déjà comptées (une fiche ne donne des rencontres qu'une fois).
  final List<String> fichesComptees = [];

  /// Bonus déjà donnés aujourd'hui ('trois', 'jeu_chiffre', 'quiz_jour') et leur jour.
  String bonusJour = '';
  final Set<String> bonusFaits = {};

  /// Lectures d'avant le tableau déjà comptées (fait une fois).
  bool amorce = false;

  // ------------------------------------------------------------------ lecture de l'état

  int r(String s) => rencontres[s] ?? 0;

  Niveau niveau(ElementChimique e) {
    final n = r(e.symbole);
    if (n >= seuilMaitrise(e)) return Niveau.maitrise;
    if (n >= seuilEtudie(e)) return Niveau.etudie;
    if (n >= seuilDecouvert(e)) return Niveau.decouvert;
    return Niveau.verrouille;
  }

  bool decouvert(String s) => niveau(parSymbole[s]!) != Niveau.verrouille;

  int get nombreDecouverts => elements.where((e) => niveau(e) != Niveau.verrouille).length;
  int get nombreMaitrises => elements.where((e) => niveau(e) == Niveau.maitrise).length;

  static final int pointsMax = elements.fold(0, (s, e) => s + seuilMaitrise(e));
  int get points => elements.fold(0, (s, e) {
        final n = r(e.symbole);
        final m = seuilMaitrise(e);
        return s + (n > m ? m : n);
      });

  /// Avancement de toute la collection, de 0 à 1.
  double get avancement => points / pointsMax;
  bool get complet => points >= pointsMax;

  /// Rencontres encore nécessaires pour le niveau suivant (0 si maîtrisé).
  (int fait, int total)? progresNiveau(ElementChimique e) {
    final n = r(e.symbole);
    return switch (niveau(e)) {
      Niveau.verrouille => voieDe(e.symbole) == Voie.lecture ? (n, seuilDecouvert(e)) : null,
      Niveau.decouvert => (n - seuilDecouvert(e), seuilEtudie(e) - seuilDecouvert(e)),
      Niveau.etudie => (n - seuilEtudie(e), seuilMaitrise(e) - seuilEtudie(e)),
      Niveau.maitrise => null,
    };
  }

  /// Rares révélés (selon les éclats).
  int get raresReveles {
    var i = 0;
    while (i < elementsRares.length && eclats >= eclatsPourRare(i)) {
      i++;
    }
    return i;
  }

  // ------------------------------------------------------------------ fusions

  /// Jours à attendre avant la prochaine fusion (0 = possible aujourd'hui).
  int joursAvantFusion(String jour) {
    if (derniereFusion == null) return 0;
    final e = joursEntreFusions - ecartJours(derniereFusion!, jour);
    return e < 0 ? 0 : e;
  }

  /// Fusions dont les deux noyaux sont déjà découverts (élément pas encore créé), par numéro atomique.
  List<String> fusionsPossibles() => [
        for (final e in elements)
          if (fusions.containsKey(e.symbole) &&
              !decouvert(e.symbole) &&
              decouvert(fusions[e.symbole]!.$1) &&
              decouvert(fusions[e.symbole]!.$2))
            e.symbole,
      ];

  /// Lance une fusion (si elle est permise aujourd'hui).
  EvenementTableau? fusionner(String s, String jour) {
    if (joursAvantFusion(jour) > 0 || !fusionsPossibles().contains(s)) return null;
    derniereFusion = jour;
    return _decouvrir(s, jour);
  }

  // ------------------------------------------------------------------ gagner des rencontres

  EvenementTableau _decouvrir(String s, String jour) {
    final e = parSymbole[s]!;
    if (r(s) < seuilDecouvert(e)) rencontres[s] = seuilDecouvert(e);
    decouvertLe.putIfAbsent(s, () => jour);
    return EvenementTableau(s, Niveau.decouvert);
  }

  /// Ajoute une rencontre à [s] ; renvoie l'événement si l'élément change de niveau.
  EvenementTableau? _ajouter(String s, String jour) {
    final e = parSymbole[s]!;
    final avant = niveau(e);
    rencontres[s] = r(s) + 1;
    final apres = niveau(e);
    if (apres == avant) return null;
    if (apres == Niveau.decouvert) decouvertLe.putIfAbsent(s, () => jour);
    return EvenementTableau(s, apres);
  }

  /// Prochain élément à découvrir par la lecture (dans l'ordre du tableau).
  ElementChimique? get prochainALire {
    for (final e in elements) {
      if (voieDe(e.symbole) == Voie.lecture && niveau(e) == Niveau.verrouille) return e;
    }
    return null;
  }

  /// Élément découvert qui progresse en ce moment : le moins avancé, puis le plus léger.
  ElementChimique? get enEtude {
    ElementChimique? choix;
    for (final e in elements) {
      final n = niveau(e);
      if (n == Niveau.verrouille || n == Niveau.maitrise) continue;
      if (choix == null || n.index < niveau(choix).index) choix = e;
    }
    return choix;
  }

  List<EvenementTableau> _donner(int n, String jour, {required bool decouverte}) {
    final ev = <EvenementTableau>[];
    for (var i = 0; i < n; i++) {
      final cible = decouverte ? (prochainALire ?? enEtude) : (enEtude ?? prochainALire);
      if (cible == null) break; // tout est maîtrisé
      final x = _ajouter(cible.symbole, jour);
      if (x != null) ev.add(x);
    }
    return ev;
  }

  /// Une fiche lue. [texte] : titre et résumé en français (pour les éléments cités).
  List<EvenementTableau> lecture(String id, int importance, String texte, String jour) {
    if (id.isEmpty || fichesComptees.contains(id)) return const [];
    fichesComptees.add(id);
    if (fichesComptees.length > 2000) fichesComptees.removeRange(0, fichesComptees.length - 2000);
    final ev = <EvenementTableau>[];
    var n = importance >= 4 ? 2 : 1;
    // Élément cité dans la fiche : il reçoit la rencontre (et se découvre aussitôt s'il est « à lire »).
    final cites = [
      for (final s in elementsCites(texte))
        if (niveau(parSymbole[s]!) != Niveau.maitrise &&
            (decouvert(s) || voieDe(s) == Voie.lecture))
          parSymbole[s]!,
    ]..sort((a, b) {
        final c = niveau(a).index.compareTo(niveau(b).index);
        return c != 0 ? c : a.z.compareTo(b.z);
      });
    if (cites.isNotEmpty) {
      final c = cites.first;
      if (!decouvert(c.symbole)) {
        ev.add(_decouvrir(c.symbole, jour));
      } else {
        final x = _ajouter(c.symbole, jour);
        if (x != null) ev.add(x);
      }
      n--;
    }
    ev.addAll(_donner(n, jour, decouverte: true));
    // Éclats des fiches importantes → éléments rares.
    final avant = raresReveles;
    eclats += eclatsFiche(importance);
    for (var i = avant; i < raresReveles; i++) {
      ev.add(_decouvrir(elementsRares[i], jour));
    }
    return ev;
  }

  /// Bonus du jour : 'trois' (3 du jour terminées), 'jeu_chiffre', 'quiz_jour'. Une fois par jour chacun.
  List<EvenementTableau> bonus(String quoi, String jour) {
    if (bonusJour != jour) {
      bonusJour = jour;
      bonusFaits.clear();
    }
    if (!bonusFaits.add(quoi)) return const [];
    return _donner(1, jour, decouverte: false);
  }

  /// Nombre de jours actifs au total : révèle les gaz nobles.
  List<EvenementTableau> jours(int n, String jour) {
    if (n > joursActifs) joursActifs = n;
    return [
      for (final e in joursNobles.entries)
        if (joursActifs >= e.value && !decouvert(e.key)) _decouvrir(e.key, jour),
    ];
  }

  /// Première ouverture du tableau : les fiches déjà lues comptent (150 au plus), sans célébration.
  void amorcer(int lecturesPassees, String jour) {
    if (amorce) return;
    amorce = true;
    _donner(lecturesPassees.clamp(0, 150), jour, decouverte: true);
  }

  // ------------------------------------------------------------------ « le prochain élément le plus proche »

  /// L'élément pas encore découvert le plus proche, avec ce qu'il reste à faire :
  /// (élément, voie, reste, unité). Estimation à 4 rencontres et 0,5 éclat par jour.
  (ElementChimique, Voie, int)? prochainProche(String jour) {
    final candidats = <(ElementChimique, Voie, int, double)>[];
    final l = prochainALire;
    if (l != null) {
      final reste = seuilDecouvert(l) - r(l.symbole);
      candidats.add((l, Voie.lecture, reste, reste / 4));
    }
    for (final e in joursNobles.entries) {
      if (!decouvert(e.key)) {
        final reste = e.value - joursActifs;
        candidats.add((parSymbole[e.key]!, Voie.noble, reste, reste.toDouble()));
        break;
      }
    }
    final i = raresReveles;
    if (i < elementsRares.length) {
      final reste = eclatsPourRare(i) - eclats;
      candidats.add((parSymbole[elementsRares[i]]!, Voie.rare, reste, reste / 0.5));
    }
    final f = fusionsPossibles();
    if (f.isNotEmpty) {
      final j = joursAvantFusion(jour);
      candidats.add((parSymbole[f.first]!, Voie.fusion, j, j.toDouble() - 0.5));
    }
    if (candidats.isEmpty) return null;
    candidats.sort((a, b) => a.$4.compareTo(b.$4));
    final c = candidats.first;
    return (c.$1, c.$2, c.$3);
  }

  // ------------------------------------------------------------------ sauvegarde

  Map<String, dynamic> versJson() => {
        'r': rencontres,
        'd': decouvertLe,
        'e': eclats,
        'j': joursActifs,
        if (derniereFusion != null) 'f': derniereFusion,
        'fc': fichesComptees,
        'bj': bonusJour,
        'bf': bonusFaits.toList(),
        'a': amorce,
      };

  void depuisJson(Map<String, dynamic> j) {
    rencontres
      ..clear()
      ..addAll({for (final e in (j['r'] as Map? ?? const {}).entries) e.key.toString(): (e.value as num).toInt()});
    decouvertLe
      ..clear()
      ..addAll({for (final e in (j['d'] as Map? ?? const {}).entries) e.key.toString(): e.value.toString()});
    eclats = (j['e'] as num?)?.toInt() ?? 0;
    joursActifs = (j['j'] as num?)?.toInt() ?? 0;
    derniereFusion = j['f'] as String?;
    fichesComptees
      ..clear()
      ..addAll([for (final x in (j['fc'] as List? ?? const [])) x.toString()]);
    bonusJour = (j['bj'] as String?) ?? '';
    bonusFaits
      ..clear()
      ..addAll([for (final x in (j['bf'] as List? ?? const [])) x.toString()]);
    amorce = j['a'] == true;
  }
}
