// Téléchargement des cartes à collectionner (21/12/2026), gratuit :
//  • index.json et morceaux {album}-{rareté}-{k}.json.gz (robots des cartes), copiés dans le dossier cartes/ du site ;
//  • un morceau (2 000 cartes, 20 à 90 Ko) n'est téléchargé que quand on tire une carte dedans, puis gardé 60 jours ;
//  • le résumé « En bref » est lu sur Wikipédia dans la langue de la personne, à l'ouverture de la fiche.
// La collection elle-même est gardée sur le téléphone (fichier), sans compte.

import 'dart:async';
import 'dart:collection' show ListBase;
import 'dart:convert';
import 'dart:io' show File;
import 'dart:math' as math;

import 'package:archive/archive.dart' show GZipDecoder;
import 'package:flutter/foundation.dart';
import 'package:flutter_cache_manager/flutter_cache_manager.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../memoire.dart' show enteteImages;
import '../../reglages.dart' show surSite;
import '../../traducteur.dart';
import '../elements.dart';
import '../raretes.dart' show rareteDe;
import 'collection.dart';
import 'infos_cartes.dart' show referencesDe;
import 'photos_elements.dart';

/// Adresse des cartes : la copie publiée avec le site (site.yml), toujours complète et remplacée d'un seul coup.
/// Sur le site lui-même : le dossier à côté de la page.
String adresseCartes =
    surSite ? Uri.base.resolve('../cartes/').toString() : 'https://jd136413-lab.github.io/Application-science/cartes/';

/// Secours si le site ne répond pas (Android seulement : un navigateur n'a pas le droit de lire une Release GitHub).
const String _adresseSecours = 'https://github.com/jd136413-lab/Application-science/releases/download/cartes/';

final CacheManager _cache = CacheManager(Config('novastem_cartes', stalePeriod: const Duration(days: 60), maxNrOfCacheObjects: 400));

/// Index du million : album → rareté → (cartes, morceaux).
class IndexCartes {
  final String version;
  final Map<String, Map<int, (int, int)>> albums;
  IndexCartes(this.version, this.albums);

  int cartesDe(String album, int rarete) => albums[album]?[rarete]?.$1 ?? 0;

  static IndexCartes lire(Map<String, Object?> j) {
    final a = <String, Map<int, (int, int)>>{};
    (j['albums'] as Map).forEach((album, m) {
      a[album as String] = {
        for (final e in (m as Map).entries)
          int.parse(e.key as String): (((e.value as Map)['cartes'] as num).toInt(), ((e.value as Map)['morceaux'] as num).toInt())
      };
    });
    return IndexCartes(j['version'] as String? ?? '', a);
  }
}

IndexCartes? _index;
final Map<String, List<Map<String, Object?>>> _morceaux = {};

Future<List<int>> _telecharger(String nom, {bool frais = false, String version = ''}) async {
  // la version de l'index dans l'adresse : quand le robot met des cartes à jour (photos en plus…), le
  // téléphone retélécharge les morceaux au lieu de garder les anciens 60 jours
  final url = version.isEmpty ? '$adresseCartes$nom' : '$adresseCartes$nom?v=$version';
  if (frais) await _cache.removeFile(url);
  try {
    return await (await _cache.getSingleFile(url, headers: enteteImages)).readAsBytes();
  } catch (_) {
    if (kIsWeb) rethrow;
    return (await _cache.getSingleFile('$_adresseSecours$nom', headers: enteteImages)).readAsBytes();
  }
}

/// Index des cartes (petit fichier relu une fois par jour pour suivre les mises à jour du robot).
Future<IndexCartes> indexCartes() async {
  if (_index != null) return _index!;
  final p = await SharedPreferences.getInstance();
  final dernier = p.getString('cartes_index_jour') ?? '';
  final aujourdhui = DateTime.now().toIso8601String().substring(0, 10);
  final vieux = dernier.isEmpty || DateTime.now().difference(DateTime.parse(dernier)).inDays >= 1;
  final octets = await _telecharger('index.json', frais: vieux);
  if (vieux) await p.setString('cartes_index_jour', aujourdhui);
  return _index = IndexCartes.lire(jsonDecode(utf8.decode(octets)) as Map<String, Object?>);
}

