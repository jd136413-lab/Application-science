// Lecture des avancées dans Supabase (lecture seule, avec la clé publique).

import 'package:supabase_flutter/supabase_flutter.dart';

import 'etat.dart';
import 'memoire.dart';
import 'modele.dart';

// Adresse et clé publique injectées à la compilation par GitHub Actions
// (--dart-define), jamais écrites dans le code.
const String supabaseUrl = String.fromEnvironment('SUPABASE_URL');
const String supabaseCle = String.fromEnvironment('SUPABASE_KEY');

bool get configurationPresente => supabaseUrl.isNotEmpty && supabaseCle.isNotEmpty;

Future<void> initialiserSupabase() async {
  if (!configurationPresente) return;
  await Supabase.initialize(url: supabaseUrl, publishableKey: supabaseCle);
}

/// Lignes d'un fil, les plus récentes d'abord (12 derniers mois, 500 au plus).
/// Avec [ajouteesApres] : seulement les fiches ajoutées en base après cette date.
Future<List<Map<String, dynamic>>> _lignes(String fil, {String? ajouteesApres}) async {
  final depuis = DateTime.now().toUtc().subtract(const Duration(days: 366)).toIso8601String();
  var requete = Supabase.instance.client.from('advances').select().eq('feed', fil).gte('published_at', depuis);
  if (ajouteesApres != null) requete = requete.gt('created_at', ajouteesApres);
  final lignes = await requete.order('published_at', ascending: false).limit(500);
  return (lignes as List).map((l) => Map<String, dynamic>.from(l as Map)).toList();
}

/// Identifiants des fiches d'un fil (12 derniers mois), ou null en cas de souci.
Future<Set<Object?>?> _identifiants(String fil) async {
  try {
    final depuis = DateTime.now().toUtc().subtract(const Duration(days: 366)).toIso8601String();
    final r = await Supabase.instance.client
        .from('advances')
        .select('id')
        .eq('feed', fil)
        .gte('published_at', depuis)
        .order('published_at', ascending: false)
        .limit(500);
    final ids = {for (final x in r as List) (x as Map)['id']};
    return ids.isEmpty ? null : ids;
  } catch (_) {
    return null;
  }
}

List<Avancee> _versAvancees(List<Map<String, dynamic>> lignes) => lignes.map(Avancee.depuisJson).toList();

/// Fil gardé sur le téléphone (affichage instantané à l'ouverture), ou null.
Future<List<Avancee>?> filEnMemoire(String fil) async {
  final m = await lireFil(fil);
  if (m == null || m.lignes.isEmpty) return null;
  try {
    return _versAvancees(m.lignes);
  } catch (_) {
    return null;
  }
}

/// Met le fil à jour depuis la base et le garde sur le téléphone.
/// Si le dernier téléchargement complet a moins de 24 h : seules les fiches
/// ajoutées depuis sont téléchargées. Sinon (ou avec [complet]) : tout le fil,
/// ce qui retire aussi les fiches supprimées ou corrigées entre-temps.
Future<List<Avancee>> mettreAJourFil(String fil, {bool complet = false}) async {
  final memoire = complet ? null : await lireFil(fil);
  final recent = memoire != null &&
      memoire.lignes.isNotEmpty &&
      memoire.dateComplet != null &&
      DateTime.now().difference(memoire.dateComplet!) < dureeFilComplet;
  List<Map<String, dynamic>> lignes;
  DateTime? dateComplet;
  if (recent) {
    final m = memoire;
    var dernier = '';
    for (final l in m.lignes) {
      final c = (l['created_at'] as String?) ?? '';
      if (c.compareTo(dernier) > 0) dernier = c;
    }
    final nouvelles = await _lignes(fil, ajouteesApres: dernier.isEmpty ? null : dernier);
    final ids = nouvelles.map((l) => l['id']).toSet();
    lignes = [...nouvelles, ...m.lignes.where((l) => !ids.contains(l['id']))];
    // Fiches supprimées en base depuis le dernier téléchargement complet : retirées tout de suite
    // grâce à la liste des seuls identifiants (environ 20 Ko au lieu de 500).
    final existants = await _identifiants(fil);
    if (existants != null) lignes = lignes.where((l) => existants.contains(l['id'])).toList();
    final limite = DateTime.now().toUtc().subtract(const Duration(days: 366)).toIso8601String();
    lignes = lignes.where((l) => ((l['published_at'] as String?) ?? '').compareTo(limite) >= 0).toList()
      ..sort((a, b) => ((b['published_at'] as String?) ?? '').compareTo((a['published_at'] as String?) ?? ''));
    if (lignes.length > 500) lignes = lignes.sublist(0, 500);
  } else {
    lignes = await _lignes(fil);
    dateComplet = DateTime.now();
  }
  await _completerTraductions(lignes);
  await ecrireFil(fil, lignes, dateComplet: dateComplet);
  return _versAvancees(lignes);
}

