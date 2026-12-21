// Le million de cartes à collectionner (21/12/2026, demande de Maxime : « inspire-toi de WikiMasters avec un onglet
// collection »). Maquettes : planches 152 (le million, 10 raretés), 153 (onglet Collection) et 154 (pochettes).
//
// Cette partie est la LOGIQUE pure (sans réseau, sans écran), testée dans test/cartes_collection_test.dart :
//  • les 10 raretés (même courbe que WikiMasters) et le tirage d'une rareté ;
//  • l'arrivée des pochettes : une toutes les 3 h, 4 au maximum en attente, + des pochettes bonus ;
//  • la collection : cartes gagnées, doubles, vitrine, poussière d'étoile, fabrication.
//
// Les cartes elles-mêmes sont fabriquées par le robot gratuit « Fabriquer les cartes » (.github/workflows/cartes.yml)
// et rangées dans la Release GitHub « cartes » : index.json + morceaux {album}-{rareté}-{k}.json.gz de 2 000 cartes.
// L'appli ne télécharge que le petit morceau de la carte tirée (cartes_reseau.dart).

import 'dart:convert';
import 'dart:math' as math;

/// Les 10 raretés, de Commune (0) à Légendaire (9). Nombre de cartes sur 1 000 000 (= chance de tirage).
const List<int> cartesParRarete = [754429, 104379, 60013, 36286, 20067, 14508, 6030, 2705, 999, 584];

const List<String> nomsRaretes = [
  'Commune', 'Peu commune', 'Assez rare', 'Rare', 'Très rare', 'Super rare', 'Épique', 'Ultra rare', 'Mythique', 'Légendaire'
];

/// Couleurs des raretés (planche 152).
const List<int> couleursRaretes = [
  0xFF8E8C99, 0xFF12A37F, 0xFF0FA3A3, 0xFF1E8FE0, 0xFF3D5AFE, 0xFF8A4CF0, 0xFFC03BD6, 0xFFF0466B, 0xFFFF7A1A, 0xFFE0A800
];

/// Les 5 albums de cartes (le 6e, les 118 éléments, est le tableau périodique déjà dans l'appli).
const List<String> albums = ['decouvertes', 'savants', 'vivant', 'ciel', 'matiere'];

/// Poussière d'étoile donnée par un double, et prix pour fabriquer une carte nouvelle, selon la rareté (planche 154).
const List<int> poussiereDoubleCarte = [1, 2, 4, 8, 15, 30, 60, 120, 250, 500];
const List<int> prixFabrication = [20, 40, 80, 160, 300, 600, 1200, 2400, 5000, 10000];

/// Rythme des pochettes (planche 154, à confirmer par Maxime) : une toutes les 3 h, 4 au maximum en attente.
const Duration intervallePochette = Duration(hours: 3);
const int pochettesMaxEnAttente = 4;
const int cartesParPochette = 5;
const int tailleVitrine = 4;

/// Tire une rareté avec la courbe des 10 raretés (r = nombre entre 0 et 1).
int rareteTiree(double r) {
  var seuil = r * 1000000;
  for (var k = 9; k >= 0; k--) {
    if (seuil < cartesParRarete[k]) return k;
    seuil -= cartesParRarete[k];
  }
  return 0;
}

/// Une carte (format compact des morceaux du robot, voir .github/scripts/cartes_robot.py).
class CarteCollection {
  final Map<String, Object?> d;
  final String album;
  final int rarete;
  CarteCollection(this.d, this.album, this.rarete);

  String get id => d['q'] as String? ?? '';
  int get numero => (d['n'] as num?)?.toInt() ?? 0;

  /// Nom dans la langue : français si on l'a, sinon anglais, sinon nom scientifique.
  String nom(String langue) {
    final fr = d['fr'] as String?, en = d['en'] as String?, sc = d['sc'] as String?;
    final n = langue == 'fr' ? (fr ?? en ?? sc) : (en ?? fr ?? sc);
    return (n == null || n.isEmpty) ? (sc ?? id) : _majuscule(n);
  }

  String? get nomScientifique => d['sc'] as String?;
  String? description(String langue) => (langue == 'fr' ? (d['d'] ?? d['de']) : (d['de'] ?? d['d'])) as String?;

  /// Adresse de l'image (Commons en 640 px de large, ou photo iNaturalist), ou null.
  String? get image {
    final i = d['img'] as String?;
    if (i == null || i.isEmpty) return null;
    if (i.startsWith('c:')) {
      return 'https://commons.wikimedia.org/wiki/Special:FilePath/${Uri.encodeComponent(i.substring(2))}?width=640';
    }
    return i;
  }