Future<List<Map<String, Object?>>> _morceau(String album, int rarete, int k) async {
  final nom = '$album-$rarete-$k.json.gz';
  final m = _morceaux[nom];
  if (m != null) return m;
  // demandé par plusieurs cartes à la fois (écran « Toutes les cartes ») : un seul téléchargement
  return _enRoute[nom] ??= _lireMorceau(nom).whenComplete(() {
    _enRoute.remove(nom); // sans « => » : rendre ce Future à whenComplete le ferait s'attendre lui-même, sans fin
  });
}

final Map<String, Future<List<Map<String, Object?>>>> _enRoute = {};

Future<List<Map<String, Object?>>> _lireMorceau(String nom) async {
  final brut = GZipDecoder().decodeBytes(await _telecharger(nom, version: (await indexCartes()).version));
  final liste = [for (final o in jsonDecode(utf8.decode(brut)) as List) Map<String, Object?>.from(o as Map)];
  if (_morceaux.length > 30) _morceaux.remove(_morceaux.keys.first);
  return _morceaux[nom] = liste;
}

/// Les cartes d'un morceau, dans l'ordre (écran « Toutes les cartes »). Les 118 éléments : une seule liste.
Future<List<CarteCollection>> cartesDuMorceau(String album, int rarete, int k) async {
  if (album == albumElements) {
    if (_elements case final l?) return l;
    final l = [for (final e in elements) await carteElement(e.z)];
    // photos pas toutes connues (réseau coupé) : on redemandera la prochaine fois
    return (await lirePhotosElements()).length == elements.length ? _elements = l : l;
  }
  await _morceau(album, rarete, k);
  return cartesEnMemoire(album, rarete, k)!;
}

List<CarteCollection>? _elements;

/// Le même morceau s'il est déjà en mémoire, sinon null.
List<CarteCollection>? cartesEnMemoire(String album, int rarete, int k) {
  if (album == albumElements) return _elements;
  final m = _morceaux['$album-$rarete-$k.json.gz'];
  if (m == null) return null;
  return _VueMorceau(m, album, rarete, k, _index?.version ?? '');
}

/// Noms et descriptions lus en ligne pour les cartes que l'on regarde sans les avoir (« Toutes les cartes »).
final Map<Object?, Map<String, Object?>> _languesVues = {};
final Map<CarteCollection, Completer<void>> _aLire = {};
Timer? _lecture;

/// Lit le nom d'une carte affichée dans « Toutes les cartes ». Les cartes visibles sont demandées ensemble.
Future<void> lireNomVisible(CarteCollection c, String langue) {
  if (langue == 'fr' || c.connaitLangue(langue) || c.z != null) return Future.value();
  final fini = _aLire[c] ??= Completer<void>();
  _lecture ??= Timer(const Duration(milliseconds: 250), () async {
    _lecture = null;
    final lot = Map.of(_aLire);
    _aLire.clear();
    await traduireCartes(lot.keys, langue, textes: false);
    if (_languesVues.length > 2000) _languesVues.clear();
    for (final MapEntry(key: c, value: fini) in lot.entries) {
      _languesVues[c.d['q']] = {for (final e in c.d.entries) if (_cleLocale(e.key) && e.key != 'mk' && e.key != 'mv') e.key: e.value};
      fini.complete();
    }
  });
  return fini.future;
}

/// Vue d'un morceau : fabrique chaque carte seulement quand on la demande.
class _VueMorceau extends ListBase<CarteCollection> {
  final List<Map<String, Object?>> m;
  final String album, version;
  final int rarete, k;
  _VueMorceau(this.m, this.album, this.rarete, this.k, this.version);
  @override
  int get length => m.length;
  @override
  set length(int n) => throw UnsupportedError('liste en lecture seule');
  @override
  CarteCollection operator [](int i) => CarteCollection({...m[i], ...?_languesVues[m[i]['q']], 'mk': k, 'mv': version}, album, rarete);
  @override
  void operator []=(int i, CarteCollection c) => throw UnsupportedError('liste en lecture seule');
}

