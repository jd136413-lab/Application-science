// Reflets dynamiques des cartes à collectionner (22/12/2026, choix de Maxime : la carte « Affiche » avec « des reflets
// dynamiques, très beaux, qui mettent en valeur la carte, réalistes »).
//  • [Lumiere] : d'où vient la lumière. Elle suit l'inclinaison du téléphone, sinon le doigt ou la souris ;
//  • [Reflets] : le calcul de la lumière sur une carte (shaders/reflets.frag, exécuté par la puce graphique) ;
//  • [CarteVivante] : la grande carte qu'on incline du doigt, en relief, avec son ombre.
// Le capteur et les animations ne tournent que quand une carte à reflets est à l'écran.

import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:sensors_plus/sensors_plus.dart';

import 'collection.dart';

/// Les reflets commencent à cette rareté (Rare) : rien du tout avant.
const int rareteReflets = 3;

/// Le programme de lumière, chargé une fois. Null tant qu'il n'est pas prêt ou si l'appareil ne sait pas l'exécuter :
/// la carte s'affiche alors simplement sans reflets.
final ValueNotifier<ui.FragmentProgram?> programmeReflets = ValueNotifier(null);
Future<void>? _chargement;

Future<void> _chargerProgramme() => _chargement ??= ui.FragmentProgram.fromAsset('shaders/reflets.frag').then((p) {
      programmeReflets.value = p;
    }, onError: (Object e) {
      debugPrint('Reflets indisponibles : $e');
    });

// ------------------------------------------------------------------ d'où vient la lumière

/// Inclinaison commune à toutes les cartes visibles (-1..1 dans chaque sens), adoucie. Écoute le capteur du téléphone et
/// le doigt ou la souris seulement tant qu'une carte le demande.
class Lumiere extends ChangeNotifier {
  Lumiere._();
  static final Lumiere instance = Lumiere._();

  Offset valeur = Offset.zero;
  bool capteur = false; // le téléphone envoie son inclinaison
  Offset _cible = Offset.zero;
  Offset? _repos; // comment la personne tient son téléphone : c'est le zéro, et il s'adapte lentement
  int _demandes = 0;
  StreamSubscription<AccelerometerEvent>? _ecoute;
  Timer? _pas;

  void demander() {
    if (_demandes++ > 0) return;
    GestureBinding.instance.pointerRouter.addGlobalRoute(_pointeur);
    try {
      _ecoute = accelerometerEventStream(samplingPeriod: SensorInterval.uiInterval).listen(_gravite, onError: (Object _) {}, cancelOnError: true);
    } catch (_) {
      // pas de capteur (ordinateur, essais) : le doigt ou la souris suffit
    }
  }

  void rendre() {
    if (--_demandes > 0) return;
    GestureBinding.instance.pointerRouter.removeGlobalRoute(_pointeur);
    _ecoute?.cancel();
    _ecoute = null;
    _pas?.cancel();
    _pas = null;
    _repos = null;
  }

  void _gravite(AccelerometerEvent e) {
    final g = math.sqrt(e.x * e.x + e.y * e.y + e.z * e.z);
    if (g < 4 || g > 16) return; // secousse, ou capteur muet (0, 0, 0)
    capteur = true;
    final brut = Offset(-e.x / g, e.y / g);
    _repos = _repos == null ? brut : Offset.lerp(_repos, brut, .012);
    final d = brut - _repos!;
    _viser(Offset((d.dx * 2.4).clamp(-1, 1), (d.dy * 2.4).clamp(-1, 1)));
  }

  void _pointeur(PointerEvent e) {
    if (capteur || (e is! PointerHoverEvent && e is! PointerMoveEvent && e is! PointerDownEvent)) return;
    final vue = WidgetsBinding.instance.platformDispatcher.views.first;
    final t = vue.physicalSize / vue.devicePixelRatio;
    if (t.isEmpty) return;
    _viser(Offset((e.position.dx / t.width * 2 - 1).clamp(-1, 1), (e.position.dy / t.height * 2 - 1).clamp(-1, 1)));
  }

