// Les petites choses qui volent autour d'une carte (22/12/2026, Maxime : « juste un petit effet en accord avec la carte »).
// Chaque carte a le sien : des plumes pour un oiseau, des bulles pour un poisson, des étoiles filantes pour le ciel, des
// formules à la craie pour un savant… Leurs couleurs sont prises dans la photo de la carte.
// Fluidité : toutes les formes tiennent dans une seule image, dessinée une fois ; la scène les pose toutes d'un seul coup.

import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import 'collection.dart';

enum Forme { lueur, point, etoile, papier, plume, feuille, petale, bulle, cristal, trait, pi, somme, racine, infini, delta, integrale, atome, papillon }

/// Ce qui vole autour d'une carte.
enum Theme { plumes, feuilles, petales, bulles, papillons, spores, filantes, formules, etincelles, cristaux, atomes }

Theme themeCarte(CarteCollection c) => switch (c.album) {
      'vivant' => switch (c.groupe) {
          'Aves' => Theme.plumes,
          'Plantae' => Theme.petales,
          'Fungi' => Theme.spores,
          'Insecta' => Theme.papillons,
          'Actinopterygii' || 'Mollusca' || 'Animalia' => Theme.bulles,
          _ => Theme.feuilles, // mammifères, reptiles, amphibiens, araignées
        },
      'ciel' => Theme.filantes,
      'savants' => Theme.formules,
      'decouvertes' => Theme.etincelles,
      'matiere' => c.d['mol'] != null || c.d['fo'] != null ? Theme.atomes : Theme.cristaux,
      _ => Theme.cristaux, // les 118 éléments
    };

class _Vol {
  final Forme forme;
  Offset p, v;
  double angle, vie = 1;
  final double tour, duree, taille, phase, poids, frein, balance, attente;
  final Color couleur;
  double age = 0;
  _Vol(this.forme, this.p, this.v, this.couleur, {required this.duree, required this.taille, this.angle = 0, this.tour = 0, this.phase = 0, this.poids = 0, this.frein = 1, this.balance = 0, this.attente = 0});
}

class Etincelles {
  static const _c = 128.0; // taille d'une case de la planche (les formes sont tracées sur 64)
  static ui.Image? _planche;
  final List<_Vol> _vols = [];
  final math.Random _h = math.Random();

  bool get vide => _vols.isEmpty;

  void avancer(double dt) {
    for (final p in _vols) {
      p.age += dt;
      if (p.age < p.attente) continue;
      p.v = p.v * math.exp(-p.frein * dt) + Offset(0, p.poids * dt);
      p.p += p.v * dt + Offset(p.balance * math.cos(p.age * 2.3 + p.phase) * dt, 0);
      p.angle += (p.tour + (p.balance > 0 ? .9 * math.sin(p.age * 2.3 + p.phase) : 0)) * dt;
      p.vie -= dt / p.duree;
    }
    _vols.removeWhere((p) => p.vie <= 0);
  }

  void _ajouter(_Vol v) {
    if (_vols.length < 760) _vols.add(v);
  }

  /// Un point au hasard du bord de [r], et la direction vers l'extérieur.
  (Offset, Offset) _bord(Rect r) {
    final a = _h.nextDouble() * 2 * math.pi, u = Offset(math.cos(a), math.sin(a));
    final d = math.min(r.width / 2 / math.max(u.dx.abs(), .001), r.height / 2 / math.max(u.dy.abs(), .001));
    return (r.center + u * d, u);
  }

