// La règle graduée du Juste Chiffre (interface « Grandes tuiles », 22/12/2026) : on fait glisser la règle sous un repère
// fixe, avec de l'élan ; les nombres défilent dessous. Une petite barre au-dessous montre où l'on est entre les deux
// bouts et permet d'y sauter d'un geste.

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/physics.dart';
import 'package:flutter/services.dart';

import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'juste_chiffre.dart' show ecrireBorne;

class RegleGraduee extends StatefulWidget {
  final QuestionChiffre question;
  final double position; // 0 à 1
  final bool actif; // la personne a déjà bougé la règle
  final String langue;
  final double hauteur;
  final ValueChanged<double> onChange;
  const RegleGraduee(
      {super.key,
      required this.question,
      required this.position,
      required this.actif,
      required this.langue,
      this.hauteur = 74,
      required this.onChange});

  @override
  State<RegleGraduee> createState() => _RegleGradueeState();
}

class _RegleGradueeState extends State<RegleGraduee> with SingleTickerProviderStateMixin {
  /// Longueur de la règle entière, en largeurs d'écran : plus elle est longue, plus on règle finement.
  static const double _longueur = 4.5;
  late final AnimationController _elan = AnimationController.unbounded(vsync: this)..addListener(_suivreElan);
  late List<Graduation> _graduations = graduationsPour(widget.question, widget.langue);

  @override
  void didUpdateWidget(RegleGraduee ancien) {
    super.didUpdateWidget(ancien);
    if (ancien.question.id != widget.question.id || ancien.langue != widget.langue) {
      _elan.stop();
      _graduations = graduationsPour(widget.question, widget.langue);
    }
  }

  @override
  void dispose() {
    _elan.dispose();
    super.dispose();
  }

  void _suivreElan() {
    if (_elan.isAnimating) _aller(_elan.value);
    if (_elan.value < 0 || _elan.value > 1) _elan.stop();
  }

  void _aller(double t) {
    t = t.clamp(0.0, 1.0);
    if (t == widget.position && widget.actif) return;
    // Petit « clic » à chaque grande graduation passée.
    final bas = math.min(t, widget.position), haut = math.max(t, widget.position);
    if (_graduations.any((g) => g.grande && g.position > bas && g.position <= haut)) HapticFeedback.selectionClick();
    widget.onChange(t);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final q = widget.question, langue = widget.langue;
    final petit = police(policeTexte, taille: 11.5, graisse: FontWeight.w700, couleur: p.texteDiscret);
    Widget borne(double v) => ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 92),
          child: FittedBox(fit: BoxFit.scaleDown, child: Text(ecrireBorne(q, v, langue, court: true), style: petit)),
        );
    String dit(double pos) => q.ecrire(q.arrondir(q.valeurA(pos.clamp(0.0, 1.0))), langue);
    return Semantics(
      slider: true,
      label: tr('Ton estimation'),
      value: dit(widget.position),
      increasedValue: dit(widget.position + .02),
      decreasedValue: dit(widget.position - .02),
      onIncrease: () => widget.onChange((widget.position + .02).clamp(0.0, 1.0)),
      onDecrease: () => widget.onChange((widget.position - .02).clamp(0.0, 1.0)),
      // une règle se lit de gauche à droite dans toutes les langues, même en arabe
      child: Directionality(
        textDirection: TextDirection.ltr,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
        LayoutBuilder(builder: (context, c) {
          final longueur = c.maxWidth * _longueur;
          return GestureDetector(
            behavior: HitTestBehavior.opaque,
            onHorizontalDragDown: (_) => _elan.stop(),
            onHorizontalDragUpdate: (d) => _aller(widget.position - d.delta.dx / longueur),
            onHorizontalDragEnd: (d) {
              final v = -d.velocity.pixelsPerSecond.dx / longueur;
              if (v.abs() < .05) return;
              _elan.animateWith(FrictionSimulation(.02, widget.position, v, tolerance: const Tolerance(velocity: .004, distance: .0004)));
            },
            onTapUp: (d) => _aller(widget.position + (d.localPosition.dx - c.maxWidth / 2) / longueur),
            child: CustomPaint(
              size: Size(c.maxWidth, widget.hauteur),
              painter: _PeintreRegle(
                  graduations: _graduations,
                  t: widget.position,
                  longueur: _longueur,
                  actif: widget.actif,
                  encre: p.texte,
                  debut: q.echelle.debutPlausible,
                  fin: q.echelle.finPlausible,
                  styleNombre: petit.copyWith(fontSize: 12, color: p.texte)),
            ),
          );
        }),
        const SizedBox(height: 2),
        Row(children: [
          borne(q.borneBasse),
          const SizedBox(width: 8),
          Expanded(
            child: LayoutBuilder(builder: (context, c) {
              void sauter(double x) {
                _elan.stop();
                _aller((x - 7) / (c.maxWidth - 14));
              }

              return GestureDetector(
                behavior: HitTestBehavior.opaque,
                onTapDown: (d) => sauter(d.localPosition.dx),
                onHorizontalDragUpdate: (d) => sauter(d.localPosition.dx),
                child: SizedBox(
                  height: 28,
                  child: Stack(alignment: Alignment.centerLeft, children: [
                    Container(height: 5, decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(3))),
                    Positioned(
                      left: widget.position * (c.maxWidth - 14),
                      child: Container(
                          width: 14,
                          height: 14,
                          decoration: BoxDecoration(color: widget.actif ? bleuJeu : p.texteDiscret, shape: BoxShape.circle)),
                    ),
                  ]),
                ),
              );
            }),
          ),
          const SizedBox(width: 8),
          borne(q.borneHaute),
        ]),
      ]),
      ),
    );
  }
}

