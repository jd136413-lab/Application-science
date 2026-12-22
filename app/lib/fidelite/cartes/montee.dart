// La montée en puissance d'une belle carte (22/12/2026, Maxime : « plus impressionnant quand on révèle une carte de rareté
// élevée », sur le modèle de sa démonstration des 11 raretés). Chaque rareté garde les effets d'avant et en ajoute un :
//   Rare        la carte tremble avant de se retourner
//   Très rare   elle tremble plus fort
//   Super rare  l'écran s'assombrit, puis une onde de choc
//   Épique      battements de cœur, triple retournement, l'écran vibre
//   Ultra rare  l'énergie se rassemble, éclair, nom de la rareté lettre par lettre
//   Mythique    la carte recule et se fissure de lumière
//   Légendaire  faisceau doré, pluie d'or
//   Supernova   le tableau périodique s'allume case par case jusqu'à la bonne, faisceaux et pluie arc-en-ciel
// La photo n'est jamais agrandie : tout se passe avant le retournement, ou autour de la carte.

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../elements.dart';
import 'collection.dart';
import 'ecrans_cartes.dart' show couleurRarete, irise;
import 'etincelles.dart';

/// Dessine une image blanche dans une couleur donnée.
typedef Teinter = void Function(Canvas c, ui.Image i, Rect r, Color k, double a, {bool lumiere});

class Montee {
  static const _durees = [0.0, 0.0, 0.0, .30, .45, .90, 1.25, 1.7, 2.4, 3.1, 4.0];
  static double dureeDe(int r) => _durees[r.clamp(0, 10)];

  double _t = -1, _duree = 1; // la montée en cours
  double _impact = 99; // temps depuis que la carte est apparue
  int r = 0;
  int? _z;
  bool vite = false; // on a touché l'écran : la fin arrive plus vite
  int _battement = 0;
  double _reste = 0;
  Offset _o = Offset.zero;
  double _l = 0;
  final math.Random _h = math.Random();

  bool get active => _t >= 0;
  double get age => _t;
  bool _tourne = false; // la montée est finie, la carte tourne : les fissures restent allumées
  double get p => active ? (_t / _duree).clamp(0.0, 1.0) : (_tourne ? 1 : 0);

  /// Temps depuis l'impact, pour ce qui s'éteint après : rien ne s'éteint tant que la carte tourne encore.
  double get _apres => _tourne ? 0 : _impact;

  Color _couleur(int k) => r >= rareteMega ? irise[k % irise.length] : (r == 9 && k.isOdd ? const Color(0xFFFFE9A0) : couleurRarete(r));

  void demarrer(CarteCollection c) {
    r = c.rarete;
    _z = c.z;
    _t = 0;
    _duree = dureeDe(r);
    vite = false;
    _battement = 0;
    _reste = 0;
  }

  /// Avance le temps. Vrai au moment où la carte doit se retourner.
  bool avancer(double dt, Etincelles vols, Rect carte, Size ecran) {
    _impact += dt;
    if (_impact < _dureePluie) {
      _reste += dt * (r >= rareteMega ? 95 : 70);
      for (; _reste >= 1; _reste--) {
        vols.pluie(ecran, r >= rareteMega ? _couleur(_h.nextInt(5)) : (_h.nextDouble() < .7 ? const Color(0xFFFFD257) : Colors.white));
      }
    }
    if (!active) return false;
    _t += dt * (vite ? 5 : 1);
    if (r >= 7) {
      _reste += dt * const [40, 80, 120, 150][math.min(r, 10) - 7] * (.4 + p);
      for (; _reste >= 1; _reste--) {
        vols.energie(carte, _couleur(_h.nextInt(6)), 1 + .5 * p);
      }
    }
    final b = (_phaseCoeur).floor();
    if (r >= 6 && b > _battement) {
      _battement = b;
      r >= 8 ? HapticFeedback.mediumImpact() : HapticFeedback.lightImpact();
    }
    if (_t < _duree) return false;
    _t = -1;
    _reste = 0;
    _tourne = true;
    return true;
  }