  /// L'effet de la carte, au bord de [r]. [force] : 0..1 selon la rareté.
  void effet(CarteCollection c, Rect r, List<Color> couleurs) {
    final theme = themeCarte(c), rarete = c.rarete, k = r.width / 350;
    final n = switch (rarete) { < 2 => 0, 2 => 6, 3 => 9, 4 => 12, 5 => 16, 6 => 20, 7 => 24, 8 => 28, 9 => 32, _ => 38 };
    if (theme == Theme.feuilles) {
      // des feuilles vertes, jaunes ou rousses : jamais le bleu du ciel de la photo
      final f = [for (final x in couleurs) if (HSVColor.fromColor(x) case final h when h.hue >= 12 && h.hue <= 140 && h.saturation > .2) x];
      couleurs = f.isEmpty ? const [Color(0xFF9CCB5A), Color(0xFFE0B04A), Color(0xFFD9793A)] : f;
    }
    Color teinte() => couleurs[_h.nextInt(couleurs.length)];
    double al(double a, double b) => a + (b - a) * _h.nextDouble();
    for (var i = 0; i < n; i++) {
      final (o, u) = _bord(r);
      final tard = al(0, .55), ph = al(0, 6.28);
      switch (theme) {
        case Theme.plumes || Theme.feuilles || Theme.petales:
          final f = theme == Theme.plumes ? Forme.plume : theme == Theme.feuilles ? Forme.feuille : Forme.petale;
          _ajouter(_Vol(f, o, u * al(50, 130) * k + Offset(0, -al(40, 110)) * k, teinte(),
              duree: al(2.2, 3.4), taille: al(20, 34) * k * (theme == Theme.plumes ? 1.75 : .9), angle: ph, tour: al(-.7, .7), phase: ph, poids: 46 * k, frein: 1.1, balance: 46 * k, attente: tard));
        case Theme.bulles:
          _ajouter(_Vol(Forme.bulle, o, u * al(20, 70) * k, Color.lerp(teinte(), const Color(0xFFBFEFFF), .55)!, duree: al(1.8, 3), taille: al(9, 26) * k, phase: ph, poids: -60 * k, frein: 1, balance: 20 * k, attente: tard));
        case Theme.papillons:
          _ajouter(_Vol(Forme.papillon, o, u * al(50, 110) * k + Offset(0, -al(20, 60)) * k, teinte(), duree: al(2, 3.2), taille: al(16, 27) * k, angle: al(-.5, .5), tour: al(-.3, .3), phase: ph, poids: -10 * k, frein: .7, balance: 60 * k, attente: tard));
        case Theme.spores:
          _ajouter(_Vol(Forme.lueur, o, u * al(20, 60) * k, Color.lerp(teinte(), Colors.white, .3)!, duree: al(2.2, 3.6), taille: al(7, 16) * k, phase: ph, poids: -14 * k, frein: .9, balance: 28 * k, attente: tard));
        case Theme.filantes:
          if (i % 3 == 0) {
            final d = Offset(al(-1, -.75), al(.38, .55)) * al(420, 620) * k;
            _ajouter(_Vol(Forme.trait, Offset(r.center.dx + al(-.2, 1.0) * r.width, r.top - al(20, 130) * k), d, Colors.white, duree: al(.5, .8), taille: al(60, 110) * k, angle: d.direction, frein: .2, attente: al(0, 1.3)));
          } else {
            _ajouter(_Vol(Forme.etoile, o, u * al(20, 80) * k, Color.lerp(teinte(), Colors.white, .55)!, duree: al(1.4, 2.8), taille: al(8, 20) * k, angle: ph, tour: al(-1, 1), frein: 1.2, attente: tard));
          }
        case Theme.formules:
          const signes = [Forme.pi, Forme.somme, Forme.racine, Forme.infini, Forme.delta, Forme.integrale];
          _ajouter(_Vol(signes[i % signes.length], o, u * al(20, 60) * k, Color.lerp(teinte(), const Color(0xFFFFF4D6), .6)!, duree: al(1.8, 3), taille: al(16, 27) * k, angle: al(-.3, .3), phase: ph, poids: -26 * k, frein: 1, balance: 10 * k, attente: tard));
        case Theme.etincelles:
          _ajouter(_Vol(i.isEven ? Forme.lueur : Forme.etoile, o, u * al(90, 260) * k, i.isEven ? const Color(0xFFFFD27A) : const Color(0xFFFFF3CF), duree: al(.7, 1.7), taille: al(7, 17) * k, angle: ph, tour: al(-3, 3), poids: 150 * k, frein: 1.7, attente: tard * .7));
        case Theme.cristaux:
          _ajouter(_Vol(i % 4 == 3 ? Forme.etoile : Forme.cristal, o, u * al(50, 150) * k, Color.lerp(teinte(), Colors.white, .25)!, duree: al(1.4, 2.6), taille: al(11, 25) * k, angle: ph, tour: al(-1.6, 1.6), poids: 26 * k, frein: 1.5, attente: tard));
        case Theme.atomes:
          _ajouter(_Vol(i % 3 == 0 ? Forme.atome : Forme.point, o, u * al(30, 110) * k, Color.lerp(teinte(), Colors.white, .3)!, duree: al(1.5, 2.8), taille: (i % 3 == 0 ? al(20, 32) : al(6, 12)) * k, angle: ph, tour: al(-1.4, 1.4), phase: ph, frein: 1.3, balance: 12 * k, attente: tard));
      }
    }
  }

