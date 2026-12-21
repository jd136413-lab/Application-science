// Téléchargement des cartes à collectionner (21/12/2026), gratuit :
//  • index.json et morceaux {album}-{rareté}-{k}.json.gz de la Release GitHub « cartes » (robot « Fabriquer les cartes ») ;
//  • un morceau (2 000 cartes, 20 à 90 Ko) n'est téléchargé que quand on tire une carte dedans, puis gardé 60 jours ;
//  • le résumé « En bref » est lu sur Wikipédia dans la langue de la personne, à l'ouverture de la fiche.
// La collection elle-même est gardée sur le téléphone (fichier), sans compte.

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
import 'collection.dart';

/// Adresse des cartes (modifiable par le banc d'essai, qui sert des morceaux locaux).
String adresseCartes = 'https://github.com/jd136413-lab/Application-science/releases/download/cartes/';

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

Future<List<int>> _telecharger(String nom, {bool frais = false}) async {
  final url = '$adresseCartes$nom';
  if (frais) await _cache.removeFile(url);
  final f = await _cache.getSingleFile(url, headers: enteteImages);
  return f.readAsBytes();
}

/// Index des cartes (gardé 60 jours ; relu chaque semaine pour suivre les mises à jour du robot).
Future<IndexCartes> indexCartes() async {
  if (_index != null) return _index!;
  final p = await SharedPreferences.getInstance();
  final dernier = p.getString('cartes_index_jour') ?? '';
  final aujourdhui = DateTime.now().toIso8601String().substring(0, 10);
  final vieux = dernier.isEmpty || DateTime.now().difference(DateTime.parse(dernier)).inDays >= 7;
  final octets = await _telecharger('index.json', frais: vieux);
  if (vieux) await p.setString('cartes_index_jour', aujourdhui);
  return _index = IndexCartes.lire(jsonDecode(utf8.decode(octets)) as Map<String, Object?>);
}

Future<List<Map<String, Object?>>> _morceau(String album, int rarete, int k) async {
  final nom = '$album-$rarete-$k.json.gz';
  final m = _morceaux[nom];
  if (m != null) return m;
  final brut = GZipDecoder().decodeBytes(await _telecharger(nom));
  final liste = [for (final o in jsonDecode(utf8.decode(brut)) as List) Map<String, Object?>.from(o as Map)];
  if (_morceaux.length > 30) _morceaux.remove(_morceaux.keys.first);
  return _morceaux[nom] = liste;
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
    final c = cartes[hasard.nextInt(cartes.length)];
    final carte = CarteCollection(c, a, rarete);
    if (!eviter.contains(carte.id) || essai == 5) return carte;
  }
  throw StateError('inaccessible');
}

/// Fabrique les 5 cartes d'une pochette (la rareté de chacune suit la courbe des 10 raretés).
Future<List<CarteCollection>> tirerPochette(math.Random hasard) async =>
    [for (var i = 0; i < cartesParPochette; i++) await tirerCarte(hasard, rareteTiree(hasard.nextDouble()))];

// ------------------------------------------------------------------ la collection sur le téléphone

const String _cleCollection = 'cartes_collection';

Future<File?> _fichier() async {
  if (kIsWeb) return null;
  final d = await getApplicationSupportDirectory();
  return File('${d.path}/cartes_collection.json');
}

Future<Collection> chargerCollection() async {
  try {
    final f = await _fichier();
    if (f != null) return Collection.depuisTexte(await f.exists() ? await f.readAsString() : null);
  } catch (_) {}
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
      await tmp.rename(f.path); // écriture sûre : jamais de fichier à moitié écrit
      return;
    }
  } catch (_) {}
  final p = await SharedPreferences.getInstance();
  await p.setString(_cleCollection, texte);
}

// ------------------------------------------------------------------ « En bref » : le résumé Wikipédia

final Map<String, String?> _resumes = {};

/// Début de l'article Wikipédia dans la langue (ou en français / anglais), sinon null : l'écran affiche alors
/// la description de la carte.
Future<String?> resumeWikipedia(CarteCollection c, String langue) async {
  final cle = '${c.id}/$langue';
  if (_resumes.containsKey(cle)) return _resumes[cle];
  String? titre;
  var lang = langue;
  try {
    if (langue == 'fr') titre = c.titreWikipediaFr;
    if (langue == 'en') titre = c.titreWikipediaEn;
    if (titre == null && c.id.startsWith('Q')) {
      // le titre de l'article dans la langue, d'après Wikidata
      final r = await http.get(
          Uri.parse('https://www.wikidata.org/w/api.php?action=wbgetentities&ids=${c.id}&props=sitelinks'
              '&sitefilter=${langue}wiki&format=json&origin=*'),
          headers: enteteImages);
      final j = jsonDecode(r.body) as Map<String, Object?>;
      titre = (((j['entities'] as Map?)?[c.id] as Map?)?['sitelinks'] as Map?)?['${langue}wiki']?['title'] as String?;
    }
    if (titre == null) {
      titre = langue == 'fr' ? c.titreWikipediaEn : (c.titreWikipediaEn ?? c.titreWikipediaFr);
      lang = (titre == c.titreWikipediaFr) ? 'fr' : 'en';
    }
    if (titre == null) return _resumes[cle] = null;
    final r = await http.get(Uri.parse('https://$lang.wikipedia.org/api/rest_v1/page/summary/${Uri.encodeComponent(titre.replaceAll(' ', '_'))}'),
        headers: enteteImages);
    if (r.statusCode != 200) return _resumes[cle] = null;
    final ex = (jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, Object?>)['extract'] as String?;
    return _resumes[cle] = (ex == null || ex.trim().isEmpty) ? null : ex.trim();
  } catch (_) {
    return null; // pas de réseau : on réessaiera à la prochaine ouverture
  }
}

/// Adresse de l'article Wikipédia de la carte (pour « Lire sur Wikipédia »).
String? lienWikipedia(CarteCollection c, String langue) {
  if (langue == 'fr' && c.titreWikipediaFr != null) return 'https://fr.wikipedia.org/wiki/${Uri.encodeComponent(c.titreWikipediaFr!.replaceAll(' ', '_'))}';
  if (c.id.startsWith('Q')) return 'https://www.wikidata.org/wiki/Special:GoToLinkedPage/${langue}wiki/${c.id}';
  if (c.titreWikipediaEn != null) return 'https://en.wikipedia.org/wiki/${Uri.encodeComponent(c.titreWikipediaEn!.replaceAll(' ', '_'))}';
  return null;
}