  /// La carte montre sa face : tout ce qui s'est accumulé part d'un coup.
  void exploser(Rect carte, int rarete, Etincelles vols, List<Color> photo) {
    r = rarete;
    _impact = 0;
    _tourne = false;
    _reste = 0;
    _o = carte.center;
    _l = carte.width;
    final n = const [0, 0, 0, 14, 26, 50, 90, 150, 230, 320, 420][r.clamp(0, 10)];
    for (var k = 0; k < n; k++) {
      vols.eclat(carte, k % 5 == 0 ? Colors.white : (k % 4 == 1 && r < rareteMega ? photo[k % photo.length] : _couleur(k)), .75 + .085 * r);
    }
  }

  double get _dureePluie => r >= rareteMega ? 3.8 : (r == 9 ? 2.8 : 0);

  // le cœur bat de plus en plus vite
  double get _phaseCoeur => (r - 3) * math.pow(p, 1.5).toDouble();

  /// Grossissement de la carte de dos à cet instant (1 = normal).
  double get pouls {
    if (!active || r < 6) return 1;
    final u = _phaseCoeur % 1;
    return 1 + (.035 + .006 * (r - 6)) * math.exp(-u * 5) * math.sin(math.min(1, u * 9) * math.pi / 2) - .02 * p;
  }

  /// La carte tremble de plus en plus.
  Offset get tremblement {
    if (!active) return Offset.zero;
    final a = (r - 1.5) * .75 * p * p;
    return Offset(math.sin(_t * 71) * a, math.sin(_t * 57 + 1) * a * .55);
  }

  double get penche => active ? math.sin(_t * 63) * .0016 * r * p * p : 0;

  /// Tout l'écran vibre à l'impact.
  Offset get secousse {
    if (r < 6 || _impact > .7) return Offset.zero;
    final a = (r - 3) * 1.9 * math.exp(-_impact * 6.5);
    return Offset(math.sin(_impact * 83) * a, math.cos(_impact * 69) * a);
  }

  /// Obscurité derrière la carte (0..1).
  double get ombre => (active || _tourne) && r >= 5 ? (.34 + .075 * (r - 5)) * Curves.easeOut.transform(math.min(1, p * 1.8)) : 0;

  /// Où se place la carte pendant la montée, dans la zone [zone], à partir de sa place normale.
  (Offset, double) recul(Rect zone, Offset c, double l) {
    if (r >= rareteMega && _z != null) {
      final t = _tableau(zone), h = math.min(zone.bottom - t.bottom - 22, l * 1.36 * .66);
      return (Offset(c.dx, zone.bottom - 4 - h / 2), h / 1.36);
    }
    return (c, l * (r >= 9 ? .82 : r >= 8 ? .87 : r >= 7 ? .93 : 1));
  }

  // ---------------------------------------------------------------- dessin

  static Rect _tableau(Rect zone) {
    final c = math.min(math.min(zone.width - 24, 470) / 18, zone.height * .40 / 9.4);
    return Rect.fromLTWH(zone.center.dx - 9 * c, zone.top + 4, 18 * c, 9.4 * c);
  }

