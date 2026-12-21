// État des cartes à collectionner dans l'appli (21/12/2026) : la collection gardée sur le téléphone, les pochettes
// qui arrivent avec le temps, la pochette bonus du jeu du jour, et la poussière d'étoile PARTAGÉE avec le tableau
// des 118 éléments (planche 154 : « la même que pour le tableau »).

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';

import '../habitude.dart';
import '../journal.dart';
import 'cartes_reseau.dart';
import 'collection.dart';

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
    await habitude.charger();
    col.avancer(maintenant());
    _charge = true;
    _minuteur = Timer.periodic(const Duration(seconds: 30), (_) => _tic());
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

  int get poussiere => habitude.tableau.poussiere;

  Duration? get avantProchaine => col.avantProchaine(maintenant());

  /// Une pochette en plus quand les deux jeux du jour sont joués (une fois par jour).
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

  /// Ouvre une pochette : tire 5 cartes (téléchargement d'un petit morceau par carte), les range.
  /// Lance une erreur s'il n'y a pas internet : la pochette reste alors à ouvrir.
  Future<Ouverture> ouvrirPochette() async {
    if (col.pochettesEnAttente <= 0) throw StateError('aucune pochette');
    final tirees = await tirerPochette(_hasard);
    final o = col.ranger(tirees, maintenant());
    await _sauver();
    notifyListeners();
    return o;
  }

  /// Transforme les doubles en poussière d'étoile (ajoutée à celle du tableau).
  int recyclerDoubles() {
    final p = col.recyclerDoubles();
    col.poussiere = 0;
    habitude.tableau.poussiere += p;
    habitude.sauver();
    _sauver();
    notifyListeners();
    return p;
  }

  /// Fabrique une carte NOUVELLE de la rareté choisie (dans un album, ou tous mélangés).
  Future<CarteCollection?> fabriquer(int rarete, String? album) async {
    final prix = prixFabrication[rarete];
    if (habitude.tableau.poussiere < prix) return null;
    final c = await tirerCarte(_hasard, rarete, album: album, eviter: col.cartes.keys.toSet());
    if (col.cartes.containsKey(c.id)) return null; // très improbable : on ne fait rien payer
    col.poussiere = prix;
    if (!col.fabriquer(c, maintenant())) return null;
    habitude.tableau.poussiere -= prix;
    habitude.sauver();
    await _sauver();
    notifyListeners();
    return c;
  }

  void basculerVitrine(String id) {
    col.basculerVitrine(id);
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
