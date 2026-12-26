// Le million de cartes à collectionner (21/12/2026, demande de Maxime : « inspire-toi de WikiMasters avec un onglet
// collection »). Maquettes : planches 152 (le million, 10 raretés), 153 (onglet Collection) et 154 (pochettes).
//
// Cette partie est la LOGIQUE pure (sans réseau, sans écran), testée dans test/cartes_collection_test.dart :
//  • les 10 raretés (même courbe que WikiMasters) et le tirage d'une rareté ;
//  • l'arrivée des pochettes : une toutes les 6 h, 3 au maximum en attente, + des pochettes bonus ;
//  • la collection : cartes gagnées, doubles changés tout seuls en poussière d'étoile, achat d'une carte précise ;
//  • les 118 éléments (21/12, demande de Maxime) : le tableau périodique devient la 6e catégorie de cartes. Chaque
//    élément est une carte « Supernova » (rareté 10, au-dessus de Légendaire) qui sort parfois d'une pochette.
//
// Les cartes elles-mêmes sont fabriquées par le robot gratuit « Fabriquer les cartes » (.github/workflows/cartes.yml)
// et rangées dans la Release GitHub « cartes » : index.json + morceaux {album}-{rareté}-{k}.json.gz de 2 000 cartes.
// L'appli ne télécharge que le petit morceau de la carte tirée (cartes_reseau.dart).

import 'dart:convert';
import 'dart:math' as math;

import 'package:crypto/crypto.dart' show md5;

import '../../langues.dart' show trPour;
import '../elements_traduits.dart';
import 'musee.dart';

/// Les 10 raretés, de Commune (0) à Légendaire (9). Nombre de cartes sur 1 000 000 (= chance de tirage).
const List<int> cartesParRarete = [754429, 104379, 60013, 36286, 20067, 14508, 6030, 2705, 999, 584];

/// Noms des raretés ; la 11e (n° 10), « Supernova », est celle des 118 éléments.
const List<String> nomsRaretes = [
  'Commune', 'Peu commune', 'Assez rare', 'Rare', 'Très rare', 'Super rare', 'Épique', 'Ultra rare', 'Mythique', 'Légendaire',
  'Supernova'
];

/// Couleurs des raretés (planche 152) ; Supernova : cyan (le cadre de la carte est un dégradé irisé).
const List<int> couleursRaretes = [
  0xFF8E8C99, 0xFF12A37F, 0xFF0FA3A3, 0xFF1E8FE0, 0xFF3D5AFE, 0xFF8A4CF0, 0xFFC03BD6, 0xFFF0466B, 0xFFFF7A1A, 0xFFE0A800,
  0xFF00B8D9
];

/// Rareté des cartes des éléments, et leur catégorie.
const int rareteMega = 10;
const String albumElements = 'elements';

/// Les 5 albums du million (la 6e catégorie, les 118 éléments, est à part : cartes Supernova).
const List<String> albums = ['decouvertes', 'savants', 'vivant', 'ciel', 'matiere'];

/// Poussière d'étoile donnée par un double, selon la rareté : il est changé tout seul (Maxime, 23/12).
const List<int> poussiereDoubleCarte = [1, 2, 3, 5, 10, 20, 40, 80, 150, 300, 600];

/// Prix d'une carte précise, choisie dans « Toutes les cartes » (Maxime, 23/12 : « n'importe quelle carte, un peu plus cher
/// qu'en gros »). Une Commune coûte 25, contre 15 à 20 la carte dans un lot, puis le prix monte avec la rareté ; choisir une
/// Légendaire coûte à peu près ce qu'il faut dépenser en lots pour en voir une au hasard.
/// Les Supernova (éléments) ne sont pas dans les lots : on les achète une par une, très cher (Maxime, 23/12).
const List<int> prixCarte = [25, 50, 100, 200, 400, 800, 1600, 3200, 10000, 27000, 100000];

/// Cartes Supernova : une pochette sur 1 000 en contient une, soit 0,02 % par carte, trois fois moins qu'une Légendaire
/// (0,058 %) (Maxime, 23/12 ; avant : une sur 400, et au début une sur 25). L'élément est pris parmi ceux qui manquent, les plus
/// abondants sur Terre plus souvent.
const double chanceMegaParPochette = 1 / 1000;