  /// Quelques poussières douces au bord de [r] : une belle carte attend.
  void souffle(Rect r, Color c, int n) {
    for (var i = 0; i < n; i++) {
      final (o, u) = _bord(r);
      _ajouter(_Vol(Forme.lueur, o, u * (30 + 50 * _h.nextDouble()), Color.lerp(c, Colors.white, .5 * _h.nextDouble())!, duree: .7 + .6 * _h.nextDouble(), taille: 6 + 9 * _h.nextDouble(), frein: 1.4));
    }
  }

  /// Un trait de lumière qui file vers la carte [r] : l'énergie se rassemble.
  void energie(Rect r, Color c, double force) {
    final a = _h.nextDouble() * 2 * math.pi, u = Offset(math.cos(a), math.sin(a)), R = r.longestSide * (.72 + .45 * _h.nextDouble()), v = r.longestSide * (1.0 + .7 * _h.nextDouble()) * force;
    final but = r.center + Offset(u.dx * r.width * .50, u.dy * r.height * .50), o = r.center + u * R, d = but - o, long = d.distance;
    if (long < 20) return;
    _ajouter(_Vol(Forme.trait, o, d / long * v, Color.lerp(c, Colors.white, .25)!, duree: long / v, taille: 26 + 34 * _h.nextDouble(), angle: d.direction, frein: 0));
  }

  /// Un éclat projeté du bord de la carte [r] au moment où elle apparaît.
  void eclat(Rect r, Color c, double force) {
    final (o, u) = _bord(r);
    final k = r.width / 350, v = (110 + 560 * math.pow(_h.nextDouble(), 1.6)) * k * force, trait = _h.nextInt(4) == 0;
    final d = Offset(math.cos(u.direction + (_h.nextDouble() - .5) * .5), math.sin(u.direction + (_h.nextDouble() - .5) * .5));
    _ajouter(_Vol(trait ? Forme.trait : (_h.nextInt(3) == 0 ? Forme.etoile : Forme.lueur), o, d * v.toDouble() * (trait ? 1.5 : 1), c,
        duree: (trait ? .5 : .9) + .9 * _h.nextDouble(), taille: (trait ? 40 + 40 * _h.nextDouble() : 6 + 13 * _h.nextDouble()) * k, angle: trait ? d.direction : _h.nextDouble() * 6, tour: trait ? 0 : 2 * (_h.nextDouble() - .5), poids: trait ? 0 : 120 * k, frein: 1.9, attente: _h.nextDouble() * .06));
  }

  /// Une paillette qui tombe du haut de l'écran.
  void pluie(Size s, Color c) {
    final papier = _h.nextInt(3) == 0;
    _ajouter(_Vol(papier ? Forme.papier : Forme.lueur, Offset(_h.nextDouble() * s.width, -12), Offset((_h.nextDouble() - .5) * 40, 110 + 190 * _h.nextDouble()), c,
        duree: 2.4 + 1.6 * _h.nextDouble(), taille: papier ? 6 + 5 * _h.nextDouble() : 5 + 8 * _h.nextDouble(), angle: _h.nextDouble() * 6, tour: (_h.nextDouble() - .5) * 9, poids: 70, frein: .35, balance: 22, phase: _h.nextDouble() * 6));
  }

  /// Les morceaux de sachet qui volent quand on déchire.
  void confettis(Offset o, int n, {double force = 1}) {
    for (var k = 0; k < n; k++) {
      final a = -math.pi / 2 + (_h.nextDouble() - .5) * 2.2, v = (120 + 360 * _h.nextDouble()) * force, papier = k % 3 != 0;
      _ajouter(_Vol(papier ? Forme.papier : Forme.lueur, o, Offset(math.cos(a) * v, math.sin(a) * v), papier ? HSVColor.fromAHSV(1, 190 + 150 * _h.nextDouble(), .35, 1).toColor() : const Color(0xFFFFF1C0),
          duree: papier ? 1 + _h.nextDouble() : .4 + .5 * _h.nextDouble(), taille: papier ? 5 + 5 * _h.nextDouble() : 6 + 8 * _h.nextDouble(), angle: a, tour: (_h.nextDouble() - .5) * 16, poids: papier ? 480 : 240, frein: papier ? 2 : 1.2));
    }
  }

