// La grande ouverture d'une pochette (22/12/2026, Maxime : « une très belle animation comme TCG Pocket où on ouvre le
// paquet et après on sort toutes les cartes ou on les retourne une à une, mets le paquet »). Le déroulé :
//  1. choisir : un manège de pochettes métallisées qu'on fait tourner ;
//  2. la pochette vient devant nous et s'incline avec le doigt ou le téléphone ;
//  3. on la déchire du doigt, dans le sens qu'on veut : la languette s'enroule, la lumière s'échappe ;
//  4. les cartes sortent, la pochette tombe ;
//  5. on les retourne une à une, ou toutes d'un coup. Une carte Épique ou mieux bat comme un cœur avant d'être
//     retournée, puis sa photo remplit tout l'écran avant de redevenir une carte ;
//  6. le bilan : la plus rare en grand, les quatre autres dessous.

import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../memoire.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'ecrans_cartes.dart' show couleurRarete, irise, nomRarete;
import 'pochette_brillante.dart';
import 'reflets.dart';
import 'visuel_carte.dart';

const _nuit = Color(0xFF070816);
const _or = Color(0xFFE0A800);

/// À partir de cette rareté (Épique), la carte a droit au grand spectacle.
const int raretePhotoEntiere = 6;

enum _Phase { choix, approche, paquet, sortie, pile, bilan }

double _part(double v, double de, double a, [Curve c = Curves.linear]) => c.transform(((v - de) / (a - de)).clamp(0.0, 1.0));

class OuverturePaquet extends StatefulWidget {
  final List<CarteCollection> cartes;
  final List<bool> nouvelles;

  /// Vrai : on commence par choisir sa pochette dans le manège. Faux : elle arrive directement (pochette suivante).
  final bool choisir;

  /// Boutons du bilan.
  final List<Widget> boutons;
  final VoidCallback onFermer;
  const OuverturePaquet({super.key, required this.cartes, required this.nouvelles, required this.boutons, required this.onFermer, this.choisir = true});

  @override
  State<OuverturePaquet> createState() => _OuverturePaquetState();
}

class _OuverturePaquetState extends State<OuverturePaquet> with TickerProviderStateMixin {
  static const _nombre = 7;
  static const _petite = 44.0, _bas = 176.0, _haut = 50.0;

  late final Ticker _horloge = createTicker(_pas)..start();
  final ValueNotifier<double> _t = ValueNotifier(0);
  PochetteBrillante? _pochette;
  _Phase _phase = _Phase.choix;

  // manège
  double _angle = .35, _elan = -1.1;
  bool _tenu = false;
  int _choisie = 0;
  late final AnimationController _entree = AnimationController(vsync: this, duration: const Duration(milliseconds: 1300));
  late final AnimationController _approche = AnimationController(vsync: this, duration: const Duration(milliseconds: 1150));

  // pochette en main
  Offset _incl = Offset.zero;
  Offset? _doigt;
  double _dechire = 0;
  int _sens = 0;
  double _avant = 0;
  late final AnimationController _fin = AnimationController(vsync: this);
  late final AnimationController _sortie = AnimationController(vsync: this, duration: const Duration(milliseconds: 2500));

  // cartes
  int _i = 0;
  bool _montree = false, _retournement = false;
  late final AnimationController _flip = AnimationController.unbounded(vsync: this, value: 0);
  late final AnimationController _depart = AnimationController(vsync: this, duration: const Duration(milliseconds: 430));
  double _attente = 0; // secondes depuis que la carte à retourner est là
  int _battement = 0;
  int? _immersion; // carte dont la photo remplit l'écran
  Rect _cibleImmersion = Rect.zero;
  Completer<void>? _finImmersion;

  // bilan
  bool _enPlace = false, _bilanFini = false;
  late List<Rect> _sources;
  late final List<int> _ordre = [for (var k = widget.cartes.length - 1; k >= 0; k--) k]..setAll(1, [for (var k = 0; k < widget.cartes.length - 1; k++) k]);
  late final List<AnimationController> _flips = [
    for (final c in widget.cartes) AnimationController(vsync: this, duration: Duration(milliseconds: 420 + 45 * c.rarete)),
  ];

  // lumière et poussières
  final List<_Poussiere> _poussieres = [];
  final math.Random _h = math.Random();
  Color _teinte = const Color(0xFF3A48C8);
  double _force = .35, _noir = 0, _eclair = 0;
  Size _ecran = Size.zero;

  CarteCollection get _carte => widget.cartes[_i];
  int get _r => _carte.rarete;
  int get _meilleure => widget.cartes.last.rarete;

  @override
  void initState() {
    super.initState();
    _horloge;
    Lumiere.instance.demander();
    PochetteBrillante.charger().then((p) {
      if (!mounted) return;
      setState(() => _pochette = p);
      if (widget.choisir) {
        _entree.forward();
      } else {
        _entree.value = 1;
        _angle = 0;
        _choisir(0);
      }
    }, onError: (Object _) {
      // appareil qui ne sait pas dessiner la pochette : les cartes directement
      if (mounted) setState(() => _phase = _Phase.pile);
    });
  }

  @override
  void dispose() {
    Lumiere.instance.rendre();
    _horloge.dispose();
    for (final c in [_entree, _approche, _fin, _sortie, _flip, _depart, ..._flips]) {
      c.dispose();
    }
    _t.dispose();
    super.dispose();
  }

  // ---------------------------------------------------------------- mesures

  double get _basScene => _ecran.height - _bas;
  double get _largeur => math.min(math.min(_ecran.width - 36, 400.0), (_basScene - _haut - 16) / 1.36);
  Offset get _centre => Offset(_ecran.width / 2, (_haut + _basScene) / 2);
  Rect get _rectCarte => Rect.fromCenter(center: _centre, width: _largeur, height: hauteurCarte(_largeur));
  Size get _taillePochette {
    final l = math.min(_ecran.width * .74, (_ecran.height - 190) / ratioPochette);
    return Size(l, l * ratioPochette);
  }

  Offset get _centrePochette => Offset(_ecran.width / 2, _haut + (_ecran.height - _haut - 92) / 2);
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

  double _dernier = 0;
  void _pas(Duration d) {
    final t = d.inMicroseconds / 1e6, dt = math.min(t - _dernier, 1 / 30);
    _dernier = t;
    if (_ecran.isEmpty) return;
    // manège : élan, puis la pochette la plus proche se met devant
    if (_phase == _Phase.choix && !_tenu) {
      const pas = 2 * math.pi / _nombre;
      _angle += _elan * dt;
      _elan *= math.pow(.10, dt);
      if (_elan.abs() < .7) {
        final cible = (_angle / pas).round() * pas;
        _elan += ((cible - _angle) * 26 - _elan * 6) * dt;
      }
    }
    // inclinaison : le doigt, sinon le téléphone, sinon un léger balancement
    final l = Lumiere.instance;
    final libre = Offset(math.sin(t * .8) * .34, math.sin(t * .57 + 1) * .22);
    final cible = _doigt ?? (l.capteur ? l.valeur + libre * .35 : libre);
    _incl = Offset.lerp(_incl, cible, 1 - math.pow(.002, dt).toDouble())!;
    // ambiance
    final (Color c, double f, double n) = switch (_phase) {
      _Phase.choix || _Phase.approche => (const Color(0xFF3A48C8), .38, 0.0),
      _Phase.paquet => (const Color(0xFF5B4CF0), .34 + .3 * _dechire, .10),
      _Phase.sortie => (couleurRarete(_meilleure), .55, .10),
      _Phase.pile => _montree
          ? (couleurRarete(_r), .30 + .055 * _r, 0.0)
          : _r >= raretePhotoEntiere
              ? (couleurRarete(_r), .10 + .40 * _pouls, .62)
              : (const Color(0xFF3A48C8), .30, .12),
      _Phase.bilan => (couleurRarete(widget.cartes[_ordre.first].rarete), _flips[_ordre.first].value > .5 || _bilanFini ? .55 : .22, .05),
    };
    final k = 1 - math.pow(.02, dt).toDouble();
    _teinte = Color.lerp(_teinte, c, k)!;
    _force += (f - _force) * k;
    _noir += (n - _noir) * k;
    _eclair = math.max(0, _eclair - dt * 2.6);
    // une très belle carte attend : son cœur bat de plus en plus fort
    if (_phase == _Phase.pile && !_montree && !_retournement && !_depart.isAnimating) {
      _attente += dt;
      if (_r >= raretePhotoEntiere) {
        final b = (_attente / .82).floor();
        if (b != _battement) {
          _battement = b;
          if (b <= 5) b <= 2 ? HapticFeedback.mediumImpact() : HapticFeedback.heavyImpact();
          _jaillir(_rectCarte, _r, nombre: 5 + 4 * math.min(b, 5), doux: true);
        }
      }
    }
    for (final p in _poussieres) {
      p.avancer(dt);
    }
    _poussieres.removeWhere((p) => p.vie <= 0);
    _t.value = t;
  }

