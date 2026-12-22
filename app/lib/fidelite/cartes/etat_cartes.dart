// État des cartes à collectionner dans l'appli (21/12/2026) : la collection gardée sur le téléphone, les pochettes
// qui arrivent avec le temps, la pochette bonus du jeu du jour, la poussière d'étoile, et les cartes Supernova
// des 118 éléments (le tableau périodique n'a plus de système à lui depuis le 21/12 : il repart de zéro).

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';

import '../../etat.dart';
import '../journal.dart';
import '../serie.dart';
import 'cartes_reseau.dart';
import 'collection.dart';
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

  /// Le banc d'essai remplace l'heure.
  DateTime Function() maintenant = DateTime.now;

  Future<void> charger() => _chargement ??= _charger();

  Future<void> _charger() async {
    col = await chargerCollection();
    _jourBonus = col.extra['bonus'] as String? ?? '';
    col.avancer(maintenant());
    _charge = true;
    _minuteur = Timer.periodic(const Duration(seconds: 30), (_) => _tic());
    notifyListeners();
    unawaited(_photosElements().then((_) => relireNoms()));
  }

  /// Cartes gagnées avant le 22/12/2026 : certaines gardaient un nom anglais. Les noms des espèces sont relus, les
  /// découvertes et substances prennent leur nom français ; une carte retirée du jeu est échangée contre une autre de la
  /// même rareté. Ensuite, seules les cartes pas encore lues dans la langue choisie le sont.
  Future<void> relireNoms() async {
    final langue = etat.langue;
    if (col.extra['noms'] != 2) {
      for (final p in col.cartes.values) {
        if (p.carte.id.startsWith('inat:')) p.carte.oublierLangues();
      }
      col.extra['noms'] = 2;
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
    final aLire = [for (final p in col.cartes.values) if (!p.carte.connaitLangue(langue)) p.carte];
    if (aCorriger.isEmpty && aLire.isEmpty) return;
    await traduireCartes(aLire, langue);
    await _sauver();
    notifyListeners();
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
    if (col.pochettesEnAttente != avant) {
      _sauver();
    }
    notifyListeners(); // le compte à rebours bouge
  }

  Future<void> _sauver() => sauverCollection(col);

  int get poussiere => col.poussiere;

  Duration? get avantProchaine => col.avantProchaine(maintenant());

  /// Une pochette en plus quand tous les jeux du jour sont finis (une fois par jour).
  void bonusJeuDuJour() {
    if (!_charge) return;
    final jour = cleJour(maintenant());
    if (_jourBonus == jour) return;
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
    if (col.extra['serie'] == jour) return 0;
    col.extra['serie'] = jour;
    col.bonus(n);
    await _sauver();
    notifyListeners();
    return n;
  }

  /// Ouvre une pochette : tire 5 cartes (téléchargement d'un petit morceau par carte), les range.
  /// Lance une erreur s'il n'y a pas internet : la pochette reste alors à ouvrir.
  Future<Ouverture> ouvrirPochette() async {
    if (col.pochettesAOuvrir <= 0) throw StateError('aucune pochette');
    // une carte Supernova (un élément) de temps en temps ; si internet coupe, le compteur n'avance pas
    final avant = col.extra['sm'];
    final mega = col.megaDansPochette(_hasard.nextDouble());
    final List<CarteCollection> tirees;
    try {
      tirees = await tirerPochette(_hasard, element: mega ? col.choisirElement(_hasard.nextDouble(), poidsElements) : null);
    } catch (_) {
      col.extra['sm'] = avant;
      rethrow;
    }
    await traduireCartes(tirees, etat.langue); // noms dans la langue choisie (sans bloquer s'il n'y a pas de réseau)
    final o = col.ranger(tirees, maintenant());
    await _sauver();
    notifyListeners();
    return o;
  }

  /// Transforme les doubles en poussière d'étoile.
  int recyclerDoubles() {
    final p = col.recyclerDoubles();
    _sauver();
    notifyListeners();
    return p;
  }

  /// Fabrique une carte NOUVELLE de la rareté choisie (dans un album, ou tous mélangés).
  Future<CarteCollection?> fabriquer(int rarete, String? album) async {
    if (!col.peutFabriquer(rarete)) return null;
    final c = await tirerCarte(_hasard, rarete, album: album, eviter: col.cartes.keys.toSet());
    if (col.cartes.containsKey(c.id)) return null; // très improbable : on ne fait rien payer
    await traduireCartes([c], etat.langue);
    if (!col.fabriquer(c, maintenant())) return null;
    await _sauver();
    notifyListeners();
    return c;
  }

  /// Après la lecture d'une fiche (nom, description dans la langue) : garde ce qui a été appris.
  void retenir() {
    _sauver();
    notifyListeners();
  }

  @override
  void dispose() {
    _minuteur?.cancel();
    super.dispose();
  }
}

final cartes = EtatCartes();