  void _viser(Offset o) {
    _cible = o;
    if ((_cible - valeur).distance < .012) return; // rien de visible : on ne redessine pas
    _pas ??= Timer.periodic(const Duration(milliseconds: 16), (t) {
      valeur = Offset.lerp(valeur, _cible, .14)!;
      if ((_cible - valeur).distance < .004) {
        t.cancel();
        _pas = null;
      }
      notifyListeners();
    });
  }
}

// ------------------------------------------------------------------ la lumière sur une carte

/// Pose les reflets sur la carte [enfant], de mêmes dimensions. Sans [inclinaison], ils suivent la lumière commune.
class Reflets extends StatefulWidget {
  final int rarete;
  final double cadre, rayon;
  final Widget enfant;
  final ValueListenable<Offset>? inclinaison;
  final ValueListenable<double>? temps;

  /// Faux : le film est posé en simple voile (petites cartes, ou photo affichée par le navigateur lui-même).
  final bool film;
  const Reflets({super.key, this.film = true, required this.rarete, required this.cadre, required this.rayon, required this.enfant, this.inclinaison, this.temps});

  @override
  State<Reflets> createState() => _RefletsState();
}

class _RefletsState extends State<Reflets> {
  bool _ecoute = false;
  ui.FragmentProgram? _programme;
  ui.FragmentShader? _film, _lumiere;

  @override
  void initState() {
    super.initState();
    _chargerProgramme();
    programmeReflets.addListener(_pret);
    _pret();
    if (widget.inclinaison == null) {
      _ecoute = true;
      Lumiere.instance.demander();
    }
  }

  void _pret() {
    final p = programmeReflets.value;
    if (p == null || _programme != null) return;
    _programme = p;
    _film = p.fragmentShader();
    _lumiere = p.fragmentShader();
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    programmeReflets.removeListener(_pret);
    if (_ecoute) Lumiere.instance.rendre();
    _film?.dispose();
    _lumiere?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final film = _film, lumiere = _lumiere;
    return Stack(fit: StackFit.passthrough, children: [
      widget.enfant,
      if (film != null && lumiere != null)
        Positioned.fill(
          child: IgnorePointer(
            child: CustomPaint(
              painter: _PeintreReflets(
                film: film,
                aviver: widget.film,
                lumiere: lumiere,
                rarete: widget.rarete,
                cadre: widget.cadre,
                rayon: widget.rayon,
                inclinaison: widget.inclinaison,
                temps: widget.temps,
              ),
            ),
          ),
        ),
    ]);
  }
}

class _PeintreReflets extends CustomPainter {
  final ui.FragmentShader film, lumiere;
  final int rarete;
  final bool aviver;
  final double cadre, rayon;
  final ValueListenable<Offset>? inclinaison;
  final ValueListenable<double>? temps;
  _PeintreReflets(
      {required this.aviver, required this.film, required this.lumiere, required this.rarete, required this.cadre, required this.rayon, this.inclinaison, this.temps})
      : super(repaint: Listenable.merge([inclinaison ?? Lumiere.instance, if (temps != null) temps]));

  void _regler(ui.FragmentShader s, Size t, double passe) {
    final i = inclinaison?.value ?? Lumiere.instance.valeur;
    final c = Color(couleursRaretes[rarete]);
    var k = 0;
    for (final v in [t.width, t.height, i.dx, i.dy, temps?.value ?? 0.0, rarete.toDouble(), c.r, c.g, c.b, cadre, rayon, passe]) {
      s.setFloat(k++, v);
    }
  }