  /// Un battement de cœur : deux coups rapprochés, puis le silence.
  double get _pouls {
    if (_phase != _Phase.pile || _montree || _r < raretePhotoEntiere) return 0;
    final p = (_attente / .82) % 1, force = math.min(1.0, .35 + _attente * .16);
    return force * (math.exp(-math.pow((p - .14) * 8, 2)) + .65 * math.exp(-math.pow((p - .42) * 8, 2)));
  }

  // ---------------------------------------------------------------- étincelles

  void _jaillir(Rect r, int rarete, {int? nombre, bool doux = false}) {
    final n = math.min(150, nombre ?? 10 + (7 * math.pow(1.42, rarete)).round());
    final c = couleurRarete(rarete);
    for (var k = 0; k < n; k++) {
      final a = _h.nextDouble() * 2 * math.pi, u = Offset(math.cos(a), math.sin(a));
      final d = math.min(r.width / 2 / math.max(u.dx.abs(), .001), r.height / 2 / math.max(u.dy.abs(), .001));
      final v = (doux ? 40 : 90) + _h.nextDouble() * (doux ? 60 : 130 + 45 * rarete);
      final couleur = rarete >= rareteMega ? irise[_h.nextInt(irise.length)] : (k % 3 == 0 ? Colors.white : Color.lerp(c, Colors.white, _h.nextDouble() * .5)!);
      _poussieres.add(_Poussiere(r.center + u * d, u * v, .7 + _h.nextDouble() * (doux ? .5 : 1.1), 1.4 + 2.8 * _h.nextDouble(), couleur,
          forme: !doux && rarete >= 5 && k % 4 == 0 ? 2 : 0, poids: doux ? 0 : 60, frein: 1.6));
    }
  }

  void _confettis(Offset o, int n, {double force = 1}) {
    for (var k = 0; k < n && _poussieres.length < 320; k++) {
      final a = -math.pi / 2 + (_h.nextDouble() - .5) * 2.2, v = (120 + 380 * _h.nextDouble()) * force;
      final papier = k.isEven;
      _poussieres.add(_Poussiere(o, Offset(math.cos(a) * v, math.sin(a) * v), papier ? 1.1 + _h.nextDouble() : .4 + .5 * _h.nextDouble(), papier ? 2.5 + 3.5 * _h.nextDouble() : 1.2 + 2 * _h.nextDouble(),
          papier ? HSVColor.fromAHSV(1, 190 + 150 * _h.nextDouble(), .35, 1).toColor() : const Color(0xFFFFF1C0),
          forme: papier ? 1 : 0, poids: papier ? 520 : 260, frein: papier ? 2.2 : 1.2, tour: (_h.nextDouble() - .5) * 18));
    }
  }

  // ---------------------------------------------------------------- 1. choisir

  double _ecart(int k) {
    final a = (_angle + k * 2 * math.pi / _nombre) % (2 * math.pi);
    return a > math.pi ? a - 2 * math.pi : a;
  }

  int get _devant {
    var m = 0;
    for (var k = 1; k < _nombre; k++) {
      if (_ecart(k).abs() < _ecart(m).abs()) m = k;
    }
    return m;
  }

  void _toucherManege(Offset p) {
    final dx = (p.dx - _centrePochette.dx) / _taillePochette.width;
    if (dx.abs() < .36) {
      _choisir(_devant);
    } else {
      _elan = -dx.sign * 2.6; // la voisine vient devant
    }
  }

  void _choisir(int k) {
    if (_phase != _Phase.choix || _pochette == null) return;
    HapticFeedback.mediumImpact();
    setState(() {
      _choisie = k;
      _phase = _Phase.approche;
    });
    _approche.forward(from: 0).whenComplete(() {
      if (!mounted) return;
      _jaillir(Rect.fromCenter(center: _centrePochette, width: _taillePochette.width, height: _taillePochette.height), 2, doux: true);
      setState(() => _phase = _Phase.paquet);
    });
  }

  // ---------------------------------------------------------------- 3. déchirer

  void _dechirer(DragUpdateDetails d) {
    if (_phase != _Phase.paquet || _fin.isAnimating) return;
    final L = _taillePochette.width, c = _centrePochette;
    _doigt = Offset(((d.localPosition.dx - c.dx) / L * 1.2).clamp(-1, 1), ((d.localPosition.dy - c.dy) / _taillePochette.height * 1.2).clamp(-1, 1));
    if (_sens == 0) {
      if (d.delta.dx.abs() < .5) return;
      _sens = d.delta.dx > 0 ? 1 : -1;
    }
    _avancer(_dechire + math.max(0, d.delta.dx * _sens) / (L * .92));
    if (_dechire >= .88) _finirDechirure();
  }

  void _avancer(double v) {
    _dechire = v.clamp(0.0, 1.0);
    final cran = (_dechire * 24).floor() / 24;
    if (cran != _avant) {
      _avant = cran;
      HapticFeedback.selectionClick();
      final t = _taillePochette, x = _sens > 0 ? t.width * _dechire : t.width * (1 - _dechire);
      _confettis(_centrePochette + Offset(x - t.width / 2, t.height * (ligneDechirure - .5)), 7, force: .8);
    }
  }

  Future<void> _finirDechirure() async {
    if (_fin.isAnimating || _phase != _Phase.paquet) return;
    if (_sens == 0) _sens = 1;
    final de = _dechire;
    void suivre() => _avancer(de + (1 - de) * Curves.easeIn.transform(_fin.value));
    _fin
      ..duration = Duration(milliseconds: 120 + (620 * (1 - de)).round())
      ..addListener(suivre);
    await _fin.forward(from: 0);
    _fin.removeListener(suivre);
    if (!mounted) return;
    HapticFeedback.heavyImpact();
    _doigt = null;
    _dechire = 1;
    _eclair = .9;
    final t = _taillePochette, y = _centrePochette.dy + t.height * (ligneDechirure - .5);
    for (var k = 0; k < 9; k++) {
      _confettis(Offset(_centrePochette.dx + t.width * (k / 8 - .5) * .9, y), 12, force: 1.35);
    }
    setState(() => _phase = _Phase.sortie);
    await _sortie.forward(from: 0);
    if (!mounted) return;
    HapticFeedback.lightImpact();
    setState(() {
      _phase = _Phase.pile;
      _attente = 0;
    });
  }

  // ---------------------------------------------------------------- 5. retourner

  void _tirer(DragUpdateDetails d) {
    if (_montree || _retournement || _depart.isAnimating) return;
    _flip.value = (_flip.value + d.delta.dx / _largeur * 1.25 / (1 + .06 * _r)).clamp(-1.0, 1.0);
  }

  Future<void> _lacher(double vitesse) async {
    if (_montree || _retournement || _depart.isAnimating) return;
    final v = _flip.value;
    if (v.abs() < .15 && vitesse.abs() < 250) {
      _flip.animateTo(0, duration: const Duration(milliseconds: 420), curve: Curves.easeOutBack);
      return;
    }
    _retournement = true;
    final sens = v.abs() > .05 ? v.sign : (vitesse < 0 ? -1.0 : 1.0), i = _i;
    await _flip.animateTo(sens, duration: Duration(milliseconds: 420 + 70 * _r), curve: _r >= raretePhotoEntiere ? Curves.easeInCubic : Curves.easeOutCubic);
    if (!mounted || i != _i) return;
    if (_r >= raretePhotoEntiere) await _grandSpectacle(_i, _rectCarte);
    if (!mounted) return;
    _r >= 5 ? HapticFeedback.heavyImpact() : HapticFeedback.mediumImpact();
    if (_r >= 3) _eclair = math.max(_eclair, .10 + .05 * _r);
    _jaillir(_rectCarte, _r);
    setState(() {
      _montree = true;
      _retournement = false;
    });
  }

