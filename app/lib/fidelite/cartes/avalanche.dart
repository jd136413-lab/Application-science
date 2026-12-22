// L'ouverture d'un gros lot (23/12/2026, Maxime : « comment ça se présente de prendre 100 cartes, comment tu l'animes ? »).
// Les cartes jaillissent de la pochette, se rangent en mosaïque, puis se retournent en vague, du bord vers le centre : les
// plus communes d'abord, de plus en plus vite. Les 5 plus belles attendent au milieu ; elles sont ensuite révélées une à
// une par l'animation habituelle (ouverture_paquet.dart). Un double tombe en poussière.
//
// Fluidité : toutes les faces sont figées dans UNE image pendant le chargement ; chaque carte n'est ensuite qu'un morceau
// de cette image, posé à sa place. Rien n'est calculé dans la page pendant l'animation.

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import 'collection.dart';
import 'ecrans_cartes.dart' show couleurRarete;

double _part(double v, double de, double a, [Curve c = Curves.linear]) => c.transform(((v - de) / (a - de)).clamp(0.0, 1.0));

class Avalanche {
  /// De la plus commune à la plus rare : les [vedettes] dernières sont les plus belles.
  final List<CarteCollection> cartes;
  final List<bool> nouvelles;
  static const int vedettes = cartesParPochette;
  Avalanche(this.cartes, this.nouvelles);

  int get n => cartes.length;
  int get simples => n - vedettes;

  /// Poussière rendue par les doubles.
  int get poussiere => [for (var i = 0; i < n; i++) if (!nouvelles[i]) poussiereDoubleCarte[cartes[i].rarete]].fold(0, (a, b) => a + b);

  // ------------------------------------------------------------ la mosaïque

  Rect _zone = Rect.zero;
  double largeur = 0;
  List<Rect> cases = const [];

  /// Range les [n] cartes dans [zone], le plus grand possible. Les plus communes au bord, les plus belles au centre.
  void placer(Rect zone) {
    if (zone == _zone) return;
    _zone = zone;
    var colonnes = 1, note = 0.0;
    for (var c = 2; c <= n; c++) {
      final lignes = (n / c).ceil(), ecart = zone.width / c * .10;
      final l = math.min((zone.width - ecart * (c - 1)) / c, (zone.height - ecart * (lignes - 1)) / lignes / 1.36);
      final plein = n % c == 0 ? 1.12 : 1.0; // de préférence sans carte seule sur la dernière ligne
      if (l * plein <= note) continue;
      note = l * plein;
      largeur = l;
      colonnes = c;
    }
    final lignes = (n / colonnes).ceil(), h = largeur * 1.36, ecart = largeur * .11;
    final haut = zone.center.dy - (lignes * h + (lignes - 1) * ecart) / 2;
    final places = <Rect>[
      for (var k = 0; k < n; k++)
        () {
          final y = k ~/ colonnes, x = k % colonnes, dans = y == lignes - 1 ? n - y * colonnes : colonnes;
          return Rect.fromLTWH(zone.center.dx - (dans * largeur + (dans - 1) * ecart) / 2 + x * (largeur + ecart), haut + y * (h + ecart), largeur, h);
        }(),
    ];
    final centre = zone.center;
    double loin(Rect r) => (r.center - centre).distanceSquared;
    cases = places..sort((a, b) => loin(b).compareTo(loin(a)));
  }

  // ------------------------------------------------------------ l'image de toutes les faces

  ui.Image? planche;
  double _echelle = 1;

  void figer(ui.Image i, double echelle) {
    planche = i;
    _echelle = echelle;
  }

  void liberer() => planche?.dispose();

  // ------------------------------------------------------------ le temps

  /// Durées : la gerbe, puis la vague (3,4 s pour 100 cartes, 1,9 s pour 25).
  static const double _depart = .10, _gerbe = 1.15, _vol = .95, _tour = .34;
  double get debutVague => _depart + _gerbe + _vol + .15;
  double get _vague => 1.2 + .22 * math.sqrt(n.toDouble());
  double get fin => debutVague + _vague + _tour + .75;

  double _envol(int i) => _depart + _gerbe * ((i * 37) % n) / n; // dans le désordre, comme une vraie gerbe
  /// La vague s'accélère : les premières cartes se laissent voir, les dernières s'enchaînent.
  double _retourne(int i) => debutVague + _vague * math.pow(i / math.max(1, simples - 1), .72);

  /// Combien de cartes montrent leur face.
  int vues(double t) {
    var k = 0;
    while (k < simples && t >= _retourne(k) + _tour / 2) {
      k++;
    }
    return k;
  }

  /// La poussière déjà rendue par les doubles retournés.
  int poussiereA(double t) {
    var p = 0;
    for (var i = 0; i < vues(t); i++) {
      if (!nouvelles[i]) p += poussiereDoubleCarte[cartes[i].rarete];
    }
    return p;
  }

  // ------------------------------------------------------------ le dessin

  final Paint _pinceau = Paint()..filterQuality = FilterQuality.medium;