  /// Crédit de la photo (iNaturalist) ; pour Commons, l'auteur est sur la page du fichier.
  String? get credit => d['cr'] as String? ?? ((d['img'] as String?)?.startsWith('c:') == true ? 'Wikimedia Commons' : null);
  String? get titreWikipediaFr => d['wf'] as String?;
  String? get titreWikipediaEn => d['we'] as String?;
  int? get annee => (d['y'] as num?)?.toInt();
  int? get anneeFin => (d['y2'] as num?)?.toInt();
  int? get lecturesParAn => (d['lu'] as num?)?.toInt();
  int? get observations => (d['obs'] as num?)?.toInt();
  int get grandesWikipedias => (d['gw'] as num?)?.toInt() ?? 0;
  String? get groupe => d['g'] as String?; // vivant : Aves, Mammalia, Plantae…
  String? get personneOuType => (d['p'] ?? d['t']) as String?;
  bool get disparue => d['ext'] == true;

  Map<String, Object?> versJson() => {'a': album, 'r': rarete, 'd': d};
  static CarteCollection depuisJson(Map<String, Object?> j) =>
      CarteCollection(Map<String, Object?>.from(j['d'] as Map), j['a'] as String, (j['r'] as num).toInt());
}

String _majuscule(String s) => s.isEmpty ? s : s[0].toUpperCase() + s.substring(1);

/// Une carte gagnée : la carte, combien d'exemplaires, quand la première est arrivée.
class Possedee {
  final CarteCollection carte;
  int exemplaires;
  final String depuis; // 2026-12-21T16:40
  Possedee(this.carte, this.exemplaires, this.depuis);
}

/// Résultat de l'ouverture d'une pochette : les cartes dans l'ordre où on les retourne (la plus rare en dernier).
class Ouverture {
  final List<CarteCollection> cartes;
  final List<bool> nouvelles;
  final int poussiere;
  const Ouverture(this.cartes, this.nouvelles, this.poussiere);
}

class Collection {
  final Map<String, Possedee> cartes = {};
  final List<String> vitrine = [];
  int poussiere = 0;

  /// Petites choses en plus gardées avec la collection (jour de la pochette bonus…).
  final Map<String, Object?> extra = {};

  /// Pochettes en attente (sans compter celles qui arrivent avec le temps) et heure de la dernière arrivée.
  int pochettesEnAttente = 1; // une pochette de bienvenue
  DateTime? derniereArrivee;
  int pochettesOuvertes = 0;

  int get total => cartes.length;
  int combien(int rarete) => cartes.values.where((p) => p.carte.rarete == rarete).length;
  int dansAlbum(String album) => cartes.values.where((p) => p.carte.album == album).length;

  /// Met à jour les pochettes arrivées avec le temps (une toutes les 3 h, 4 au maximum en attente).
  void avancer(DateTime maintenant) {
    final dep = derniereArrivee;
    if (dep == null) {
      derniereArrivee = maintenant;
      return;
    }
    if (pochettesEnAttente >= pochettesMaxEnAttente) {
      // pleine : le compteur repart de maintenant (comme WikiMasters, rien ne s'accumule au-delà)
      if (maintenant.difference(dep) >= intervallePochette) derniereArrivee = maintenant;
      return;
    }
    final n = maintenant.difference(dep).inMinutes ~/ intervallePochette.inMinutes;
    if (n <= 0) return;
    final ajout = math.min(n, pochettesMaxEnAttente - pochettesEnAttente);
    pochettesEnAttente += ajout;
    derniereArrivee = pochettesEnAttente >= pochettesMaxEnAttente ? maintenant : dep.add(intervallePochette * n);
  }

  /// Temps avant la prochaine pochette (null si déjà au maximum).
  Duration? avantProchaine(DateTime maintenant) {
    if (pochettesEnAttente >= pochettesMaxEnAttente || derniereArrivee == null) return null;
    final reste = derniereArrivee!.add(intervallePochette).difference(maintenant);
    return reste.isNegative ? Duration.zero : reste;
  }

  /// Pochette bonus (jeu du jour…) : peut dépasser le maximum d'une pochette.
  void bonus() => pochettesEnAttente = math.min(pochettesEnAttente + 1, pochettesMaxEnAttente + 1);

  /// Range les cartes tirées d'une pochette ouverte. La plus rare est mise en dernier.
  Ouverture ranger(List<CarteCollection> tirees, DateTime maintenant) {
    final ordre = [...tirees]..sort((a, b) => a.rarete.compareTo(b.rarete));
    final nouvelles = <bool>[];
    final quand = maintenant.toIso8601String().substring(0, 16);
    for (final c in ordre) {
      final p = cartes[c.id];
      if (p == null) {
        cartes[c.id] = Possedee(c, 1, quand);
        nouvelles.add(true);
      } else {
        p.exemplaires++;
        nouvelles.add(false);
      }
    }
    if (pochettesEnAttente > 0) pochettesEnAttente--;
    pochettesOuvertes++;
    return Ouverture(ordre, nouvelles, 0); // les doubles se recyclent ensuite (écran « Doubles »)
  }

