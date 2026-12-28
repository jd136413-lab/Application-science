// État des cartes à collectionner dans l'appli (21/12/2026) : la collection gardée sur le téléphone, les pochettes
// qui arrivent avec le temps, la pochette bonus du jeu du jour, la poussière d'étoile, et les cartes Supernova
// des 118 éléments (le tableau périodique n'a plus de système à lui depuis le 21/12 : il repart de zéro).

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';

import '../../etat.dart';
import '../../traducteur.dart' show traductionArticlesPossible;
import '../heure_sure.dart';
import '../journal.dart';
import '../serie.dart';
import 'cartes_reseau.dart';
import 'collection.dart';
import 'lots.dart';
import 'musee.dart';
import 'photos_elements.dart';

class EtatCartes extends ChangeNotifier {
  Collection col = Collection();
  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _chargement;
  Timer? _minuteur;
  final math.Random _hasard = math.Random();

  /// Jour (2026-12-21) où la pochette bonus du jeu du jour a été donnée.
  String _jourBonus = '';

  /// L'heure sûre : changer l'heure du téléphone ne fait rien gagner. Le banc d'essai la remplace.
  DateTime Function() maintenant = heureSure.maintenant;

  Future<void> charger() => _chargement ??= _charger();

  Future<void> _charger() async {
    col = await chargerCollection();
    _jourBonus = col.extra['bonus'] as String? ?? '';
    col.avancer(maintenant());
    col.museeAvancer(maintenant());
    _charge = true;
    heureSure.addListener(_tic); // la vraie heure vient d'arriver d'internet
    _minuteur = Timer.periodic(const Duration(seconds: 30), (_) => _tic());
    notifyListeners();
    var langue = etat.langue;
    etat.addListener(() {
      if (etat.langue == langue) return;
      langue = etat.langue; // langue changée : les noms des cartes suivent tout de suite
      unawaited(relireNoms().catchError((Object _) {}));
    });
    unawaited(_photosElements().then((_) => relireNoms()).then((_) => _revoirImages()));
  }

  /// Cartes gagnées avant le 22/12/2026 : certaines gardaient un nom anglais. Les noms des espèces sont relus, les
  /// découvertes et substances prennent leur nom français ; une carte retirée du jeu est échangée contre une autre de la
  /// même rareté. Ensuite, seules les cartes pas encore lues dans la langue choisie le sont.
  Future<void> relireNoms() async {
    final langue = etat.langue;
    final lus = col.extra['noms'];
    if (lus != 3) {
      for (final p in col.cartes.values) {
        // 26/12/2026 : le portugais et le chinois étaient lus dans la variante d'un autre pays
        if (lus != 2 && p.carte.id.startsWith('inat:') || p.carte.connaitLangue('pt') || p.carte.connaitLangue('zh')) p.carte.oublierLangues();
      }
      col.extra['noms'] = 3;
    }
    final aCorriger = [for (final p in col.cartes.values) if (p.carte.nomAnglais) p.carte];
    for (final c in aCorriger) {
      var retiree = false;
      await rafraichirCarte(c, retiree: () => retiree = true);
      if (!retiree) continue;
      try {
        final autre = await tirerCarte(_hasard, c.rarete, eviter: col.cartes.keys.toSet());
        if (!col.cartes.containsKey(autre.id)) col.remplacer(c, autre);
      } catch (_) {} // pas de réseau : au prochain démarrage
    }
    final aLire = [for (final p in col.cartes.values) if (!p.carte.connaitLangue(langue) || (traductionArticlesPossible && langue != 'fr' && langue != 'en' && !p.carte.texteTraduit(langue))) p.carte];
    if (aCorriger.isEmpty && aLire.isEmpty) return;
    await traduireCartes(aLire, langue);
    await _sauver();
    notifyListeners();
  }