  @override
  void paint(Canvas canvas, Size t) {
    canvas.save();
    canvas.clipRRect(RRect.fromRectAndRadius(Offset.zero & t, Radius.circular(rayon)));
    if (rarete >= 5) {
      // Grande carte : le film avive les couleurs de la photo, comme sur une vraie carte (« densité couleur »). Dans les
      // grilles, un simple voile : trente cartes à la fois doivent rester fluides sur un petit téléphone.
      _regler(film, t, aviver ? 0 : .25);
      canvas.drawRect(Offset.zero & t, Paint()..shader = film..blendMode = aviver ? BlendMode.colorDodge : BlendMode.srcOver);
    }
    _regler(lumiere, t, 1);
    canvas.drawRect(Offset.zero & t, Paint()..shader = lumiere);
    canvas.restore();
  }

  @override
  bool shouldRepaint(_PeintreReflets o) =>
      o.rarete != rarete || o.aviver != aviver || o.cadre != cadre || o.rayon != rayon || o.film != film || o.inclinaison != inclinaison;
}

/// Les mêmes reflets, posés directement sur un dessin (l'ouverture de pochette peint toute sa scène d'un seul coup).
/// Un pinceau par carte visible.
class PinceauReflets {
  ui.FragmentShader? _film, _lumiere;
  static Future<void> charger() => _chargerProgramme();

  void peindre(Canvas canvas, Size t, {required int rarete, required double cadre, required double rayon, required Offset inclinaison, required double temps}) {
    final p = programmeReflets.value;
    if (rarete < rareteReflets || p == null) return;
    _PeintreReflets(
            film: _film ??= p.fragmentShader(),
            lumiere: _lumiere ??= p.fragmentShader(),
            aviver: true,
            rarete: rarete,
            cadre: cadre,
            rayon: rayon,
            inclinaison: AlwaysStoppedAnimation(inclinaison),
            temps: AlwaysStoppedAnimation(temps))
        .paint(canvas, t);
  }

  void liberer() {
    _film?.dispose();
    _lumiere?.dispose();
  }
}

// ------------------------------------------------------------------ la grande carte en relief

/// La grande carte (fiche) : elle s'incline avec le téléphone ou le doigt, sa lumière et son ombre bougent avec elle.
/// Au repos, un très léger mouvement montre qu'elle est vivante (sauf si la personne a réduit les animations).
class CarteVivante extends StatefulWidget {
  final double largeur, hauteur, rayon;
  final Color ombre;
  final int rarete;

  /// Construit la carte avec l'inclinaison et le temps à donner à ses [Reflets].
  final Widget Function(ValueListenable<Offset> inclinaison, ValueListenable<double> temps) carte;
  final VoidCallback? onTap;
  const CarteVivante(
      {super.key, required this.largeur, required this.hauteur, required this.rayon, required this.ombre, required this.rarete, required this.carte, this.onTap});

  @override
  State<CarteVivante> createState() => _CarteVivanteState();
}

class _CarteVivanteState extends State<CarteVivante> with SingleTickerProviderStateMixin {
  // une carte brillante arrive inclinée et se pose : la lumière la balaie une première fois
  late final ValueNotifier<Offset> _i = ValueNotifier(widget.rarete >= 5 ? const Offset(-1, -.7) : Offset.zero);
  final ValueNotifier<double> _t = ValueNotifier(0);
  late final Ticker _horloge;
  late final Widget _carte = RepaintBoundary(child: widget.carte(_i, _t));
  Offset? _doigt; // position du doigt ou de la souris sur la carte, -1..1
  Offset _vitesse = Offset.zero;
  double _dernier = 0;
  bool _calme = false;

  @override
  void initState() {
    super.initState();
    Lumiere.instance.demander();
    _horloge = createTicker(_pas)..start();
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _calme = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (_calme) _i.value = Offset.zero;
  }

  @override
  void dispose() {
    _horloge.dispose();
    Lumiere.instance.rendre();
    _i.dispose();
    _t.dispose();
    super.dispose();
  }