/// Un trait de la règle ; [nombre] est écrit dessous (grandes graduations seulement).
class Graduation {
  final double position;
  final bool grande;
  final String nombre;
  const Graduation(this.position, this.grande, [this.nombre = '']);
}

/// Pas « rond » (1, 2 ou 5 × 10ⁿ) pour avoir une dizaine de grandes graduations sur [etendue].
double pasRond(double etendue) {
  final brut = etendue / 10;
  final p = math.pow(10, (math.log(brut) / math.ln10).floor()).toDouble();
  for (final m in const [1, 2, 5]) {
    if (m * p >= brut * .999) return m * p;
  }
  return 10 * p;
}

/// Les traits de la règle, rangés de gauche à droite. Ordres de grandeur : un nombre à chaque × 10, et les 8 traits
/// entre deux ; sinon un pas rond dans la zone plausible, puis × 10, × 100… vers les bouts.
List<Graduation> graduationsPour(QuestionChiffre q, String langue) {
  String nom(double v) => ecrireBorne(q, v, langue, court: true);
  final l = <Graduation>[];
  void ajouter(double v, bool grande) {
    if (v < q.borneBasse || v > q.borneHaute) return;
    l.add(Graduation(q.positionDe(v), grande, grande ? nom(v) : ''));
  }

  if (q.log) {
    final bas = (math.log(q.borneBasse) / math.ln10 + 1e-9).floor(), haut = (math.log(q.borneHaute) / math.ln10 + 1e-9).floor();
    for (var k = bas; k <= haut; k++) {
      final d = math.pow(10, k).toDouble();
      ajouter(d, true);
      for (var m = 2; m <= 9; m++) {
        ajouter(m * d, false);
      }
    }
  } else {
    final entier = q.decimales == 0 && q.max - q.min >= 5;
    var pas = pasRond(q.max - q.min);
    if (entier) pas = math.max(1, pas);
    final petits = entier && pas < 5 ? pas.round() : 5;
    for (var i = (q.min / pas - 1e-9).ceil(); i * pas <= q.max + pas * 1e-9; i++) {
      ajouter(i * pas, true);
      for (var j = 1; j < petits; j++) {
        final v = (i + j / petits) * pas;
        if (v < q.max) ajouter(v, false);
      }
    }
    for (var f = 1.0; f <= 1e9; f *= 10) {
      for (final m in const [1, 2, 5]) {
        ajouter(((q.max / pas).floor() + m * f) * pas, m == 1);
        ajouter(((q.min / pas).ceil() - m * f) * pas, m == 1);
      }
    }
  }
  l.sort((a, b) => a.position != b.position ? a.position.compareTo(b.position) : (a.grande ? -1 : 1));
  final sortie = <Graduation>[];
  for (final g in l) {
    if (sortie.isNotEmpty && (g.position - sortie.last.position).abs() < 1e-9) continue; // même valeur deux fois
    sortie.add(g);
  }
  return sortie;
}