  /// Derrière la carte : faisceaux, tableau périodique, ondes de choc.
  void peindreFond(Canvas canvas, Size ecran, Rect zone, Rect carte, ui.Image faisceau, Teinter teinter) {
    // les faisceaux tombent du ciel et restent un instant après l'impact
    final f = r < 9 ? 0.0 : (active ? _u(p, .30, .85) : (1 - _u(_apres, .15, 1.5)));
    if (f > .01 && (active || _apres < 2)) {
      final n = r >= rareteMega ? 5 : 3;
      for (var k = 0; k < n; k++) {
        final e = k - (n - 1) / 2, tps = active ? _t : _duree + _apres;
        canvas.save();
        canvas.translate(carte.center.dx, carte.center.dy);
        canvas.rotate(e * .15 + .03 * math.sin(tps * 1.7 + k * 2));
        final l = carte.width * (r >= rareteMega ? .62 : 1.25 - .3 * e.abs());
        teinter(canvas, faisceau, Rect.fromLTRB(-l / 2, -carte.center.dy - 80, l / 2, carte.height * .4), _couleur(r >= rareteMega ? k : 1), f * (r >= rareteMega ? .62 : .80) * (.85 + .15 * math.sin(tps * 9 + k)), lumiere: true);
        canvas.restore();
      }
    }
    if (_z != null && r >= rareteMega && (active || _apres < .8)) _peindreTableau(canvas, zone, carte);
    // ondes de choc
    if (r >= 5 && _impact < 2.2) {
      final n = r >= 9 ? 3 : r >= 7 ? 2 : 1;
      for (var k = 0; k < n; k++) {
        final v = (_impact - k * .16) / (.75 + .05 * r);
        if (v <= 0 || v >= 1) continue;
        final e = Curves.easeOutCubic.transform(v), a = (1 - v) * (1 - v), R = _l * (.45 + (.9 + .16 * (r - 5)) * e);
        for (final (g, al) in const [(5.0, .16), (2.2, .35), (.8, .9)]) {
          canvas.drawCircle(_o, R, Paint()..blendMode = BlendMode.plus..style = PaintingStyle.stroke..strokeWidth = (1 + 6 * (1 - v)) * g..color = (g < 1 ? Colors.white : _couleur(k * 2)).withValues(alpha: al * a));
        }
      }
    }
  }

  static final List<double> _ordre = () {
    final l = [for (var k = 0; k < 118; k++) k / 118]..shuffle(math.Random(8));
    return l;
  }();

  void _peindreTableau(Canvas canvas, Rect zone, Rect carte) {
    final t = _tableau(zone), c = t.width / 18, q = active ? p : 1.0, fin = active ? 1.0 : 1 - _u(_apres, 0, .7), fond = _u(q, 0, .10) * fin, z = _z!;
    Rect place(int n) {
      final (ligne, colonne) = placeDe(n);
      return Rect.fromLTWH(t.left + colonne * c + 1, t.top + ligne * c + (ligne > 6 ? .4 * c : 0) + 1, c - 2, c - 2);
    }

    final pt = Paint();
    final trouve = _u(q, .70, .78); // les autres s'éteignent, la bonne reste
    for (var n = 1; n <= 118; n++) {
      final depuis = q - (.06 + .58 * _ordre[n - 1]);
      final feu = depuis < 0 ? 0.0 : math.max(math.exp(-depuis * 22), .34) * (1 - .75 * trouve);
      final teinte = HSVColor.fromAHSV(1, (n * 7.0) % 360, .62, 1).toColor();
      canvas.drawRect(place(n), pt..color = Color.lerp(Colors.white, teinte, math.min(1, feu * 3))!.withValues(alpha: (.13 + .87 * feu).clamp(0, 1) * fond));
    }
    if (trouve > 0) {
      final b = place(z), o = b.center, s = 1 + .55 * trouve + .08 * math.sin(_t * 22);
      final e = _u(q, .80, 1); // la lumière va de la case à la carte
      if (e > 0) {
        final bout = Offset.lerp(o, carte.topCenter + Offset(0, carte.height * .5), e)!, n = Offset(-(bout - o).dy, (bout - o).dx) / math.max(1, (bout - o).distance);
        canvas.drawPath(
            Path()..addPolygon([o - n * 2, o + n * 2, bout + n * carte.width * .34 * e, bout - n * carte.width * .34 * e], true),
            Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.linear(o, bout, [const Color(0xFFFFF3C4).withValues(alpha: .95 * fin), const Color(0xFFFFD257).withValues(alpha: .20 * fin)]));
      }
      canvas.drawCircle(o, c * 3.2, Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.radial(o, c * 3.2, [const Color(0xFFFFD257).withValues(alpha: .8 * trouve * fin), const Color(0x00FFD257)]));
      canvas.drawRect(Rect.fromCenter(center: o, width: b.width * s, height: b.height * s), pt..color = const Color(0xFFFFE07A).withValues(alpha: fin));
      final texte = TextPainter(
          text: TextSpan(text: elements[z - 1].symbole, style: TextStyle(fontSize: c * .72 * s, height: 1, fontWeight: FontWeight.w800, color: const Color(0xFF3A2600).withValues(alpha: trouve * fin))), textDirection: TextDirection.ltr)
        ..layout();
      texte.paint(canvas, o - Offset(texte.width / 2, texte.height / 2));
      texte.dispose();
    }
  }