  /// [t] : temps depuis l'ouverture. [bouche] : le haut de la pochette. [depart] : 0..1, la mosaïque s'en va (les vedettes
  /// sont alors dessinées par ouverture_paquet). [lueur] : la lueur en forme de carte.
  void peindre(Canvas canvas, double t, Offset bouche, ui.Image dos, Offset compteur, void Function(Canvas, Rect, Color, double) lueur,
      void Function(Offset, double, Color, double) poussiere,
      {double depart = 0}) {
    final p = planche;
    if (p == null) return;
    final srcDos = Offset.zero & Size(dos.width.toDouble(), dos.height.toDouble());
    // celles qui volent encore passent devant celles qui sont posées
    for (final enVol in const [false, true]) {
      for (var i = 0; i < n; i++) {
        final v = _part(t, _envol(i), _envol(i) + _vol);
        if (v <= 0 || (v < 1) != enVol) continue;
        final vedette = i >= simples;
        if (vedette && depart > 0) continue;
        _carte(canvas, i, v, t, bouche, p, dos, srcDos, compteur, lueur, poussiere, depart);
      }
    }
  }

  void _carte(Canvas canvas, int i, double v, double t, Offset bouche, ui.Image p, ui.Image dos, Rect srcDos, Offset compteur,
      void Function(Canvas, Rect, Color, double) lueur, void Function(Offset, double, Color, double) poussiere, double depart) {
    final r = cases[i], h = math.Random(i * 71 + 5), c = cartes[i], vedette = i >= simples, cr = couleurRarete(c.rarete);
    // la gerbe : vers le haut, puis chacune retombe à sa place en tournant
    final e = Curves.easeOutCubic.transform(v), arc = Offset(_zone.center.dx + (h.nextDouble() - .5) * _zone.width * 1.3, _zone.top - 60 * h.nextDouble());
    var o = bouche * ((1 - e) * (1 - e)) + arc * (2 * e * (1 - e)) + r.center * (e * e);
    var angle = (1 - e) * (h.nextDouble() - .5) * 9, echelle = .55 + .45 * e + .55 * math.sin(e * math.pi);
    // le retournement
    final f = vedette ? 0.0 : _part(t, _retourne(i), _retourne(i) + _tour, Curves.easeInOut), face = f > .5;
    echelle *= 1 + .22 * math.sin(f * math.pi);
    var alpha = 1.0;
    // un double : il pâlit et s'envole en poussière vers le compteur
    final d = !vedette && !nouvelles[i] ? _part(t, _retourne(i) + _tour, _retourne(i) + _tour + .9) : 0.0;
    alpha *= 1 - .72 * _part(d, 0, .5);
    if (depart > 0) {
      // la mosaïque s'éteint en tombant, le bord d'abord
      final q = _part(depart, .35 * h.nextDouble(), .65 + .35 * h.nextDouble(), Curves.easeInCubic);
      if (q >= 1) return;
      o += Offset((o.dx - _zone.center.dx) * .5 * q, _zone.height * .9 * q);
      angle += (h.nextDouble() - .5) * 2.2 * q;
      alpha *= 1 - q;
    }
    final attend = vedette && v >= 1 && t > debutVague ? .5 + .5 * math.sin(t * 5.2 + i) : 0.0;
    if (attend > 0) lueur(canvas, r.inflate(largeur * .10), cr, (.45 + .55 * attend) * _part(t, debutVague, debutVague + .5));
    // l'éclat de la rareté au moment où la face paraît
    final eclat = face && c.rarete >= 2 ? (1 - _part(t, _retourne(i) + _tour / 2, _retourne(i) + _tour / 2 + .7)) : 0.0;
    if (eclat > 0) lueur(canvas, r.inflate(largeur * (.05 + .06 * c.rarete)), cr, eclat * math.min(1, .35 + .12 * c.rarete));
    canvas.save();
    canvas.translate(o.dx, o.dy);
    if (angle != 0) canvas.rotate(angle);
    canvas.scale(echelle * math.max(.04, math.cos(f * math.pi).abs()) * (1 + .05 * attend), echelle * (1 + .05 * attend));
    final dst = Rect.fromCenter(center: Offset.zero, width: r.width, height: r.height);
    _pinceau.color = Colors.white.withValues(alpha: alpha);
    if (face) {
      canvas.drawImageRect(p, Rect.fromLTWH((r.left - _zone.left) * _echelle, (r.top - _zone.top) * _echelle, r.width * _echelle, r.height * _echelle), dst, _pinceau);
    } else {
      canvas.drawImageRect(dos, srcDos, dst, _pinceau);
    }
    canvas.restore();
    if (d > 0 && d < 1) {
      for (var k = 0; k < 9; k++) {
        final q = _part(d, .06 * k * h.nextDouble(), .75 + .25 * h.nextDouble(), Curves.easeInCubic);
        final dep = r.topLeft + Offset(r.width * h.nextDouble(), r.height * h.nextDouble());
        final m = Offset.lerp(dep, compteur, .35)! + Offset((h.nextDouble() - .5) * 90, 40 * h.nextDouble());
        if (q < 1) {
          poussiere(dep * ((1 - q) * (1 - q)) + m * (2 * q * (1 - q)) + compteur * (q * q), 9 + 9 * h.nextDouble(),
              k.isEven ? const Color(0xFFCBA6FF) : const Color(0xFFFFE9A8), math.min(1, d * 6));
        }
      }
    }
  }
}
