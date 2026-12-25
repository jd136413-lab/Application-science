// La grande ouverture d'une pochette (22/12/2026, Maxime : « une très belle animation comme TCG Pocket… mets le paquet »,
// puis, après l'essai : « ne fais pas le truc où tu choisis ton paquet, ça saccade, pas de zoom pour une carte rare, juste
// un petit effet en accord avec la carte »). Le déroulé :
//  1. la pochette arrive en tournant et s'incline avec le doigt ou le téléphone ;
//  2. on la déchire en glissant le doigt sur les pointillés, dans le sens qu'on veut (rien d'autre ne l'ouvre) : la languette s'enroule, la lumière s'échappe ;
//  3. les cartes sortent, la pochette tombe ;
//  4. on les retourne une à une, ou toutes d'un coup ; chaque carte a son petit effet (etincelles.dart) ;
//  5. le bilan : la plus rare en grand, les quatre autres dessous.
// Un gros lot acheté passe d'abord par la mosaïque (avalanche.dart), puis par les étapes 3 à 5 avec ses 5 plus belles cartes.
//
// Pour que ce soit fluide sur un petit téléphone :
//  • chaque carte devient une image fixe avant le début (rien ne se charge ni ne s'écrit pendant l'animation) ;
//  • toute la scène est peinte par un seul pinceau, à partir de quelques images préparées : aucun flou calculé en route ;
//  • une seule horloge, des ressorts : aucune carte ne change de place d'un coup, donc aucune image qui clignote.

import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'avalanche.dart';
import 'chargement_cartes.dart';
import 'collection.dart';
import 'ecrans_cartes.dart' show couleurRarete, infoAlbum, irise, nomRarete;
import 'etincelles.dart';
import 'montee.dart';
import 'pochette_brillante.dart';
import 'reflets.dart';
import 'sons.dart';
import 'visuel_carte.dart';

const _nuit = Color(0xFF070816);
const _or = Color(0xFFE0A800);

/// À partir de cette rareté (Épique), la carte se fait attendre : une lueur bat doucement derrière elle.
const int rareteAttendue = 6;

enum _Phase { prepare, arrivee, paquet, sortie, avalanche, pile, bilan }

double _entre(double v, double de, double a, [Curve c = Curves.linear]) => c.transform(((v - de) / (a - de)).clamp(0.0, 1.0));

/// Une carte de la scène : son image fixe, sa place, son retournement. Tout bouge par ressorts.
class _Acteur {
  final CarteCollection carte;
  final bool nouvelle;
  _Acteur(this.carte, this.nouvelle);

  ui.Image? image, avant; // [avant] : la même carte sans sa photo, si elle a été montrée avant qu'elle arrive
  double fondu = 1; // 0 : on voit encore [avant], 1 : la carte avec sa photo
  bool complete = false; // la photo est là (ou il n'y en aura pas)
  List<Color> couleurs = const [Colors.white];
  final PinceauReflets reflets = PinceauReflets();

  Offset p = Offset.zero, vp = Offset.zero; // centre
  double l = 0, vl = 0; // largeur
  double f = 0, vf = 0, cible = 0; // retournement, en demi-tours : 0 dos, ±1 face, ±3 face après un tour de plus
  double suit = 0; // 0 = posée, 1 = suit la main (passe de l'un à l'autre en douceur)
  double attente = 0; // avant de se retourner toute seule
  bool partie = false; // rangée en bas
  bool vue = false; // son effet a été joué
  late final TextPainter badgeDouble = TextPainter(
      text: TextSpan(text: '${avecSigne('+', '${poussiereDoubleCarte[r]}', etat.langue)} ', style: police(policeTexte, taille: 23, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1), children: [
        TextSpan(text: String.fromCharCode(Icons.auto_awesome_rounded.codePoint), style: TextStyle(fontFamily: Icons.auto_awesome_rounded.fontFamily)),
      ]),
      textDirection: TextDirection.ltr)
    ..layout();
  bool sansImage = false; // l'appareil n'a pas pu la figer : la vraie carte est posée par-dessus
  double lustre = 0; // 1 au moment où elle apparaît, puis redescend : la lumière la balaie

  int get r => carte.rarete;
  bool get deFace => cible != 0 && f.abs() > cible.abs() - .5;
  bool calee = false; // elle ne tourne plus du tout
  bool get posee => cible != 0 && (f.abs() - cible.abs()).abs() < .25;

  /// Vers (centre, largeur), raideur en 1/s².
  void aller(Offset c, double largeur, double dt, double raideur) {
    final frein = 2 * math.sqrt(raideur);
    vp += ((c - p) * raideur - vp * frein) * dt;
    p += vp * dt;
    vl += ((largeur - l) * raideur - vl * frein) * dt;
    l += vl * dt;
  }

  void tourner(double dt) {
    final k = r >= rareteAttendue ? 34.0 : 62.0 - 3 * r; // une carte rare tourne plus lentement
    vf += ((cible - f) * k - vf * 1.86 * math.sqrt(k)) * dt;
    f += vf * dt;
  }

  Rect get rect => Rect.fromCenter(center: p, width: l, height: hauteurCarte(l));
}

class OuverturePaquet extends StatefulWidget {
  final List<CarteCollection> cartes;
  final List<bool> nouvelles;

  /// Boutons du bilan.
  final List<Widget> boutons;
  final VoidCallback onFermer;

  /// Les cartes de la pochette d'après : leurs photos se chargent pendant qu'on regarde le bilan.
  final List<CarteCollection> suivantes;

  /// Un lot acheté : sa catégorie, et toutes ses cartes (de la plus commune à la plus rare ; les 5 dernières sont [cartes]).
  final String? album;
  final Ouverture? lot;

  /// Au bilan, toucher la grande carte ouvre sa fiche.
  final void Function(CarteCollection)? onFiche;

  /// La pochette vient d'être ouverte (une seule fois) : avant, fermer l'écran ne perd rien.
  final VoidCallback? onOuvert;

  /// L'écran d'attente déjà affiché pendant le tirage : il continue ici sans repartir de zéro.
  final GlobalKey? chargement;
  const OuverturePaquet({super.key, this.chargement, required this.cartes, required this.nouvelles, required this.boutons, required this.onFermer, this.suivantes = const [], this.album, this.lot, this.onFiche, this.onOuvert});

  @override
  State<OuverturePaquet> createState() => _OuverturePaquetState();
}

class _OuverturePaquetState extends State<OuverturePaquet> with SingleTickerProviderStateMixin {
  static const _petite = 44.0, _bas = 176.0, _haut = 50.0;

  late final Ticker _horloge = createTicker(_pas);
  final ValueNotifier<double> _t = ValueNotifier(0);
  double _debut = 0, _dernier = 0;
  _Phase _phase = _Phase.prepare;

  late final List<_Acteur> _acteurs = [for (final (i, c) in widget.cartes.indexed) _Acteur(c, widget.nouvelles[i])];
  late final List<GlobalKey> _cles = [for (final _ in widget.cartes) GlobalKey()];
  final Etincelles _vols = Etincelles();
  final Montee _montee = Montee();
  _Acteur? _enMontee;
  double _sens2 = 1; // sens du retournement après la montée
  PochetteBrillante? _pochette;
  _Decor? _decor;

  /// Un gros lot : toutes ses cartes jaillissent d'abord (avalanche.dart).
  late Avalanche? _avalanche = (widget.lot?.cartes.length ?? 0) > widget.cartes.length ? Avalanche(widget.lot!.cartes, widget.lot!.nouvelles) : null;
  final GlobalKey _cleMosaique = GlobalKey();
  int _mosaiquePretes = 0;
  bool _vite = false;
  bool _delai = false; // on a assez attendu les photos
  bool _pochetteFinie = false; // la pochette est prête, ou impossible à dessiner sur cet appareil

  // pochette en main
  /// La personne a réduit les animations de son téléphone : pas de pochette à déchirer, pas de secousse ni de pluie, les cartes
  /// se retournent simplement.
  bool _calme = false;
  double _monteeDe(_Acteur a) => _calme ? 0 : Montee.dureeDe(a.r);
  Offset _incl = Offset.zero;
  Offset? _doigt;
  double _dechire = 0, _finDechirure = -1;
  int _sens = 0, _cran = 0;

  int _i = 0; // carte du dessus
  bool _tire = false;
  double _attente = 0;
  int _souffles = 0;

  late final List<int> _ordre = [widget.cartes.length - 1, for (var k = 0; k < widget.cartes.length - 1; k++) k];
  bool _bilanFini = false;

  Color _teinte = const Color(0xFF3A48C8);
  double _force = .35, _rayons = 0, _eclair = 0, _blanc = 0, _ombre = 0;
  Size _ecran = Size.zero;

  _Acteur get _dessus => _acteurs[_i];
  _Acteur get _derniere => _acteurs.last;
  double get _depuis => _t.value - _debut;

  @override
  void initState() {
    super.initState();
    _horloge.start();
    Lumiere.instance.demander();
    Sons.instance.preparer();
    Future.wait([
      (widget.album == null ? PochetteBrillante.charger() : PochetteBrillante.duLot(widget.album!, widget.lot?.cartes.length ?? widget.cartes.length)).then<PochetteBrillante?>((p) => p, onError: (Object _) => null),
      Etincelles.preparer(),
      PinceauReflets.charger(),
    ]).then((l) {
      if (!mounted) {
        if (widget.album != null) (l.first as PochetteBrillante?)?.liberer();
        return;
      }
      setState(() {
        _pochette = l.first as PochetteBrillante?;
        _pochetteFinie = true;
      });
      _commencer();
    });
    Future.delayed(Duration(seconds: _avalanche == null ? 10 : 15), () {
      _delai = true;
      _commencer();
    });
  }

  @override
  void dispose() {
    Lumiere.instance.rendre();
    Sons.instance.silence();
    _horloge.dispose();
    _t.dispose();
    for (final a in _acteurs) {
      a.image?.dispose();
      a.avant?.dispose();
      a.reflets.liberer();
    }
    _decor?.liberer();
    _avalanche?.liberer();
    if (widget.album != null) _pochette?.liberer();
    super.dispose();
  }

  void _passer(_Phase p) {
    if (!mounted) return;
    setState(() {
      _phase = p;
      _debut = _t.value;
    });
  }

  // ---------------------------------------------------------------- préparation