  void _pas(Duration d) {
    final t = d.inMicroseconds / 1e6;
    final dt = math.min(t - _dernier, 1 / 30);
    _dernier = t;
    var cible = _doigt ?? (Lumiere.instance.capteur ? Lumiere.instance.valeur : Offset.zero);
    if (_doigt == null && !_calme) cible += Offset(math.sin(t * .75) * .30, math.sin(t * .53 + 1) * .20) * (Lumiere.instance.capteur ? .45 : 1);
    // ressort doux : la carte a un poids, elle revient en se posant
    _vitesse += ((cible - _i.value) * 46 - _vitesse * 10.5) * dt;
    final v = _i.value + _vitesse * dt;
    if ((v - _i.value).distance > .0002) _i.value = v;
    if (!_calme) _t.value = t;
  }

  void _toucher(Offset p) =>
      _doigt = Offset((p.dx / widget.largeur * 2 - 1).clamp(-1.1, 1.1), (p.dy / widget.hauteur * 2 - 1).clamp(-1.1, 1.1));

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onHover: (e) => _toucher(e.localPosition),
      onExit: (_) => _doigt = null,
      child: Listener(
        onPointerDown: (e) => _toucher(e.localPosition),
        onPointerMove: (e) => _toucher(e.localPosition),
        onPointerUp: (e) => _doigt = e.kind == PointerDeviceKind.mouse ? _doigt : null,
        onPointerCancel: (_) => _doigt = null,
        child: GestureDetector(
          onTap: widget.onTap,
          child: ValueListenableBuilder<Offset>(
            valueListenable: _i,
            child: _carte,
            builder: (context, i, carte) => Transform(
              alignment: Alignment.center,
              transform: Matrix4.identity()
                ..setEntry(3, 2, .0011)
                ..rotateX(-i.dy * .20)
                ..rotateY(i.dx * .24),
              child: DecoratedBox(
                decoration: BoxDecoration(borderRadius: BorderRadius.circular(widget.rayon), boxShadow: [
                  BoxShadow(color: Colors.black.withValues(alpha: .30), blurRadius: 26, offset: Offset(-i.dx * 16, 14 - i.dy * 10)),
                  BoxShadow(color: widget.ombre.withValues(alpha: .38), blurRadius: 30, spreadRadius: 1),
                ]),
                child: SizedBox(
                  width: widget.largeur,
                  height: widget.hauteur,
                  child: widget.rarete < 8
                      ? carte
                      : Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
                          Positioned(
                            left: -widget.largeur * .42,
                            right: -widget.largeur * .42,
                            top: -widget.largeur * .42,
                            bottom: -widget.largeur * .42,
                            child: IgnorePointer(
                                child: RepaintBoundary(
                                    child: CustomPaint(painter: PeintreAura(rarete: widget.rarete, couleur: widget.ombre, temps: _t, inclinaison: _i)))),
                          ),
                          carte!,
                        ]),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Lumière qui déborde de la carte, derrière elle : lueur qui respire (Mythique), éclairs d'or qui jaillissent du cadre (Légendaire),
/// couronne arc-en-ciel et rayons (Supernova).
class PeintreAura extends CustomPainter {
  final int rarete;
  final Color couleur;
  final ValueListenable<double> temps;
  final ValueListenable<Offset> inclinaison;
  PeintreAura({required this.rarete, required this.couleur, required this.temps, required this.inclinaison}) : super(repaint: temps);

  static const _irise = [Color(0xFF00C8FF), Color(0xFF8A4CF0), Color(0xFFFF4F9A), Color(0xFFFFB800), Color(0xFF1FD6A0), Color(0xFF00C8FF)];

  @override
  void paint(Canvas canvas, Size s) {
    final t = temps.value, i = inclinaison.value;
    final centre = s.center(Offset(i.dx * 10, i.dy * 10));
    final r = s.shortestSide * .5;
    final souffle = .5 + .5 * math.sin(t * 1.6);
    final cercle = Rect.fromCircle(center: centre, radius: r * 1.12);
    List<Color> tour(double alpha) => rarete >= 10 ? [for (final c in _irise) c.withValues(alpha: alpha)] : [for (final k in [1.0, .55, 1.0]) couleur.withValues(alpha: alpha * k)];

    // éclairs : chacun vit une demi-seconde, puis repart d'un autre endroit du cadre
    if (rarete == 9) {
      final dw = s.width * .27, dh = s.height * .33;
      for (var k = 0; k < 7; k++) {
        final phase = t * 1.5 + k * .37, tour = phase.floor(), vie = phase - tour;
        final h = math.Random(tour * 31 + k * 977);
        final a = h.nextDouble() * 2 * math.pi;
        // point du bord de la carte dans cette direction, puis une ligne brisée vers l'extérieur
        final kx = dw / math.max(math.cos(a).abs(), .001), ky = dh / math.max(math.sin(a).abs(), .001);
        final d0 = math.min(kx, ky) * .96, long = r * (.24 + .20 * h.nextDouble());
        final trait = Path()..moveTo(centre.dx + math.cos(a) * d0, centre.dy + math.sin(a) * d0);
        for (var j = 1; j <= 7; j++) {
          final d = d0 + long * j / 7, e = (h.nextDouble() - .5) * r * .13;
          final x = centre.dx + math.cos(a) * d - math.sin(a) * e, y = centre.dy + math.sin(a) * d + math.cos(a) * e;
          trait.lineTo(x, y);
          if (j == 3 || j == 5) {
            final b = a + (h.nextBool() ? .7 : -.7), f = r * .10;
            trait
              ..lineTo(x + math.cos(b) * f, y + math.sin(b) * f)
              ..moveTo(x, y);
          }
        }
        final force = math.pow(1 - vie, 1.4) * (.75 + .25 * math.sin(vie * 40));
        Paint pinceau(Color c, double l, double flou) => Paint()
          ..style = PaintingStyle.stroke
          ..strokeJoin = StrokeJoin.round
          ..strokeCap = StrokeCap.round
          ..strokeWidth = l
          ..color = c.withValues(alpha: (c.a * force).clamp(0.0, 1.0))
          ..maskFilter = flou > 0 ? MaskFilter.blur(BlurStyle.normal, flou) : null;
        canvas.drawPath(trait, pinceau(const Color(0xCCFFB300), 7, 6));
        canvas.drawPath(trait, pinceau(const Color(0xFFFFD75A), 2.6, 1));
        canvas.drawPath(trait, pinceau(const Color(0xFFFFFBE8), 1.2, 0));
      }
    }
    // rayons, de longueurs inégales, qui tournent lentement
    if (rarete >= 10) {
      final rayons = Path();
      const n = 22;
      for (var k = 0; k < n; k++) {
        final a = 2 * math.pi * k / n + t * .16 + i.dx * .35;
        final long = r * (1.02 + .22 * math.sin(k * 2.4 + t * .9));
        final e = .030 + .022 * math.sin(k * 5.1);
        rayons
          ..moveTo(centre.dx, centre.dy)
          ..lineTo(centre.dx + math.cos(a - e) * long, centre.dy + math.sin(a - e) * long)
          ..lineTo(centre.dx + math.cos(a + e) * long, centre.dy + math.sin(a + e) * long)
          ..close();
      }
      canvas.drawPath(
          rayons,
          Paint()
            ..shader = ui.Gradient.radial(centre, r * 1.2, [
              couleur.withValues(alpha: .75),
              const Color(0xFFB45CFF).withValues(alpha: .55),
              couleur.withValues(alpha: 0),
            ], [0, .70, 1])
            ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 5));
    }
    // couronne floue autour de la carte
    final carte = RRect.fromRectAndRadius(Rect.fromCenter(center: s.center(Offset.zero), width: s.width * .545, height: s.height * .66), const Radius.circular(30));
    canvas.drawRRect(
        carte,
        Paint()
          ..shader = SweepGradient(colors: tour(.55 + .25 * souffle), transform: GradientRotation(t * .5)).createShader(cercle)
          ..maskFilter = MaskFilter.blur(BlurStyle.normal, rarete >= 10 ? 26 : 20));
  }

  @override
  bool shouldRepaint(PeintreAura o) => o.rarete != rarete || o.couleur != couleur;
}