/// Rythme des pochettes (21/12, avant : 3 h et 4) : une toutes les 6 h, 3 au maximum en attente. La réserve est pleine
/// en 18 h : qui vient une fois par jour, même un peu plus tôt que la veille, trouve toujours 3 pochettes ; qui vient
/// matin, midi et soir en trouve une à chaque fois.
const Duration intervallePochette = Duration(hours: 6);
const int pochettesMaxEnAttente = 3;
const int cartesParPochette = 5;
const int tailleVitrine = 4; // « Mes plus rares » : les 4 plus rares, choisies toutes seules

/// Tire une rareté avec la courbe des 10 raretés (r = nombre entre 0 et 1).
int rareteTiree(double r) {
  var seuil = r * 1000000;
  for (var k = 9; k >= 0; k--) {
    if (seuil < cartesParRarete[k]) return k;
    seuil -= cartesParRarete[k];
  }
  return 0;
}

/// La chance qu'une carte d'une pochette soit de cette rareté (même calcul que [rareteTiree]).
double chanceRarete(int r) {
  const mega = chanceMegaParPochette / cartesParPochette;
  if (r >= rareteMega) return mega;
  final part = r > 0 ? cartesParRarete[r] / 1000000 : 1 - cartesParRarete.skip(1).fold(0, (s, n) => s + n) / 1000000;
  return part * (1 - mega);
}

/// Une carte (format compact des morceaux du robot, voir .github/scripts/cartes_robot.py).
class CarteCollection {
  final Map<String, Object?> d;
  final String album;
  final int rarete;
  CarteCollection(this.d, this.album, this.rarete);

  String get id => d['q'] as String? ?? '';
  int get numero => (d['n'] as num?)?.toInt() ?? 0;

  /// Nom dans la langue. En français : celui de la carte (relu par le robot), puis celui lu en ligne. Ailleurs : celui
  /// lu en ligne (traduireCartes). À défaut le nom scientifique ; l'anglais ne sert que s'il n'y a rien d'autre
  /// (nom propre d'une personne, d'une étoile, d'un satellite).
  String nom(String langue) {
    if (_element(nomsElements, langue) case final e?) return _majuscule(e, langue);
    final lu = (d['ln'] as Map?)?[langue] as String?;
    final fr = d['fr'] as String?, en = d['en'] as String?, sc = d['sc'] as String?;
    final choix = switch (langue) { 'fr' => [fr, lu, sc, en], 'en' => [lu, en, sc, fr], _ => [lu, sc, en, fr] };
    final n = choix.where((x) => x != null && x.isNotEmpty).firstOrNull;
    return n == null ? id : (n == sc ? n : apostrophes(_majuscule(n, langue)));
  }

  String? get nomScientifique => d['sc'] as String?;

  /// Élément chimique : son nom ou son usage dans la langue, relus dans l'appli ; null pour les autres cartes.
  String? _element(Map<String, List<String>> textes, String langue) {
    final n = z;
    return n == null || n < 1 || n > 118 ? null : textes[langue]?[n - 1];
  }

  /// Description dans la langue, jamais dans une autre : null si on ne l'a pas.
  String? description(String langue) {
    if (_element(usagesElements, langue) case final e?) return e;
    // « astéroïde », « composé chimique »… : la moitié des cartes a une description toute simple, traduite dans l'appli
    final simple = langue == 'fr' ? null : descriptionSimple(d['d'] as String?, langue);
    if (simple != null) return simple;
    final lue = (d['ld'] as Map?)?[langue] as String?;
    final t = switch (langue) { 'fr' => d['d'] as String? ?? lue, 'en' => lue ?? d['de'] as String?, _ => lue };
    return t == null ? null : apostrophes(t);
  }

  /// Garde le nom et la description lus en ligne dans une langue (gardés avec la carte dans la collection).
  void retenirLangue(String langue, {String? nom, String? description}) {
    if (nom != null && nom.isNotEmpty) d['ln'] = {...?(d['ln'] as Map?), langue: nom};
    if (description != null && description.isNotEmpty) d['ld'] = {...?(d['ld'] as Map?), langue: description};
  }

  /// Le nom et la description de cette langue ont-ils déjà été demandés en ligne ?
  bool connaitLangue(String langue) => (d['lq'] as List?)?.contains(langue) == true;
  void marquerLangue(String langue) => d['lq'] = [...?(d['lq'] as List?), langue];

  /// Les textes que personne n'a écrits dans cette langue ont-ils déjà été traduits par le téléphone ?
  bool texteTraduit(String langue) => (d['lt'] as List?)?.contains(langue) == true;
  void marquerTexte(String langue) => d['lt'] = [...?(d['lt'] as List?), langue];