  double _dpr = 1;
  bool _decorDemande = false;
  Future<void> _preparerDecor(double dpr) async {
    if (_decorDemande) return;
    _decorDemande = true;
    try {
      await GoogleFonts.pendingFonts().timeout(const Duration(seconds: 2), onTimeout: () => const []);
    } catch (_) {
      // sans réseau : la police du téléphone
    }
    await attendrePoliceSecours([tr('NOUVEAU')]);
    final d = await _Decor.preparer(_ecran, math.min(900, _largeur * dpr));
    if (!mounted) return d.liberer();
    _decor = d;
    _commencer();
  }

  /// La carte [k] a sa photo : on en fait une image fixe et on relève ses couleurs.
  /// Photo arrivée en retard : la carte déjà retournée la reçoit en fondu.
  Future<void> _figer(int k, double dpr, {bool complete = true}) async {
    final a = _acteurs[k];
    if (a.complete || (!complete && a.image != null)) return;
    try {
      await GoogleFonts.pendingFonts().timeout(const Duration(seconds: 2), onTimeout: () => const []);
    } catch (_) {
      // idem
    }
    await attendrePoliceSecours();
    await WidgetsBinding.instance.endOfFrame;
    if (!mounted || a.complete || (!complete && a.image != null)) return;
    final b = _cles[k].currentContext?.findRenderObject();
    if (b is! RenderRepaintBoundary || !b.hasSize) return;
    final ui.Image image;
    try {
      image = await b.toImage(pixelRatio: math.min(dpr, 900 / _largeur));
    } catch (e) {
      debugPrint('Carte non figée : $e');
      if (mounted) setState(() => a.sansImage = true);
      return;
    }
    if (!mounted) return image.dispose();
    final couleurs = await _couleurs(image, couleurRarete(a.r));
    if (!mounted || a.complete || (!complete && a.image != null)) return image.dispose();
    setState(() {
      a.couleurs = couleurs;
      a.complete = complete;
      if (a.image != null) {
        a.avant?.dispose();
        a.avant = a.vue ? a.image : null;
        a.fondu = a.vue ? 0 : 1;
        if (!a.vue) a.image!.dispose();
      }
      a.image = image;
    });
    _commencer();
  }

  bool _mosaiqueDemandee = false;

  /// Toutes les cartes du lot, déjà rangées en mosaïque sous le fond, deviennent une seule image.
  Future<void> _figerMosaique() async {
    if (_mosaiqueDemandee) return;
    _mosaiqueDemandee = true;
    await WidgetsBinding.instance.endOfFrame;
    if (!mounted) return;
    final b = _cleMosaique.currentContext?.findRenderObject();
    try {
      final e = math.min(_dpr, 2.5);
      final i = await (b! as RenderRepaintBoundary).toImage(pixelRatio: e);
      if (!mounted) return i.dispose();
      setState(() => _avalanche!.figer(i, e));
    } catch (e) {
      debugPrint('Mosaïque non figée : $e');
      if (mounted) setState(() => _avalanche = null); // seulement les 5 plus belles
    }
    _commencer();
  }

  /// Les teintes vives de la photo, pour que l'effet s'accorde à la carte.
  static Future<List<Color>> _couleurs(ui.Image i, Color secours) async {
    final e = ui.PictureRecorder();
    Canvas(e).drawImageRect(i, Rect.fromLTWH(i.width * .08, i.height * .06, i.width * .84, i.height * .46), const Rect.fromLTWH(0, 0, 12, 9), Paint()..filterQuality = FilterQuality.medium);
    final d = e.endRecording(), p = await d.toImage(12, 9);
    d.dispose();
    final o = await p.toByteData();
    p.dispose();
    if (o == null) return [secours, Colors.white];
    final l = [
      for (var k = 0; k < 108; k++) HSVColor.fromColor(Color.fromARGB(255, o.getUint8(k * 4), o.getUint8(k * 4 + 1), o.getUint8(k * 4 + 2))),
    ]..sort((a, b) => (b.saturation * b.value).compareTo(a.saturation * a.value));
    // trois teintes différentes, ravivées pour se voir sur la nuit
    final choix = <HSVColor>[];
    for (final c in l) {
      if (c.saturation < .12 || choix.length == 3) break;
      if (choix.every((x) => (x.hue - c.hue).abs() > 28 && (x.hue - c.hue).abs() < 332)) choix.add(c);
    }
    return [
      for (final c in choix) c.withValue(math.max(.86, c.value)).withSaturation(math.min(.85, c.saturation * 1.1)).toColor(),
      Color.lerp(secours, Colors.white, .25)!,
      if (choix.isEmpty) Colors.white,
    ];
  }

  void _commencer() {
    if (!mounted || _phase != _Phase.prepare || _decor == null || _chauffe > 0) return;
    if (_acteurs.any((a) => !a.complete && !a.sansImage) && !_delai) return;
    if (_avalanche case final x? when x.planche == null) {
      if (_mosaiquePretes >= x.n || _delai) _figerMosaique();
      return;
    }
    if (!_pochetteFinie) return; // téléphone lent : on attend la pochette, on ne la saute pas
    _chauffe = 1;
  }

  /// Répétition générale, cachée sous le fond : chaque carte, chaque reflet et chaque étape est dessinée une fois pendant le
  /// chargement. Sinon le téléphone prépare tout ça au premier retournement, et l'image se fige (Maxime, 22/12 : « gros lag
  /// pour le premier paquet »).
  int _chauffe = 0;
  int get _nbChauffes => _acteurs.length + 4;

  void _repeter() {
    if (_chauffe == 0 || ++_chauffe <= _nbChauffes + 2) return;
    if (_t.value < 1.2 && !_calme) return; // le temps que le logo se compose : pas d'écran qui ne fait que clignoter
    if (_pochette == null || _calme) {
      _versPile(); // appareil qui ne sait pas dessiner la pochette : les cartes directement
      return;
    }
    _passer(_Phase.arrivee);
  }

  // ---------------------------------------------------------------- mesures

  Rect get _zoneMosaique => Rect.fromLTRB(12, 66, _ecran.width - 12, _ecran.height - 104);
  double get _basScene => _ecran.height - _bas;
  double get _largeur => math.min(math.min(_ecran.width - 36, 400.0), (_basScene - _haut - 16) / 1.36);
  Offset get _centre => Offset(_ecran.width / 2, (_haut + _basScene) / 2);
  Size get _taillePochette {
    final l = math.min(_ecran.width * .80, (_ecran.height - 150) / ratioPochette);
    return Size(l, l * ratioPochette);
  }

  Offset get _centrePochette => Offset(_ecran.width / 2, _haut + (_ecran.height - _haut - 36) / 2);
  /// Là où la carte et ce qui l'entoure peuvent se placer pendant la montée.
  Rect get _zone => _phase == _Phase.bilan ? Rect.fromLTRB(0, 62, _ecran.width, _place(1).top - 18) : Rect.fromLTRB(0, _haut, _ecran.width, _basScene + 20);
  Rect _case(int k) => Rect.fromCenter(
      center: Offset(_ecran.width / 2 + (k - (widget.cartes.length - 1) / 2) * (_petite + 9), _ecran.height - 12 - hauteurCarte(_petite) / 2),
      width: _petite,
      height: hauteurCarte(_petite));

  /// Place de la carte de rang [rang] dans le bilan : 0 = la grande, puis la rangée du dessous.
  Rect _place(int rang) {
    const boutons = 74.0, dessus = 88.0, espace = 9.0;
    final n = widget.cartes.length - 1;
    final l = math.min((_ecran.width - 32 - espace * (n - 1)) / n, 96.0), h = hauteurCarte(l);
    final yBas = _ecran.height - boutons - h - 14;
    if (rang > 0) return Rect.fromLTWH(_ecran.width / 2 + (rang - 1 - n / 2) * (l + espace) + espace / 2, yBas, l, h);
    final dispo = yBas - dessus - 26, g = math.min(math.min(dispo / 1.36, _ecran.width - 72), 380.0);
    return Rect.fromCenter(center: Offset(_ecran.width / 2, dessus + dispo / 2), width: g, height: hauteurCarte(g));
  }

  // ---------------------------------------------------------------- le temps

  void _pas(Duration d) {
    final t = d.inMicroseconds / 1e6, dt = math.min(t - _dernier, .05);
    _dernier = t;
    if (_ecran.isEmpty || dt <= 0) return;
    // inclinaison : le doigt, sinon le téléphone, sinon un léger balancement
    final l = Lumiere.instance, libre = _calme ? Offset.zero : Offset(math.sin(t * .8) * .34, math.sin(t * .57 + 1) * .22);
    final cible = _calme ? Offset.zero : _doigt ?? (l.capteur ? l.valeur + libre * .35 : libre);
    _incl = Offset.lerp(_incl, cible, 1 - math.pow(.002, dt).toDouble())!;

    if (_phase == _Phase.prepare) _repeter();
    if (_phase == _Phase.arrivee && t - _debut > 1.05) _passer(_Phase.paquet);
    if (_phase == _Phase.paquet && _finDechirure >= 0) {
      _avancer(_dechire + dt * (1.2 + 3.2 * _finDechirure));
      _finDechirure += dt * 4;
      if (_dechire >= 1) _ouvrir();
    }
    if (_phase == _Phase.sortie) {
      // recalculé ici : la pochette a pu s'ouvrir à l'instant, l'âge de l'étape repart alors de zéro
      final v = t - _debut;
      _placerSortie(v);
      if (v > 1.95) _versPile();
    }
    if (_phase == _Phase.avalanche) {
      final x = _avalanche!, avant = x.vues(_age);
      _age += dt * (_vite ? 4 : 1);
      final apres = x.vues(_age);
      if (apres != avant) {
        if (apres % 4 == 0 || apres == x.simples) HapticFeedback.selectionClick();
        scheduleMicrotask(() => mounted ? setState(() {}) : null); // les comptes
      }
      if (_age >= x.fin) _finirAvalanche();
    }
    // la montée en puissance d'une belle carte, puis son retournement
    if (_montee.avancer(dt, _vols, _enMontee?.rect ?? Rect.zero, _ecran)) {
      final a = _enMontee!;
      a.cible = _sens2 * (a.r >= rareteAttendue ? 3 : 1);
      a.vf = _sens2 * (a.r >= rareteAttendue ? 5 : 2);
      HapticFeedback.mediumImpact();
      if (_montee.vite) Sons.instance.arreter('montee_${a.r}');
      if (a.image == null) _figerRetards();
      scheduleMicrotask(() => mounted ? setState(() {}) : null);
    }
    // petits pas réguliers : les ressorts restent doux même si le téléphone perd des images
    final n = (dt / .009).ceil();
    for (var k = 0; k < n; k++) {
      _ressorts(dt / n);
    }
    if (_phase == _Phase.pile && !_dessus.deFace && _dessus.cible == 0) {
      _attente += dt;
      if (_dessus.r >= rareteAttendue && (_attente / 1.15).floor() != _souffles) {
        _souffles = (_attente / 1.15).floor();
        if (_souffles <= 4) HapticFeedback.lightImpact();
        if (!_calme) _vols.souffle(_dessus.rect, couleurRarete(_dessus.r), 7);
      }
    }
    // ambiance : la couleur de la carte qu'on regarde
    final (Color c, double f, double rayons) = switch (_phase) {
      _Phase.prepare || _Phase.arrivee => (const Color(0xFF3A48C8), .38, 0.0),
      _Phase.paquet => (const Color(0xFF5B4CF0), .36 + .25 * _dechire, 0.0),
      _Phase.sortie || _Phase.avalanche => (couleurRarete(_derniere.r), .52, 0.0),
      _ when _enMontee != null => (couleurRarete(_montee.r), .30 + .5 * _montee.p, _montee.p * _montee.p * math.max(0, .16 * (_montee.r - 4))),
      _Phase.pile => _dessus.vue ? (couleurRarete(_dessus.r), .30 + .045 * _dessus.r, _forceRayons(_dessus.r)) : (_dessus.r >= rareteAttendue ? couleurRarete(_dessus.r) : const Color(0xFF3A48C8), .26, 0.0),
      _Phase.bilan => _acteurs[_ordre.first].vue ? (couleurRarete(_acteurs[_ordre.first].r), .55, _forceRayons(_acteurs[_ordre.first].r)) : (const Color(0xFF3A48C8), .30, 0.0),
    };
    final k = 1 - math.pow(.03, dt).toDouble();
    _teinte = Color.lerp(_teinte, c, k)!;
    _force += (f - _force) * k;
    _rayons += (rayons - _rayons) * k;
    _eclair = math.max(0, _eclair - dt * 2.6);
    _blanc += (_eclair - _blanc) * (1 - math.exp(-14 * dt)); // la lumière monte et descend, elle n'éclate pas sur une seule image
    _ombre += (_montee.ombre - _ombre) * (1 - math.exp(-9 * dt));
    _vols.avancer(dt);
    _t.value = t;
  }