/// Les traductions de l'agent peuvent arriver après la fiche (rattrapage des
/// anciennes fiches) : pour les fiches gardées qui n'ont pas encore la langue
/// de l'app, on va chercher seulement leurs traductions (requête légère).
Future<void> _completerTraductions(List<Map<String, dynamic>> lignes) async {
  final langue = etat.langue;
  if (!languesTraduitesParAgent.contains(langue)) return;
  final sans = [
    for (final l in lignes)
      if (!((l['traductions'] is Map) && (l['traductions'] as Map).containsKey(langue))) l['id'],
  ].where((id) => id != null).take(100).toList();
  if (sans.isEmpty) return;
  try {
    final r = await Supabase.instance.client.from('advances').select('id,traductions').inFilter('id', sans);
    final par = {for (final x in r as List) (x as Map)['id']: x['traductions']};
    for (final l in lignes) {
      final t = par[l['id']];
      if (t is Map && t.isNotEmpty) l['traductions'] = t;
    }
  } catch (_) {} // colonne absente (migration 006 pas lancée) ou pas de réseau : plus tard
}

/// Avancées d'un fil, directement depuis la base (sans mémoire).
Future<List<Avancee>> chargerAvancees(String fil) async => _versAvancees(await _lignes(fil));

/// Une seule avancée, par son identifiant (ouverte depuis une notification).
Future<Avancee?> chargerAvancee(String id) async {
  final ligne = await Supabase.instance.client.from('advances').select().eq('id', id).maybeSingle();
  return ligne == null ? null : Avancee.depuisJson(Map<String, dynamic>.from(ligne));
}

/// Recherche dans toute la base (titre et résumé), pour trouver aussi ce qui n'est pas dans le
/// fil gardé sur le téléphone (plus d'un an, au-delà de 500 fiches). Un seul mot (le plus long) :
/// le tri fin se fait ensuite sur le téléphone, sans tenir compte des accents.
Future<List<Avancee>> rechercherEnLigne(String texte) async {
  if (!configurationPresente) return const [];
  final mots = texte
      .split(RegExp(r'\s+'))
      .map((m) => m.replaceAll(RegExp(r'[^\p{L}\p{N}-]', unicode: true), ''))
      .where((m) => m.length >= 3)
      .toList()
    ..sort((a, b) => b.length.compareTo(a.length));
  if (mots.isEmpty) return const [];
  final m = '*${mots.first}*';
  // 11/12 : on cherche aussi dans la traduction faite par l'agent (langue de l'app), sinon une
  // recherche en anglais, en espagnol… ne trouvait rien dans la base (colonnes en français).
  final l = etat.langue;
  final traduites = l != 'fr' && languesTraduitesParAgent.contains(l)
      ? ',traductions->$l->>title.ilike.$m,traductions->$l->>summary.ilike.$m'
      : '';
  final lignes = await Supabase.instance.client
      .from('advances')
      .select()
      .or('title.ilike.$m,summary.ilike.$m,avant.ilike.$m,decouverte.ilike.$m,apres.ilike.$m$traduites')
      .order('published_at', ascending: false)
      .limit(150);
  return _versAvancees((lignes as List).map((l) => Map<String, dynamic>.from(l as Map)).toList());
}