  Future<void> _grandSpectacle(int k, Rect cible) {
    HapticFeedback.heavyImpact();
    _finImmersion = Completer<void>();
    setState(() {
      _immersion = k;
      _cibleImmersion = cible;
    });
    return _finImmersion!.future;
  }

  void _immersionFinie() {
    setState(() => _immersion = null);
    _finImmersion?.complete();
  }

  Future<void> _suivante() async {
    if (!_montree || _depart.isAnimating) return;
    if (_i == widget.cartes.length - 1) {
      for (final f in _flips) {
        f.value = 1;
      }
      _ouvrirBilan([for (var k = 0; k < widget.cartes.length - 1; k++) _case(k), _rectCarte]);
      return;
    }
    await _depart.forward(from: 0);
    if (!mounted) return;
    setState(() {
      _i++;
      _montree = false;
      _flip.value = 0;
      _depart.value = 0;
      _attente = 0;
      _battement = 0;
    });
  }

  void _ouvrirBilan(List<Rect> sources) {
    setState(() {
      _sources = sources;
      _phase = _Phase.bilan;
      _enPlace = false;
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) setState(() => _enPlace = true);
    });
    if (_flips.every((f) => f.value == 1)) {
      Future.delayed(const Duration(milliseconds: 620), () {
        if (mounted) setState(() => _bilanFini = true);
      });
    }
  }

  /// Toutes d'un coup : les cartes se posent, se retournent en cascade, et la plus rare finit en beauté.
  Future<void> _toutes() async {
    if (_montree || _retournement || _phase != _Phase.pile) return;
    HapticFeedback.mediumImpact();
    _ouvrirBilan([for (final _ in widget.cartes) _rectCarte]);
    await Future<void>.delayed(const Duration(milliseconds: 760));
    final n = widget.cartes.length;
    for (var k = 0; k < n - 1; k++) {
      if (!mounted) return;
      final r = widget.cartes[k].rarete, rang = _ordre.indexOf(k);
      _flips[k].forward().whenComplete(() {
        if (mounted) _jaillir(_place(rang), r, nombre: 8 + 4 * r);
      });
      HapticFeedback.lightImpact();
      await Future<void>.delayed(const Duration(milliseconds: 260));
    }
    await Future<void>.delayed(Duration(milliseconds: _meilleure >= raretePhotoEntiere ? 900 : 420));
    if (!mounted) return;
    await _flips.last.forward();
    if (!mounted) return;
    if (_meilleure >= raretePhotoEntiere) await _grandSpectacle(n - 1, _place(0));
    if (!mounted) return;
    HapticFeedback.heavyImpact();
    _eclair = .10 + .05 * _meilleure;
    _jaillir(_place(0), _meilleure);
    setState(() => _bilanFini = true);
  }

  // ---------------------------------------------------------------- l'écran

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(builder: (context, contraintes) {
      _ecran = contraintes.biggest;
      final paquetVisible = _pochette != null && _phase.index <= _Phase.sortie.index;
      return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
        // les photos se chargent pendant qu'on choisit sa pochette : aucune carte n'apparaît vide
        for (final k in widget.cartes)
          for (final petite in [false, true])
            Offstage(child: VisuelCarte(carte: k, largeur: petite ? _petite : _largeur, vignette: petite, marge: false, reflets: false)),
        Positioned.fill(child: CustomPaint(painter: _PeintreFond(this))),
        if (paquetVisible) Positioned.fill(child: CustomPaint(painter: _PeintrePaquet(this, _pochette!, avant: false))),
        if (_phase == _Phase.sortie) Positioned.fill(child: _cartesQuiSortent()),
        if (paquetVisible) Positioned.fill(child: CustomPaint(painter: _PeintrePaquet(this, _pochette!, avant: true))),
        if (_phase == _Phase.pile) ..._pile(),
        if (_phase == _Phase.bilan) ..._bilan(),
        if (paquetVisible && _phase != _Phase.sortie) Positioned.fill(child: _gestesPaquet()),
        ..._textes(),
        if (_immersion != null)
          Positioned.fill(
              child: _Immersion(key: ValueKey('photo$_immersion'), carte: widget.cartes[_immersion!], cible: _cibleImmersion, onFin: _immersionFinie, onEtincelles: (r) => _jaillir(r, widget.cartes[_immersion!].rarete))),
        Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _PeintrePoussieres(this)))),
        Positioned(
            left: 4, top: 0, child: IconButton(tooltip: 'Fermer', icon: const Icon(Icons.close_rounded, color: Colors.white), onPressed: widget.onFermer)),
      ]);
    });
  }

  Widget _gestesPaquet() => GestureDetector(
        behavior: HitTestBehavior.opaque,
        onTapUp: (d) => switch (_phase) { _Phase.choix => _toucherManege(d.localPosition), _Phase.paquet => _finirDechirure(), _ => null },
        onPanStart: (d) => _tenu = true,
        onPanUpdate: (d) {
          if (_phase == _Phase.choix) {
            final v = d.delta.dx / (_taillePochette.width * .88);
            _angle += v;
            _elan = v * 60 * .6 + _elan * .4;
          } else {
            _dechirer(d);
          }
        },
        onPanEnd: (d) {
          _tenu = false;
          _doigt = null;
          if (_phase == _Phase.choix) _elan = (d.velocity.pixelsPerSecond.dx / (_taillePochette.width * .88)).clamp(-9.0, 9.0);
          if (_phase == _Phase.paquet && _dechire > .55) _finirDechirure();
        },
        onPanCancel: () => _tenu = false,
      );

  /// Position de la pochette et des cartes pendant la sortie.
  ({double descente, double chute, double montee, double envol, double devant}) get _s {
    final v = _sortie.value;
    return (
      envol: _part(v, 0, .30, Curves.easeOut),
      montee: _part(v, .13, .50, Curves.easeInOutCubic),
      descente: _part(v, .13, .50, Curves.easeInOutCubic),
      chute: _part(v, .50, .80, Curves.easeInCubic),
      devant: _part(v, .52, .92, Curves.easeInOutCubic),
    );
  }

  Widget _cartesQuiSortent() => AnimatedBuilder(
        animation: _sortie,
        child: _paquetDeDos(widget.cartes.length),
        builder: (context, enfant) {
          final s = _s, tp = _taillePochette, l0 = tp.width * .80, k = ui.lerpDouble(l0 / _largeur, 1, s.devant)!;
          final y0 = _centrePochette.dy + tp.height * .045;
          final y = ui.lerpDouble(y0 - hauteurCarte(l0) * .62 * s.montee, _centre.dy, s.devant)!;
          final pose = math.sin(s.devant * math.pi);
          return Stack(clipBehavior: Clip.none, children: [
            Positioned.fromRect(
              rect: Rect.fromCenter(center: Offset(_centre.dx, y), width: _largeur, height: hauteurCarte(_largeur)),
              child: Transform(
                alignment: Alignment.center,
                transform: Matrix4.identity()
                  ..setEntry(3, 2, .0011)
                  ..rotateX(-.42 * pose)
                  ..rotateZ(.05 * pose)
                  ..scaleByDouble(k * (1 + .06 * pose), k * (1 + .06 * pose), 1, 1),
                child: enfant,
              ),
            ),
          ]);
        },
      );

  /// Le tas de cartes vues de dos.
  Widget _paquetDeDos(int n, {double avance = 0}) => Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
        for (var k = n - 1; k >= 0; k--)
          Transform.translate(
            offset: Offset(0, -6.0 * (k - avance)),
            child: Transform.scale(scale: 1 - .020 * (k - avance), alignment: Alignment.topCenter, child: RepaintBoundary(child: DosBrillant(largeur: _largeur))),
          ),
      ]);

  List<Widget> _pile() {
    final reste = widget.cartes.length - 1 - _i, rc = _rectCarte, cr = couleurRarete(_r);
    final dos = RepaintBoundary(child: DosBrillant(largeur: _largeur));
    final face = _montree
        ? CarteVivante(
            key: ValueKey('vive$_i'),
            largeur: _largeur,
            hauteur: hauteurCarte(_largeur),
            rayon: _largeur * .10,
            ombre: cr,
            rarete: _r,
            onTap: _suivante,
            carte: (i, t) => VisuelCarte(carte: _carte, largeur: _largeur, marge: false, inclinaison: i, temps: t))
        : VisuelCarte(key: ValueKey('face$_i'), carte: _carte, largeur: _largeur, marge: false);
    return [
      if (reste > 0)
        Positioned.fromRect(
          rect: rc,
          child: AnimatedBuilder(
              animation: _depart,
              builder: (_, __) => Transform.translate(
                  offset: Offset(0, -6 * (1 - _depart.value)), child: Transform.scale(scale: 1 - .02 * (1 - _depart.value), alignment: Alignment.topCenter, child: _paquetDeDos(reste)))),
        ),
      Positioned.fill(
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTap: _montree ? _suivante : () => _lacher(900),
          onHorizontalDragUpdate: _montree ? null : _tirer,
          onHorizontalDragEnd: _montree ? null : (d) => _lacher(d.primaryVelocity ?? 0),
        ),
      ),
      Positioned.fromRect(
        rect: rc,
        child: IgnorePointer(
          ignoring: !_montree,
          child: AnimatedBuilder(
            animation: Listenable.merge([_flip, _depart, _t]),
            child: face,
            builder: (context, face) {
              if (_montree) {
                if (!_depart.isAnimating) return face!;
                final v = Curves.easeInCubic.transform(_depart.value), c = _case(_i);
                return Transform.translate(
                    offset: Offset.lerp(Offset.zero, c.center - rc.center, v)! + Offset(0, -60 * math.sin(v * math.pi)),
                    child: Transform.scale(scale: ui.lerpDouble(1, _petite / _largeur, v), child: face));
              }
              final v = _flip.value, deFace = v.abs() > .5, fuite = math.sin(v.abs() * math.pi), p = _pouls;
              return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
                if (fuite > .02 || p > .02)
                  Positioned(
                    left: -_largeur * .5,
                    right: -_largeur * .5,
                    top: -_largeur * .4,
                    bottom: -_largeur * .4,
                    child: CustomPaint(painter: _LumiereTranche(cr, fuite, p, _r, _largeur)),
                  ),
                Transform(
                  alignment: Alignment.center,
                  transform: Matrix4.identity()
                    ..setEntry(3, 2, .0011)
                    ..rotateX(-_incl.dy * .10 * (1 - fuite))
                    ..rotateY((deFace ? v - v.sign : v) * math.pi + _incl.dx * .12 * (1 - fuite))
                    ..scaleByDouble(1 + .06 * fuite + .035 * p, 1 + .06 * fuite + .035 * p, 1, 1),
                  child: deFace ? face : dos,
                ),
              ]);
            },
          ),
        ),
      ),
      for (var k = 0; k < widget.cartes.length; k++)
        Positioned.fromRect(
          rect: _case(k),
          child: k < _i
              ? VisuelCarte(carte: widget.cartes[k], largeur: _petite, vignette: true, marge: false)
              : DecoratedBox(
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: k == _i ? .14 : .05),
                    borderRadius: BorderRadius.circular(6),
                    border: Border.all(color: k == widget.cartes.length - 1 ? _or : Colors.white.withValues(alpha: k == _i ? .7 : .22), width: 1.4),
                  ),
                  child: k == widget.cartes.length - 1 ? const Icon(Icons.star_rounded, size: 18, color: _or) : null,
                ),
        ),
    ];
  }

  List<Widget> _bilan() {
    final n = widget.cartes.length;
    return [
      for (var rang = n - 1; rang >= 0; rang--)
        () {
          final k = _ordre[rang], c = widget.cartes[k], cible = _place(rang), r = _enPlace ? cible : _sources[k];
          final vive = rang == 0 && _bilanFini;
          return AnimatedPositioned(
            key: ValueKey('bilan$k'),
            duration: Duration(milliseconds: _bilanFini ? 380 : 520 + 40 * rang),
            curve: Curves.easeInOutCubic,
            left: r.left,
            top: r.top,
            width: r.width,
            height: r.height,
            child: GestureDetector(
              onTap: !_bilanFini || rang == 0
                  ? null
                  : () => setState(() {
                        _ordre[rang] = _ordre[0];
                        _ordre[0] = k;
                      }),
              child: AnimatedBuilder(
                animation: _flips[k],
                builder: (context, _) {
                  final v = Curves.easeInOutCubic.transform(_flips[k].value), deFace = v > .5, fuite = math.sin(v * math.pi);
                  return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
                    if (fuite > .02)
                      Positioned(
                          left: -cible.width * .5,
                          right: -cible.width * .5,
                          top: -cible.width * .4,
                          bottom: -cible.width * .4,
                          child: CustomPaint(painter: _LumiereTranche(couleurRarete(c.rarete), fuite, 0, c.rarete, cible.width))),
                    FittedBox(
                      fit: BoxFit.fill,
                      clipBehavior: Clip.none,
                      child: Transform(
                        alignment: Alignment.center,
                        transform: Matrix4.identity()
                          ..setEntry(3, 2, .0011)
                          ..rotateY((deFace ? v - 1 : v) * math.pi),
                        child: deFace
                            ? (vive
                                ? CarteVivante(
                                    key: ValueKey('grande$k'),
                                    largeur: cible.width,
                                    hauteur: cible.height,
                                    rayon: cible.width * .10,
                                    ombre: couleurRarete(c.rarete),
                                    rarete: c.rarete,
                                    carte: (i, t) => VisuelCarte(carte: c, largeur: cible.width, marge: false, inclinaison: i, temps: t))
                                : VisuelCarte(carte: c, largeur: cible.width, marge: false, vignette: rang > 0))
                            : DosBrillant(largeur: cible.width),
                      ),
                    ),
                    if (_bilanFini && widget.nouvelles[k]) const Positioned(right: -5, top: -7, child: _Nouveau()),
                  ]);
                },
              ),
            ),
          );
        }(),
    ];
  }

  // ---------------------------------------------------------------- textes et boutons

  List<Widget> _textes() {
    Widget consigne(String t, {String? sous, double taille = 19}) => Column(mainAxisSize: MainAxisSize.min, children: [
          Text(t, textAlign: TextAlign.center, style: police(policeTitres, taille: taille, graisse: FontWeight.w800, couleur: Colors.white)),
          if (sous != null) ...[
            const SizedBox(height: 3),
            Text(sous, textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: Colors.white70)),
          ],
        ]);
    final (Widget? contenu, double haut) = switch (_phase) {
      _Phase.choix => (_pochette == null ? null : consigne('Choisis ta pochette', sous: 'Fais tourner, puis touche celle de devant'), _ecran.height - 84),
      _Phase.paquet => (consigne('Déchire le haut avec ton doigt', sous: 'Dans le sens que tu veux'), _ecran.height - 78),
      _Phase.pile when _montree => (
          Column(mainAxisSize: MainAxisSize.min, children: [
            FittedBox(fit: BoxFit.scaleDown, child: Row(mainAxisSize: MainAxisSize.min, children: [
              Text(_r >= raretePhotoEntiere ? '${nomRarete(_r)} !' : nomRarete(_r),
                  style: police(policeTitres, taille: _r >= raretePhotoEntiere ? 27 : 22, graisse: FontWeight.w800, couleur: Color.lerp(couleurRarete(_r), Colors.white, .35))),
              if (widget.nouvelles[_i]) const Padding(padding: EdgeInsets.only(left: 10), child: _Nouveau()),
            ])),
            const SizedBox(height: 2),
            Text('Touche pour continuer', style: police(policeTexte, taille: 13.5, couleur: Colors.white70)),
          ]),
          _basScene + 18
        ),
      _Phase.pile => (
          Column(mainAxisSize: MainAxisSize.min, children: [
            consigne(_r >= raretePhotoEntiere ? 'Celle-ci est spéciale…' : 'Retourne la carte', taille: 17),
            const SizedBox(height: 8),
            if (_i == 0)
              SizedBox(
                height: 38,
                child: FilledButton.icon(
                  style: FilledButton.styleFrom(
                      backgroundColor: Colors.white.withValues(alpha: .16), foregroundColor: Colors.white, shape: const StadiumBorder(), textStyle: police(policeTexte, taille: 14, graisse: FontWeight.w700)),
                  onPressed: _toutes,
                  icon: const Icon(Icons.dashboard_customize_rounded, size: 18),
                  label: const Text('Toutes d’un coup'),
                ),
              ),
          ]),
          _basScene + 8
        ),
      _ => (null, 0.0),
    };
    return [
      Positioned(
        left: 16,
        right: 16,
        top: contenu == null ? _basScene : haut,
        child: AnimatedSwitcher(
            duration: const Duration(milliseconds: 280),
            child: contenu == null ? const SizedBox(width: 1, height: 1) : KeyedSubtree(key: ValueKey('$_phase$_montree$_i'), child: SizedBox(width: double.infinity, child: Center(child: contenu)))),
      ),
      if (_phase == _Phase.pile)
        Positioned(right: 18, top: 15, child: Text('${_i + 1} / ${widget.cartes.length}', style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white70))),
      if (_phase == _Phase.bilan) ...[
        Positioned(
          left: 56,
          right: 56,
          top: 16,
          child: Column(children: [
            Text('Ta pochette', style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: Colors.white)),
            AnimatedOpacity(
              opacity: _bilanFini ? 1 : 0,
              duration: const Duration(milliseconds: 300),
              child: Text(nomRarete(widget.cartes[_ordre.first].rarete),
                  style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: Color.lerp(couleurRarete(widget.cartes[_ordre.first].rarete), Colors.white, .35))),
            ),
          ]),
        ),
        Positioned(
          left: 16,
          right: 16,
          bottom: 14,
          child: AnimatedOpacity(
            opacity: _bilanFini ? 1 : 0,
            duration: const Duration(milliseconds: 300),
            child: IgnorePointer(
              ignoring: !_bilanFini,
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 460),
                  child: Row(children: [for (final (k, b) in widget.boutons.indexed) ...[if (k > 0) const SizedBox(width: 10), Expanded(child: b)]]),
                ),
              ),
            ),
          ),
        ),
      ],
    ];
  }
}