  static double _forceRayons(int r) => r < 5 ? 0 : .30 + .10 * (r - 5);

  void _ressorts(double dt) {
    if (_phase == _Phase.pile) {
      for (final (k, a) in _acteurs.indexed) {
        if (a.partie) {
          final c = _case(k);
          a.aller(c.center, _petite, dt, 105);
        } else {
          final j = k - _i;
          var (c, l) = (_centre + Offset(0, -6.0 * j - .010 * j * hauteurCarte(_largeur)), _largeur * (1 - .020 * j));
          final monte = _montee.active && identical(a, _enMontee);
          if (monte) (c, l) = _montee.recul(_zone, c, l);
          a.aller(c, l, dt, monte ? 60 : 150);
        }
      }
    } else if (_phase == _Phase.bilan) {
      for (final (rang, k) in _ordre.indexed) {
        final r = _place(rang);
        final monte = _montee.active && identical(_acteurs[k], _enMontee);
        final (c, l) = monte ? _montee.recul(_zone, r.center, r.width) : (r.center, r.width);
        _acteurs[k].aller(c, l, dt, monte ? 60 : 88);
      }
    }
    if (_phase.index < _Phase.pile.index) return;
    final tenue = _phase == _Phase.bilan ? _acteurs[_ordre.first] : _dessus;
    for (final a in _acteurs) {
      a.suit += ((identical(a, tenue) ? 1 : 0) - a.suit) * (1 - math.exp(-8 * dt));
      if (a.attente > 0) {
        a.attente -= dt;
        if (a.attente <= 0) {
          if (identical(a, _derniere) && _monteeDe(a) > 0) {
            _sens2 = 1;
            _enMontee = a;
            _montee.demarrer(a.carte);
            Sons.instance.jouer('montee_${a.r}');
          } else {
            a.cible = 1;
          }
          _figerRetards();
          HapticFeedback.lightImpact();
        }
      }
      if (!(_tire && identical(a, _dessus)) && (a.cible == 0 || a.image != null || a.sansImage)) a.tourner(dt);
      if (!a.vue && a.deFace && a.cible != 0) _reveler(a);
      if (a.vue && !a.calee && (a.f - a.cible).abs() < .01 && a.vf.abs() < .05) {
        a.calee = true;
        if (photoIllisible(a.carte) || a.sansImage) scheduleMicrotask(() => mounted ? setState(() {}) : null);
      }
      a.lustre = math.max(0, a.lustre - dt * .75);
      if (a.fondu < 1) a.fondu = math.min(1, a.fondu + dt * 2.4);
    }
  }

  /// La face vient d'apparaître : le petit effet de la carte.
  void _reveler(_Acteur a) {
    a
      ..vue = true
      ..lustre = 1;
    a.r >= 5 ? HapticFeedback.heavyImpact() : HapticFeedback.mediumImpact();
    Sons.instance.jouer('revele_${a.r}');
    if (!a.nouvelle) Future.delayed(const Duration(milliseconds: 340), () => mounted ? Sons.instance.jouer('poussiere') : null);
    if (identical(a, _enMontee)) {
      _enMontee = null;
      _montee.exploser(a.rect, a.r, _vols, a.couleurs);
      if (a.r >= 5) _rayons = math.max(_rayons, .55 + .09 * (a.r - 5));
      if (a.r >= 7) _eclair = .62 + .06 * (a.r - 7);
      if (a.r >= 8) {
        for (var k = 1; k < 4; k++) {
          Future.delayed(Duration(milliseconds: 90 * k), HapticFeedback.heavyImpact);
        }
      }
    }
    if (!_calme) _vols.effet(a.carte, a.rect, a.couleurs);
    // le tour de texte change au prochain affichage, pas pendant le calcul de l'image
    scheduleMicrotask(() {
      if (!mounted) return;
      setState(() {
        if (_phase == _Phase.bilan && !_bilanFini && _acteurs.every((x) => x.vue)) _terminer();
      });
    });
  }

  // ---------------------------------------------------------------- déchirer

  void _avancer(double v) {
    _dechire = v.clamp(0.0, 1.0);
    final cran = (_dechire * 22).floor();
    if (cran <= _cran) return;
    final son = (cran - 1) ~/ 2; // le son avance avec le doigt : un morceau tous les deux crans
    if (_cran == 0 || son != (_cran - 1) ~/ 2) Sons.instance.jouer('cran_$son');
    _cran = cran;
    HapticFeedback.selectionClick();
    final t = _taillePochette, x = _sens > 0 ? t.width * _dechire : t.width * (1 - _dechire);
    _vols.confettis(_centrePochette + Offset(x - t.width / 2, t.height * (ligneDechirure - .5)), 6, force: .8);
  }

  void _finir() {
    if (_phase != _Phase.paquet || _finDechirure >= 0) return;
    if (_sens == 0) _sens = 1;
    _finDechirure = 0;
  }

  bool _ouverte = false;
  void _signalerOuverte() {
    if (_ouverte) return;
    _ouverte = true;
    widget.onOuvert?.call();
  }

  void _ouvrir() {
    _signalerOuverte();
    HapticFeedback.heavyImpact();
    Sons.instance.jouer('ouvre');
    _doigt = null;
    _dechire = 1;
    _eclair = .62;
    final t = _taillePochette, y = _centrePochette.dy + t.height * (ligneDechirure - .5);
    for (var k = 0; k < 7; k++) {
      _vols.confettis(Offset(_centrePochette.dx + t.width * (k / 6 - .5) * .9, y), 10, force: 1.3);
    }
    if (_avalanche != null) {
      _age = 0;
      return _passer(_Phase.avalanche);
    }
    _placerSortie(0);
    _passer(_Phase.sortie);
  }

  double _age = 0; // depuis que le lot est ouvert

  /// La mosaïque est retournée : les 5 plus belles quittent leur place et viennent en main, le reste s'éteint.
  void _finirAvalanche() {
    final x = _avalanche!;
    for (final (k, a) in _acteurs.indexed) {
      final r = x.cases[x.simples + k];
      a
        ..p = r.center
        ..l = r.width
        ..vp = Offset.zero
        ..vl = 0;
    }
    HapticFeedback.mediumImpact();
    _attente = 0;
    _passer(_Phase.pile);
  }

  /// Les cartes montent ensemble de la pochette, puis viennent vers nous.
  void _placerSortie(double v) {
    final tp = _taillePochette, l0 = tp.width * .80;
    final montee = _entre(v, .22, 1.05, Curves.easeInOutCubic), devant = _entre(v, 1.0, 1.85, Curves.easeInOutCubic);
    final y0 = _centrePochette.dy + tp.height * .045 - hauteurCarte(l0) * .62 * montee;
    for (final (k, a) in _acteurs.indexed) {
      final l1 = _largeur * (1 - .020 * k), y1 = _centre.dy - 6.0 * k - .010 * k * hauteurCarte(_largeur);
      a
        ..l = ui.lerpDouble(l0 * (1 - .020 * k), l1, devant)!
        ..p = Offset(_centre.dx, ui.lerpDouble(y0 - 4.5 * k, y1, devant)!)
        ..vp = Offset.zero
        ..vl = 0;
    }
  }

  void _versPile() {
    _signalerOuverte();
    if (_avalanche != null && _phase == _Phase.prepare) {
      // animations réduites : la mosaïque directement, déjà retournée
      _age = _avalanche!.fin - (_calme ? 1.2 : 0);
      return _passer(_Phase.avalanche);
    }
    _placerSortie(9);
    HapticFeedback.lightImpact();
    _attente = 0;
    _passer(_Phase.pile);
  }

  // ---------------------------------------------------------------- retourner

  /// Photo pas encore arrivée (réseau lent) : la carte est figée telle qu'elle est, puis elle se retourne. Elle ne change plus
  /// ensuite d'un coup : sa photo la rejoint en fondu dès qu'elle arrive.
  void _figerRetards() {
    for (final (k, a) in _acteurs.indexed) {
      if ((a.cible != 0 || identical(a, _enMontee)) && a.image == null) _figer(k, _dpr, complete: false);
    }
  }