  /// Oublie ce qui a été lu en ligne (noms, descriptions, résumés), pour le relire.
  void oublierLangues() => d.removeWhere((k, _) => const {'ln', 'ld', 'lq', 'lt'}.contains(k) || k.startsWith('r_') || k.startsWith('w_'));

  /// Découverte ou substance gagnée quand elle n'avait encore qu'un nom anglais (avant le 22/12/2026).
  bool get nomAnglais {
    final fr = (d['fr'] as String? ?? '').toLowerCase(), en = (d['en'] as String? ?? '').toLowerCase();
    return const {'decouvertes', 'matiere'}.contains(album) && (fr.isEmpty || fr == en && titreWikipediaFr == null) || en.startsWith('name ');
  }

  /// Identifiant Wikidata (Q…) : celui de la carte, ou celui retenu pour une carte d'élément (« el:79 »).
  String? get wikidataId => id.startsWith('Q') ? id : d['qid'] as String?;

  /// Élément chimique : numéro atomique (cartes Supernova), sinon null.
  int? get z => (d['z'] as num?)?.toInt();

  /// Molécule à dessiner (robot des images), ou null.
  String? get molecule => d['mol'] as String?;

  /// Règle de Maxime (23/12/2026) : l'image montre le sujet de la carte, sinon pas d'image. Les cartes gagnées avant ont
  /// encore une image LIÉE (université du savant, observatoire, espèce voisine) : on ne la montre plus. Seuls les
  /// éléments en gardent une, choisie par Maxime (la personne ou le lieu qui a donné son nom à l'élément).
  String? get _imageLiee => album == albumElements ? d['im2'] as String? : null;

  /// La carte d'élément montre ce qui lui a donné son nom : de quoi il s'agit, à écrire sur la carte. Sinon null.
  (String, String)? lienImage(String langue) {
    final l = d['li'] as List?;
    if (l == null || l.length < 4 || (d['img'] as String? ?? '').isNotEmpty || (_imageLiee ?? '').isEmpty) return null;
    final nom = (langue == 'fr' ? (l[2] ?? l[3]) : (l[3] ?? l[2])) as String?;
    return nom == null ? null : (l[0] as String, _majuscule(nom, langue));
  }

  /// Adresse de l'image (Commons en 960 px de large, ou photo iNaturalist), ou null.
  String? get image {
    var i = d['img'] as String?;
    if (i == null || i.isEmpty) i = _imageLiee;
    if (i == null || i.isEmpty) return null;
    return i.startsWith('c:') ? adresseCommons(i.substring(2), 960) : i;
  }

  /// La même image en plus petit (grilles) : moins de données, défilement plus rapide.
  String? get vignette {
    final f = _fichierCommons;
    return f != null ? adresseCommons(f, 500) : image?.replaceFirst('/large.', '/medium.');
  }

  String? get _fichierCommons {
    var i = d['img'] as String?;
    if (i == null || i.isEmpty) i = _imageLiee;
    return i != null && i.startsWith('c:') ? i.substring(2) : null;
  }

  /// Adresse de secours d'une image Commons : la page de redirection, plus lente mais qui accepte tous les fichiers
  /// (photos plus petites que la taille demandée, formats rares).
  String? get imageSecours {
    final f = _fichierCommons;
    return f == null ? null : 'https://commons.wikimedia.org/wiki/Special:FilePath/${Uri.encodeComponent(f)}?width=500';
  }

  /// Crédit de la photo (iNaturalist) ; pour Commons, l'auteur est sur la page du fichier.
  String? get credit {
    final vraie = (d['img'] as String? ?? '').isNotEmpty;
    final i = vraie ? d['img'] as String? : _imageLiee;
    if (i == null || i.isEmpty) return null;
    return d[vraie ? 'cr' : 'cr2'] as String? ?? (i.startsWith('c:') ? 'Wikimedia Commons' : null);
  }
  String? get titreWikipediaFr => d['wf'] as String?;
  String? get titreWikipediaEn => d['we'] as String?;
  int? get annee => (d['y'] as num?)?.toInt();
  int? get anneeFin => (d['y2'] as num?)?.toInt();
  int? get lecturesParAn => (d['lu'] as num?)?.toInt();
  int? get observations => (d['obs'] as num?)?.toInt();
  String? get groupe => d['g'] as String?; // vivant : Aves, Mammalia, Plantae…
  bool get disparue => d['ext'] == true;