  /// Nombre de doubles qu'on peut recycler, et la poussière qu'ils donneraient.
  (int, int) doubles() {
    var n = 0, p = 0;
    for (final c in cartes.values) {
      if (c.exemplaires > 1) {
        n += c.exemplaires - 1;
        p += (c.exemplaires - 1) * poussiereDoubleCarte[c.carte.rarete];
      }
    }
    return (n, p);
  }

  /// Transforme tous les doubles en poussière d'étoile (on garde un exemplaire de chaque carte).
  int recyclerDoubles() {
    final (_, p) = doubles();
    for (final c in cartes.values) {
      c.exemplaires = 1;
    }
    poussiere += p;
    return p;
  }

  bool peutFabriquer(int rarete) => poussiere >= prixFabrication[rarete];

  /// Met une carte fabriquée dans la collection (la carte, nouvelle, est tirée par cartes_reseau.dart).
  bool fabriquer(CarteCollection c, DateTime maintenant) {
    if (!peutFabriquer(c.rarete) || cartes.containsKey(c.id)) return false;
    poussiere -= prixFabrication[c.rarete];
    cartes[c.id] = Possedee(c, 1, maintenant.toIso8601String().substring(0, 16));
    return true;
  }

  void basculerVitrine(String id) {
    if (vitrine.remove(id)) return;
    if (!cartes.containsKey(id)) return;
    if (vitrine.length >= tailleVitrine) vitrine.removeAt(0);
    vitrine.add(id);
  }

  /// Cartes d'un album, les plus rares d'abord (puis les plus célèbres).
  List<Possedee> album(String a) => cartes.values.where((p) => p.carte.album == a).toList()
    ..sort((x, y) => y.carte.rarete != x.carte.rarete ? y.carte.rarete.compareTo(x.carte.rarete) : x.carte.numero.compareTo(y.carte.numero));

  /// Recherche parmi ses propres cartes (nom, nom scientifique, description).
  List<Possedee> chercher(String texte, String langue) {
    final t = _plat(texte.trim());
    if (t.isEmpty) return [];
    return cartes.values.where((p) {
      final c = p.carte;
      return _plat('${c.nom(langue)} ${c.nomScientifique ?? ''} ${c.description(langue) ?? ''}').contains(t);
    }).toList()
      ..sort((x, y) => y.carte.rarete.compareTo(x.carte.rarete));
  }

  String versTexte() => jsonEncode({
        'v': 1,
        'c': [for (final p in cartes.values) {...p.carte.versJson(), 'x': p.exemplaires, 't': p.depuis}],
        'vi': vitrine,
        'po': poussiere,
        'pa': pochettesEnAttente,
        'da': derniereArrivee?.toIso8601String(),
        'ou': pochettesOuvertes,
        'ex': extra,
      });

  static Collection depuisTexte(String? s) {
    final col = Collection();
    if (s == null || s.isEmpty) return col;
    try {
      final j = jsonDecode(s) as Map<String, Object?>;
      for (final o in (j['c'] as List? ?? const [])) {
        final m = Map<String, Object?>.from(o as Map);
        final c = CarteCollection.depuisJson(m);
        col.cartes[c.id] = Possedee(c, (m['x'] as num?)?.toInt() ?? 1, m['t'] as String? ?? '');
      }
      col.vitrine.addAll([for (final v in (j['vi'] as List? ?? const [])) v as String]);
      col.poussiere = (j['po'] as num?)?.toInt() ?? 0;
      col.pochettesEnAttente = (j['pa'] as num?)?.toInt() ?? 1;
      final da = j['da'] as String?;
      col.derniereArrivee = da == null ? null : DateTime.tryParse(da);
      col.pochettesOuvertes = (j['ou'] as num?)?.toInt() ?? 0;
      if (j['ex'] is Map) col.extra.addAll(Map<String, Object?>.from(j['ex'] as Map));
    } catch (_) {
      // fichier abîmé : on repart d'une collection vide plutôt que de planter
    }
    return col;
  }
}

String _plat(String s) {
  const de = 'àâäáãåçéèêëíìîïñóòôöõúùûüýÿœæ', vers = 'aaaaaaceeeeiiiinooooouuuuyyoa';
  final b = StringBuffer();
  for (final ch in s.toLowerCase().split('')) {
    final i = de.indexOf(ch);
    b.write(i >= 0 ? vers[i] : ch);
  }
  return b.toString();
}