/// Tire une carte d'une rareté donnée, tous albums mélangés (ou dans un album), en évitant si possible [eviter].
Future<CarteCollection> tirerCarte(math.Random hasard, int rarete, {String? album, Set<String> eviter = const {}}) async {
  final idx = await indexCartes();
  final choix = album != null ? [album] : albums;
  final poids = [for (final a in choix) idx.cartesDe(a, rarete)];
  final total = poids.fold(0, (s, v) => s + v);
  if (total == 0) throw StateError('aucune carte de rareté $rarete');
  for (var essai = 0; essai < 6; essai++) {
    // l'album, puis le morceau, au prorata du nombre de cartes : chaque carte a la même chance
    var t = hasard.nextInt(total), i = 0;
    while (t >= poids[i]) {
      t -= poids[i];
      i++;
    }
    final a = choix[i];
    final k = t ~/ 2000;
    final cartes = await _morceau(a, rarete, k);
    // mk / mv : morceau et version d'où vient la carte (pour lui ajouter plus tard les infos du robot)
    final c = {...cartes[hasard.nextInt(cartes.length)], 'mk': k, 'mv': idx.version};
    final carte = CarteCollection(c, a, rarete);
    if (!eviter.contains(carte.id) || essai == 5) return carte;
  }
  throw StateError('inaccessible');
}

/// Tire les cartes d'un lot dans une catégorie, une par rareté de [raretes]. Des cartes que la personne n'a pas ([eviter]),
/// toutes différentes, tant qu'il en reste. Jusqu'à 25 cartes viennent du même morceau : un lot de 100 ne télécharge
/// qu'une douzaine de petits fichiers.
Future<List<CarteCollection>> tirerLot(math.Random hasard, List<int> raretes, String album, {Set<String> eviter = const {}}) async {
  final idx = await indexCartes();
  final pris = <String>{}, sortie = <CarteCollection>[];
  for (final r in raretes.toSet()) {
    var reste = raretes.where((x) => x == r).length;
    final total = idx.cartesDe(album, r);
    if (total == 0) throw StateError('aucune carte de rareté $r dans $album');
    for (var essai = 0; reste > 0; essai++) {
      final k = hasard.nextInt(total) ~/ 2000;
      final m = await _morceau(album, r, k);
      // après 6 morceaux sans assez de nouvelles, des doubles
      final rangs = [for (var i = 0; i < m.length; i++) if (essai >= 6 || !eviter.contains(m[i]['q']) && !pris.contains(m[i]['q'])) i]..shuffle(hasard);
      for (final i in rangs.take(math.min(reste, 25))) {
        final c = CarteCollection({...m[i], 'mk': k, 'mv': idx.version}, album, r);
        pris.add(c.id);
        sortie.add(c);
        reste--;
      }
    }
  }
  return sortie;
}

/// Données propres au téléphone, jamais remplacées par celles du robot (noms lus dans la langue, résumés…).
bool _cleLocale(String k) => const {'ln', 'ld', 'lq', 'lt', 'lx', 'mk', 'mv'}.contains(k) || k.startsWith('w_') || k.startsWith('r_');

/// Cherche une carte dans une rareté : dans le morceau [k] s'il est connu, sinon par dichotomie sur le numéro (les
/// morceaux sont rangés par numéro), puis dans les deux morceaux voisins (les numéros bougent un peu d'une version à l'autre).
Future<(Map<String, Object?>, int)?> _chercherCarte(CarteCollection c, int rarete, int? k, int nb) async {
  final vus = <int>{};
  Future<(Map<String, Object?>, int)?> dans(int m) async {
    if (m < 0 || m >= nb || !vus.add(m)) return null;
    final x = (await _morceau(c.album, rarete, m)).where((x) => x['q'] == c.id).firstOrNull;
    return x == null ? null : (x, m);
  }

  if (k != null) {
    if (await dans(k) case final r?) return r;
  }
  var bas = 0, haut = nb - 1, ici = 0;
  while (bas <= haut) {
    ici = (bas + haut) ~/ 2;
    if (await dans(ici) case final r?) return r;
    final premier = ((await _morceau(c.album, rarete, ici)).first['n'] as num?)?.toInt() ?? 0;
    if (c.numero < premier) {
      haut = ici - 1;
    } else {
      bas = ici + 1;
    }
  }
  return await dans(ici - 1) ?? await dans(ici + 1);
}