  Map<String, Object?> versJson() => {'a': album, 'r': rarete, 'd': d};
  static CarteCollection depuisJson(Map<String, Object?> j) =>
      CarteCollection(Map<String, Object?>.from(j['d'] as Map), j['a'] as String, (j['r'] as num).toInt());
}

/// Adresse directe d'un fichier Wikimedia Commons réduit à [largeur] pixels. Commons range ses fichiers selon le MD5 de
/// leur nom et n'accepte que certaines largeurs (330, 500, 960…). Sans redirection : plus rapide, et lisible par le site.
String adresseCommons(String fichier, int largeur) {
  var nom = fichier.trim().replaceAll(' ', '_');
  if (nom.isNotEmpty) nom = nom[0].toUpperCase() + nom.substring(1);
  final h = md5.convert(utf8.encode(nom)).toString();
  final n = Uri.encodeComponent(nom), ext = nom.split('.').last.toLowerCase();
  final fin = switch (ext) {
    'svg' => '${largeur}px-$n.png',
    'tif' || 'tiff' => 'lossy-page1-${largeur}px-$n.jpg',
    _ => '${largeur}px-$n',
  };
  return 'https://upload.wikimedia.org/wikipedia/commons/thumb/${h[0]}/${h.substring(0, 2)}/$n/$fin';
}

/// Descriptions les plus fréquentes des cartes (comptées sur le million) → texte de l'appli déjà traduit.
const Map<String, String> _descriptionsSimples = {
  'astéroïde': 'Astéroïde',
  'astéroïde de la ceinture principale d’astéroïdes': 'Astéroïde entre Mars et Jupiter',
  'astéroïde de la ceinture principale': 'Astéroïde entre Mars et Jupiter',
  'astéroïde de la ceinture d’astéroïdes principale': 'Astéroïde entre Mars et Jupiter',
  'astéroïde de la ceinture de Kuiper': 'Petit monde glacé au-delà de Neptune',
  'objet transneptunien': 'Petit monde glacé au-delà de Neptune',
  'transneptunien': 'Petit monde glacé au-delà de Neptune',
  'cubewano': 'Petit monde glacé au-delà de Neptune',
  'petit corps glacé au-delà de Neptune': 'Petit monde glacé au-delà de Neptune',
  'astéroïde troyen de Jupiter': 'Astéroïde troyen de Jupiter',
  'troyen de Jupiter': 'Astéroïde troyen de Jupiter',
  'galaxie': 'Galaxie',
  'étoile': 'Étoile',
  'comète': 'Comète',
  'comète du système solaire': 'Comète',
  'météorite': 'Météorite',
  'exoplanète': 'Planète d’une autre étoile',
  'planète extrasolaire': 'Planète d’une autre étoile',
  'constellation': 'Constellation',
  'amas d’étoiles': 'Amas d’étoiles',
  'amas stellaire': 'Amas d’étoiles',
  'amas de galaxies': 'Amas de galaxies',
  'groupe de galaxies': 'Amas de galaxies',
  'satellite artificiel': 'Satellite artificiel',
  'satellite artificiel soviétique': 'Satellite artificiel soviétique',
  'satellite artificiel russe': 'Satellite artificiel russe',
  'satellite de télécommunications': 'Satellite de télécommunications',
  'composé chimique': 'Composé chimique',
  'minéral': 'Minéral',
  'médicament': 'Médicament',
  'pierre précieuse': 'Pierre précieuse',
  'protéine': 'Protéine',
  'chercheur': 'chercheur',
  'chercheuse': 'chercheur',
  'théorème mathématique': 'Théorème',
};

/// Une description toute simple dans la langue, null si elle n'est pas de celles-là.
String? descriptionSimple(String? francais, String langue) {
  if (francais == null) return null;
  final cle = _descriptionsSimples[apostrophes(francais)] ?? _descriptionsSimples[apostrophes(francais).toLowerCase()];
  return cle == null ? null : trPour(langue, cle);
}

String _majuscule(String s, String langue) => s.isEmpty ? s : (langue == 'tr' && s[0] == 'i' ? 'İ' : s[0].toUpperCase()) + s.substring(1);

/// Une carte gagnée, et quand elle est arrivée.
class Possedee {
  final CarteCollection carte;
  final String depuis; // 2026-12-21T16:40
  const Possedee(this.carte, this.depuis);
}