  void _retourner(double sens) {
    if (_dessus.cible != 0 || _montee.active) return;
    if (_monteeDe(_dessus) > 0) {
      _sens2 = sens;
      _enMontee = _dessus;
      _montee.demarrer(_dessus.carte);
      Sons.instance.jouer('montee_${_dessus.r}');
    } else {
      _dessus.cible = sens;
    }
    _figerRetards();
    HapticFeedback.selectionClick();
    setState(() {});
  }

  void _terminer() {
    _bilanFini = true;
    Future.delayed(const Duration(milliseconds: 1500), () async {
      for (final c in widget.suivantes) {
        if (!mounted) return;
        await prechargerCarte(context, c);
      }
    });
  }

  void _suivante() {
    if (!_dessus.vue || !_dessus.posee) return;
    if (_i == widget.cartes.length - 1) {
      _terminer();
      _passer(_Phase.bilan);
      return;
    }
    setState(() {
      _dessus.partie = true;
      _i++;
      _attente = 0;
      _souffles = 0;
    });
  }

  /// Toutes d'un coup : les cartes se posent, se retournent en cascade, la plus rare en dernier.
  void _toutes() {
    if (_phase != _Phase.pile || _i > 0 || _dessus.cible != 0 || _montee.active) return;
    HapticFeedback.mediumImpact();
    final n = widget.cartes.length;
    for (var k = 0; k < n; k++) {
      _acteurs[k].attente = k < n - 1 ? .75 + .24 * k : .75 + .24 * k + (_derniere.r >= rareteAttendue ? .75 : .30);
    }
    _passer(_Phase.bilan);
  }

  // ---------------------------------------------------------------- gestes

  void _viser(Offset o) {
    final (Offset c, double l) = switch (_phase) { _Phase.pile => (_centre, _largeur), _Phase.bilan => (_place(0).center, _place(0).width), _ => (_centrePochette, _taillePochette.width) };
    _doigt = Offset(((o.dx - c.dx) / l * 1.7).clamp(-1, 1), ((o.dy - c.dy) / l * 1.25).clamp(-1, 1));
  }

  void _toucher(Offset o) {
    if (_montee.active) {
      if (_montee.age > .5) _montee.vite = true; // pressé : la montée s'accélère
      return;
    }
    switch (_phase) {
      case _Phase.paquet:
        // un toucher ne l'ouvre pas : il faut glisser sur la coupure (Maxime, 22/12) ; sauf avec un lecteur d'écran
        if (MediaQuery.accessibleNavigationOf(context)) _finir();
      case _Phase.avalanche:
        if (_age > _avalanche!.debutVague) _vite = true; // pressé : la vague s'accélère
      case _Phase.pile:
        _dessus.cible == 0 ? _retourner(1) : _suivante();
      case _Phase.bilan:
        if (!_bilanFini) return;
        for (var rang = 1; rang < _ordre.length; rang++) {
          if (_place(rang).inflate(4).contains(o)) {
            HapticFeedback.selectionClick();
            setState(() {
              final k = _ordre[rang];
              _ordre[rang] = _ordre[0];
              _ordre[0] = k;
              _acteurs[k].lustre = .8;
            });
            return;
          }
        }
        if (_place(0).contains(o)) widget.onFiche?.call(_acteurs[_ordre[0]].carte);
      default:
    }
  }

  /// Où en était la scène quand le doigt s'est posé : un seul geste ne déchire pas ET ne retourne pas une carte.
  (_Phase, int)? _prise;

  /// Le doigt s'est posé sur la ligne à déchirer : lui seul ouvre la pochette.
  bool _coupe = false;
  bool _surCoupure(Offset o, double ecart) {
    final t = _taillePochette, y = _centrePochette.dy + t.height * (ligneDechirure - .5);
    return (o.dy - y).abs() <= ecart && (o.dx - _centrePochette.dx).abs() <= t.width / 2 + 40;
  }

  void _glisser(DragUpdateDetails d) {
    if (_prise != (_phase, _i) || _montee.active) return;
    if (_phase == _Phase.paquet && _finDechirure < 0) {
      if (!_surCoupure(d.localPosition, 60)) _coupe = false; // le doigt s'est écarté : il faut reprendre sur la coupure
      if (!_coupe) return;
      if (_sens == 0) {
        if (d.delta.dx.abs() < .5) return;
        _sens = d.delta.dx > 0 ? 1 : -1;
      }
      _avancer(_dechire + math.max(0, d.delta.dx * _sens) / (_taillePochette.width * .92));
      if (_dechire >= .86) _finir();
    } else if (_phase == _Phase.pile && _dessus.cible == 0) {
      _tire = true;
      final seuil = _monteeDe(_dessus) > 0 ? .5 - .035 * _dessus.r : .5; // une belle carte résiste : elle se charge d'abord
      _dessus
        ..f = (_dessus.f + d.delta.dx / _largeur * 1.15 / (1 + .05 * _dessus.r)).clamp(-seuil * 1.2, seuil * 1.2)
        ..vf = 0;
      if (_dessus.f.abs() >= seuil) {
        _tire = false;
        _retourner(_dessus.f.sign);
      }
    }
  }

  void _lacher(DragEndDetails? d) {
    _doigt = null;
    final v = d?.velocity.pixelsPerSecond.dx ?? 0;
    _coupe = false;
    if (_phase == _Phase.pile && _tire) {
      _tire = false;
      _dessus.vf = (v / _largeur).clamp(-6, 6);
      if (_dessus.f.abs() > .14 || v.abs() > 250) _retourner(_dessus.f.abs() > .05 ? _dessus.f.sign : v.sign);
    }
  }

  // ---------------------------------------------------------------- l'écran