  /// Le robot vérifie les images des cartes et retire les mauvaises : les cartes déjà gagnées suivent, quelques-unes à
  /// chaque démarrage pour ne pas user le forfait (une carte ouverte est mise à jour tout de suite).
  Future<void> _revoirImages() async {
    const parDemarrage = 25;
    try {
      final avecImage = [for (final p in col.cartes.values) if (p.carte.album != albumElements && p.carte.image != null) p.carte];
      if (avecImage.isEmpty) return;
      final version = (await indexCartes()).version;
      final aVoir = avecImage.where((c) => c.d['mv'] != version).take(parDemarrage).toList();
      var change = false;
      for (final c in aVoir) {
        // site : un morceau de cartes à la fois, sans bloquer la page (le téléphone, lui, va assez vite)
        if (kIsWeb) await Future<void>.delayed(const Duration(milliseconds: 400));
        change = await rafraichirCarte(c) || change;
      }
      if (!change) return;
      await _sauver();
      notifyListeners();
    } catch (_) {} // pas de réseau : au prochain démarrage
  }

  /// Les cartes d'éléments gagnées avant le 22/12 prennent elles aussi la photo choisie.
  Future<void> _photosElements() async {
    final miennes = [for (final p in col.cartes.values) if (p.carte.album == albumElements && p.carte.z != null) p.carte];
    if (miennes.isEmpty) return;
    final photos = await lirePhotosElements();
    var change = false;
    for (final c in miennes) {
      change = poserPhotoElement(c.d, c.z!, photos[c.z]) || change;
    }
    if (!change) return;
    await _sauver();
    notifyListeners();
  }

  void _tic() {
    final avant = col.pochettesEnAttente;
    col.avancer(maintenant());
    col.museeAvancer(maintenant());
    if (col.pochettesEnAttente != avant) {
      _sauver();
    }
    notifyListeners(); // le compte à rebours bouge
  }

  bool _aSauver = false;
  Future<void>? _sauvegarde;

  /// Un seul enregistrement à la fois : deux en même temps mélangeraient leurs textes et la collection deviendrait illisible.
  /// Ce qui change pendant l'écriture est enregistré juste après.
  Future<void> _sauver() {
    _aSauver = true;
    return _sauvegarde ??= _ecrire();
  }

  Future<void> _ecrire() async {
    await Future<void>.value(); // _sauvegarde est posé avant la suite ; les changements du même instant s'écrivent ensemble
    try {
      while (_aSauver) {
        _aSauver = false;
        await heureSure.garder();
        await sauverCollection(col);
      }
    } finally {
      _sauvegarde = null;
    }
  }

  int get poussiere => col.poussiere;

  Duration? get avantProchaine => col.avantProchaine(maintenant());

  /// Une pochette en plus quand tous les jeux du jour sont finis (une fois par jour).
  void bonusJeuDuJour() {
    if (!_charge) return;
    final jour = cleJour(maintenant());
    if (!jourNouveau(jour, _jourBonus)) return;
    _jourBonus = jour;
    col.extra['bonus'] = jour;
    col.bonus();
    _sauver();
    notifyListeners();
  }

  /// Les pochettes bonus de la série de jours, une fois par jour actif. Renvoie le nombre donné (0 : rien ou déjà donné).
  Future<int> bonusSerie(EtatSerie s) async {
    final n = s.aujourdhuiActif ? pochettesPourSerie(s.serie) : 0;
    if (n == 0) return 0;
    await charger();
    final jour = cleJour(journal.maintenant());
    if (!jourNouveau(jour, col.extra['serie'] as String? ?? '')) return 0;
    col.extra['serie'] = jour;
    col.bonus(n);
    await _sauver();
    notifyListeners();
    return n;
  }

  /// Les cartes de la prochaine pochette, tirées d'avance. Gardées tant que la pochette n'est pas déchirée : fermer l'écran
  /// pendant le chargement ne perd rien, et on retrouve la même pochette en revenant (26/12/2026).
  Future<List<CarteCollection>>? _tirage;

  /// Les essais remplacent le tirage.
  late Future<List<CarteCollection>> Function() tirage = _tirer;

  /// Prépare une pochette : tire ses 5 cartes (téléchargement d'un petit morceau par carte), sans rien ranger ni la compter.
  /// Lance une erreur s'il n'y a pas internet.
  Future<Ouverture> preparerPochette() async {
    if (col.pochettesAOuvrir <= 0) throw StateError('aucune pochette');
    final t = _tirage ??= tirage();
    try {
      return col.prevoir(await t);
    } catch (_) {
      if (identical(_tirage, t)) _tirage = null;
      rethrow;
    }
  }