  /// Des fissures de lumière sur le dos de la carte (à partir de Mythique). Le dessin est dans le repère de la carte.
  void peindreFissures(Canvas canvas, Size s) {
    if (!(active || _tourne) || r < 8) return;
    final q = _tourne ? 1.0 : _u(p, r >= rareteMega ? .55 : .22, 1);
    if (q <= 0) return;
    final traits = Path();
    for (final f in _fissures) {
      final n = f.length - 1, v = q * 1.25 * n;
      for (var k = 0; k < n && k < v; k++) {
        final a = f[k], b = Offset.lerp(f[k], f[k + 1], math.min(1, v - k))!;
        if (k == 0) traits.moveTo(a.dx * s.width, a.dy * s.height);
        traits.lineTo(b.dx * s.width, b.dy * s.height);
      }
    }
    final clair = .7 + .3 * math.sin(_t * 30), k = s.width / 350;
    canvas.save();
    canvas.clipRRect(RRect.fromRectAndRadius(Offset.zero & s, Radius.circular(s.width * .07)));
    final o = s.center(Offset.zero), c = _couleur(0), R = s.height * (.2 + .5 * q);
    canvas.drawCircle(o, R, Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.radial(o, R, [Colors.white.withValues(alpha: .55 * q * q), c.withValues(alpha: .40 * q), c.withValues(alpha: 0)], const [0, .4, 1]));
    for (final (l, x, al) in [(15.0, c, .20), (7.0, Color.lerp(c, Colors.white, .4)!, .40), (2.4, Colors.white, 1.0)]) {
      canvas.drawPath(traits, Paint()..blendMode = BlendMode.plus..style = PaintingStyle.stroke..strokeJoin = StrokeJoin.round..strokeCap = StrokeCap.round..strokeWidth = l * k * (.6 + .6 * q)..color = x.withValues(alpha: al * clair));
    }
    canvas.restore();
  }

  static final List<List<Offset>> _fissures = () {
    final h = math.Random(12), l = <List<Offset>>[];
    for (var k = 0; k < 8; k++) {
      var a = 2 * math.pi * (k + .5 * h.nextDouble()) / 8, o = const Offset(.5, .5);
      final f = [o];
      for (var j = 0; j < 7; j++) {
        a += (h.nextDouble() - .5) * 1.0;
        o += Offset(math.cos(a) * .105, math.sin(a) * .088);
        f.add(o);
        if (j == 2 || j == 4) {
          var b = a + (h.nextBool() ? .9 : -.9), q = o;
          final branche = [o];
          for (var m = 0; m < 3; m++) {
            b += (h.nextDouble() - .5) * .8;
            q += Offset(math.cos(b) * .07, math.sin(b) * .055);
            branche.add(q);
          }
          l.add(branche);
        }
      }
      l.add(f);
    }
    return l;
  }();

  static double _u(double v, double a, double b) => Curves.easeInOut.transform(((v - a) / (b - a)).clamp(0.0, 1.0));

  /// Pour la répétition cachée : place la montée à un instant donné, sans rien faire bouger.
  void poser(CarteCollection c, double part) {
    demarrer(c);
    _t = part * _duree;
  }

  void poserImpact(Rect carte, int rarete, double t) {
    r = rarete;
    _o = carte.center;
    _l = carte.width;
    _impact = t;
    _tourne = false;
    _t = -1;
  }

  void effacer() {
    _t = -1;
    _tourne = false;
    _impact = 99;
  }
}