  // ---------------------------------------------------------------- dessin

  final Float32List _poses = Float32List(900 * 4), _cases = Float32List(900 * 4);
  final Int32List _teintes = Int32List(900);
  int _n = 0;

  void _poser(Forme f, Offset p, double taille, double angle, Color c, double alpha) {
    if (_n >= 900 || alpha <= .01) return;
    final e = taille / _c, co = math.cos(angle) * e, si = math.sin(angle) * e, j = _n * 4, x = (f.index % 6) * _c, y = (f.index ~/ 6) * _c;
    _poses[j] = co;
    _poses[j + 1] = si;
    _poses[j + 2] = p.dx - co * _c / 2 + si * _c / 2;
    _poses[j + 3] = p.dy - si * _c / 2 - co * _c / 2;
    _cases[j] = x;
    _cases[j + 1] = y;
    _cases[j + 2] = x + _c;
    _cases[j + 3] = y + _c;
    _teintes[_n++] = c.withValues(alpha: alpha.clamp(0, 1)).toARGB32();
  }

  /// Une poussière du décor (posée avec les autres).
  void poussiere(Offset p, double taille, Color c, double alpha) => _poser(Forme.lueur, p, taille, 0, c, alpha);

  /// Pose une fois chaque forme : le téléphone la prépare avant qu'on en ait besoin.
  void echantillon(Offset o) {
    for (final f in Forme.values) {
      _poser(f, o, 24, .4, Colors.white, .8);
    }
  }

  void peindre(Canvas canvas) {
    for (final p in _vols) {
      if (p.age < p.attente) continue;
      final entree = math.min(1.0, (p.age - p.attente) * 6), a = math.min(1.0, p.vie * 2.6) * entree;
      var taille = p.taille * (.6 + .4 * entree);
      if (p.forme == Forme.papillon) taille *= .72 + .28 * math.sin(p.age * 17 + p.phase).abs();
      if (p.forme == Forme.etoile || p.forme == Forme.cristal) taille *= .8 + .2 * math.sin(p.age * 7 + p.phase);
      _poser(p.forme, p.p, taille, p.angle, p.couleur, a);
    }
    final planche = _planche;
    if (planche != null && _n > 0) {
      canvas.drawRawAtlas(planche, Float32List.sublistView(_poses, 0, _n * 4), Float32List.sublistView(_cases, 0, _n * 4), Int32List.sublistView(_teintes, 0, _n), BlendMode.modulate, null,
          Paint()..filterQuality = FilterQuality.low);
    }
    _n = 0;
  }

  /// Dessine la planche des formes, une fois pour toute l'appli.
  static Future<void> preparer() async {
    if (_planche != null) return;
    final e = ui.PictureRecorder(), c = Canvas(e);
    for (final f in Forme.values) {
      c.save();
      c.translate((f.index % 6) * _c + _c / 2, (f.index ~/ 6) * _c + _c / 2);
      c.scale(_c / 64);
      _forme(c, f);
      c.restore();
    }
    final d = e.endRecording();
    _planche = await d.toImage((_c * 6).round(), (_c * 3).round());
    d.dispose();
  }