  Future<List<CarteCollection>> _tirer() async {
    // une carte Supernova (un élément) de temps en temps
    final mega = col.megaDansPochette(_hasard.nextDouble());
    final tirees = await tirerPochette(_hasard, element: mega ? col.choisirElement(_hasard.nextDouble(), poidsElements) : null);
    await traduireCartes(tirees, etat.langue); // noms dans la langue choisie (sans bloquer s'il n'y a pas de réseau)
    return tirees;
  }

  /// La pochette préparée vient d'être déchirée : elle est comptée et ses cartes sont rangées.
  void ouvrirPochette(Ouverture o) {
    if (_tirage == null || col.pochettesAOuvrir <= 0) return; // déjà rangée
    _tirage = null;
    col.ranger(o.cartes, maintenant());
    _sauver();
    notifyListeners();
  }

  // ------------------------------------------------------------------ Mon musée

  /// Fait tomber la poussière jusqu'à maintenant (l'écran du musée l'appelle à chaque seconde), sans rien enregistrer :
  /// l'heure du dernier calcul enregistré suffit pour tout retrouver.
  void museeActualiser() => col.museeAvancer(maintenant());

  T _museeChange<T>(T Function() action) {
    final r = action();
    _sauver();
    notifyListeners();
    return r;
  }

  int museeRecolter() => _museeChange(() => col.museeRecolter(maintenant()));
  bool museeOuvrir() => _museeChange(col.museeOuvrir);
  bool museePoser(int rang, String id) => _museeChange(() => col.museePoser(rang, id, maintenant()));
  void museeRetirer(int rang) => _museeChange(() => col.museeRetirer(rang, maintenant()));
  bool museeRemplir() => _museeChange(() => col.museeRemplir(maintenant()));

  /// Achète un lot de cartes d'une catégorie avec la poussière. null s'il en manque ; lance une erreur sans internet
  /// (rien n'est payé). [encoreLa] : l'écran est toujours ouvert ; sinon rien n'est payé non plus. Les noms des 5 plus belles, ouvertes une à une, sont lus tout de suite, les autres ensuite.
  Future<Ouverture?> acheterLot(Lot lot, String album, {bool Function()? encoreLa}) async {
    if (!col.peutAcheter(lot)) return null;
    final tirees = await tirerLot(_hasard, raretesLot(lot, _hasard), album, eviter: col.cartes.keys.toSet());
    tirees.sort((a, b) => a.rarete.compareTo(b.rarete));
    final debut = tirees.length - cartesParPochette;
    await traduireCartes(tirees.sublist(debut), etat.langue);
    if (encoreLa != null && !encoreLa()) return null;
    final o = col.acheterLot(lot, tirees, maintenant());
    if (o == null) return null;
    await _sauver();
    notifyListeners();
    if (debut > 0) unawaited(traduireCartes(tirees.sublist(0, debut), etat.langue).then((_) => retenir()));
    return o;
  }

  /// Achète une carte précise, vue dans « Toutes les cartes ».
  bool acheterCarte(CarteCollection c) {
    if (!col.acheterCarte(c, maintenant())) return false;
    _sauver();
    notifyListeners();
    return true;
  }

  /// Après la lecture d'une fiche (nom, description dans la langue) : garde ce qui a été appris.
  void retenir() {
    _sauver();
    notifyListeners();
  }

  @override
  void dispose() {
    heureSure.removeListener(_tic);
    _minuteur?.cancel();
    super.dispose();
  }
}

/// Une récompense « une fois par jour » est due : [jour] vient après le [dernier] jour récompensé. Passer d'un fuseau horaire
/// à l'autre fait revenir la veille : rien de plus. Un dernier jour très en avance vient d'un téléphone mal réglé avant le
/// 25/12/2026 : on l'oublie.
bool jourNouveau(String jour, String dernier) {
  if (dernier.isEmpty || jour.compareTo(dernier) > 0) return true;
  final d = DateTime.tryParse(dernier), j = DateTime.tryParse(jour);
  return d == null || j == null || d.difference(j).inDays > 2;
}

final cartes = EtatCartes();
