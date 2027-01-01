// L'écran d'attente avant une pochette (Maxime, 23/12/2026 : « un écran de chargement très stylé avec le logo NovaSTEM
// quand les cartes du paquet chargent ») : le logo se compose au centre, cinq cartes tournent autour de lui comme les
// électrons d'un atome et s'allument en or à mesure que les vraies cartes sont prêtes, avec une barre d'avancement.

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';

const _or = Color(0xFFE9B949);

class ChargementCartes extends StatefulWidget {
  /// Cartes prêtes, sur [total] (0 : on ne sait pas encore, la barre glisse).
  final int pretes, total;
  const ChargementCartes({super.key, this.pretes = 0, this.total = 0});

  @override
  State<ChargementCartes> createState() => _ChargementCartesState();
}

class _ChargementCartesState extends State<ChargementCartes> with SingleTickerProviderStateMixin {
  late final AnimationController _t = AnimationController(vsync: this, duration: const Duration(seconds: 9));
  late final TextPainter _n = TextPainter(
      text: TextSpan(text: 'N', style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: _or, hauteur: 1)), textDirection: TextDirection.ltr)
    ..layout();
  bool _calme = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _calme = MediaQuery.disableAnimationsOf(context);
    _calme ? _t.stop() : (_t.isAnimating ? null : _t.repeat());
  }

  @override
  void dispose() {
    _t.dispose();
    _n.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, c) {
        final l = math.min(c.maxWidth, 460.0), taille = l * .145;
        final part = widget.total == 0 ? 0.0 : (widget.pretes / widget.total).clamp(0.0, 1.0);
        return Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            SizedBox(
              width: l,
              height: math.min(l * .92, c.maxHeight * .62),
              child: RepaintBoundary(
                child: TweenAnimationBuilder<double>(
                  tween: Tween(end: part * _Orbite.nombre),
                  duration: const Duration(milliseconds: 500),
                  builder: (context, allumees, logo) => CustomPaint(
                    painter: _Orbite(_t, _n, allumees, devant: false),
                    foregroundPainter: _Orbite(_t, _n, allumees, devant: true),
                    child: logo,
                  ),
                  child: Center(
                    // le logo en version claire, sur la nuit
                    child: Theme(data: ThemeData(brightness: Brightness.dark), child: LogoNovaStem(taille: taille, boucle: !_calme, cycle: const Duration(seconds: 9))),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 22),
            _Barre(_t, widget.total == 0 ? null : part, l * .46),
            const SizedBox(height: 14),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 24),
              child: Text(tr('Tes cartes arrivent…'),
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 15.5, graisse: FontWeight.w700, couleur: Colors.white)),
            ),
            if (widget.total > 0) ...[
              const SizedBox(height: 3),
              Text('${widget.pretes} / ${widget.total}',
                  textDirection: TextDirection.ltr, style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white60)),
            ],
          ]),
        );
      });
}

/// La barre rose et bleue du logo.
class _Barre extends StatelessWidget {
  final Animation<double> t;
  final double? part;
  final double largeur;
  const _Barre(this.t, this.part, this.largeur);

  @override
  Widget build(BuildContext context) => Container(
        width: largeur,
        height: 6,
        clipBehavior: Clip.antiAlias,
        decoration: BoxDecoration(color: Colors.white.withValues(alpha: .14), borderRadius: BorderRadius.circular(3)),
        child: part == null
            ? AnimatedBuilder(
                animation: t,
                builder: (context, _) => Align(alignment: Alignment(math.sin(t.value * 12 * math.pi), 0), child: _encre(largeur * .34)),
              )
            : TweenAnimationBuilder<double>(
                tween: Tween(begin: 0, end: part),
                duration: const Duration(milliseconds: 500),
                curve: Curves.easeOut,
                builder: (context, v, _) => Align(alignment: AlignmentDirectional.centerStart, child: _encre(math.max(6, largeur * v))),
              ),
      );

  Widget _encre(double l) => Container(
        width: l,
        height: 6,
        decoration: BoxDecoration(gradient: const LinearGradient(colors: [logoEncreRose, logoEncreBleue]), borderRadius: BorderRadius.circular(3)),
      );
}

/// Les cartes en orbite : celles du fond passent derrière le logo, celles de devant dessous, sans le cacher.
class _Orbite extends CustomPainter {
  static const nombre = 5;
  final Animation<double> t;
  final TextPainter n;
  final double allumees;
  final bool devant;
  _Orbite(this.t, this.n, this.allumees, {required this.devant}) : super(repaint: t);