class _Nouveau extends StatelessWidget {
  const _Nouveau();
  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2.5),
        decoration: BoxDecoration(color: const Color(0xFFFF5A8A), borderRadius: BorderRadius.circular(99), boxShadow: const [BoxShadow(color: Color(0x66000000), blurRadius: 4)]),
        child: Text('NOUVEAU', style: police(policeTexte, taille: 9, graisse: FontWeight.w800, couleur: Colors.white)),
      );
}

// ------------------------------------------------------------------ poussières, étincelles, confettis

class _Poussiere {
  Offset p, v;
  double vie = 1, angle = 0;
  final double duree, taille, poids, frein, tour;
  final Color couleur;
  final int forme; // 0 : étincelle, 1 : morceau de sachet, 2 : étoile
  _Poussiere(this.p, this.v, this.duree, this.taille, this.couleur, {this.forme = 0, this.poids = 0, this.frein = 1, this.tour = 0});

  void avancer(double dt) {
    v = v * math.exp(-frein * dt) + Offset(0, poids * dt);
    p += v * dt;
    angle += tour * dt;
    vie -= dt / duree;
  }
}

class _PeintrePoussieres extends CustomPainter {
  final _OuverturePaquetState e;
  _PeintrePoussieres(this.e) : super(repaint: e._t);

