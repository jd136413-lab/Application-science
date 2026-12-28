// Le mur de cartes derrière « Ta collection » (onglet Jouer), version du site (28/12/2026). Un navigateur redessine tout à
// chaque image : dix-huit cartes avec photos, flous et reflets bloquaient la page plusieurs secondes. Ici chaque carte est
// dessinée une seule fois, une après l'autre, puis gardée comme une simple image ; en attendant, on voit son dos.

import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:google_fonts/google_fonts.dart';

import 'collection.dart';
import 'ecrans_cartes.dart' show DosCarte;
import 'infos_cartes.dart' show resumeCarte;
import 'pochette_brillante.dart' show attendrePoliceSecours;
import 'visuel_carte.dart';

/// Place de la carte [colonne], [ligne] du mur dans la liste des cartes montrées (partagé avec la version de l'appli).
int caseDuMur(int colonne, int ligne, int cases) => (colonne * 7 + ligne * 5) % cases;

class MurCartes extends StatefulWidget {
  final List<CarteCollection> cartes;
  final int colonnes, lignes, cases;
  final double largeur;

  /// Agrandissement du mur à l'écran : les images sont faites à cette taille pour rester nettes.
  final double echelle;

  /// Langue des noms écrits sur les cartes.
  final String langue;
  const MurCartes(
      {super.key, required this.cartes, required this.colonnes, required this.lignes, required this.cases, required this.largeur, required this.echelle, required this.langue});

  @override
  State<MurCartes> createState() => _MurCartesState();
}

class _MurCartesState extends State<MurCartes> {
  static const _bord = 14.0; // place pour la lueur autour de la carte
  static const _attenteMax = Duration(seconds: 8); // photo trop lente : la carte est montrée avec son dessin

  final Map<String, ui.Image> _images = {}; // contenu de la carte (numéro, nom, photo) → image
  final GlobalKey _atelier = GlobalKey();
  CarteCollection? _enCours;
  Completer<void>? _prete;
  bool _travaille = false;
  final Set<String> _demandees = {};

  /// Cartes dessinées avant l'arrivée d'une police (arabe, japonais, hindi… : le navigateur la télécharge à la demande) :
  /// on y verrait des carrés à la place des lettres. Elles sont redessinées ; l'ancienne image reste en attendant.
  final Set<String> _aRefaire = {};
  Timer? _policeArrivee;
  int _tour = 0;

  /// Change quand la carte doit être redessinée : autre langue, nom ou photo arrivés après coup.
  String _cle(CarteCollection c) => '${widget.langue}|${c.id}|${c.nom(widget.langue)}|${c.vignette}|${c.rarete}';

  @override
  void initState() {
    super.initState();
    PaintingBinding.instance.systemFonts.addListener(_nouvellePolice);
    // la page d'abord, le décor ensuite
    Timer(const Duration(milliseconds: 250), _travailler);
  }

  void _nouvellePolice() {
    _aRefaire.addAll(_images.keys);
    if (_enCours case final c?) _aRefaire.add(_cle(c));
    if (_aRefaire.isEmpty) return;
    _policeArrivee?.cancel(); // elles arrivent souvent à plusieurs
    _policeArrivee = Timer(const Duration(milliseconds: 500), _travailler);
  }

  @override
  void didUpdateWidget(MurCartes o) {
    super.didUpdateWidget(o);
    _travailler();
  }

  @override
  void dispose() {
    PaintingBinding.instance.systemFonts.removeListener(_nouvellePolice);
    _policeArrivee?.cancel();
    for (final i in _images.values) {
      i.dispose();
    }
    super.dispose();
  }

  Iterable<CarteCollection> get _visibles sync* {
    final vues = <int>{};
    // du milieu vers les bords : ce qu'on regarde en premier arrive en premier
    final places = [for (var x = 0; x < widget.colonnes; x++) for (var y = 0; y < widget.lignes; y++) (x, y)]
      ..sort((a, b) => _loin(a).compareTo(_loin(b)));
    for (final (x, y) in places) {
      final k = caseDuMur(x, y, widget.cases);
      if (k < widget.cartes.length && vues.add(k)) yield widget.cartes[k];
    }
  }

  double _loin((int, int) p) => (p.$1 - (widget.colonnes - 1) / 2).abs() + (p.$2 - (widget.lignes - 1) / 2).abs();