/// Remplace les données d'une carte par celles du robot. Ce que le robot a retiré (une photo qui n'était pas la bonne)
/// disparaît aussi ; ce que l'appli a ajouté (noms et résumés lus en ligne) reste.
void poserDonnees(Map<String, Object?> d, Map<String, Object?> neuve) {
  d.removeWhere((cle, _) => !_cleLocale(cle) && !neuve.containsKey(cle));
  neuve.forEach((cle, v) {
    if (!_cleLocale(cle)) d[cle] = v;
  });
}

/// Met à jour une carte de la collection avec la dernière version du robot (textes corrigés, infos et photos ajoutées
/// depuis qu'on l'a gagnée). true si changée. [retiree] est appelée si la carte n'existe plus dans aucune rareté.
Future<bool> rafraichirCarte(CarteCollection c, {void Function()? retiree}) async {
  if (c.album == albumElements || !albums.contains(c.album)) return false;
  try {
    final idx = await indexCartes();
    if (idx.version.isEmpty || c.d['mv'] == idx.version) return false;
    int morceaux(int r) => idx.albums[c.album]?[r]?.$2 ?? 0;
    var trouvee = await _chercherCarte(c, c.rarete, (c.d['mk'] as num?)?.toInt(), morceaux(c.rarete));
    if (trouvee == null && retiree != null) {
      // la rareté a pu glisser d'un cran quand elles ont été refaites
      for (final r in [c.rarete - 1, c.rarete + 1]) {
        if (trouvee == null && morceaux(r) > 0) trouvee = await _chercherCarte(c, r, null, morceaux(r));
      }
      if (trouvee == null) {
        retiree();
        return true;
      }
    }
    c.d['mv'] = idx.version;
    if (trouvee == null) return true;
    final (neuve, k) = trouvee;
    c.d['mk'] = k;
    poserDonnees(c.d, neuve);
    return true;
  } catch (_) {
    return false; // pas de réseau : on réessaiera
  }
}

/// Fabrique les 5 cartes d'une pochette (la rareté de chacune suit la courbe des 10 raretés). Si [element] est
/// donné, la 1re carte est la carte Supernova de cet élément.
Future<List<CarteCollection>> tirerPochette(math.Random hasard, {int? element}) async => [
      if (element != null) await carteElement(element),
      for (var i = element == null ? 0 : 1; i < cartesParPochette; i++) await tirerCarte(hasard, rareteTiree(hasard.nextDouble())),
    ];

/// Poids de tirage des éléments qui manquent : les plus abondants sur Terre sortent plus souvent
/// (commun 32, peu commun 16, rare 8, très rare 4, fugace 2, artificiel 1).
final List<int> poidsElements = [for (final e in elements) 32 >> rareteDe(e.z).index];

/// La carte Supernova d'un élément : celle du robot (articles, dates) si on peut la lire, sinon celle fabriquée à
/// partir des données de l'appli ; avec la photo choisie par Maxime.
Future<CarteCollection> carteElement(int z) async {
  final e = elements[z - 1];
  final d = <String, Object?>{'q': 'el:$z', 'z': z, 'sym': e.symbole, 'fr': e.nomFr, 'en': e.nomEn, 'd': e.usageFr, 'de': e.usageEn, 'n': z};
  try {
    final idx = await indexCartes();
    if (idx.cartesDe(albumElements, rareteMega) > 0) {
      for (final c in await _morceau(albumElements, rareteMega, 0)) {
        if ((c['z'] as num?)?.toInt() == z) {
          // le nom et l'usage de l'appli (relus par Maxime) restent prioritaires ; le reste vient du robot
          c.forEach((cle, v) => d.putIfAbsent(cle, () => v));
          d['qid'] = c['q'];
          break;
        }
      }
    }
  } catch (_) {}
  poserPhotoElement(d, z, (await lirePhotosElements())[z]);
  return CarteCollection(d, albumElements, rareteMega);
}

// ------------------------------------------------------------------ la collection sur le téléphone