  @override
  void paint(Canvas canvas, Size s) {
    if (e._eclair > 0) canvas.drawRect((Offset.zero & s).inflate(60), Paint()..color = Colors.white.withValues(alpha: (e._eclair * e._eclair).clamp(0, 1)));
    final pt = Paint();
    for (final p in e._poussieres) {
      final a = math.min(1.0, p.vie * 2.2);
      switch (p.forme) {
        case 1:
          canvas.save();
          canvas.translate(p.p.dx, p.p.dy);
          canvas.rotate(p.angle * .6);
          canvas.scale(1, math.cos(p.angle * 1.7));
          canvas.drawRect(Rect.fromCenter(center: Offset.zero, width: p.taille * 1.7, height: p.taille), pt..color = Color.lerp(p.couleur, Colors.white, .5 + .5 * math.sin(p.angle * 2))!.withValues(alpha: a));
          canvas.restore();
        case 2:
          final r = p.taille * 2.6 * (.5 + .5 * p.vie), t = Path();
          for (var i = 0; i < 8; i++) {
            final g = i * math.pi / 4, d = i.isEven ? r : r * .22, q = p.p + Offset(math.sin(g) * d, -math.cos(g) * d);
            i == 0 ? t.moveTo(q.dx, q.dy) : t.lineTo(q.dx, q.dy);
          }
          canvas.drawPath(t..close(), pt..color = p.couleur.withValues(alpha: a));
        default:
          canvas.drawCircle(p.p, p.taille * 2.1, pt..color = p.couleur.withValues(alpha: a * .22));
          canvas.drawCircle(p.p, p.taille * (.4 + .6 * p.vie), pt..color = p.couleur.withValues(alpha: a));
      }
    }
  }

  @override
  bool shouldRepaint(_PeintrePoussieres o) => false;
}

// ------------------------------------------------------------------ le décor

/// Une scène dans la nuit : projecteurs, poussière de lumière, sol brillant. Elle prend la couleur de la rareté.
class _PeintreFond extends CustomPainter {
  final _OuverturePaquetState e;
  _PeintreFond(this.e) : super(repaint: e._t);

  @override
  void paint(Canvas canvas, Size s) {
    final t = e._t.value, c = e._teinte, f = e._force, clair = 1 - e._noir, zone = (Offset.zero & s).inflate(80);
    final centre = e._phase.index < _Phase.sortie.index ? e._centrePochette : e._centre;
    canvas.drawRect(zone, Paint()..color = _nuit);
    canvas.drawRect(
        zone,
        Paint()
          ..shader = ui.Gradient.radial(centre, s.longestSide * .60, [
            Color.lerp(_nuit, c, (f * 1.15).clamp(0, .9))!.withValues(alpha: clair),
            Color.lerp(_nuit, c, f * .42)!.withValues(alpha: clair),
            _nuit.withValues(alpha: 0),
          ], const [0, .45, 1]));
    // projecteurs
    for (var k = 0; k < 4; k++) {
      final x = s.width * (.08 + .28 * k), a = (k - 1.5) * -.20 + .10 * math.sin(t * .35 + k * 1.7), long = s.height * 1.1;
      final d = Offset(math.sin(a), math.cos(a)), n = Offset(d.dy, -d.dx), o = Offset(x, -40);
      canvas.drawPath(
          Path()
            ..moveTo(o.dx, o.dy)
            ..lineTo(o.dx + d.dx * long + n.dx * long * .13, o.dy + d.dy * long + n.dy * long * .13)
            ..lineTo(o.dx + d.dx * long - n.dx * long * .13, o.dy + d.dy * long - n.dy * long * .13)
            ..close(),
          Paint()
            ..blendMode = BlendMode.plus
            ..shader = ui.Gradient.linear(o, o + d * long, [Color.lerp(c, Colors.white, .45)!.withValues(alpha: .13 * clair), c.withValues(alpha: 0)]));
    }
    // rayons derrière une belle carte révélée
    final rarete = switch (e._phase) { _Phase.pile when e._montree => e._r, _Phase.bilan when e._bilanFini => e.widget.cartes[e._ordre.first].rarete, _ => 0 };
    if (rarete >= 5) {
      final n = 8 + 2 * (rarete - 5), long = s.longestSide * .85, h = math.Random(rarete), trace = Path();
      final o = e._phase == _Phase.pile ? centre : e._place(0).center;
      for (var k = 0; k < n; k++) {
        final a = 2 * math.pi * k / n + h.nextDouble() * .3 + t * .07, l = .03 + .05 * h.nextDouble();
        trace
          ..moveTo(o.dx, o.dy)
          ..lineTo(o.dx + math.cos(a - l) * long, o.dy + math.sin(a - l) * long)
          ..lineTo(o.dx + math.cos(a + l) * long, o.dy + math.sin(a + l) * long)
          ..close();
      }
      canvas.drawPath(trace, Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.radial(o, long, [Color.lerp(c, Colors.white, .3)!.withValues(alpha: .20 + .02 * rarete), c.withValues(alpha: 0)]));
    }
    // poussière de lumière, plusieurs profondeurs
    final h = math.Random(21), pt = Paint()..blendMode = BlendMode.plus;
    for (var k = 0; k < 54; k++) {
      final prof = h.nextDouble(), v = 5 + 16 * prof;
      final x = (h.nextDouble() * s.width + math.sin(t * .4 + k) * 14 + e._incl.dx * 26 * prof) % s.width;
      final y = s.height - (h.nextDouble() * s.height + t * v) % s.height;
      final flou = k % 6 == 0, r = flou ? 5 + 12 * prof : .7 + 1.5 * prof;
      final a = (flou ? .07 : .45) * (.55 + .45 * math.sin(t * 1.3 + k * 2.1)) * clair;
      canvas.drawCircle(Offset(x, y), r, pt..color = Color.lerp(c, Colors.white, .65)!.withValues(alpha: a.clamp(0, 1)));
    }
  }