/// Résultat de l'ouverture d'une pochette : les cartes dans l'ordre où on les retourne (la plus rare en dernier),
/// lesquelles sont nouvelles, et la poussière rendue par les doubles.
class Ouverture {
  final List<CarteCollection> cartes;
  final List<bool> nouvelles;
  final int poussiere;
  const Ouverture(this.cartes, this.nouvelles, this.poussiere);
}

class Collection {
  final Map<String, Possedee> cartes = {};
  int poussiere = 0;
  Musee musee = Musee();

  /// Petites choses en plus gardées avec la collection (jour de la pochette bonus…).
  final Map<String, Object?> extra = {};

  /// Pochettes en attente (sans compter celles qui arrivent avec le temps) et heure de la dernière arrivée.
  int pochettesEnAttente = 3; // trois pochettes de bienvenue, pour commencer une vraie collection dès le premier jour
  DateTime? derniereArrivee;

  /// Pochettes bonus (série de jours, jeux du jour finis) : à part, pour ne jamais en perdre ni bloquer l'arrivée des autres.
  int pochettesBonus = 0;
  int get pochettesAOuvrir => pochettesEnAttente + pochettesBonus;
  int pochettesOuvertes = 0;

  int get total => cartes.length;

  /// Met [nouvelle] à la place d'une carte retirée du jeu (même date).
  void remplacer(CarteCollection ancienne, CarteCollection nouvelle) {
    final p = cartes.remove(ancienne.id);
    if (p != null) cartes[nouvelle.id] = Possedee(nouvelle, p.depuis);
    final rang = musee.places.indexWhere((x) => x?.id == ancienne.id);
    if (rang >= 0) musee.places[rang] = Exposee(nouvelle.id, musee.places[rang]!.depuis, musee.places[rang]!.rapporte);
  }

  /// Numéros atomiques des éléments gagnés (cartes Supernova).
  Set<int> get elementsGagnes => {for (final p in cartes.values) if (p.carte.album == albumElements && p.carte.z != null) p.carte.z!};

  /// Les cartes les plus rares (pour l'aperçu de l'onglet Jouer et « Mes plus rares »).
  List<Possedee> plusRares([int n = tailleVitrine]) => (cartes.values.toList()
        ..sort((a, b) => b.carte.rarete != a.carte.rarete ? b.carte.rarete.compareTo(a.carte.rarete) : a.carte.numero.compareTo(b.carte.numero)))
      .take(n)
      .toList();

  /// Une pochette contient-elle une carte Supernova ? (r = nombre entre 0 et 1).
  bool megaDansPochette(double r) => r < chanceMegaParPochette;

  /// Choisit l'élément d'une carte Supernova : parmi ceux qui manquent, au hasard pondéré par [poids]
  /// (118 poids, dans l'ordre des numéros atomiques) ; quand tout est gagné, n'importe lequel (un double).
  int choisirElement(double r, List<int> poids) {
    final gagnes = elementsGagnes;
    final candidats = [for (var z = 1; z <= 118; z++) if (!gagnes.contains(z)) z];
    if (candidats.isEmpty) return 1 + (r * 118).floor().clamp(0, 117);
    final total = candidats.fold<int>(0, (s, z) => s + poids[z - 1]);
    var t = r * total;
    for (final z in candidats) {
      t -= poids[z - 1];
      if (t < 0) return z;
    }
    return candidats.last;
  }
  int combien(int rarete) => cartes.values.where((p) => p.carte.rarete == rarete).length;
  int dansAlbum(String album) => cartes.values.where((p) => p.carte.album == album).length;