  Future<void> _travailler() async {
    if (_travaille || !mounted) return;
    _travaille = true;
    try {
      await GoogleFonts.pendingFonts().timeout(const Duration(seconds: 3), onTimeout: () => const []);
    } catch (_) {
      // sans réseau : la police de secours
    }
    if (_images.isEmpty) {
      await attendrePoliceSecours([
        for (final c in _visibles) ...[c.nom(widget.langue), if (resumeCarte(c).$1 case final t?) t, ...resumeCarte(c).$2],
      ]);
    }
    while (mounted) {
      final reste = _visibles.where((c) => !_images.containsKey(_cle(c)) || _aRefaire.contains(_cle(c))).toList();
      if (reste.isEmpty) break;
      final c = reste.first;
      // les photos suivantes se téléchargent pendant qu'on dessine celle-ci
      for (final d in reste.skip(1).take(4)) {
        if (d.vignette case final v? when _demandees.add(v)) unawaited(prechargerVignette(d, context));
      }
      if (!await _dessiner(c)) break;
      await Future<void>.delayed(const Duration(milliseconds: 40)); // la page respire entre deux cartes
    }
    _travaille = false;
    if (!mounted) return;
    final utiles = {for (final c in widget.cartes) _cle(c)};
    _aRefaire.retainAll(utiles);
    _images.removeWhere((k, i) {
      if (utiles.contains(k)) return false;
      i.dispose();
      return true;
    });
    setState(() => _enCours = null);
  }

  /// Dessine la carte dans l'atelier (caché derrière le mur) et la garde en image. Faux : le navigateur n'a pas pu.
  Future<bool> _dessiner(CarteCollection c) async {
    final cle = _cle(c), prete = _prete = Completer<void>();
    _aRefaire.remove(cle);
    setState(() {
      _enCours = c;
      _tour++;
    });
    await prete.future.timeout(_attenteMax, onTimeout: () {});
    await WidgetsBinding.instance.endOfFrame;
    if (!mounted) return false;
    final b = _atelier.currentContext?.findRenderObject();
    if (b is! RenderRepaintBoundary || !b.hasSize) return false;
    try {
      final image = await b.toImage(pixelRatio: math.min(3, widget.echelle));
      if (!mounted) {
        image.dispose();
        return false;
      }
      _images[cle]?.dispose();
      _images[cle] = image; // montrée avec la mise en place de la carte suivante : un seul dessin de la page au lieu de deux
      return true;
    } catch (e) {
      debugPrint('Mur de cartes : $e');
      return false;
    }
  }

  Widget _case(int k) {
    final dos = DosCarte(largeur: widget.largeur);
    if (k >= widget.cartes.length) return dos;
    final image = _images[_cle(widget.cartes[k])];
    if (image == null) return dos;
    return Stack(clipBehavior: Clip.none, children: [
      dos,
      Positioned(
        left: -_bord,
        top: -_bord,
        right: -_bord,
        bottom: -_bord,
        // pas de fondu : chaque image d'une animation ferait redessiner toute la page
        child: RawImage(image: image, fit: BoxFit.fill, filterQuality: FilterQuality.medium),
      ),
    ]);
  }

  @override
  Widget build(BuildContext context) {
    final l = widget.largeur, c = _enCours;
    return Stack(clipBehavior: Clip.none, children: [
      if (c != null)
        Positioned(
          left: 0,
          top: 0,
          child: RepaintBoundary(
            key: _atelier,
            child: Padding(
              padding: const EdgeInsets.all(_bord),
              child: VisuelCarte(
                  key: ValueKey(_tour),
                  carte: c,
                  largeur: l,
                  vignette: true,
                  reflets: false,
                  onPret: () {
                    if (_prete?.isCompleted == false) _prete!.complete();
                  }),
            ),
          ),
        ),
      // le mur couvre l'atelier
      Row(mainAxisSize: MainAxisSize.min, children: [
        for (var x = 0; x < widget.colonnes; x++)
          Transform.translate(
            offset: Offset(0, x.isOdd ? -l * .6 : 0),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              for (var y = 0; y < widget.lignes; y++) _case(caseDuMur(x, y, widget.cases)),
            ]),
          ),
      ]),
    ]);
  }
}