  // Toutes les formes sont blanches ou grises : la couleur est donnée au moment de les poser.
  static void _forme(Canvas c, Forme f) {
    Paint plein(Color k) => Paint()..color = k;
    Paint ligne(double l, [Color k = Colors.white]) => Paint()
      ..color = k
      ..style = PaintingStyle.stroke
      ..strokeWidth = l
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    // tracés à la main : pas de police à attendre
    void trace(List<Offset> l, {bool ferme = false}) => c.drawPath(Path()..addPolygon(l, ferme), ligne(5));

    switch (f) {
      case Forme.lueur:
        c.drawCircle(Offset.zero, 30, Paint()..shader = ui.Gradient.radial(Offset.zero, 30, const [Colors.white, Color(0xCCFFFFFF), Color(0x40FFFFFF), Color(0x00FFFFFF)], const [0, .18, .42, 1]));
      case Forme.point:
        c.drawCircle(Offset.zero, 26, Paint()..shader = ui.Gradient.radial(const Offset(-8, -9), 40, const [Colors.white, Color(0xFFD0D0D0), Color(0xFF808080)], const [0, .45, 1]));
      case Forme.etoile:
        final p = Path();
        for (var i = 0; i < 8; i++) {
          final a = i * math.pi / 4, d = i.isEven ? 30.0 : 5.5;
          i == 0 ? p.moveTo(0, -d) : p.lineTo(math.sin(a) * d, -math.cos(a) * d);
        }
        c.drawPath(p..close(), plein(Colors.white));
      case Forme.papier:
        c.drawRect(const Rect.fromLTRB(-28, -17, 28, 17), Paint()..shader = ui.Gradient.linear(const Offset(-28, 0), const Offset(28, 0), const [Color(0xFFB0B0B0), Colors.white, Color(0xFFC0C0C0)], const [0, .5, 1]));
      case Forme.plume:
        c.translate(0, 3.5);
        c.scale(.88);
        // une vraie plume : tige courbe, barbes fines qui se séparent par endroits, duvet à la base
        Offset tige(double t) => Offset(9 * math.sin(t * 2.2) - 5, -30 + 60 * t);
        final h = math.Random(5);
        for (final cote in const [-1.0, 1.0]) {
          var ecart = 0.0;
          for (var i = 0; i <= 64; i++) {
            final t = .015 + .70 * i / 64, o = tige(t);
            if (h.nextInt(13) == 0) ecart = 1;
            ecart = math.max(0, ecart - .22);
            final l = (cote < 0 ? 9.5 : 7.5) * math.pow(math.sin(math.min(1, t * 1.9 + .10) * math.pi / 2), .8) * (t > .58 ? 1 - (t - .58) * 2.6 : 1) * (1 - .38 * ecart), g = (190 + 55 * (i.isEven ? 1 : .55) - (cote < 0 ? 38 : 0)).round();
            c.drawPath(Path()..moveTo(o.dx, o.dy)..quadraticBezierTo(o.dx + cote * l * .75, o.dy - 1.5, o.dx + cote * l, o.dy - 6.5 + 4 * ecart), ligne(1.05, Color.fromARGB(ecart > .5 ? 150 : 255, g, g, g)));
          }
          for (var i = 0; i < 7; i++) {
            final o = tige(.70 + .018 * i), l = 6.5 - .6 * i;
            c.drawPath(Path()..moveTo(o.dx, o.dy)..quadraticBezierTo(o.dx + cote * l, o.dy - 2, o.dx + cote * l * .9, o.dy + 3 - 5 * h.nextDouble()), ligne(.7, const Color(0xB3FFFFFF)));
          }
        }
        c.drawPath(Path()..addPolygon([for (var i = 0; i <= 20; i++) tige(.02 + .97 * i / 20)], false), ligne(1.5));
      case Forme.feuille:
        final p = Path()
          ..moveTo(0, -28)
          ..cubicTo(20, -14, 18, 12, 0, 22)
          ..cubicTo(-18, 12, -20, -14, 0, -28)
          ..close();
        c.drawPath(p, Paint()..shader = ui.Gradient.linear(const Offset(-16, 0), const Offset(16, 0), const [Color(0xFF9A9A9A), Color(0xFFD8D8D8), Colors.white], const [0, .5, 1]));
        for (var k = 0; k < 5; k++) {
          final y = -14.0 + 7 * k;
          c.drawLine(Offset(0, y + 4), Offset(12 - (k - 2).abs() * 2, y - 3), ligne(1.2, const Color(0x4D000000)));
          c.drawLine(Offset(0, y + 4), Offset(-12 + (k - 2).abs() * 2, y - 3), ligne(1.2, const Color(0x4D000000)));
        }
        c.drawLine(const Offset(0, -24), const Offset(0, 30), ligne(1.8, const Color(0xFF8A8A8A)));
      case Forme.petale:
        final p = Path()
          ..moveTo(0, 26)
          ..cubicTo(-24, 8, -20, -24, -5, -26)
          ..quadraticBezierTo(0, -18, 5, -26)
          ..cubicTo(20, -24, 24, 8, 0, 26)
          ..close();
        c.drawPath(p, Paint()..shader = ui.Gradient.linear(const Offset(0, 26), const Offset(0, -26), const [Color(0xFFB8B8B8), Colors.white]));
      case Forme.bulle:
        c.drawCircle(Offset.zero, 27, Paint()..shader = ui.Gradient.radial(Offset.zero, 27, const [Color(0x14FFFFFF), Color(0x26FFFFFF), Color(0xB3FFFFFF)], const [0, .72, 1]));
        c.drawCircle(Offset.zero, 26.5, ligne(1.8, const Color(0xE6FFFFFF)));
        c.drawArc(const Rect.fromLTRB(-19, -19, 19, 19), 3.5, .9, false, ligne(4.2));
      case Forme.cristal:
        const h = Offset(0, -29), b = Offset(0, 29), g = Offset(-15, -6), d = Offset(15, -6), m = Offset(3, -1);
        void face(List<Offset> l, int k) => c.drawPath(Path()..addPolygon(l, true), plein(Color.fromARGB(245, k, k, k)));
        face([h, g, m], 215);
        face([h, m, d], 255);
        face([g, b, m], 150);
        face([d, b, m], 190);
      case Forme.trait:
        c.drawPath(
            Path()
              ..moveTo(-31, 0)
              ..lineTo(24, -2.6)
              ..arcToPoint(const Offset(24, 2.6), radius: const Radius.circular(2.6))
              ..close(),
            Paint()..shader = ui.Gradient.linear(const Offset(-31, 0), const Offset(28, 0), const [Color(0x00FFFFFF), Color(0x80FFFFFF), Colors.white], const [0, .7, 1]));
        c.drawCircle(const Offset(24, 0), 7.5, Paint()..shader = ui.Gradient.radial(const Offset(24, 0), 7.5, const [Colors.white, Color(0x00FFFFFF)]));
      case Forme.pi:
        trace(const [Offset(-21, -15), Offset(21, -15)]);
        c.drawPath(Path()..moveTo(-9, -15)..cubicTo(-9, 2, -10, 12, -17, 19), ligne(5));
        c.drawPath(Path()..moveTo(9, -15)..lineTo(9, 10)..quadraticBezierTo(10, 19, 19, 16), ligne(5));
      case Forme.somme:
        trace(const [Offset(16, -17), Offset(16, -22), Offset(-16, -22), Offset(3, 0), Offset(-16, 22), Offset(16, 22), Offset(16, 17)]);
      case Forme.racine:
        trace(const [Offset(-23, 2), Offset(-15, -2), Offset(-6, 20), Offset(5, -21), Offset(23, -21)]);
      case Forme.infini:
        c.drawPath(Path()..moveTo(0, 0)..cubicTo(9, -15, 26, -13, 26, 0)..cubicTo(26, 13, 9, 15, 0, 0)..cubicTo(-9, -15, -26, -13, -26, 0)..cubicTo(-26, 13, -9, 15, 0, 0), ligne(5));
      case Forme.delta:
        trace(const [Offset(0, -22), Offset(21, 19), Offset(-21, 19)], ferme: true);
      case Forme.integrale:
        c.drawPath(Path()..moveTo(12, -21)..cubicTo(3, -31, -1, -18, 0, 0)..cubicTo(1, 18, -3, 31, -12, 21), ligne(5));
      case Forme.atome:
        for (var k = 0; k < 3; k++) {
          c.save();
          c.rotate(k * math.pi / 3);
          c.drawOval(const Rect.fromLTRB(-28, -10, 28, 10), ligne(2.2));
          c.restore();
        }
        c.drawCircle(Offset.zero, 6, plein(Colors.white));
      case Forme.papillon:
        for (final s in const [1.0, -1.0]) {
          c.save();
          c.scale(s, 1);
          c.drawPath(
              Path()
                ..moveTo(1, -4)
                ..cubicTo(8, -28, 30, -28, 27, -8)
                ..cubicTo(26, 2, 12, 4, 1, 1)
                ..cubicTo(14, 2, 24, 12, 17, 21)
                ..cubicTo(10, 27, 3, 14, 1, 5)
                ..close(),
              Paint()..shader = ui.Gradient.radial(Offset.zero, 32, const [Color(0xFF9A9A9A), Colors.white, Color(0xFF8A8A8A)], const [0, .6, 1]));
          c.restore();
        }
        c.drawLine(const Offset(0, -10), const Offset(0, 14), ligne(3, const Color(0xFF606060)));
    }
  }
}