  @override
  Widget build(BuildContext context) {
    _calme = MediaQuery.disableAnimationsOf(context);
    final dpr = _dpr = MediaQuery.devicePixelRatioOf(context);
    return LayoutBuilder(builder: (context, contraintes) {
      _ecran = contraintes.biggest;
      _avalanche?.placer(_zoneMosaique);
      _preparerDecor(dpr);
      return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
        // l'atelier, caché derrière la scène : les cartes y sont dessinées une fois pour devenir des images
        for (final (k, a) in _acteurs.indexed)
          if (!a.complete && !a.sansImage)
            Positioned(
              left: 0,
              top: 0,
              child: RepaintBoundary(
                  key: _cles[k], child: VisuelCarte(carte: a.carte, largeur: _largeur, marge: false, reflets: false, onPret: () => _figer(k, dpr))),
            ),
        if (_avalanche case final x? when x.planche == null)
          Positioned.fromRect(
            rect: _zoneMosaique,
            child: RepaintBoundary(
              key: _cleMosaique,
              child: Stack(children: [
                for (final (i, r) in x.cases.indexed)
                  Positioned.fromRect(
                    key: ValueKey(i),
                    rect: r.shift(-_zoneMosaique.topLeft),
                    child: VisuelCarte(carte: x.cartes[i], largeur: r.width, marge: false, reflets: false, vignette: true, onPret: () {
                      _mosaiquePretes++;
                      if (mounted) setState(() {});
                      _commencer();
                    }),
                  ),
              ]),
            ),
          ),
        Positioned.fill(child: RepaintBoundary(child: CustomPaint(isComplex: true, willChange: true, painter: _Scene(this)))),
        // photo que le navigateur montre sans la laisser lire (site seulement) : la vraie carte par-dessus, au repos
        for (final a in _acteurs)
          if ((photoIllisible(a.carte) || a.sansImage) && a.calee && (_phase == _Phase.pile ? identical(a, _dessus) : _bilanFini && identical(a, _acteurs[_ordre.first])))
            Positioned.fromRect(
              rect: _phase == _Phase.pile ? Rect.fromCenter(center: _centre, width: _largeur, height: hauteurCarte(_largeur)) : _place(0),
              child: IgnorePointer(
                  child: TweenAnimationBuilder<double>(
                      key: ValueKey('photo-${a.carte.id}'),
                      tween: Tween(begin: 0, end: 1),
                      duration: const Duration(milliseconds: 260),
                      builder: (_, v, e) => Opacity(opacity: v, child: e),
                      child: VisuelCarte(carte: a.carte, largeur: _phase == _Phase.pile ? _largeur : _place(0).width, marge: false))),
            ),
        Positioned.fill(
          child: Semantics(
            liveRegion: true,
            label: _vueParLecteur,
            child: Listener(
            onPointerDown: (e) => _viser(e.localPosition),
            onPointerMove: (e) => _viser(e.localPosition),
            onPointerUp: (_) => _doigt = null,
            onPointerCancel: (_) => _doigt = null,
            child: GestureDetector(
              behavior: HitTestBehavior.opaque,
              dragStartBehavior: DragStartBehavior.down,
              onTapUp: (d) => _toucher(d.localPosition),
              onPanDown: (d) {
                _prise = (_phase, _i);
                _coupe = _phase == _Phase.paquet && _surCoupure(d.localPosition, 34);
              },
              onPanUpdate: _glisser,
              onPanEnd: _lacher,
              onPanCancel: () => _lacher(null),
            ),
          ),
          ),
        ),
        ..._textes(),
        PositionedDirectional(start: 4, top: 0, child: IconButton(tooltip: tr('Fermer'), icon: const Icon(Icons.close_rounded, color: Colors.white), onPressed: widget.onFermer)),
        if (!_bilanFini)
          PositionedDirectional(
            start: 48,
            top: 0,
            child: ValueListenableBuilder(
              valueListenable: Sons.instance.actif,
              builder: (_, oui, __) => IconButton(
                tooltip: oui ? tr('Couper le son') : tr('Remettre le son'),
                icon: Icon(oui ? Icons.volume_up_rounded : Icons.volume_off_rounded, color: oui ? Colors.white : Colors.white54),
                onPressed: Sons.instance.basculer,
              ),
            ),
          ),
      ]);
    });
  }

  /// Pour un lecteur d'écran, la scène n'est qu'un dessin : on lui dit la carte qu'on voit.
  String? get _vueParLecteur {
    final a = _phase == _Phase.pile ? _dessus : (_phase == _Phase.bilan ? _acteurs[_ordre.first] : null);
    return a == null || !a.vue ? null : '${a.carte.nom(etat.langue)}, ${nomRarete(a.r)}';
  }

  /// La poussière des doubles déjà vus : tout le lot, ou les cartes de la pochette.
  int get _poussiereRendue {
    if (_avalanche case final x? when _phase == _Phase.avalanche) return x.poussiereA(_age);
    if (_phase.index < _Phase.pile.index) return 0;
    var n = _avalanche?.poussiereA(_avalanche!.fin) ?? 0;
    for (final a in _acteurs) {
      if (a.vue && !a.nouvelle) n += poussiereDoubleCarte[a.r];
    }
    return n;
  }

  /// Pendant la vague d'un gros lot : combien de cartes retournées, et combien de chaque rareté.
  List<Widget> _comptes(Widget Function(String, double, Color) ligne) {
    final x = _avalanche!, vues = x.vues(_age);
    final parRarete = <int, int>{};
    for (final c in x.cartes.take(vues)) {
      parRarete[c.rarete] = (parRarete[c.rarete] ?? 0) + 1;
    }
    return [
      if (_age > x.debutVague - .4)
        Positioned(left: 100, right: 100, top: 12, child: Center(child: ligne('\u2066$vues / ${x.n}\u2069', 26, Colors.white))),
      Positioned(
        left: 14,
        right: 14,
        top: _ecran.height - 92,
        height: 80,
        child: Center(
          child: Wrap(alignment: WrapAlignment.center, spacing: 6, runSpacing: 6, children: [
            for (final e in parRarete.entries)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(color: couleurRarete(e.key), borderRadius: BorderRadius.circular(30)),
                child: Text('${e.value} · ${nomRarete(e.key)}',
                    textScaler: TextScaler.noScaling, style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: Colors.white)),
              ),
          ]),
        ),
      ),
    ];
  }

  List<Widget> _textes() {
    Widget ligne(String t, double taille, Color c, [FontWeight g = FontWeight.w800, String famille = policeTitres]) =>
        FittedBox(fit: BoxFit.scaleDown, child: Text(t, textAlign: TextAlign.center, maxLines: 1, style: police(famille, taille: taille, graisse: g, couleur: c)));
    final r = _dessus.r;
    final (String cle, Widget? contenu, double haut) = switch (_phase) {
      _Phase.pile when _montee.active || (_dessus.cible != 0 && !_dessus.vue) => ('monte$_i', null, _basScene),
      _Phase.pile when _dessus.vue => (
          'nom$_i',
          Column(mainAxisSize: MainAxisSize.min, children: [
            FittedBox(fit: BoxFit.scaleDown, child: r >= 7 ? _NomEclatant(rarete: r) : ligne(r >= rareteAttendue ? exclame(nomRarete(r)) : nomRarete(r), r >= rareteAttendue ? 27 : 22, Color.lerp(couleurRarete(r), Colors.white, .35)!)),
            if (!_dessus.nouvelle) ligne(trv('Déjà dans ta collection : +{n} ✦', {'n': '${poussiereDoubleCarte[r]}'}), 15.5, const Color(0xFFD9BCFF)),
            const SizedBox(height: 2),
            ligne(tr('Touche pour continuer'), 13.5, Colors.white70, FontWeight.w400, policeTexte),
          ]),
          _basScene + 18
        ),
      _Phase.pile => (
          'tourne$_i',
          Column(mainAxisSize: MainAxisSize.min, children: [
            ligne(r >= rareteAttendue ? tr('Celle-ci est spéciale…') : tr('Retourne la carte'), 17, Colors.white),
            const SizedBox(height: 8),
            if (_i == 0)
              SizedBox(
                height: 38,
                child: FilledButton.icon(
                  style: FilledButton.styleFrom(
                      backgroundColor: Colors.white.withValues(alpha: .16), foregroundColor: Colors.white, shape: const StadiumBorder(), textStyle: police(policeTexte, taille: 14, graisse: FontWeight.w700)),
                  onPressed: _toutes,
                  icon: const Icon(Icons.dashboard_customize_rounded, size: 18),
                  label: Text(tr('Toutes d’un coup')),
                ),
              ),
          ]),
          _basScene + 8
        ),
      _ => ('', null, _basScene),
    };
    return [
      Positioned.fill(
        child: IgnorePointer(
          child: AnimatedSwitcher(
            duration: Duration.zero,
            reverseDuration: const Duration(milliseconds: 420),
            child: _phase != _Phase.prepare
                ? const SizedBox.shrink()
                : ChargementCartes(
                    key: widget.chargement,
                    pretes: _avalanche == null ? _acteurs.where((a) => a.complete || a.sansImage).length : math.min(_mosaiquePretes, _avalanche!.n),
                    total: _avalanche?.n ?? _acteurs.length),
          ),
        ),
      ),
      if (_phase == _Phase.avalanche) ..._comptes(ligne),
      if (_poussiereRendue case final n when n > 0)
        PositionedDirectional(
          end: 14,
          top: _phase == _Phase.pile ? 40 : 12,
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 5),
            decoration: BoxDecoration(color: const Color(0xFF6A2FD0), borderRadius: BorderRadius.circular(30)),
            child: Row(mainAxisSize: MainAxisSize.min, textDirection: TextDirection.ltr, children: [
              Text(avecSigne('+', '$n', etat.langue), style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white)),
              const SizedBox(width: 4),
              const Icon(Icons.auto_awesome_rounded, size: 14, color: Colors.white),
            ]),
          ),
        ),
      if (contenu != null)
        Positioned(
          left: 16,
          right: 16,
          top: haut,
          child: TweenAnimationBuilder<double>(
              key: ValueKey(cle),
              tween: Tween(begin: 0, end: 1),
              // la carte d'avant part se ranger en passant ici : le texte attend qu'elle soit passée
              duration: Duration(milliseconds: cle.startsWith('tourne') && _i > 0 ? 650 : 240),
              curve: cle.startsWith('tourne') && _i > 0 ? const Interval(.6, 1) : Curves.linear,
              builder: (_, v, e) => Opacity(opacity: v, child: e), child: Center(child: contenu)),
        ),
      if (_phase == _Phase.pile)
        PositionedDirectional(end: 18, top: 15, child: Text('${_i + 1} / ${widget.cartes.length}', textDirection: TextDirection.ltr, style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white70))),
      if (_phase == _Phase.bilan) ...[
        Positioned(
          left: 56,
          right: 56,
          top: 16,
          child: Column(children: [
            ligne(widget.album == null ? tr('Ta pochette') : infoAlbum(widget.album!).$3, 20, Colors.white),
            if (_bilanFini) FittedBox(fit: BoxFit.scaleDown, child: ligne(nomRarete(_acteurs[_ordre.first].r), 17, Color.lerp(couleurRarete(_acteurs[_ordre.first].r), Colors.white, .35)!)),
            if (_bilanFini && widget.onFiche != null)
              Padding(
                  padding: const EdgeInsets.only(top: 1),
                  child: FittedBox(fit: BoxFit.scaleDown, child: ligne(tr('Touche la grande carte pour lire sa fiche.'), 12, Colors.white60, FontWeight.w400, policeTexte))),
          ]),
        ),
        if (_bilanFini)
          Positioned(
            left: 16,
            right: 16,
            bottom: 14,
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 460),
                child: Row(children: [for (final (k, b) in widget.boutons.indexed) ...[if (k > 0) const SizedBox(width: 10), Expanded(child: b)]]),
              ),
            ),
          ),
      ],
    ];
  }
}

// ------------------------------------------------------------------ le décor, préparé une fois

/// Tout ce qui serait lent à calculer à chaque image (flous, dégradés, textes), dessiné une fois dans de petites images.
class _Decor {
  final ui.Image projecteurs, lueur, faisceau, rayons, dos, nouveau;
  _Decor._(this.projecteurs, this.lueur, this.faisceau, this.rayons, this.dos, this.nouveau);

  /// La lueur a la forme d'une carte, floue, avec une marge de 40 % autour.
  static const margeLueur = .40;

  void liberer() {
    for (final i in [projecteurs, lueur, faisceau, rayons, dos, nouveau]) {
      i.dispose();
    }
  }

  static Future<ui.Image> _image(double l, double h, void Function(Canvas, Size) peindre) async {
    final e = ui.PictureRecorder();
    peindre(Canvas(e), Size(l, h));
    final d = e.endRecording();
    final i = await d.toImage(l.round(), h.round());
    d.dispose();
    return i;
  }

  static Future<_Decor> preparer(Size ecran, double largeurDos) async {
    // le fond en blanc : sa couleur est donnée plus tard. Un quart de la taille suffit, tout y est doux.
    final e = 300 / ecran.shortestSide;
    final projecteurs = await _image(ecran.width * e, ecran.height * e, (c, s) {
      final centre = Offset(s.width / 2, s.height * .44);
      c.drawRect(Offset.zero & s, Paint()..shader = ui.Gradient.radial(centre, s.longestSide * .60, const [Color(0xD9FFFFFF), Color(0x59FFFFFF), Color(0x00FFFFFF)], const [0, .45, 1]));
      for (var k = 0; k < 4; k++) {
        final a = (k - 1.5) * -.20, long = s.height * 1.05, d = Offset(math.sin(a), math.cos(a)), n = Offset(d.dy, -d.dx), o = Offset(s.width * (.08 + .28 * k), -s.height * .04);
        c.drawPath(
            Path()
              ..moveTo(o.dx, o.dy)
              ..lineTo(o.dx + d.dx * long + n.dx * long * .12, o.dy + d.dy * long + n.dy * long * .12)
              ..lineTo(o.dx + d.dx * long - n.dx * long * .12, o.dy + d.dy * long - n.dy * long * .12)
              ..close(),
            Paint()
              ..shader = ui.Gradient.linear(o, o + d * long, const [Color(0x40FFFFFF), Color(0x00FFFFFF)])
              ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 5));
      }
    });
    final lueur = await _image(180, 180 / 1.8 * (1.36 + .8), (c, s) {
      const l = 100.0, h = 136.0;
      final r = RRect.fromRectAndRadius(Rect.fromCenter(center: s.center(Offset.zero), width: l, height: h), const Radius.circular(12));
      c.drawRRect(r, Paint()..color = const Color(0xA6FFFFFF)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12));
      c.drawRRect(r, Paint()..color = const Color(0x80FFFFFF)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
    });
    final faisceau = await _image(64, 256, (c, s) {
      c.drawPath(
          Path()
            ..moveTo(26, 256)
            ..lineTo(38, 256)
            ..lineTo(54, 0)
            ..lineTo(10, 0)
            ..close(),
          Paint()
            ..shader = ui.Gradient.linear(const Offset(0, 256), Offset.zero, const [Colors.white, Color(0x73FFFFFF), Color(0x00FFFFFF)], const [0, .35, 1])
            ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
    });
    final rayons = await _image(512, 512, (c, s) {
      final h = math.Random(3), o = s.center(Offset.zero);
      for (var k = 0; k < 18; k++) {
        final a = 2 * math.pi * k / 18 + h.nextDouble() * .25, l = .03 + .055 * h.nextDouble();
        c.drawPath(
            Path()
              ..moveTo(o.dx, o.dy)
              ..lineTo(o.dx + math.cos(a - l) * 256, o.dy + math.sin(a - l) * 256)
              ..lineTo(o.dx + math.cos(a + l) * 256, o.dy + math.sin(a + l) * 256)
              ..close(),
            Paint()..shader = ui.Gradient.radial(o, 256, [Colors.white.withValues(alpha: .75), Colors.white.withValues(alpha: .35), const Color(0x00FFFFFF)], const [0, .5, 1]));
      }
    });
    final dos = await _image(largeurDos, hauteurCarte(largeurDos), peindreDosCarte);
    final nouveau = await _image(150, 44, (c, s) {
      c.drawRRect(RRect.fromRectAndRadius(Offset.zero & s, const Radius.circular(22)), Paint()..color = const Color(0xFFFF5A8A));
      final p = TextPainter(text: TextSpan(text: tr('NOUVEAU'), style: police(policeTexte, taille: 23, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)), textDirection: TextDirection.ltr)..layout();
      final k = math.min(1.0, 128 / p.width);
      c.translate(75, 22);
      c.scale(k);
      p.paint(c, Offset(-p.width / 2, -p.height / 2));
      p.dispose();
    });
    return _Decor._(projecteurs, lueur, faisceau, rayons, dos, nouveau);
  }
}