  @override
  bool shouldRepaint(_PeintreFond o) => false;
}

// ------------------------------------------------------------------ les pochettes dans l'espace

class _PeintrePaquet extends CustomPainter {
  final _OuverturePaquetState e;
  final PochetteBrillante p;

  /// Pendant la sortie, les cartes passent entre l'intérieur du sachet (faux) et sa face (vrai).
  final bool avant;
  _PeintrePaquet(this.e, this.p, {required this.avant}) : super(repaint: e._t);

  Matrix4 _pose(Offset centre, {double x = 0, double y = 0, double z = 0, double rx = 0, double ry = 0, double rz = 0, double k = 1, required Size t}) => Matrix4.identity()
    ..translateByDouble(centre.dx, centre.dy, 0, 1)
    ..multiply(Matrix4.identity()..setEntry(3, 2, .00115))
    ..translateByDouble(x, y, z, 1)
    ..rotateX(rx)
    ..rotateY(ry)
    ..rotateZ(rz)
    ..scaleByDouble(k, k, 1, 1)
    ..translateByDouble(-t.width / 2, -t.height / 2, 0, 1);

  @override
  void paint(Canvas canvas, Size s) {
    if (avant) p.nouvelleImage();
    final t = e._taillePochette;
    switch (e._phase) {
      case _Phase.choix || _Phase.approche:
        if (avant) _manege(canvas, s, t);
      case _Phase.paquet:
        final m = _main(t);
        canvas.save();
        canvas.transform(m.storage);
        if (!avant) {
          p.interieur(canvas, t, part: e._dechire, sens: e._sens);
        } else {
          p.dechiree(canvas, t, part: e._dechire, sens: e._sens == 0 ? 1 : e._sens, incl: _lumiere(0), temps: e._t.value);
          _fente(canvas, t);
        }
        canvas.restore();
      case _Phase.sortie:
        _sortie(canvas, t);
      default:
    }
  }

  Offset _lumiere(double ry) => Offset((math.sin(ry) * .95 + e._incl.dx * .85).clamp(-1.3, 1.3), e._incl.dy * .8);

  Matrix4 _main(Size t) {
    final temps = e._t.value;
    return _pose(e._centrePochette + Offset(0, 5 * math.sin(temps * 1.4)), rx: -e._incl.dy * .20, ry: e._incl.dx * .34, rz: .012 * math.sin(temps * .9), t: t);
  }

  void _manege(Canvas canvas, Size s, Size t) {
    final v = _part(e._approche.value, 0, 1, Curves.easeInOutCubic), entree = e._entree.value;
    final k0 = .66, rayon = t.width * .88 * (1 + .9 * v), c = e._centrePochette;
    final sol = c.dy + t.height * k0 * .5 + 16;
    final ordre = [for (var k = 0; k < _OuverturePaquetState._nombre; k++) k];
    double prof(int k) => k == e._choisie && e._phase == _Phase.approche ? -1 : 1 - math.cos(e._ecart(k));
    ordre.sort((a, b) => prof(b).compareTo(prof(a)));
    // halo sous le manège
    canvas.drawOval(Rect.fromCenter(center: Offset(c.dx, sol + 6), width: t.width * 2.0, height: 74),
        Paint()..color = const Color(0xFF6E7BFF).withValues(alpha: .30 * (1 - v) * entree)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 24));
    for (final k in ordre) {
      final a = e._ecart(k), choisie = e._phase == _Phase.approche && k == e._choisie;
      // les pochettes tombent en place l'une après l'autre
      final arr = _part(entree, .07 * k, .07 * k + .55, Curves.easeOutBack), flotte = 4 * math.sin(e._t.value * 1.3 + k * 1.1);
      final x = math.sin(a) * rayon, z = (1 - math.cos(a)) * rayon, avantPlan = math.cos(a);
      if (choisie) {
        final tour = v * 2 * math.pi, ry = ui.lerpDouble(-a * .9, e._incl.dx * .34, v)! + tour, saut = math.sin(v * math.pi);
        final dos = math.cos(ry) < 0;
        final m = _pose(c + Offset(0, flotte * (1 - v)), x: x * (1 - v), y: -26 * saut, z: z * (1 - v), rx: -e._incl.dy * .20 * v, ry: ry + (dos ? math.pi : 0), k: ui.lerpDouble(k0, 1, v)! * (1 + .05 * saut), t: t);
        canvas.save();
        canvas.transform(m.storage);
        p.entiere(canvas, t, incl: _lumiere(ry), temps: e._t.value, dos: dos);
        canvas.restore();
        continue;
      }
      final alpha = (arr * (1 - v * 1.4)).clamp(0.0, 1.0);
      if (alpha <= 0) continue;
      final ry = -a * .9 - e._elan * .03, dos = math.cos(ry) < 0;
      final lum = .34 + .66 * ((avantPlan + 1) / 2) + .06 * (avantPlan > .97 ? 1 : 0);
      final y = -z * .13 + flotte - (1 - arr) * 220;
      for (final reflet in [if (avantPlan > -.2) true, false]) {
        final m = _pose(c, x: x, y: reflet ? y + t.height * k0 + 20 - 2 * flotte : y, z: z, ry: ry + (dos ? math.pi : 0), k: k0 * (1 + .05 * math.max(0, avantPlan)), t: t);
        canvas.save();
        canvas.transform(m.storage);
        if (reflet) {
          canvas.translate(0, t.height);
          canvas.scale(1, -1);
        }
        p.entiere(canvas, t, incl: _lumiere(ry), temps: e._t.value, lum: lum, alpha: alpha * (reflet ? .16 : 1), dos: dos);
        canvas.restore();
      }
    }
    // le sol avale les reflets
    canvas.drawRect(Rect.fromLTRB(-80, sol + 20, s.width + 80, s.height + 80),
        Paint()..shader = ui.Gradient.linear(Offset(0, sol + 20), Offset(0, sol + 150), [_nuit.withValues(alpha: 0), _nuit.withValues(alpha: .92 * (1 - v))]));
  }

  /// La ligne à déchirer : une lueur qui la parcourt tant qu'on n'a pas commencé, puis la lumière qui s'échappe.
  void _fente(Canvas canvas, Size t) {
    final y = t.height * ligneDechirure, L = t.width, d = e._dechire;
    if (d <= 0) {
      final x = L * (((e._t.value * .55) % 1.25) - .12);
      for (var k = 0.0; k < L; k += 11) {
        canvas.drawLine(Offset(k + 2, y), Offset(k + 7, y), Paint()..strokeWidth = 1.8..color = Colors.white.withValues(alpha: .55));
      }
      canvas.save();
      canvas.clipRect(Rect.fromLTRB(0, 0, L, t.height));
      canvas.drawOval(Rect.fromCenter(center: Offset(x, y), width: 90, height: 7), Paint()..blendMode = BlendMode.plus..color = Colors.white..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
      canvas.drawCircle(Offset(x, y), 13, Paint()..blendMode = BlendMode.plus..color = const Color(0xCCFFF0C0)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 9));
      canvas.restore();
      return;
    }
    final x = e._sens > 0 ? L * d : L * (1 - d), de = e._sens > 0 ? 0.0 : x, a = e._sens > 0 ? x : L;
    _gerbe(canvas, t, de, a, .30 + .55 * d, Colors.white);
    _bordLumineux(canvas, t, de, a, 1);
    canvas.drawCircle(Offset(x, y), 26, Paint()..blendMode = BlendMode.plus..color = const Color(0xE6FFF3C8)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16));
    canvas.drawCircle(Offset(x, y), 6, Paint()..color = Colors.white..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3));
  }

  void _bordLumineux(Canvas canvas, Size t, double de, double a, double force) {
    final b = PochetteBrillante.bord(t, de, a);
    canvas.drawPath(b, Paint()..style = PaintingStyle.stroke..strokeWidth = 9..blendMode = BlendMode.plus..color = const Color(0xFFFFE6A0).withValues(alpha: .75 * force)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 7));
    canvas.drawPath(b, Paint()..style = PaintingStyle.stroke..strokeWidth = 1.8..color = Colors.white.withValues(alpha: .95 * force));
  }

  /// Rayons qui montent de l'ouverture.
  void _gerbe(Canvas canvas, Size t, double de, double a, double force, Color couleur) {
    final y = t.height * ligneDechirure, L = t.width, tps = e._t.value, larg = a - de;
    if (larg < 4) return;
    canvas.drawPath(
        Path()
          ..moveTo(de, y)
          ..lineTo(de - L * .16, y - L * .95)
          ..lineTo(a + L * .16, y - L * .95)
          ..lineTo(a, y)
          ..close(),
        Paint()
          ..blendMode = BlendMode.plus
          ..shader = ui.Gradient.linear(Offset(0, y), Offset(0, y - L * .95), [Color.lerp(couleur, Colors.white, .5)!.withValues(alpha: (force * .75).clamp(0, 1)), couleur.withValues(alpha: force * .22), couleur.withValues(alpha: 0)], const [0, .35, 1])
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 10));
    final h = math.Random(6), n = math.max(3, (larg / L * 15).round());
    for (var k = 0; k < n; k++) {
      final x = de + larg * (k + .5) / n, ang = (x / L - .5) * .95 + .10 * math.sin(tps * 1.7 + k * 2.3), long = L * (.75 + .75 * h.nextDouble());
      final l = L * (.010 + .030 * h.nextDouble()), sc = (.45 + .55 * math.sin(tps * 5 + k * 1.9)) * force;
      if (sc <= 0) continue;
      final u = Offset(math.sin(ang), -math.cos(ang)), nn = Offset(u.dy, -u.dx), o = Offset(x, y);
      canvas.drawPath(
          Path()
            ..moveTo(o.dx - l * .4, o.dy)
            ..lineTo(o.dx + u.dx * long - nn.dx * l * 2.6, o.dy + u.dy * long - nn.dy * l * 2.6)
            ..lineTo(o.dx + u.dx * long + nn.dx * l * 2.6, o.dy + u.dy * long + nn.dy * l * 2.6)
            ..lineTo(o.dx + l * .4, o.dy)
            ..close(),
          Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.linear(o, o + u * long, [Colors.white.withValues(alpha: (sc * .55).clamp(0, 1)), couleur.withValues(alpha: 0)]));
    }
  }

  void _sortie(Canvas canvas, Size t) {
    final s = e._s, v = e._sortie.value, secousse = math.exp(-v * 16) * 9;
    final lumiere = _part(v, 0, .10) * (1 - _part(v, .55, .78));
    final couleur = Color.lerp(Colors.white, couleurRarete(e._meilleure), _part(v, .10, .34) * .85)!;
    final m = _pose(e._centrePochette + Offset(math.sin(v * 190) * secousse, s.descente * t.height * .27 + s.chute * (e._ecran.height * .85)),
        rx: -.10 * s.descente - .55 * s.chute, ry: e._incl.dx * .2 * (1 - s.chute), rz: -.32 * s.chute, t: t);
    canvas.save();
    canvas.transform(m.storage);
    if (!avant) {
      p.interieur(canvas, t, part: 1, sens: e._sens == 0 ? 1 : e._sens);
      _gerbe(canvas, t, 0, t.width, 1.15 * lumiere, couleur);
    } else {
      p.dechiree(canvas, t, part: 1, sens: e._sens == 0 ? 1 : e._sens, envol: s.envol, incl: _lumiere(0) + Offset(0, -.3 * s.descente), temps: e._t.value);
      _bordLumineux(canvas, t, 0, t.width, lumiere);
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_PeintrePaquet o) => o.avant != avant;
}