  @override
  void paint(Canvas canvas, Size s) {
    final c = s.center(Offset.zero), rx = s.width * .40, ry = math.min(s.height * .33, s.width * .31), v = t.value;
    if (!devant) {
      // lueur rose et bleue, qui respire
      final souffle = 1 + .08 * math.sin(v * 6 * math.pi);
      for (final (coul, dx) in [(logoEncreRose, -.10), (logoEncreBleue, .10)]) {
        final o = c + Offset(s.width * dx, 0), r = s.width * .42 * souffle;
        canvas.drawCircle(o, r, Paint()..shader = ui.Gradient.radial(o, r, [coul.withValues(alpha: .34), coul.withValues(alpha: 0)]));
      }
      final trait = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.3
        ..color = _or.withValues(alpha: .42);
      canvas.drawOval(Rect.fromCenter(center: c, width: rx * 2, height: ry * 2), trait);
      // deux autres orbites, plus discrètes, avec leur électron
      for (final (k, a) in [(0, .62), (1, -.62)]) {
        canvas.save();
        canvas.translate(c.dx, c.dy);
        canvas.rotate(a);
        canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: rx * 2.05, height: ry * .95), trait..color = _or.withValues(alpha: .18));
        final w = (v * (k == 0 ? 3 : -2) + k * .4) * 2 * math.pi, e = Offset(math.cos(w) * rx * 1.025, math.sin(w) * ry * .475);
        canvas.drawCircle(e, 9, Paint()..color = _or.withValues(alpha: .20));
        canvas.drawCircle(e, 3.4, Paint()..color = const Color(0xFFFFE9A8));
        canvas.restore();
      }
      // étoiles qui scintillent
      final h = math.Random(3);
      for (var i = 0; i < 34; i++) {
        final p = Offset(h.nextDouble() * s.width, h.nextDouble() * s.height), f = h.nextDouble();
        canvas.drawCircle(p, .6 + f, Paint()..color = Colors.white.withValues(alpha: .15 + .45 * math.pow(math.sin((v * (2 + i % 4) + f) * math.pi), 2)));
      }
    }
    // du fond vers l'avant
    final angles = [for (var i = 0; i < nombre; i++) (i, (v + i / nombre) * 2 * math.pi + .5)]..sort((a, b) => math.sin(a.$2).compareTo(math.sin(b.$2)));
    for (final (i, a) in angles) {
      final prof = math.sin(a); // -1 au fond, 1 devant
      if ((prof >= 0) != devant) continue;
      final e = .74 + .26 * prof, allume = (allumees - i).clamp(0.0, 1.0);
      canvas.save();
      canvas.translate(c.dx + math.cos(a) * rx, c.dy + prof * ry);
      canvas.rotate(math.cos(a) * .22);
      canvas.scale(e * s.width / 320 * (.35 + .65 * math.cos(a * .5 + i).abs()), e * s.width / 320); // elle pivote sur elle-même
      _carte(canvas, allume, prof);
      canvas.restore();
    }
  }

  void _carte(Canvas canvas, double allume, double prof) {
    const r = Rect.fromLTWH(-25, -34, 50, 68);
    final f = RRect.fromRectAndRadius(r, const Radius.circular(7));
    if (allume > 0) {
      canvas.drawCircle(Offset.zero, 62, Paint()..shader = ui.Gradient.radial(Offset.zero, 62, [_or.withValues(alpha: .55 * allume), _or.withValues(alpha: 0)]));
    }
    canvas.drawRRect(f, Paint()..shader = ui.Gradient.linear(r.topLeft, r.bottomRight, const [Color(0xFF2B4BB8), Color(0xFF1B1F5C), Color(0xFF4A2C9E)], const [0, .55, 1]));
    final or = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = .9
      ..color = _or.withValues(alpha: .75);
    for (var k = 0; k < 3; k++) {
      canvas.save();
      canvas.rotate(k * math.pi / 3);
      canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: 38, height: 15), or);
      canvas.restore();
    }
    n.paint(canvas, Offset(-n.width / 2, -n.height / 2));
    canvas.drawRRect(
        f,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.6 + allume
          ..color = Color.lerp(_or.withValues(alpha: .7), const Color(0xFFFFE9A8), allume)!);
    if (prof < 0) canvas.drawRRect(f, Paint()..color = const Color(0xFF070816).withValues(alpha: -.45 * prof)); // au loin, plus sombre
  }

  @override
  bool shouldRepaint(_Orbite o) => o.allumees != allumees;
}