const String _cleCollection = 'cartes_collection';

Future<File?> _fichier() async {
  if (kIsWeb) return null;
  final d = await getApplicationSupportDirectory();
  return File('${d.path}/cartes_collection.json');
}

/// La collection du téléphone. Si le fichier est abîmé, la copie d'avant ; en dernier recours, ce qui a pu être lu.
Future<Collection> chargerCollection() async {
  final f = await _fichier().then<File?>((f) => f, onError: (_) => null);
  Collection? secours;
  if (f != null) {
    for (final x in [f, File('${f.path}.tmp'), File('${f.path}.avant')]) {
      try {
        if (!await x.exists()) continue;
        var lisible = true;
        final c = Collection.depuisTexte(await x.readAsString(), siAbime: () => lisible = false);
        if (lisible) return c;
        if (secours == null || c.cartes.length > secours.cartes.length) secours = c;
      } catch (_) {}
    }
    if (secours != null) return secours;
  }
  final p = await SharedPreferences.getInstance();
  return Collection.depuisTexte(p.getString(_cleCollection));
}

Future<void> sauverCollection(Collection c) async {
  final texte = c.versTexte();
  try {
    final f = await _fichier();
    if (f != null) {
      final tmp = File('${f.path}.tmp');
      await tmp.writeAsString(texte, flush: true);
      if (await f.exists()) await f.rename('${f.path}.avant'); // la version précédente reste en secours
      await tmp.rename(f.path); // écriture sûre : jamais de fichier à moitié écrit
      return;
    }
  } catch (_) {}
  final p = await SharedPreferences.getInstance();
  await p.setString(_cleCollection, texte);
}

// ------------------------------------------------------------------ noms et résumés dans la langue choisie