// ------------------------------------------------------------------ toute la scène, d'un seul pinceau

class _Scene extends CustomPainter {
  final _OuverturePaquetState e;
  _Scene(this.e) : super(repaint: e._t);

  static final _doux = Paint()..filterQuality = FilterQuality.low;

  void _teinter(Canvas c, ui.Image i, Rect r, Color k, double a, {bool lumiere = false}) {
    if (a <= .004) return;
    c.drawImageRect(
        i,
        Offset.zero & Size(i.width.toDouble(), i.height.toDouble()),
        r,
        Paint()
          ..filterQuality = FilterQuality.low
          ..blendMode = lumiere ? BlendMode.plus : BlendMode.srcOver
          ..colorFilter = ColorFilter.mode(k.withValues(alpha: a.clamp(0, 1)), BlendMode.modulate));
  }

  /// Lueur en forme de carte derrière [r].
  void _lueur(Canvas c, Rect r, Color k, double a, {double gonfle = 1}) {
    const m = _Decor.margeLueur;
    _teinter(c, e._decor!.lueur, Rect.fromCenter(center: r.center, width: r.width * (1 + 2 * m) * gonfle, height: r.width * (1.36 + 2 * m) * gonfle), k, a);
  }

  Matrix4 _pose(Offset centre, Size t, {double rx = 0, double ry = 0, double rz = 0, double k = 1, double persp = .0011}) => Matrix4.identity()
    ..translateByDouble(centre.dx, centre.dy, 0, 1)
    ..multiply(Matrix4.identity()..setEntry(3, 2, persp))
    ..rotateX(rx)
    ..rotateY(ry)
    ..rotateZ(rz)
    ..scaleByDouble(k, k, 1, 1)
    ..translateByDouble(-t.width / 2, -t.height / 2, 0, 1);

  @override
  void paint(Canvas canvas, Size s) {
    canvas.drawRect((Offset.zero & s).inflate(60), Paint()..color = _nuit);
    if (e._decor == null) return;
    if (e._phase == _Phase.prepare && e._chauffe > 0 && e._chauffe <= e._nbChauffes) _repetition(canvas, s, e._chauffe - 1);
    final m = e._montee, secousse = m.secousse;
    canvas.translate(secousse.dx, secousse.dy);
    _fond(canvas, s);
    final vedette = e._enMontee ?? (e._phase == _Phase.bilan ? e._acteurs[e._ordre.first] : e._dessus);
    if (e._phase.index >= _Phase.pile.index) m.peindreFond(canvas, s, e._zone, vedette.rect, e._decor!.faisceau, _teinter);
    switch (e._phase) {
      case _Phase.arrivee || _Phase.paquet:
        _pochetteEnMain(canvas);
      case _Phase.sortie:
        _sortie(canvas);
      case _Phase.avalanche:
        if (e._depuis < 1.7 && e._pochette != null && !e._calme) _sortie(canvas, cartes: false);
        _mosaique(canvas);
      case _Phase.pile:
        if (e._avalanche != null && e._i == 0 && e._depuis < 1.1 && !e._calme) _mosaique(canvas, depart: e._depuis / 1.1);
        _pile(canvas);
      case _Phase.bilan:
        for (var rang = e._ordre.length - 1; rang >= 0; rang--) {
          _carte(canvas, e._acteurs[e._ordre[rang]], vive: rang == 0, badge: true);
        }
      default:
    }
    e._vols.peindre(canvas);
    if (e._blanc > .02) canvas.drawRect((Offset.zero & s).inflate(60), Paint()..color = Colors.white.withValues(alpha: e._blanc * e._blanc));
  }

  /// Une étape de la répétition, aussitôt recouverte par le fond.
  void _repetition(Canvas canvas, Size s, int k) {
    final n = e._acteurs.length, avant = (e._phase, e._debut, e._dechire, e._sens, e._rayons), t = e._t.value;
    e._rayons = .6;
    if (k < n) {
      final a = e._acteurs[k];
      e._phase = _Phase.pile;
      _fond(canvas, s);
      a
        ..p = e._centre
        ..l = e._largeur
        ..suit = 1
        ..lustre = .5
        ..cible = 1
        ..vue = true;
      for (final f in const [.25, .75, 1.0]) {
        a.f = f;
        _carte(canvas, a, vive: true, badge: true);
      }
      a.l = _OuverturePaquetState._petite;
      _carte(canvas, a, badge: true);
      a
        ..f = 0
        ..suit = 0
        ..lustre = 0
        ..cible = 0
        ..vue = false;
      _carte(canvas, a);
      if (Montee.dureeDe(a.r) > 0) {
        final m = e._montee;
        e._enMontee = a;
        a.l = e._largeur;
        for (final q in const [.5, .95]) {
          m.poser(a.carte, q);
          m.peindreFond(canvas, s, e._zone, a.rect, e._decor!.faisceau, _teinter);
          _carte(canvas, a, vive: true);
        }
        m.poserImpact(a.rect, a.r, .3);
        m.peindreFond(canvas, s, e._zone, a.rect, e._decor!.faisceau, _teinter);
        m.effacer();
        e._enMontee = null;
      }
    } else if (k < n + 3 && e._pochette != null) {
      e
        .._sens = 1
        .._phase = k == n ? _Phase.paquet : _Phase.sortie
        .._debut = t - (k == n ? .5 : k == n + 1 ? .12 : 1.3);
      if (k == n) {
        for (final d in const [0.0, .5]) {
          e._dechire = d;
          _pochetteEnMain(canvas);
        }
      } else {
        e._placerSortie(e._depuis);
        _sortie(canvas);
      }
    } else if (k == n + 3) {
      e._placerSortie(9);
      _pile(canvas);
      e._vols
        ..echantillon(e._centre)
        ..peindre(canvas);
      canvas.drawRect((Offset.zero & s).inflate(60), Paint()..color = const Color(0x40FFFFFF));
    }
    final (phase, debut, dechire, sens, rayons) = avant;
    e
      .._phase = phase
      .._debut = debut
      .._dechire = dechire
      .._sens = sens
      .._rayons = rayons;
    // en deux morceaux : un seul grand rectangle opaque ferait sauter le dessin d'en dessous
    final fond = Paint()..color = _nuit;
    canvas.drawRect(Rect.fromLTRB(-60, -60, s.width + 60, s.height / 2), fond);
    canvas.drawRect(Rect.fromLTRB(-60, s.height / 2 - 1, s.width + 60, s.height + 60), fond);
  }

  void _fond(Canvas canvas, Size s) {
    final d = e._decor!, t = e._t.value, c = e._teinte;
    _teinter(canvas, d.projecteurs, (Offset.zero & s).inflate(2), c, e._force);
    if (e._ombre > .01) canvas.drawRect((Offset.zero & s).inflate(60), Paint()..color = Colors.black.withValues(alpha: e._ombre));
    if (e._rayons > .01) {
      final o = e._phase == _Phase.bilan ? e._place(0).center : e._centre, r = s.longestSide * .72;
      canvas.save();
      canvas.translate(o.dx, o.dy);
      canvas.rotate(e._calme ? .1 : t * .06);
      _teinter(canvas, d.rayons, Rect.fromCircle(center: Offset.zero, radius: r), Color.lerp(c, Colors.white, .25)!, e._rayons * .55, lumiere: true);
      canvas.restore();
    }
    // poussière de lumière, posée avec les autres étincelles
    final h = math.Random(21), k = Color.lerp(c, Colors.white, .65)!;
    for (var i = 0; i < 30; i++) {
      final prof = h.nextDouble(), v = 5 + 15 * prof;
      final x = (h.nextDouble() * s.width + math.sin(t * .4 + i) * 14 + e._incl.dx * 24 * prof) % s.width, y = s.height - (h.nextDouble() * s.height + t * v) % s.height;
      final grosse = i % 7 == 0;
      e._vols.poussiere(Offset(x, y), grosse ? 26 + 30 * prof : 4 + 7 * prof, k, (grosse ? .12 : .55) * (.6 + .4 * math.sin(t * 1.3 + i * 2.1)));
    }
  }

  // ---------------------------------------------------------------- la pochette

  Offset _lumiere(double ry) => Offset((math.sin(ry) * .95 + e._incl.dx * .85).clamp(-1.3, 1.3), e._incl.dy * .8);