  /// Met à jour les pochettes arrivées avec le temps (une toutes les 6 h, 3 au maximum en attente).
  void avancer(DateTime maintenant) {
    final dep = derniereArrivee;
    if (dep == null || dep.isAfter(maintenant)) {
      derniereArrivee = maintenant; // dans le futur : gardée d'un téléphone dont l'heure était en avance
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

  /// Pochettes bonus gagnées (jeux du jour, série de jours).
  void bonus([int n = 1]) => pochettesBonus += n;

  /// Met des cartes tirées dans la collection ; un double devient tout de suite de la poussière. La plus rare est mise en dernier.
  Ouverture ajouter(List<CarteCollection> tirees, DateTime maintenant) {
    final o = prevoir(tirees);
    final quand = maintenant.toIso8601String().substring(0, 16);
    for (final (i, c) in o.cartes.indexed) {
      if (o.nouvelles[i]) cartes[c.id] = Possedee(c, quand);
    }
    poussiere += o.poussiere;
    return o;
  }

  /// Ce que [ajouter] donnera pour ces cartes, sans rien ranger : la plus rare en dernier, et lesquelles sont nouvelles.
  Ouverture prevoir(List<CarteCollection> tirees) {
    final ordre = [...tirees]..sort((a, b) => a.rarete.compareTo(b.rarete));
    final vues = <String>{};
    final nouvelles = [for (final c in ordre) vues.add(c.id) && !cartes.containsKey(c.id)];
    var rendue = 0;
    for (final (i, c) in ordre.indexed) {
      if (!nouvelles[i]) rendue += poussiereDoubleCarte[c.rarete];
    }
    return Ouverture(ordre, nouvelles, rendue);
  }

  /// Range les cartes d'une pochette ouverte, et compte cette pochette.
  Ouverture ranger(List<CarteCollection> tirees, DateTime maintenant) {
    final o = ajouter(tirees, maintenant);
    // d'abord celles qui arrivent avec le temps : leur réserve se vide, la suivante peut arriver
    if (pochettesEnAttente > 0) {
      pochettesEnAttente--;
    } else if (pochettesBonus > 0) {
      pochettesBonus--;
    }
    pochettesOuvertes++;
    return o;
  }

  bool peutAcheterCarte(int rarete) => poussiere >= prixCarte[rarete];

  /// Achète une carte précise. false si on l'a déjà ou s'il manque de la poussière.
  bool acheterCarte(CarteCollection c, DateTime maintenant) {
    if (cartes.containsKey(c.id) || !peutAcheterCarte(c.rarete)) return false;
    poussiere -= prixCarte[c.rarete];
    cartes[c.id] = Possedee(c, maintenant.toIso8601String().substring(0, 16));
    return true;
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
        'c': [for (final p in cartes.values) {...p.carte.versJson(), 't': p.depuis}],
        'po': poussiere,
        'pa': pochettesEnAttente,
        'pb': pochettesBonus,
        'da': derniereArrivee?.toUtc().toIso8601String(),
        'ou': pochettesOuvertes,
        'mu': museeVersJson(musee),
        'ex': extra,
      });

  /// [siAbime] est appelé quand le texte est illisible.
  static Collection depuisTexte(String? s, {void Function()? siAbime}) {
    final col = Collection();
    if (s == null || s.isEmpty) return col;
    try {
      final j = jsonDecode(s) as Map<String, Object?>;
      for (final o in (j['c'] as List? ?? const [])) {
        final m = Map<String, Object?>.from(o as Map);
        final c = CarteCollection.depuisJson(m);
        col.cartes[c.id] = Possedee(c, m['t'] as String? ?? '');
        // doubles gardés avant le 23/12/2026 : changés en poussière
        col.poussiere += (((m['x'] as num?)?.toInt() ?? 1) - 1) * poussiereDoubleCarte[c.rarete];
      }
      col.poussiere += (j['po'] as num?)?.toInt() ?? 0;
      col.pochettesEnAttente = (j['pa'] as num?)?.toInt() ?? 1;
      col.pochettesBonus = (j['pb'] as num?)?.toInt() ?? 0;
      final da = j['da'] as String?;
      col.derniereArrivee = da == null ? null : DateTime.tryParse(da)?.toLocal();
      col.pochettesOuvertes = (j['ou'] as num?)?.toInt() ?? 0;
      col.musee = museeDepuisJson(j['mu']);
      if (j['ex'] is Map) col.extra.addAll(Map<String, Object?>.from(j['ex'] as Map));
    } catch (_) {
      siAbime?.call(); // on garde ce qui a pu être lu plutôt que de planter
    }
    return col;
  }
}

/// Même apostrophe partout : « l’eau », pas « l'eau » (les textes de Wikipédia et Wikidata mélangent les deux).
String apostrophes(String s) => s.replaceAllMapped(_apostrophe, (m) => '’');
final RegExp _apostrophe = RegExp(r"(?<=\p{L})'(?=\p{L})", unicode: true);

String _plat(String s) {
  const de = 'àâäáãåçéèêëíìîïñóòôöõúùûüýÿœæ', vers = 'aaaaaaceeeeiiiinooooouuuuyyoa';
  final b = StringBuffer();
  for (final ch in s.toLowerCase().replaceAll('’', "'").split('')) {
    final i = de.indexOf(ch);
    b.write(i >= 0 ? vers[i] : ch);
  }
  return b.toString();
}