class _PeintreRegle extends CustomPainter {
  final List<Graduation> graduations;
  final double t, longueur, debut, fin;
  final bool actif;
  final Color encre;
  final TextStyle styleNombre;
  _PeintreRegle(
      {required this.graduations,
      required this.t,
      required this.longueur,
      required this.actif,
      required this.encre,
      required this.debut,
      required this.fin,
      required this.styleNombre});

  @override
  void paint(Canvas canvas, Size s) {
    final milieu = s.width / 2, l = s.width * longueur;
    final hGrand = s.height - 32, haut = 6.0;
    double x(double pos) => milieu + (pos - t) * l;
    // s'efface vers les bords
    double force(double px) => (1 - ((px - milieu).abs() / milieu)).clamp(0.0, 1.0) * .85 + .1;

    canvas.save();
    canvas.clipRect(Offset.zero & s);
    final trait = Paint()..strokeCap = StrokeCap.round;
    var dernier = double.negativeInfinity, finNombre = double.negativeInfinity;
    // les grandes d'abord : une petite ne s'affiche que si elle a la place
    final grandes = [for (final g in graduations) if (g.grande) x(g.position)];
    for (final g in graduations) {
      final px = x(g.position);
      if (px < -60 || px > s.width + 60) continue;
      if (!g.grande) {
        if (px - dernier < 6 || grandes.any((v) => v > px && v - px < 6)) continue;
      } else if (px - dernier < 3) {
        continue;
      }
      dernier = px;
      final plausible = g.position >= debut - 1e-6 && g.position <= fin + 1e-6;
      final a = force(px) * (plausible ? 1 : .6);
      final h = g.grande ? hGrand : hGrand * .52;
      canvas.drawLine(
          Offset(px, haut + (hGrand - h) / 2),
          Offset(px, haut + (hGrand + h) / 2),
          trait
            ..strokeWidth = g.grande ? 3 : 2
            ..color = encre.withValues(alpha: a * (g.grande ? 1 : .6)));
      if (g.nombre.isNotEmpty) {
        final tp = TextPainter(
            text: TextSpan(text: g.nombre, style: styleNombre.copyWith(color: encre.withValues(alpha: a * .8))),
            textDirection: TextDirection.ltr,
            maxLines: 1)
          ..layout();
        final g0 = px - tp.width / 2;
        if (g0 > finNombre + 10) {
          tp.paint(canvas, Offset(g0, s.height - 20));
          finNombre = g0 + tp.width;
        }
        tp.dispose();
      }
    }
    canvas.restore();
    // le repère fixe
    final repere = Paint()..color = actif ? bleuJeu : encre.withValues(alpha: .45);
    canvas.drawRRect(
        RRect.fromRectAndRadius(Rect.fromCenter(center: Offset(milieu, haut + hGrand / 2), width: 5, height: hGrand + 12), const Radius.circular(3)),
        repere);
  }

  @override
  bool shouldRepaint(_PeintreRegle o) => o.t != t || o.actif != actif || o.encre != encre || o.graduations != graduations;
}