  void _pochetteEnMain(Canvas canvas) {
    final p = e._pochette!, t = e._taillePochette, temps = e._t.value;
    // elle monte du bas en faisant un tour sur elle-même, puis flotte dans la main
    final v = e._phase == _Phase.arrivee ? _entre(e._depuis, 0, 1.05, Curves.easeOutCubic) : 1.0;
    final flotte = Offset(0, 5 * math.sin(temps * 1.4)) * v, rx = -e._incl.dy * .20 * v - .35 * (1 - v);
    final ry = e._incl.dx * .34 * v + (1 - v) * -2 * math.pi, dos = math.cos(ry) < 0;
    final centre = e._centrePochette + flotte + Offset(0, (e._ecran.height * .85) * (1 - v));
    _lueur(canvas, Rect.fromCenter(center: centre + const Offset(0, 16), width: t.width * .98, height: 1), Colors.black, .55 * v, gonfle: 1.12);
    canvas.save();
    canvas.transform(_pose(centre, t, rx: rx, ry: ry + (dos ? math.pi : 0), rz: .012 * math.sin(temps * .9), k: .62 + .38 * v).storage);
    if (e._phase == _Phase.arrivee || e._dechire <= 0) {
      p.entiere(canvas, t, incl: _lumiere(ry), temps: temps, dos: dos);
      if (e._phase == _Phase.paquet) _guide(canvas, t);
    } else {
      final d = e._dechire, de = e._sens > 0 ? 0.0 : t.width * (1 - d), a = e._sens > 0 ? t.width * d : t.width;
      PochetteBrillante.interieur(canvas, t, part: d, sens: e._sens);
      _gerbe(canvas, t, de, a, .35 + .55 * d, const Color(0xFFFFF0CC));
      p.dechiree(canvas, t, part: d, sens: e._sens, incl: _lumiere(0), temps: temps);
      final x = e._sens > 0 ? a : de, y = t.height * ligneDechirure;
      _halo(canvas, Offset(x, y), 90, const Color(0xFFFFF3C8), .95);
      _halo(canvas, Offset(x, y), 34, Colors.white, 1);
    }
    canvas.restore();
  }

  void _halo(Canvas canvas, Offset o, double r, Color c, double a) => canvas.drawCircle(
      o, r, Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.radial(o, r, [c.withValues(alpha: a), c.withValues(alpha: a * .25), c.withValues(alpha: 0)], const [0, .35, 1]));

  /// Les pointillés à déchirer, et une lueur qui montre le geste.
  void _guide(Canvas canvas, Size t) {
    final y = t.height * ligneDechirure, L = t.width, v = (e._depuis * .5) % 1.3, a = _entre(e._depuis, 0, .4);
    canvas.drawPoints(ui.PointMode.lines, [for (var k = 4.0; k < L - 6; k += 11) ...[Offset(k, y), Offset(k + 5, y)]],
        Paint()..strokeWidth = 1.8..color = Colors.white.withValues(alpha: .6 * a));
    if (v < 1) _halo(canvas, Offset(L * (.04 + .92 * Curves.easeInOut.transform(v)), y), 30, const Color(0xFFFFF6DC), math.sin(v * math.pi) * a);
  }

  /// Rayons qui montent de l'ouverture.
  void _gerbe(Canvas canvas, Size t, double de, double a, double force, Color c) {
    final y = t.height * ligneDechirure, L = t.width, tps = e._t.value, larg = a - de;
    if (larg < 4 || force <= .01) return;
    final d = e._decor!, n = math.max(2, (larg / L * 9).round()), h = math.Random(6);
    for (var k = 0; k < n; k++) {
      final x = de + larg * (k + .5) / n, ang = (x / L - .5) * 1.0 + .08 * math.sin(tps * 1.7 + k * 2.3), long = L * (.75 + .6 * h.nextDouble()), l = L * (.10 + .22 * h.nextDouble());
      final sc = (.62 + .38 * math.sin(tps * 4 + k * 1.9)) * force;
      canvas.save();
      canvas.translate(x, y);
      canvas.rotate(ang);
      _teinter(canvas, d.faisceau, Rect.fromLTRB(-l / 2, -long, l / 2, 4), c, sc * .62, lumiere: true);
      canvas.restore();
    }
  }

  /// Toutes les cartes d'un gros lot (avalanche.dart).
  void _mosaique(Canvas canvas, {double depart = 0}) {
    final t = e._taillePochette;
    e._avalanche!.peindre(canvas, depart > 0 ? e._avalanche!.fin : e._age, e._centrePochette + Offset(0, t.height * (ligneDechirure - .5)), e._decor!.dos,
        Offset(const {'ar', 'ur'}.contains(etat.langue) ? 46 : e._ecran.width - 46, 27), (c, r, k, a) => _lueur(c, r, k, a), e._vols.poussiere,
        depart: depart);
  }

  void _sortie(Canvas canvas, {bool cartes = true}) {
    final v = e._depuis, t = e._taillePochette, p = e._pochette!, sens = e._sens == 0 ? 1 : e._sens;
    final descente = _entre(v, .22, 1.05, Curves.easeInOutCubic), chute = _entre(v, .98, 1.60, Curves.easeInCubic), envol = _entre(v, 0, .70, Curves.easeOut);
    final lumiere = _entre(v, 0, .16) * (1 - _entre(v, 1.0, 1.5)), couleur = Color.lerp(const Color(0xFFFFF0CC), couleurRarete(e._derniere.r), _entre(v, .15, .7) * .75)!;
    // même pose que dans la main au départ (_pochetteEnMain) : rien ne saute quand le haut se détache
    final temps = e._t.value, main = 1 - descente;
    final centre = e._centrePochette + Offset(math.sin(v * 80) * 7 * math.exp(-v * 7), 5 * math.sin(temps * 1.4) * main + descente * t.height * .27 + chute * e._ecran.height * .9);
    final m = _pose(centre, t, rx: -e._incl.dy * .20 * main - .10 * descente - .5 * chute, ry: e._incl.dx * .34 * (1 - chute), rz: .012 * math.sin(temps * .9) * main - .30 * chute);
    _lueur(canvas, Rect.fromCenter(center: centre + const Offset(0, 16), width: t.width * .98, height: 1), Colors.black, .55 * main, gonfle: 1.12);
    canvas.save();
    canvas.transform(m.storage);
    PochetteBrillante.interieur(canvas, t, part: 1, sens: sens);
    _gerbe(canvas, t, 0, t.width, math.max(1.1 * lumiere, .90 * (1 - _entre(v, 0, .3))), couleur);
    canvas.restore();
    final pose = math.sin(_entre(v, 1.0, 1.85, Curves.easeInOut) * math.pi);
    if (cartes) {
      for (final a in e._acteurs.reversed) {
        _carte(canvas, a, rx: -.30 * pose, rz: .04 * pose);
      }
    }
    canvas.save();
    canvas.transform(m.storage);
    p.dechiree(canvas, t, part: 1, sens: sens, envol: envol, incl: _lumiere(0) + Offset(0, -.3 * descente), temps: temps);
    final doigt = 1 - _entre(v, 0, .28);
    if (doigt > 0) {
      final o = Offset(sens > 0 ? t.width : 0, t.height * ligneDechirure);
      _halo(canvas, o, 90, const Color(0xFFFFF3C8), .95 * doigt);
      _halo(canvas, o, 34, Colors.white, doigt);
    }
    if (lumiere > 0) {
      final y = t.height * ligneDechirure;
      _teinter(canvas, e._decor!.lueur, Rect.fromCenter(center: Offset(t.width / 2, y), width: t.width * 1.7, height: 74), const Color(0xFFFFE9B0), .85 * lumiere, lumiere: true);
    }
    canvas.restore();
  }

  // ---------------------------------------------------------------- les cartes

  void _pile(Canvas canvas) {
    // les places vides, en bas
    for (var k = 0; k < e._acteurs.length; k++) {
      final r = RRect.fromRectAndRadius(e._case(k), const Radius.circular(6)), fin = k == e._acteurs.length - 1, ici = k == e._i;
      canvas.drawRRect(r, Paint()..color = Colors.white.withValues(alpha: ici ? .14 : .05));
      canvas.drawRRect(r, Paint()..style = PaintingStyle.stroke..strokeWidth = 1.4..color = fin ? _or : Colors.white.withValues(alpha: ici ? .7 : .22));
      if (fin) {
        final o = r.center;
        canvas.drawPath(
            Path()..addPolygon([for (var i = 0; i < 10; i++) o + Offset(math.sin(i * math.pi / 5), -math.cos(i * math.pi / 5)) * (i.isEven ? 8.5 : 3.7)], true), Paint()..color = _or);
      }
    }
    for (var k = e._acteurs.length - 1; k > e._i; k--) {
      _carte(canvas, e._acteurs[k]);
    }
    _carte(canvas, e._dessus, vive: true);
    for (var k = 0; k < e._i; k++) {
      _carte(canvas, e._acteurs[k], vive: e._acteurs[k].l > e._largeur * .5);
    }
  }