/// Va chercher le nom et la description des cartes dans la langue de la personne (gratuit, sans compte) :
/// Wikidata pour les cartes « Q… » (50 par requête), iNaturalist pour les espèces (30 par requête).
/// Gardés avec chaque carte : ensuite, les albums affichent les noms dans la langue sans rien retélécharger.
/// [textes] : traduit aussi sur le téléphone ce que personne n'a écrit dans la langue.
Future<void> traduireCartes(Iterable<CarteCollection> cartes, String langue, {bool textes = true}) async {
  final aFaire = cartes.where((c) => !c.connaitLangue(langue)).toList();
  final wd = [for (final c in aFaire) if (c.wikidataId != null) c];
  final inat = [for (final c in aFaire) if (c.id.startsWith('inat:')) c];
  try {
    for (var i = 0; i < wd.length; i += 50) {
      final lot = wd.sublist(i, math.min(i + 50, wd.length));
      final r = await http.get(
          Uri.parse('https://www.wikidata.org/w/api.php?action=wbgetentities&props=labels|descriptions|sitelinks'
              '&languages=${languesWikidata(langue).join('|')}&sitefilter=${langue}wiki&format=json&origin=*&ids=${lot.map((c) => c.wikidataId).join('|')}'),
          headers: enteteImages).timeout(const Duration(seconds: 10));
      final ent = (jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['entities'] as Map? ?? const {};
      for (final c in lot) {
        c.marquerLangue(langue);
        final e = ent[c.wikidataId] as Map?;
        if (e == null) continue;
        final titre = ((e['sitelinks'] as Map?)?['${langue}wiki'] as Map?)?['title'] as String?;
        if (titre != null) c.d['w_$langue'] = titre;
        c.retenirLangue(langue,
            nom: _dansLaLangue(e['labels'], langue) ?? '', description: _dansLaLangue(e['descriptions'], langue) ?? '');
      }
    }
    for (var i = 0; i < inat.length; i += 30) {
      final lot = inat.sublist(i, math.min(i + 30, inat.length));
      final r = await http.get(
          Uri.parse('https://api.inaturalist.org/v1/taxa/${lot.map((c) => c.id.substring(5)).join(',')}?locale=${_localeEspeces(langue)}&all_names=true'),
          headers: enteteImages).timeout(const Duration(seconds: 10));
      final res = (jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['results'] as List? ?? const [];
      final parId = {for (final t in res) 'inat:${(t as Map)['id']}': t};
      for (final c in lot) {
        c.marquerLangue(langue);
        final t = parId[c.id];
        if (t == null) continue;
        final url = t['wikipedia_url'] as String? ?? '';
        if (url.contains('//$langue.wikipedia.org/wiki/')) {
          c.d['w_$langue'] = Uri.decodeComponent(url.split('/wiki/').last).replaceAll('_', ' ');
          final resume = _sansBalises(t['wikipedia_summary'] as String? ?? '');
          if (resume.isNotEmpty && (langue == 'en' || !sembleAnglais(resume))) c.d['r_$langue'] = resume;
        }
        c.retenirLangue(langue, nom: nomEspece(t, langue, anglais: [c.d['en'] as String?, c.titreWikipediaEn]) ?? '');
      }
    }
    await _traduireReferences(aFaire, langue);
  } catch (_) {
    // pas de réseau : on réessaiera à la prochaine ouverture
  }
  // Une pochette n'attend pas le traducteur du téléphone (son dictionnaire se télécharge peut-être) : passé ce délai,
  // les textes arrivent un peu après.
  if (textes) await _traduireTextes(cartes, langue).timeout(const Duration(seconds: 4), onTimeout: () {});
}

/// Codes à demander à Wikidata, du meilleur au remplaçant : portugais du Brésil, chinois simplifié (« zh » seul est
/// parfois écrit en chinois traditionnel). « mul » : le nom commun à toutes les langues, rangé à part par Wikidata
/// (surtout les noms de personnes) ; en lettres latines, donc pas demandé pour le russe, l'arabe…
List<String> languesWikidata(String langue) => [
      ...switch (langue) { 'pt' => const ['pt-br', 'pt'], 'zh' => const ['zh-hans', 'zh-cn', 'zh'], _ => [langue] },
      if (const {'fr', 'en', 'es', 'pt', 'de', 'it', 'nl', 'pl', 'tr', 'id', 'vi'}.contains(langue)) 'mul',
    ];

String? _dansLaLangue(Object? textes, String langue) {
  if (textes is! Map) return null;
  for (final l in languesWikidata(langue)) {
    final v = (textes[l] as Map?)?['value'] as String?;
    if (v != null && v.isNotEmpty) return v;
  }
  return null;
}

String _localeEspeces(String langue) => switch (langue) { 'pt' => 'pt-BR', 'zh' => 'zh-CN', _ => langue };

/// Nom courant d'une espèce dans [langue] (réponse d'iNaturalist), ou null. Quand il n'existe pas dans la langue,
/// iNaturalist donne le nom anglais : on ne le prend pas.
String? nomEspece(Map espece, String langue, {Iterable<String?> anglais = const []}) {
  final prefere = (espece['preferred_common_name'] as String?)?.trim();
  final noms = [for (final n in espece['names'] as List? ?? const []) if (n is Map && n['locale'] is String && n['is_valid'] != false) n];
  if (noms.isNotEmpty) {
    List<String> dans(bool Function(String) locale) =>
        [for (final n in noms) if (locale(n['locale'] as String)) (n['name'] as String? ?? '').trim()].where((n) => n.isNotEmpty).toList();
    final exacts = dans((l) => l == _localeEspeces(langue));
    final miens = [...exacts, ...dans((l) => l == langue), ...dans((l) => l.startsWith('$langue-'))];
    // le nom préféré d'iNaturalist, sauf s'il vient d'un pays voisin (Portugal, Taïwan) alors qu'on a le bon
    return (exacts.isEmpty ? miens : exacts).where((n) => n.toLowerCase() == prefere?.toLowerCase()).firstOrNull ?? miens.firstOrNull;
  }
  if (prefere == null || prefere.isEmpty) return null;
  final refuses = {for (final a in [espece['english_common_name'] as String?, ...anglais]) a?.trim().toLowerCase()};
  return langue != 'en' && refuses.contains(prefere.toLowerCase()) ? null : prefere;
}

/// Un texte écrit en anglais ? (trois petits mots anglais courants au moins)
bool sembleAnglais(String t) => RegExp(r'\b(?:the|of|and|is|was|with|which)\b', caseSensitive: false).allMatches(t).length >= 3;

/// Ce que Wikidata n'a pas dans la langue (nom d'une découverte ou d'une substance, description) : traduit sur le
/// téléphone, de l'anglais si la carte l'a, sinon du français. Sur le site, ce n'est pas possible : la carte garde son nom et montre son type.
Future<void> _traduireTextes(Iterable<CarteCollection> cartes, String langue) async {
  if (!traductionArticlesPossible || langue == 'fr' || langue == 'en') return;
  for (final c in cartes.where((c) => c.connaitLangue(langue) && !c.texteTraduit(langue)).toList()) {
    final fr = c.d['fr'] as String?, d = c.d['d'] as String?;
    final sansNom = fr != null && const {'decouvertes', 'matiere'}.contains(c.album) && (c.d['ln'] as Map?)?[langue] == null;
    final sansDescription = d != null && c.description(langue) == null;
    if (sansNom || sansDescription) {
      final nom = sansNom ? await traduireArticle(fr, langue, anglais: c.d['en'] as String?) : null;
      final description = sansDescription ? await traduireArticle(d, langue, anglais: c.d['de'] as String?) : null;
      if ((sansNom && nom == fr) && (!sansDescription || description == d) || (sansDescription && description == d && !sansNom)) {
        continue; // traducteur pas encore prêt : à la prochaine ouverture
      }
      c.retenirLangue(langue, nom: nom == fr ? null : nom, description: description == d ? null : description);
    }
    c.marquerTexte(langue);
  }
}

/// Noms dans la langue des choses dont parle la carte (famille d'une espèce, pays et ville d'un savant), gardés dans
/// d['lx'][langue] ; le français et l'anglais sont déjà dans la carte.
Future<void> _traduireReferences(List<CarteCollection> cartes, String langue) async {
  if (langue == 'fr' || langue == 'en') return;
  final ids = {for (final c in cartes) ...referencesDe(c)}.toList();
  final noms = <String, String>{};
  for (var i = 0; i < ids.length; i += 50) {
    final r = await http.get(
        Uri.parse('https://www.wikidata.org/w/api.php?action=wbgetentities&props=labels&languages=${languesWikidata(langue).join('|')}'
            '&format=json&origin=*&ids=${ids.sublist(i, math.min(i + 50, ids.length)).join('|')}'),
        headers: enteteImages).timeout(const Duration(seconds: 10));
    final ent = (jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['entities'] as Map? ?? const {};
    ent.forEach((q, e) {
      final v = _dansLaLangue((e as Map)['labels'], langue);
      if (v != null) noms[q as String] = v;
    });
  }
  for (final c in cartes) {
    final miens = {for (final q in referencesDe(c)) if (noms[q] != null) q: noms[q]!};
    if (miens.isNotEmpty) c.d['lx'] = {...?(c.d['lx'] as Map?), langue: miens};
  }
}

String _sansBalises(String s) => s.replaceAll(RegExp(r'<[^>]*>'), '').replaceAll('&nbsp;', ' ').replaceAll('&amp;', '&').trim();

/// [traduit] : texte de l'article anglais, traduit sur le téléphone.
typedef Resume = ({String texte, bool traduit});

final Map<String, Resume?> _resumes = {};

/// Résumé « En bref », toujours dans la langue de la personne : son article Wikipédia, sinon le résumé d'iNaturalist,
/// sinon l'article anglais (ou français) traduit sur le téléphone. null : l'écran se contente de la description.
Future<Resume?> resumeWikipedia(CarteCollection c, String langue) async {
  final cle = '${c.id}/$langue';
  if (_resumes.containsKey(cle)) return _resumes[cle];
  try {
    await traduireCartes([c], langue);
    final titre = switch (langue) { 'fr' => c.titreWikipediaFr, 'en' => c.titreWikipediaEn, _ => null } ?? c.d['w_$langue'] as String?;
    if (titre != null) {
      final t = await _extrait(langue, titre);
      if (t != null) return _resumes[cle] = (texte: t, traduit: false);
    }
    final rinat = c.d['r_$langue'] as String?;
    if (rinat != null && rinat.isNotEmpty) return _resumes[cle] = (texte: rinat, traduit: false);
    if (!traductionArticlesPossible) return _resumes[cle] = null;
    for (final (l, t) in [('en', c.titreWikipediaEn), ('fr', c.titreWikipediaFr)]) {
      if (t == null || l == langue) continue;
      final ex = await _extrait(l, t, max: 700);
      if (ex == null) continue;
      // null : dictionnaire pas encore téléchargé (il arrive en Wi-Fi) ; on réessaiera à la prochaine ouverture
      final traduit = await traduireVers(ex, de: l, vers: langue).timeout(const Duration(seconds: 8), onTimeout: () => null);
      return traduit == null ? null : _resumes[cle] = (texte: traduit, traduit: true);
    }
    return _resumes[cle] = null;
  } catch (_) {
    return null; // pas de réseau : on réessaiera à la prochaine ouverture
  }
}

/// « En bref » : toute l'introduction de l'article (elle raconte un peu tout : quoi, où, quand, pourquoi c'est
/// important), coupée proprement à la fin d'une phrase vers 1 200 caractères. Sinon le court résumé.
Future<String?> _extrait(String lang, String titre, {int max = 1200}) async {
  try {
    final r = await http.get(
        Uri.parse('https://$lang.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&redirects=1'
            '${lang == 'zh' ? '&variant=zh-cn' : ''}&format=json&formatversion=2&origin=*&titles=${Uri.encodeComponent(titre)}'),
        headers: enteteImages).timeout(const Duration(seconds: 10));
    if (r.statusCode == 200) {
      final pages = ((jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['query'] as Map?)?['pages'] as List?;
      final ex = (pages?.firstOrNull as Map?)?['extract'] as String?;
      if (ex != null && ex.trim().length > 40) return couperResume(ex, max: max);
    }
  } catch (_) {}
  final r = await http.get(Uri.parse('https://$lang.wikipedia.org/api/rest_v1/page/summary/${Uri.encodeComponent(titre.replaceAll(' ', '_'))}'),
      headers: {...enteteImages, if (lang == 'zh') 'Accept-Language': 'zh-cn'}).timeout(const Duration(seconds: 10));
  if (r.statusCode != 200) return null;
  final ex = (jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['extract'] as String?;
  return (ex == null || ex.trim().isEmpty) ? null : ex.trim();
}

/// Introduction d'un article ramenée à environ [max] caractères, en s'arrêtant à la fin d'une phrase ; paragraphes
/// gardés, lignes vides et parenthèses de prononciation vides retirées.
String couperResume(String texte, {int max = 1200}) {
  var t = texte.replaceAll(RegExp(r'\(\s*[;,]?\s*\)'), '').replaceAll(RegExp(r'\n\s*\n+'), '\n').replaceAll(RegExp(r' {2,}'), ' ').trim();
  if (t.length <= max) return t;
  final debut = t.substring(0, max);
  final fin = [for (final m in RegExp(r'[.!?。！？](\s|$)').allMatches(debut)) m.start + 1];
  final coupe = fin.where((i) => i > max * 0.4).lastOrNull;
  return coupe != null ? debut.substring(0, coupe).trim() : '${debut.substring(0, debut.lastIndexOf(' ')).trim()}…';
}

/// Adresse de l'article Wikipédia de la carte dans la langue (« Lire sur Wikipédia ») ; null s'il n'existe pas.
String? lienWikipedia(CarteCollection c, String langue) {
  final t = c.d['w_$langue'] as String?;
  if (t != null) return 'https://$langue.wikipedia.org/${langue == 'zh' ? 'zh-cn' : 'wiki'}/${Uri.encodeComponent(t.replaceAll(' ', '_'))}';
  if (langue == 'fr' && c.titreWikipediaFr != null) return 'https://fr.wikipedia.org/wiki/${Uri.encodeComponent(c.titreWikipediaFr!.replaceAll(' ', '_'))}';
  if (langue == 'en' && c.titreWikipediaEn != null) return 'https://en.wikipedia.org/wiki/${Uri.encodeComponent(c.titreWikipediaEn!.replaceAll(' ', '_'))}';
  return null;
}
