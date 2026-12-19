// Nova, la mascotte de NovaSTEM (maquettes 121, 122, 129) : une tête ronde bleue (#3D7BFF) avec un
// atome au-dessus, et un sweat rose (#FF5A8A). Dessinée en Flutter (aucune image à télécharger).
// Trois humeurs : contente (par défaut), fière (paliers, « Tu es à jour »), endormie (pas encore
// venu aujourd'hui : jamais triste, elle fait juste la sieste).

import 'dart:math' as math;

import 'package:flutter/material.dart';

enum HumeurNova { contente, fiere, endormie }

const Color bleuNova = Color(0xFF3D7BFF);
const Color roseNova = Color(0xFFFF5A8A);

class Nova extends StatelessWidget {
  final double taille;
  final HumeurNova humeur;
  const Nova({super.key, this.taille = 64, this.humeur = HumeurNova.contente});

  @override
  Widget build(BuildContext context) => Semantics(
        label: 'Nova',
        image: true,
        child: SizedBox(
          width: taille,
          height: taille * 1.1,
          child: CustomPaint(painter: _PeintreNova(humeur)),
        ),
      );
}

class _PeintreNova extends CustomPainter {
  final HumeurNova humeur;
  _PeintreNova(this.humeur);

  @override
  void paint(Canvas canvas, Size taille) {
    final s = taille.width;
    Offset o(double x, double y) => Offset(x * s, y * s);
    canvas.save();
    canvas.clipRect(Offset.zero & taille);

    // Sweat rose (buste), avec une capuche plus foncée et deux cordons.
    final corps = RRect.fromLTRBAndCorners(0.15 * s, 0.74 * s, 0.85 * s, 1.4 * s,
        topLeft: Radius.circular(0.34 * s), topRight: Radius.circular(0.34 * s));
    canvas.drawRRect(
        corps,
        Paint()
          ..shader = const LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Color(0xFFFF7AA2), roseNova],
          ).createShader(corps.outerRect));
    canvas.drawArc(Rect.fromCenter(center: o(0.5, 0.76), width: 0.5 * s, height: 0.16 * s), 0, math.pi, false,
        Paint()
          ..color = const Color(0xFFE2466F)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 0.035 * s
          ..strokeCap = StrokeCap.round);
    final cordon = Paint()
      ..color = Colors.white.withValues(alpha: 0.9)
      ..strokeWidth = 0.022 * s
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(o(0.43, 0.86), o(0.42, 0.97), cordon);
    canvas.drawLine(o(0.57, 0.86), o(0.58, 0.97), cordon);

    // Tête ronde bleue, un peu de relief.
    final centre = o(0.5, 0.49);
    final r = 0.3 * s;
    canvas.drawCircle(
        centre,
        r,
        Paint()
          ..shader = const RadialGradient(
            center: Alignment(-0.35, -0.45),
            radius: 1.0,
            colors: [Color(0xFF79A6FF), bleuNova, Color(0xFF2C62DB)],
            stops: [0, 0.55, 1],
          ).createShader(Rect.fromCircle(center: centre, radius: r)));

    // Atome au-dessus de la tête : trois orbites roses et un noyau.
    final atome = o(0.5, 0.135);
    final orbite = Paint()
      ..color = roseNova
      ..style = PaintingStyle.stroke
      ..strokeWidth = 0.02 * s;
    for (final angle in [0.0, math.pi / 3, -math.pi / 3]) {
      canvas.save();
      canvas.translate(atome.dx, atome.dy);
      canvas.rotate(angle);
      canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: 0.27 * s, height: 0.095 * s), orbite);
      canvas.restore();
    }
    canvas.drawCircle(atome, 0.034 * s, Paint()..color = bleuNova);
    canvas.drawCircle(atome.translate(-0.01 * s, -0.01 * s), 0.011 * s, Paint()..color = Colors.white70);

    const encre = Color(0xFF14204A);
    final trait = Paint()
      ..color = encre
      ..style = PaintingStyle.stroke
      ..strokeWidth = 0.03 * s
      ..strokeCap = StrokeCap.round;
    final yeux = [o(0.39, 0.47), o(0.61, 0.47)];

    // Joues roses (contente, fière).
    if (humeur != HumeurNova.endormie) {
      final joue = Paint()..color = roseNova.withValues(alpha: humeur == HumeurNova.fiere ? 0.55 : 0.4);
      canvas.drawCircle(o(0.30, 0.575), 0.042 * s, joue);
      canvas.drawCircle(o(0.70, 0.575), 0.042 * s, joue);
    }

    switch (humeur) {
      case HumeurNova.contente:
        for (final y in yeux) {
          canvas.drawCircle(y, 0.07 * s, Paint()..color = Colors.white);
          canvas.drawCircle(y.translate(0.008 * s, 0.01 * s), 0.037 * s, Paint()..color = encre);
          canvas.drawCircle(y.translate(-0.006 * s, -0.008 * s), 0.013 * s, Paint()..color = Colors.white);
        }
        canvas.drawArc(Rect.fromCenter(center: o(0.5, 0.585), width: 0.16 * s, height: 0.1 * s), 0.15, math.pi - 0.3,
            false, trait..color = Colors.white..strokeWidth = 0.028 * s);
      case HumeurNova.fiere:
        // Yeux plissés de joie (^ ^) et grand sourire ouvert.
        for (final y in yeux) {
          canvas.drawArc(Rect.fromCenter(center: y.translate(0, 0.02 * s), width: 0.12 * s, height: 0.1 * s), math.pi + 0.2,
              math.pi - 0.4, false, trait..color = encre);
        }
        final bouche = Path()
          ..moveTo(0.4 * s, 0.57 * s)
          ..quadraticBezierTo(0.5 * s, 0.7 * s, 0.6 * s, 0.57 * s)
          ..close();
        canvas.drawPath(bouche, Paint()..color = Colors.white);
        // Petites étincelles dorées.
        _etincelle(canvas, o(0.13, 0.28), 0.05 * s);
        _etincelle(canvas, o(0.88, 0.36), 0.038 * s);
        _etincelle(canvas, o(0.84, 0.13), 0.028 * s);
      case HumeurNova.endormie:
        for (final y in yeux) {
          canvas.drawArc(Rect.fromCenter(center: y.translate(0, -0.005 * s), width: 0.11 * s, height: 0.07 * s), 0.25,
              math.pi - 0.5, false, trait..color = encre);
        }
        canvas.drawCircle(o(0.5, 0.6), 0.022 * s, Paint()..color = encre.withValues(alpha: 0.75));
        _z(canvas, o(0.80, 0.27), 0.085 * s);
        _z(canvas, o(0.9, 0.15), 0.06 * s);
    }
    canvas.restore();
  }

  void _etincelle(Canvas canvas, Offset c, double r) {
    final p = Path()
      ..moveTo(c.dx, c.dy - r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx + r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy + r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx - r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy - r)
      ..close();
    canvas.drawPath(p, Paint()..color = const Color(0xFFFFC233));
  }

  void _z(Canvas canvas, Offset c, double t) {
    final p = Path()
      ..moveTo(c.dx - t / 2, c.dy - t / 2)
      ..lineTo(c.dx + t / 2, c.dy - t / 2)
      ..lineTo(c.dx - t / 2, c.dy + t / 2)
      ..lineTo(c.dx + t / 2, c.dy + t / 2);
    canvas.drawPath(
        p,
        Paint()
          ..color = bleuNova.withValues(alpha: 0.8)
          ..style = PaintingStyle.stroke
          ..strokeWidth = t * 0.22
          ..strokeCap = StrokeCap.round
          ..strokeJoin = StrokeJoin.round);
  }

  @override
  bool shouldRepaint(_PeintreNova ancien) => ancien.humeur != humeur;
}