  /// Une carte, de dos ou de face. [vive] : elle suit le doigt, avec ses reflets et sa lumière.
  void _carte(Canvas canvas, _Acteur a, {bool vive = false, double rx = 0, double rz = 0, bool badge = false}) {
    final d = e._decor!, L = e._largeur, t = Size(L, hauteurCarte(L)), k = a.l / L, r = a.r, cr = couleurRarete(r), temps = e._t.value;
    final f = a.f, tranche = math.sin(f * math.pi).abs(), face = a.deFace;
    // l'attente d'une belle carte : une lueur qui respire
    final attend = vive && !a.vue && r >= rareteAttendue && e._phase == _Phase.pile ? math.min(1.0, e._attente * .8) * (.55 + .45 * math.sin(e._attente * 5.4 - 1.5)) : 0.0;
    // l'ombre et la lueur se resserrent avec la carte quand elle tourne
    canvas.save();
    canvas.translate(a.p.dx, 0);
    canvas.scale(math.max(.10, math.cos(f * math.pi).abs()), 1);
    canvas.translate(-a.p.dx, 0);
    if (vive || a.l > L * .3) _lueur(canvas, a.rect.shift(Offset(-e._incl.dx * 8 * k, 12 * k)), Colors.black, .50);
    if (attend > .01) _lueur(canvas, a.rect, cr, .85 * attend, gonfle: 1.04);
    if (a.vue && (vive || badge) && r >= 3) _lueur(canvas, a.rect, cr, (.20 + .028 * r) * (vive ? 1 : .7));
    if (vive && a.vue && r >= 8) _aura(canvas, a, cr);
    canvas.restore();
    if (tranche > .03 && (vive || badge)) {
      // la lumière qui passe derrière la carte pendant qu'elle tourne
      canvas.save();
      canvas.translate(a.p.dx, a.p.dy);
      canvas.scale(.34 + .030 * r, 1);
      _halo(canvas, Offset.zero, a.rect.height * .74, Color.lerp(cr, Colors.white, .30)!, tranche * (.45 + .045 * r));
      canvas.restore();
    }
    final suit = a.suit;
    // de dos ou de face, l'image n'est jamais vue à l'envers
    final ry = (math.cos(f * math.pi) < 0 ? f - f.sign : f) * math.pi + e._incl.dx * .22 * suit;
    canvas.save();
    final m = e._montee, monte = identical(a, e._enMontee);
    canvas.transform(_pose(a.p + (monte ? m.tremblement : Offset.zero), t, rx: rx - e._incl.dy * .16 * suit, ry: ry, rz: rz + (monte ? m.penche : 0), k: k * (1 + .05 * tranche) * (monte ? m.pouls : 1)).storage);
    final image = face ? a.image ?? d.dos : d.dos;
    void poser(ui.Image i, double alpha) => canvas.drawImageRect(i, Offset.zero & Size(i.width.toDouble(), i.height.toDouble()), Offset.zero & t,
        Paint()
          ..filterQuality = k < .5 ? FilterQuality.medium : FilterQuality.low
          ..color = Colors.white.withValues(alpha: alpha));
    final fondu = face && a.avant != null && a.fondu < 1;
    if (fondu) poser(a.avant!, 1);
    poser(image, fondu ? Curves.easeInOut.transform(a.fondu) : 1);
    if (face && vive && a.image != null) {
      // la lumière balaie la carte quand elle arrive, puis suit la main
      final incl = Offset((e._incl.dx * .9 - 1.9 * a.lustre * (f < 0 ? -1 : 1)).clamp(-1.4, 1.4), (e._incl.dy * .9 - .9 * a.lustre).clamp(-1.2, 1.2));
      a.reflets.peindre(canvas, t, rarete: r, cadre: cadreCarte(L, r), rayon: rayonCarte(L), inclinaison: e._calme ? Offset.zero : incl, temps: e._calme ? 3 : temps);
    } else if (!face && vive) {
      // un lustre glisse sur le dos
      final x = L * (.5 + e._incl.dx * .9);
      canvas.drawRRect(
          RRect.fromRectAndRadius(Offset.zero & t, Radius.circular(rayonCarte(L))),
          Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.linear(Offset(x - L * .35, 0), Offset(x + L * .35, L * .25), [const Color(0x00FFFFFF), Colors.white.withValues(alpha: .18 * suit), const Color(0x00FFFFFF)], const [0, .5, 1]));
    }
    if (monte && !face) m.peindreFissures(canvas, t);
    if (badge && !a.nouvelle && a.vue) {
      // un double : ce qu'il a rendu en poussière
      final p = a.badgeDouble, l = L * (vive ? .22 : .62) * _entre(1 - a.lustre, .1, .4, Curves.easeOut);
      canvas.save();
      canvas.translate(L * 1.03 - l, -l * .16);
      canvas.scale(l / (p.width + 28));
      canvas.drawRRect(RRect.fromRectAndRadius(Rect.fromLTWH(0, 0, p.width + 28, 44), const Radius.circular(22)), Paint()..color = const Color(0xFF6A2FD0));
      p.paint(canvas, Offset(14, 22 - p.height / 2));
      canvas.restore();
    }
    if (badge && a.nouvelle && a.vue) {
      final l = L * (vive ? .20 : .62) * _entre(1 - a.lustre, .1, .4, Curves.easeOut);
      if (l > 1) canvas.drawImageRect(d.nouveau, Offset.zero & Size(d.nouveau.width.toDouble(), d.nouveau.height.toDouble()), Rect.fromLTWH(L - l + L * .03, -l * .16, l, l * 44 / 150), _doux);
    }
    canvas.restore();
  }

  /// La lumière qui déborde des trois plus hautes raretés : lueur (Mythique), petits éclairs (Légendaire), arc-en-ciel (Supernova).
  void _aura(Canvas canvas, _Acteur a, Color c) {
    final t = e._t.value, r = a.rect, souffle = e._calme ? .5 : .5 + .5 * math.sin(t * 1.6);
    if (a.r >= rareteMega) {
      for (var k = 0; k < 5; k++) {
        final g = t * .5 + k * 2 * math.pi / 5;
        _lueur(canvas, r.shift(Offset(math.cos(g), math.sin(g)) * r.width * .055), irise[k % irise.length], .26, gonfle: 1.03);
      }
    } else {
      _lueur(canvas, r, c, .16 + .20 * souffle, gonfle: 1.05 + .03 * souffle);
    }
    if (a.r != 9 || e._calme) return;
    for (var k = 0; k < 4; k++) {
      final phase = t * 1.3 + k * .43, tour = phase.floor(), vie = phase - tour, h = math.Random(tour * 31 + k * 977);
      final ang = h.nextDouble() * 2 * math.pi, u = Offset(math.cos(ang), math.sin(ang)), n = Offset(-u.dy, u.dx);
      final d0 = math.min(r.width / 2 / math.max(u.dx.abs(), .001), r.height / 2 / math.max(u.dy.abs(), .001)) * .97, long = r.width * (.12 + .12 * h.nextDouble());
      final trait = Path()..moveTo(r.center.dx + u.dx * d0, r.center.dy + u.dy * d0);
      for (var j = 1; j <= 6; j++) {
        final o = r.center + u * (d0 + long * j / 6) + n * ((h.nextDouble() - .5) * r.width * .07);
        trait.lineTo(o.dx, o.dy);
      }
      final f = math.pow(1 - vie, 1.4).toDouble();
      for (final (l, k2, al) in const [(9.0, Color(0xFFFFB300), .16), (5.0, Color(0xFFFFC94A), .30), (2.0, Color(0xFFFFF6D8), 1.0)]) {
        canvas.drawPath(trait, Paint()..style = PaintingStyle.stroke..strokeWidth = l..strokeJoin = StrokeJoin.round..strokeCap = StrokeCap.round..color = k2.withValues(alpha: al * f));
      }
    }
  }

  @override
  bool shouldRepaint(_Scene o) => false;
}

// ------------------------------------------------------------------ le dos des cartes

/// Le dos des cartes en grand : nuit étoilée, trois orbites comme sur la pochette, double filet d'or et le N.
void peindreDosCarte(Canvas canvas, Size s) {
  final L = s.width, H = s.height, bord = RRect.fromRectAndRadius(Offset.zero & s, Radius.circular(rayonCarte(L))), c = s.center(Offset.zero);
  canvas.save();
  canvas.clipRRect(bord);
  canvas.drawRect(Offset.zero & s, Paint()..shader = ui.Gradient.linear(Offset.zero, Offset(L, H), const [Color(0xFF26318A), Color(0xFF14163A), Color(0xFF472A96)], const [0, .5, 1]));
  canvas.drawCircle(c, L * .46, Paint()..shader = ui.Gradient.radial(c, L * .46, const [Color(0x8C7C6BFF), Color(0x007C6BFF)]));
  final h = math.Random(19), pt = Paint();
  for (var k = 0; k < 110; k++) {
    canvas.drawCircle(Offset(h.nextDouble() * L, h.nextDouble() * H), L * (.0012 + .003 * h.nextDouble()), pt..color = Colors.white.withValues(alpha: .15 + .45 * h.nextDouble()));
  }
  for (final a in const [-.52, .52, 1.5708]) {
    canvas.save();
    canvas.translate(c.dx, c.dy);
    canvas.rotate(a);
    canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: L * .84, height: L * .33), Paint()..style = PaintingStyle.stroke..strokeWidth = L * .007..color = const Color(0xB3E9B92E));
    canvas.drawCircle(Offset(L * .42 * math.cos(a + .9), L * .165 * math.sin(a + .9)), L * .020, pt..color = const Color(0xFFFFE7A0));
    canvas.restore();
  }
  canvas.restore();
  for (final (m, e, a) in [(L * .012, L * .016, 1.0), (L * .048, L * .004, .6)]) {
    canvas.drawRRect(
        bord.deflate(m),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = e
          ..shader = ui.Gradient.linear(Offset.zero, Offset(L, H), [for (final k in const [Color(0xFFFFE9A6), Color(0xFFC08A12), Color(0xFFFFE08A), Color(0xFFA87408)]) k.withValues(alpha: a)], const [0, .35, .65, 1]));
  }
  final p = TextPainter(
      text: TextSpan(
          text: 'N',
          style: police(policeTitres, taille: L * .36, graisse: FontWeight.w800, couleur: const Color(0xFFFFD25A), hauteur: 1).copyWith(shadows: [Shadow(color: const Color(0xB3E0A800), blurRadius: L * .08)])),
      textDirection: TextDirection.ltr)
    ..layout();
  p.paint(canvas, c - Offset(p.width / 2, p.height / 2));
  p.dispose();
}

/// Le nom d'une très belle rareté, qui arrive lettre par lettre (dès Ultra rare). Supernova : aux couleurs de l'arc-en-ciel.
class _NomEclatant extends StatelessWidget {
  final int rarete;
  const _NomEclatant({required this.rarete});

  @override
  Widget build(BuildContext context) {
    final nom = exclame(nomRarete(rarete));
    // arabe, ourdou, hindi, bengali : les lettres sont liées, le nom arrive d'un bloc
    final lie = MediaQuery.disableAnimationsOf(context) || RegExp(r'[\u0590-\u09FF]').hasMatch(nom);
    final lettres = lie ? [nom] : nom.characters.toList(), pas = rarete >= 9 ? .11 : .05, duree = pas * lettres.length + .40;
    Widget lettre(int k, double t) {
      final v = ((t - pas * k) / .40).clamp(0.0, 1.0), e = Curves.easeOutBack.transform(v);
      final c = rarete >= rareteMega ? HSVColor.fromAHSV(1, (190 + k * 34) % 360, .45, 1).toColor() : Color.lerp(couleurRarete(rarete), Colors.white, .35)!;
      return Transform.translate(
          offset: Offset(0, 20 * (1 - e)),
          child: Transform.scale(
              scale: 1.7 - .7 * e, child: Text(lettres[k], style: police(policeTitres, taille: 31 + 2.0 * (rarete - 7), graisse: FontWeight.w800, couleur: c.withValues(alpha: math.min(1, v * 2.5)), hauteur: 1.1))));
    }

    return Semantics(
      label: nom,
      excludeSemantics: true,
      child: TweenAnimationBuilder<double>(
          tween: Tween(begin: 0, end: duree), duration: Duration(milliseconds: (duree * 1000).round()), builder: (_, t, vide) => Row(mainAxisSize: MainAxisSize.min, children: [for (var k = 0; k < lettres.length; k++) lettre(k, t)])),
    );
  }
}