/// La lumière qui s'échappe quand la carte est sur la tranche, et le halo qui bat autour d'une très belle carte.
class _LumiereTranche extends CustomPainter {
  final Color couleur;
  final double fuite, pouls, largeur;
  final int rarete;
  _LumiereTranche(this.couleur, this.fuite, this.pouls, this.rarete, this.largeur);

  @override
  void paint(Canvas canvas, Size s) {
    final c = s.center(Offset.zero), h = hauteurCarte(largeur);
    if (pouls > .02) {
      final carte = RRect.fromRectAndRadius(Rect.fromCenter(center: c, width: largeur * (1 + .05 * pouls), height: h * (1 + .04 * pouls)), Radius.circular(largeur * .10));
      canvas.drawRRect(carte, Paint()..color = couleur.withValues(alpha: (.85 * pouls).clamp(0, 1))..maskFilter = MaskFilter.blur(BlurStyle.normal, 16 + 40 * pouls));
      canvas.drawRRect(carte, Paint()..color = Colors.white.withValues(alpha: (.55 * pouls).clamp(0, 1))..maskFilter = const MaskFilter.blur(BlurStyle.normal, 9));
    }
    if (fuite > .02) {
      final large = largeur * (.12 + .045 * rarete);
      canvas.drawOval(Rect.fromCenter(center: c, width: large, height: h * 1.18),
          Paint()..color = couleur.withValues(alpha: (fuite * (.35 + .06 * rarete)).clamp(0, .95))..maskFilter = MaskFilter.blur(BlurStyle.normal, large * .38 + 1));
      canvas.drawOval(Rect.fromCenter(center: c, width: large * .30, height: h * 1.02),
          Paint()..color = Colors.white.withValues(alpha: fuite * .85)..maskFilter = MaskFilter.blur(BlurStyle.normal, large * .13 + 1));
    }
  }

  @override
  bool shouldRepaint(_LumiereTranche o) => o.fuite != fuite || o.pouls != pouls;
}

// ------------------------------------------------------------------ la photo qui remplit l'écran

class _Immersion extends StatefulWidget {
  final CarteCollection carte;
  final Rect cible;
  final VoidCallback onFin;
  final void Function(Rect) onEtincelles;
  const _Immersion({super.key, required this.carte, required this.cible, required this.onFin, required this.onEtincelles});

  @override
  State<_Immersion> createState() => _ImmersionState();
}

class _ImmersionState extends State<_Immersion> with SingleTickerProviderStateMixin {
  int get _r => widget.carte.rarete;
  late final AnimationController _v = AnimationController(vsync: this, duration: Duration(milliseconds: 3000 + 380 * (_r - raretePhotoEntiere)));
  final ValueNotifier<Offset> _incl = ValueNotifier(const Offset(-1, -.5));
  final ValueNotifier<double> _temps = ValueNotifier(0);
  bool _salve = false;

  static const _retour = .72; // la photo redevient une carte

  @override
  void initState() {
    super.initState();
    _v
      ..addListener(() {
        final s = _v.value * _v.duration!.inMilliseconds / 1000;
        _temps.value = s;
        _incl.value = Offset(math.sin(-1.2 + s * 1.05), -.5 + .5 * math.sin(s * .8));
        if (!_salve && _v.value > .20) {
          _salve = true;
          HapticFeedback.heavyImpact();
          final t = context.size;
          if (t != null) widget.onEtincelles(Rect.fromCenter(center: Offset(t.width / 2, t.height * .74), width: t.width * .7, height: 50));
        }
      })
      ..forward().whenComplete(() {
        if (mounted) widget.onFin();
      });
  }

  @override
  void dispose() {
    _v.dispose();
    _incl.dispose();
    _temps.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.carte, cr = couleurRarete(_r), adresse = c.image;
    final affichable = adresse != null && !RegExp(r'\.(svg|gif)').hasMatch(adresse.toLowerCase()) && !(kIsWeb && adresse.contains('api.gbif.org'));
    Widget image0() => Image(
        image: CachedNetworkImageProvider(adresse!, cacheManager: cacheImages, headers: kIsWeb ? null : enteteImages),
        fit: BoxFit.cover,
        alignment: const Alignment(0, -.2),
        gaplessPlayback: true,
        errorBuilder: (_, __, ___) => const SizedBox.expand());
    // Sur un téléphone, une photo en largeur serait très zoomée : elle garde sa place en haut et se fond dans elle-même, floue.
    Widget photo(Size t) {
      if (!affichable) return const SizedBox.expand();
      if (t.width > t.height * .8) return image0();
      return Stack(fit: StackFit.expand, children: [
        RepaintBoundary(child: ImageFiltered(imageFilter: ui.ImageFilter.blur(sigmaX: 22, sigmaY: 22, tileMode: TileMode.mirror), child: image0())),
        Positioned(
          left: 0,
          right: 0,
          top: t.height * .06,
          height: t.height * .60,
          child: RepaintBoundary(
            child: ShaderMask(
              blendMode: BlendMode.dstIn,
              shaderCallback: (b) => const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0x00000000), Color(0xFF000000), Color(0xFF000000), Color(0x00000000)], stops: [0, .16, .80, 1]).createShader(b),
              child: image0(),
            ),
          ),
        ),
      ]);
    }

    final nom = nomRarete(_r).toUpperCase();
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: () {
        if (_v.value > .15 && _v.value < _retour) _v.forward(from: _retour);
      },
      child: LayoutBuilder(builder: (context, t) {
        final taille = t.biggest, lettres = math.min(54.0, (taille.width - 40) / (nom.length * .80));
        return AnimatedBuilder(
          animation: _v,
          child: Reflets(
            film: false,
            rarete: _r,
            cadre: 0,
            rayon: 0,
            inclinaison: _incl,
            temps: _temps,
            enfant: AnimatedBuilder(
              animation: _v,
              child: photo(taille),
              builder: (_, photo) => ColoredBox(
                color: Color.lerp(cr, Colors.black, .55)!,
                child: SizedBox.expand(child: Transform.scale(scale: 1.24 - .22 * Curves.easeOutCubic.transform(_part(_v.value, 0, _retour)), child: photo)),
              ),
            ),
          ),
          builder: (context, image) {
            final v = _v.value, m = _part(v, _retour, .93, Curves.easeInOutCubic), rayon = Radius.circular(widget.cible.width * .10);
            final cadre = RRect.lerp(RRect.fromRectAndRadius((Offset.zero & taille).inflate(60), Radius.zero), RRect.fromRectAndRadius(widget.cible, rayon), m)!;
            final texte = _part(v, .14, .20) * (1 - _part(v, _retour - .06, _retour));
            return Stack(fit: StackFit.expand, clipBehavior: Clip.none, children: [
              Opacity(
                opacity: 1 - _part(v, .90, 1),
                child: ClipRRect(
                  clipper: _Decoupe(cadre),
                  child: Stack(fit: StackFit.expand, clipBehavior: Clip.none, children: [
                    image!,
                    if (texte > 0)
                      Opacity(
                        opacity: texte,
                        child: const DecoratedBox(
                            decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0x00000000), Color(0x00000000), Color(0xD9000000)], stops: [0, .52, 1]))),
                      ),
                  ]),
                ),
              ),
              if (m > 0 && m < 1)
                CustomPaint(
                    painter: _Contour(cadre, cr, (1 - _part(v, .90, 1)))),
              if (texte > 0)
                Positioned(
                  left: 0,
                  right: 0,
                  top: taille.height * .70,
                  child: Opacity(
                    opacity: texte,
                    child: Column(children: [
                      FittedBox(fit: BoxFit.scaleDown, child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                        for (final (k, l) in nom.split('').indexed)
                          () {
                            final a = _part(v, .14 + .016 * k, .24 + .016 * k, Curves.easeOutBack);
                            return Transform.scale(
                              scale: 2.6 - 1.6 * a,
                              child: Opacity(
                                opacity: a.clamp(0, 1),
                                child: ShaderMask(
                                  blendMode: BlendMode.srcIn,
                                  shaderCallback: (b) => LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: _r >= rareteMega ? [Colors.white, irise[k % irise.length]] : [Colors.white, Color.lerp(cr, Colors.white, .15)!]).createShader(b),
                                  child: Text(l, style: police(policeTitres, taille: lettres, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.1).copyWith(letterSpacing: 2)),
                                ),
                              ),
                            );
                          }(),
                      ])),
                      const SizedBox(height: 4),
                      Transform.translate(
                        offset: Offset(0, 16 * (1 - _part(v, .30, .42, Curves.easeOutCubic))),
                        child: Opacity(
                          opacity: _part(v, .30, .42),
                          child: Padding(
                            padding: const EdgeInsets.symmetric(horizontal: 24),
                            child: Text(c.nom(etat.langue), textAlign: TextAlign.center, style: police(policeTitres, taille: 24, graisse: FontWeight.w700, couleur: Colors.white)),
                          ),
                        ),
                      ),
                    ]),
                  ),
                ),
              IgnorePointer(child: ColoredBox(color: Colors.white.withValues(alpha: math.pow(1 - _part(v, 0, .13), 2).toDouble()))),
            ]);
          },
        );
      }),
    );
  }
}

class _Decoupe extends CustomClipper<RRect> {
  final RRect r;
  _Decoupe(this.r);
  @override
  RRect getClip(Size size) => r;
  @override
  bool shouldReclip(_Decoupe o) => o.r != r;
}

class _Contour extends CustomPainter {
  final RRect r;
  final Color couleur;
  final double force;
  _Contour(this.r, this.couleur, this.force);
  @override
  void paint(Canvas canvas, Size s) {
    canvas.drawRRect(r, Paint()..style = PaintingStyle.stroke..strokeWidth = 14..color = couleur.withValues(alpha: .8 * force)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12));
    canvas.drawRRect(r, Paint()..style = PaintingStyle.stroke..strokeWidth = 5..color = Color.lerp(couleur, Colors.white, .5)!.withValues(alpha: force));
  }

  @override
  bool shouldRepaint(_Contour o) => true;
}

// ------------------------------------------------------------------ le dos des cartes

/// Le dos des cartes en grand : nuit étoilée, constellations, double filet d'or et le N.
class DosBrillant extends StatelessWidget {
  final double largeur;
  const DosBrillant({super.key, required this.largeur});

  @override
  Widget build(BuildContext context) => SizedBox(
        width: largeur,
        height: hauteurCarte(largeur),
        child: CustomPaint(
          painter: const _PeintreDos(),
          child: Center(
            child: Text('N',
                style: police(policeTitres, taille: largeur * .36, graisse: FontWeight.w800, couleur: const Color(0xFFFFD25A), hauteur: 1)
                    .copyWith(shadows: [Shadow(color: const Color(0xB3E0A800), blurRadius: largeur * .08)])),
          ),
        ),
      );
}

class _PeintreDos extends CustomPainter {
  const _PeintreDos();

  @override
  void paint(Canvas canvas, Size s) {
    final L = s.width, H = s.height, bord = RRect.fromRectAndRadius(Offset.zero & s, Radius.circular(L * .10)), c = s.center(Offset.zero);
    canvas.save();
    canvas.clipRRect(bord);
    canvas.drawRect(Offset.zero & s, Paint()..shader = ui.Gradient.linear(Offset.zero, Offset(L, H), const [Color(0xFF26318A), Color(0xFF14163A), Color(0xFF472A96)], const [0, .5, 1]));
    canvas.drawCircle(c, L * .46, Paint()..shader = ui.Gradient.radial(c, L * .46, const [Color(0x8C7C6BFF), Color(0x007C6BFF)]));
    final h = math.Random(19), pt = Paint();
    for (var k = 0; k < 110; k++) {
      canvas.drawCircle(Offset(h.nextDouble() * L, h.nextDouble() * H), L * (.0012 + .003 * h.nextDouble()), pt..color = Colors.white.withValues(alpha: .15 + .45 * h.nextDouble()));
    }
    // trois orbites, comme sur la pochette
    for (final a in const [-.52, .52, 1.5708]) {
      canvas.save();
      canvas.translate(c.dx, c.dy);
      canvas.rotate(a);
      final r = Rect.fromCenter(center: Offset.zero, width: L * .84, height: L * .33);
      canvas.drawOval(r, Paint()..style = PaintingStyle.stroke..strokeWidth = L * .007..color = const Color(0xB3E9B92E));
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
  }

  @override
  bool shouldRepaint(_PeintreDos o) => false;
}
