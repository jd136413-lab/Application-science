// Cartes sans photo (21/12/2026, demande de Maxime : « le plus d'images possible dans les cartes ») : l'appli DESSINE
// un vrai visuel à partir des données de la carte, au lieu d'une simple icône. Aucun téléchargement.
//  • Terre et matière : la molécule, atome par atome (champ « mol » préparé par le robot, .github/scripts/cartes_images.py),
//    sinon la formule en grand ;
//  • Le ciel : astéroïde, comète, étoile (couleur de son type), planète, galaxie, nébuleuse, satellite… Le dessin est
//    tiré de l'identifiant : toujours le même pour une carte, jamais deux cartes identiques ;
//  • Savants : ses initiales dans un médaillon.
// Ce sont des dessins, et la fiche le dit (« Dessin de l'appli ») : jamais présentés comme des photos.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';

/// Le dessin d'une carte sans photo, ou null (l'icône de son album suffit).
Widget? dessinCarte(CarteCollection c, double largeur, Color couleur) {
  final Widget? w = switch (c.album) {
    'matiere' || 'decouvertes' when Molecule.lire(c.molecule) != null =>
      CustomPaint(painter: PeintreMolecule(Molecule.lire(c.molecule)!, couleur), size: Size.infinite),
    'matiere' when (c.d['fo'] as String? ?? '').isNotEmpty => _Formule(c.d['fo'] as String, largeur, couleur),
    'ciel' => CustomPaint(painter: PeintreCiel(genreCiel(c), graineDe(c.id), '${c.d['t'] ?? ''} ${c.d['d'] ?? ''}'), size: Size.infinite),
    'savants' => _Initiales(c.nom('fr'), largeur, couleur),
    _ => null,
  };
  return w == null ? null : RepaintBoundary(child: w);
}

/// Nombre tiré de l'identifiant (le même sur tous les téléphones, contrairement à hashCode).
int graineDe(String id) {
  var h = 2166136261;
  for (final u in id.codeUnits) {
    h = ((h ^ u) * 16777619) & 0x7fffffff;
  }
  return h;
}

LinearGradient _degrade(Color c) => LinearGradient(
    begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color.lerp(c, Colors.white, .15)!, Color.lerp(c, Colors.black, .45)!]);

// ------------------------------------------------------------------ molécules

/// Molécule lue dans le champ « mol » : "C,12,50;O,80,20|0-1;1=2" (positions 0 à 1000, liaisons - = #).
class Molecule {
  final List<(String, Offset)> atomes;
  final List<(int, int, int)> liaisons; // atome, atome, ordre
  const Molecule(this.atomes, this.liaisons);

  static Molecule? lire(String? s) {
    if (s == null || s.isEmpty) return null;
    final parts = s.split('|');
    final atomes = <(String, Offset)>[];
    for (final a in parts.first.split(';')) {
      final x = a.split(',');
      final px = x.length == 3 ? double.tryParse(x[1]) : null, py = x.length == 3 ? double.tryParse(x[2]) : null;
      if (px == null || py == null) return null;
      atomes.add((x[0], Offset(px, py)));
    }
    final liaisons = <(int, int, int)>[];
    if (parts.length > 1) {
      for (final l in parts[1].split(';')) {
        final m = RegExp(r'^(\d+)([-=#])(\d+)$').firstMatch(l);
        if (m == null) continue;
        final i = int.parse(m[1]!), j = int.parse(m[3]!);
        if (i < atomes.length && j < atomes.length) liaisons.add((i, j, const {'-': 1, '=': 2, '#': 3}[m[2]]!));
      }
    }
    return Molecule(atomes, liaisons);
  }
}

/// Couleurs habituelles des atomes (celles des modèles de chimie : oxygène rouge, azote bleu…).
Color couleurAtome(String s) => switch (s) {
      'C' => const Color(0xFF3B3F4C),
      'H' => const Color(0xFFF2F4F8),
      'O' => const Color(0xFFF0433A),
      'N' => const Color(0xFF3F6BFF),
      'S' => const Color(0xFFF2C21B),
      'P' => const Color(0xFFFF8A1F),
      'F' || 'Cl' => const Color(0xFF35C759),
      'Br' => const Color(0xFFA63A28),
      'I' => const Color(0xFF8A3FC9),
      'B' => const Color(0xFFFFB199),
      'Si' => const Color(0xFFD9B98A),
      'Na' || 'K' || 'Li' || 'Rb' || 'Cs' => const Color(0xFFA66BFF),
      'Mg' || 'Ca' || 'Sr' || 'Ba' => const Color(0xFF3FA34D),
      'Fe' => const Color(0xFFE0762F),
      'Cu' => const Color(0xFFC88033),
      'Au' => const Color(0xFFFFCB2E),
      _ => const Color(0xFF9FB2C4),
    };

class PeintreMolecule extends CustomPainter {
  final Molecule m;
  final Color couleur;
  const PeintreMolecule(this.m, this.couleur);

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..shader = _degrade(couleur).createShader(Offset.zero & size));
    // halo clair derrière la molécule
    final centre = Offset(size.width / 2, size.height * .41);
    canvas.drawRect(
        Offset.zero & size,
        Paint()
          ..shader = RadialGradient(colors: [Colors.white.withValues(alpha: .38), Colors.white.withValues(alpha: 0)])
              .createShader(Rect.fromCircle(center: centre, radius: size.width * .75)));
    // la molécule tient dans la carte, au-dessus du nom
    var xmin = double.infinity, xmax = -double.infinity, ymin = double.infinity, ymax = -double.infinity;
    for (final (_, p) in m.atomes) {
      xmin = math.min(xmin, p.dx);
      xmax = math.max(xmax, p.dx);
      ymin = math.min(ymin, p.dy);
      ymax = math.max(ymax, p.dy);
    }
    final zone = Rect.fromCenter(center: centre, width: size.width * .76, height: size.height * .62);
    // un ou deux atomes : on ne les étire pas sur toute la carte
    final echelle = math.min(math.min(zone.width / math.max(1, xmax - xmin), zone.height / math.max(1, ymax - ymin)),
        size.width * (m.atomes.length <= 3 ? .42 : .8) / 1000);
    Offset place(Offset p) => centre + Offset((p.dx - (xmin + xmax) / 2) * echelle, (p.dy - (ymin + ymax) / 2) * echelle);
    final pts = [for (final (_, p) in m.atomes) place(p)];
    var liaison = size.width * .3;
    if (m.liaisons.isNotEmpty) {
      final l = [for (final (i, j, _) in m.liaisons) (pts[i] - pts[j]).distance]..sort();
      liaison = l[l.length ~/ 2];
    }
    final r = math.min(liaison * .3, size.width * .13);
    final ep = math.max(1.0, r * .32);
    for (final (i, j, ordre) in m.liaisons) {
      final d = pts[j] - pts[i];
      if (d.distance == 0) continue;
      final n = Offset(-d.dy, d.dx) / d.distance * ep * 1.5;
      for (var k = 0; k < ordre; k++) {
        final dec = n * (k - (ordre - 1) / 2);
        canvas.drawLine(
            pts[i] + dec,
            pts[j] + dec,
            Paint()
              ..color = const Color(0xFFE9EEF6)
              ..strokeWidth = ordre == 1 ? ep * 1.25 : ep
              ..strokeCap = StrokeCap.round);
      }
    }
    for (var i = 0; i < pts.length; i++) {
      final s = m.atomes[i].$1;
      final c = couleurAtome(s);
      final ra = s == 'H' ? r * .72 : s == 'C' ? r * .9 : r;
      final rect = Rect.fromCircle(center: pts[i], radius: ra);
      canvas.drawCircle(pts[i] + Offset(0, ra * .16), ra * 1.04, Paint()..color = Colors.black.withValues(alpha: .22));
      canvas.drawCircle(
          pts[i],
          ra,
          Paint()
            ..shader = RadialGradient(
                center: const Alignment(-.4, -.45),
                radius: 1.05,
                colors: [Color.lerp(c, Colors.white, .62)!, c, Color.lerp(c, Colors.black, .35)!],
                stops: const [0, .5, 1]).createShader(rect));
      if (ra >= 5 && s != 'C') {
        final t = TextPainter(
            text: TextSpan(
                text: s,
                style: police(policeTexte,
                    taille: ra * (s.length > 1 ? .95 : 1.2),
                    graisse: FontWeight.w800,
                    couleur: c.computeLuminance() > .45 ? const Color(0xFF20242E) : Colors.white,
                    hauteur: 1)),
            textDirection: TextDirection.ltr)
          ..layout();
        t.paint(canvas, pts[i] - Offset(t.width / 2, t.height / 2));
      }
    }
  }

  @override
  bool shouldRepaint(PeintreMolecule ancien) => ancien.m != m || ancien.couleur != couleur;
}

/// Matière sans plan de molécule (minéraux, alliages) : sa formule en grand sur un cristal.
class _Formule extends StatelessWidget {
  final String formule;
  final double largeur;
  final Color couleur;
  const _Formule(this.formule, this.largeur, this.couleur);

  @override
  Widget build(BuildContext context) => Stack(fit: StackFit.expand, children: [
        CustomPaint(painter: _PeintreCristal(couleur, graineDe(formule))),
        Align(
          alignment: const Alignment(0, -.2),
          child: Padding(
            padding: EdgeInsets.symmetric(horizontal: largeur * .08),
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(formule, style: police(policeTitres, taille: largeur * .2, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1).copyWith(shadows: const [Shadow(blurRadius: 8, color: Color(0x99000000))])),
            ),
          ),
        ),
      ]);
}

class _PeintreCristal extends CustomPainter {
  final Color couleur;
  final int graine;
  const _PeintreCristal(this.couleur, this.graine);

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..shader = _degrade(couleur).createShader(Offset.zero & size));
    final h = math.Random(graine);
    final teinte = HSVColor.fromAHSV(1, h.nextDouble() * 360, .45, .95).toColor();
    final base = Offset(size.width / 2, size.height * .7);
    // des pointes de cristal en éventail, chacune avec une face claire et une face sombre
    final n = 5 + h.nextInt(3);
    for (var i = 0; i < n; i++) {
      final a = (i - (n - 1) / 2) * .34 + (h.nextDouble() - .5) * .14;
      final l = size.height * (.5 - .055 * (i - (n - 1) / 2).abs() * 1.6) * (.85 + h.nextDouble() * .25), w = size.width * (.09 + h.nextDouble() * .05);
      canvas.save();
      canvas.translate(base.dx + a * size.width * .22, base.dy);
      canvas.rotate(a);
      Path face(double s) => Path()
        ..moveTo(0, 0)
        ..lineTo(s * w, -l * .08)
        ..lineTo(s * w, -l * .78)
        ..lineTo(0, -l)
        ..close();
      canvas.drawPath(face(-1), Paint()..color = Color.lerp(teinte, Colors.white, .35)!.withValues(alpha: .72));
      canvas.drawPath(face(1), Paint()..color = Color.lerp(teinte, Colors.black, .3)!.withValues(alpha: .72));
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_PeintreCristal ancien) => ancien.graine != graine;
}

// ------------------------------------------------------------------ savants

class _Initiales extends StatelessWidget {
  final String nom;
  final double largeur;
  final Color couleur;
  const _Initiales(this.nom, this.largeur, this.couleur);

  @override
  Widget build(BuildContext context) {
    final mots = nom.split(RegExp(r'[\s\-]+')).where((m) => m.isNotEmpty && RegExp(r'^\p{L}', unicode: true).hasMatch(m)).toList();
    final ini = mots.isEmpty ? '?' : (mots.first.characters.first + (mots.length > 1 ? mots.last.characters.first : '')).toUpperCase();
    return Container(
      decoration: BoxDecoration(gradient: _degrade(couleur)),
      alignment: const Alignment(0, -.28),
      child: Container(
        width: largeur * .6,
        height: largeur * .6,
        alignment: Alignment.center,
        decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: Colors.white.withValues(alpha: .13),
            border: Border.all(color: Colors.white.withValues(alpha: .75), width: math.max(1, largeur * .014))),
        child: Text(ini, style: police(policeTitres, taille: largeur * .25, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)),
      ),
    );
  }
}

// ------------------------------------------------------------------ le ciel

enum GenreCiel { asteroide, comete, etoile, etoileDouble, planete, galaxie, groupe, nebuleuse, amas, satellite, meteorite, asterisme }

/// Le genre de dessin, d'après le type et la description de la carte.
GenreCiel genreCiel(CarteCollection c) {
  final direct = switch (c.d['t']) {
    'Astéroïde' || 'Objet transneptunien' => GenreCiel.asteroide,
    'Comète' => GenreCiel.comete,
    'Météorite' => GenreCiel.meteorite,
    'Exoplanète' || 'Planète' || 'Planète naine' || 'Lune' => GenreCiel.planete,
    'Galaxie' || 'Quasar' => GenreCiel.galaxie,
    'Amas de galaxies' => GenreCiel.groupe,
    'Amas d’étoiles' => GenreCiel.amas,
    'Nébuleuse' || 'Supernova' || 'Nova' => GenreCiel.nebuleuse,
    'Constellation' || 'Astérisme' => GenreCiel.asterisme,
    'Satellite artificiel' || 'Sonde spatiale' || 'Télescope spatial' || 'Station spatiale' || 'Rover' => GenreCiel.satellite,
    'Pulsar' || 'Naine brune' => GenreCiel.etoile,
    _ => null,
  };
  if (direct != null) return direct;
  final t = '${c.d['t'] ?? ''} ${c.d['d'] ?? ''} ${c.d['de'] ?? ''}'.toLowerCase();
  if (c.d['t'] == 'Étoile') {
    return ['binaire', 'étoile double', 'binary star', 'double star', 'étoiles doubles'].any(t.contains) ? GenreCiel.etoileDouble : GenreCiel.etoile;
  }
  bool a(List<String> mots) => mots.any(t.contains);
  if (a(['météorite', 'meteorite'])) return GenreCiel.meteorite;
  if (a(['famille des comètes', 'comète', 'comet'])) return GenreCiel.comete;
  if (a(['astéro', 'asteroid', 'géocroiseur', 'cubewano', 'transnept', 'planète mineure', 'minor planet', 'troyen', 'plutino', 'centaure (', 'planétoïde'])) return GenreCiel.asteroide;
  if (a(['groupe de galaxies', 'amas de galaxies', 'galaxy cluster', 'galaxy group', 'superamas'])) return GenreCiel.groupe;
  if (a(['exoplan', 'extrasolar', 'planète', 'lune ', 'satellite naturel', 'moon of'])) return GenreCiel.planete;
  if (a(['satellite', 'cubesat', 'cosmos', 'sonde', 'spacecraft', 'vaisseau', '11ф', 'station spatiale', 'télescope spatial'])) return GenreCiel.satellite;
  if (a(['galaxie', 'galaxy', 'quasar', 'blazar'])) return GenreCiel.galaxie;
  if (a(['amas', 'cluster', 'association stellaire'])) return GenreCiel.amas;
  if (a(['nébul', 'nebul', 'région h', 'h ii region', 'nuage', 'rémanent', 'supernova'])) return GenreCiel.nebuleuse;
  if (a(['astérisme', 'asterism', 'constellation chinoise'])) return GenreCiel.asterisme;
  if (a(['binaire', 'étoile double', 'binary star', 'double star', 'étoiles doubles'])) return GenreCiel.etoileDouble;
  return GenreCiel.etoile;
}

class PeintreCiel extends CustomPainter {
  final GenreCiel genre;
  final int graine;
  final String type;
  const PeintreCiel(this.genre, this.graine, this.type);

  @override
  void paint(Canvas canvas, Size size) {
    final h = math.Random(graine);
    final w = size.width, tout = Offset.zero & size;
    canvas.save();
    canvas.clipRect(tout);
    // le fond : nuit bleu-violet, un voile coloré, des étoiles
    final voile = HSVColor.fromAHSV(1, 200 + h.nextDouble() * 120, .7, .55).toColor();
    canvas.drawRect(tout, Paint()..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0xFF070A1E), Color(0xFF1A1746)]).createShader(tout));
    final coin = Offset(w * h.nextDouble(), size.height * h.nextDouble());
    canvas.drawRect(tout, Paint()..shader = RadialGradient(colors: [voile.withValues(alpha: .5), voile.withValues(alpha: 0)]).createShader(Rect.fromCircle(center: coin, radius: w * .9)));
    for (var i = 0; i < 46; i++) {
      canvas.drawCircle(Offset(w * h.nextDouble(), size.height * h.nextDouble()), w * (.002 + .006 * math.pow(h.nextDouble(), 3)),
          Paint()..color = Colors.white.withValues(alpha: .35 + .6 * h.nextDouble()));
    }
    final c = Offset(w * .5, size.height * .4);
    switch (genre) {
      case GenreCiel.asteroide:
        _rocher(canvas, c, w * (.24 + .08 * h.nextDouble()), h, _teinteRoche(h));
      case GenreCiel.meteorite:
        // traînée de feu, puis la pierre à croûte sombre
        final p = Path()
          ..moveTo(w * 1.05, -size.height * .1)
          ..lineTo(c.dx - w * .16, c.dy + w * .1)
          ..lineTo(c.dx + w * .12, c.dy + w * .2)
          ..close();
        canvas.drawPath(p, Paint()..shader = const LinearGradient(begin: Alignment.topRight, end: Alignment.bottomLeft, colors: [Color(0x00FFB347), Color(0xCCFF7A1A), Color(0xFFFFE08A)]).createShader(p.getBounds()));
        _rocher(canvas, c + Offset(-w * .03, w * .1), w * .2, h, const Color(0xFF6B5A4E));
      case GenreCiel.comete:
        final a = -math.pi / 4 - .5 * h.nextDouble();
        final tete = Offset(w * .36, size.height * .52);
        for (final (ouv, coul, alpha) in [(.30, const Color(0xFFBFD9FF), .35), (.16, const Color(0xFF7FE3FF), .5), (.07, Colors.white, .6)]) {
          final l = size.height * .85;
          final q = Path()
            ..moveTo(tete.dx + math.cos(a + math.pi / 2) * w * .05, tete.dy + math.sin(a + math.pi / 2) * w * .05)
            ..lineTo(tete.dx + math.cos(a + ouv) * l, tete.dy + math.sin(a + ouv) * l)
            ..lineTo(tete.dx + math.cos(a - ouv) * l, tete.dy + math.sin(a - ouv) * l)
            ..lineTo(tete.dx - math.cos(a + math.pi / 2) * w * .05, tete.dy - math.sin(a + math.pi / 2) * w * .05)
            ..close();
          canvas.drawPath(q, Paint()..shader = RadialGradient(colors: [coul.withValues(alpha: alpha), coul.withValues(alpha: 0)]).createShader(Rect.fromCircle(center: tete, radius: l * .8)));
        }
        _lueur(canvas, tete, w * .2, const Color(0xFFBFF0FF));
        canvas.drawCircle(tete, w * .045, Paint()..color = Colors.white);
      case GenreCiel.etoile:
        final (coul, r) = _etoile(h);
        _soleil(canvas, c, w * r, coul);
      case GenreCiel.etoileDouble:
        final (coul, _) = _etoile(h);
        _soleil(canvas, c + Offset(-w * .13, w * .05), w * .16, coul);
        _soleil(canvas, c + Offset(w * .2, -w * .13), w * .085, HSVColor.fromAHSV(1, h.nextBool() ? 215 : 22, .45, 1).toColor());
      case GenreCiel.planete:
        _soleil(canvas, Offset(w * .84, size.height * .12), w * .07, const Color(0xFFFFE2A0));
        _planete(canvas, c, w * (.24 + .06 * h.nextDouble()), h);
      case GenreCiel.galaxie:
        _galaxie(canvas, c, w * .4, h);
      case GenreCiel.groupe:
        for (var i = 0; i < 9; i++) {
          final p = c + Offset((h.nextDouble() - .5) * w * .8, (h.nextDouble() - .5) * size.height * .55);
          _ellipseFloue(canvas, p, w * (.05 + .06 * h.nextDouble()), .35 + .5 * h.nextDouble(), h.nextDouble() * math.pi, h.nextBool() ? const Color(0xFFFFD9A0) : const Color(0xFFBCD0FF));
        }
      case GenreCiel.nebuleuse:
        final t = h.nextDouble() * 360;
        for (var i = 0; i < 16; i++) {
          final coul = HSVColor.fromAHSV(1, (t + (h.nextDouble() - .5) * 110) % 360, .6, .95).toColor();
          final p = c + Offset((h.nextDouble() - .5) * w * .7, (h.nextDouble() - .5) * w * .7), r = w * (.14 + .2 * h.nextDouble());
          canvas.drawCircle(p, r, Paint()..blendMode = BlendMode.plus..shader = RadialGradient(colors: [coul.withValues(alpha: .3), coul.withValues(alpha: 0)]).createShader(Rect.fromCircle(center: p, radius: r)));
        }
        for (var i = 0; i < 4; i++) {
          _soleil(canvas, c + Offset((h.nextDouble() - .5) * w * .5, (h.nextDouble() - .5) * w * .5), w * .025, Colors.white);
        }
      case GenreCiel.amas:
        for (var i = 0; i < 130; i++) {
          final a = h.nextDouble() * 2 * math.pi, d = w * .42 * math.pow(h.nextDouble(), 1.6);
          canvas.drawCircle(c + Offset(math.cos(a) * d, math.sin(a) * d), w * (.004 + .012 * h.nextDouble()),
              Paint()..color = [Colors.white, const Color(0xFFFFE0A8), const Color(0xFFBFD4FF)][h.nextInt(3)].withValues(alpha: .9));
        }
        _lueur(canvas, c, w * .28, const Color(0xFFFFE9C4));
      case GenreCiel.satellite:
        _satellite(canvas, size, c, h);
      case GenreCiel.asterisme:
        final pts = [for (var i = 0; i < 6; i++) Offset(w * (.16 + .68 * h.nextDouble()), size.height * (.1 + .1 * i + .05 * h.nextDouble()))];
        for (var i = 1; i < pts.length; i++) {
          canvas.drawLine(pts[i - 1], pts[i], Paint()..color = const Color(0x88BFD4FF)..strokeWidth = math.max(1, w * .008));
        }
        for (final p in pts) {
          _soleil(canvas, p, w * .03, const Color(0xFFEAF1FF));
        }
    }
    canvas.restore();
  }

  Color _teinteRoche(math.Random h) => [
        const Color(0xFF8C8A8E), const Color(0xFFA08A74), const Color(0xFF9A7466), const Color(0xFF77757D), const Color(0xFFB09A7C), const Color(0xFF7E8796),
      ][type.toLowerCase().contains('cubewano') || type.toLowerCase().contains('transnept') ? 2 : h.nextInt(6)];

  /// Couleur et taille d'une étoile, d'après son type (lettre spectrale O B A F G K M, sinon le nom du type).
  (Color, double) _etoile(math.Random h) {
    const lettres = {'O': Color(0xFF8FB0FF), 'B': Color(0xFFA9C2FF), 'A': Color(0xFFDCE6FF), 'F': Color(0xFFFFF8E8), 'G': Color(0xFFFFE680), 'K': Color(0xFFFFB45C), 'M': Color(0xFFFF7A4D)};
    final t = type.toLowerCase();
    final m = RegExp(r'type spectral ([OBAFGKM])').firstMatch(type)?[1];
    var r = .17 + .06 * h.nextDouble();
    if (t.contains('géante')) r = .3;
    if (t.contains('naine blanche') || t.contains('neutrons') || t.contains('pulsar')) return (const Color(0xFFD6E6FF), .09);
    if (t.contains('naine brune')) return (const Color(0xFFB0553A), .15);
    if (t.contains('naine')) r = .13;
    if (m != null) return (lettres[m]!, r);
    if (t.contains('carbon') || t.contains('mira') || t.contains('rouge') || t.contains('infrarouge') || t.contains('longue période')) return (const Color(0xFFFF6B42), math.max(r, .24));
    if (t.contains('uv') || t.contains('chimiquement') || t.contains('rr lyrae') || t.contains('bleue')) return (const Color(0xFFBFD2FF), r);
    return (lettres.values.elementAt(h.nextInt(7)), r);
  }

  void _lueur(Canvas canvas, Offset c, double r, Color coul) => canvas.drawCircle(
      c, r, Paint()..blendMode = BlendMode.plus..shader = RadialGradient(colors: [coul.withValues(alpha: .75), coul.withValues(alpha: .18), coul.withValues(alpha: 0)], stops: const [0, .45, 1]).createShader(Rect.fromCircle(center: c, radius: r)));

  void _soleil(Canvas canvas, Offset c, double r, Color coul) {
    _lueur(canvas, c, r * 2.5, coul);
    // aigrettes de lumière, comme sur les photos de télescope
    for (final (a, l) in [(0.0, 3.0), (math.pi / 2, 3.0)]) {
      final d = Offset(math.cos(a), math.sin(a)) * r * l, n = Offset(-d.dy, d.dx) / d.distance * r * .07;
      canvas.drawPath(
          Path()..addPolygon([c - d, c + n, c + d, c - n], true),
          Paint()..blendMode = BlendMode.plus..shader = RadialGradient(colors: [Colors.white.withValues(alpha: .9), coul.withValues(alpha: 0)]).createShader(Rect.fromCircle(center: c, radius: r * l)));
    }
    canvas.drawCircle(c, r, Paint()..shader = RadialGradient(colors: [Colors.white, Color.lerp(coul, Colors.white, .45)!, coul], stops: const [0, .55, 1]).createShader(Rect.fromCircle(center: c, radius: r)));
  }

  void _rocher(Canvas canvas, Offset c, double r, math.Random h, Color coul) {
    // contour bosselé : somme de quelques ondes
    final ondes = [for (var k = 2; k <= 6; k++) (k, h.nextDouble() * 6.28, (.16 / k) * (.6 + h.nextDouble()))];
    final etire = .72 + .25 * h.nextDouble(), tourne = h.nextDouble() * math.pi;
    double rayon(double a) => r * (1 + ondes.fold(0.0, (s, o) => s + o.$3 * math.sin(o.$1 * a + o.$2)));
    final p = Path();
    for (var i = 0; i < 72; i++) {
      final a = i * math.pi / 36, d = rayon(a);
      final x = math.cos(a) * d, y = math.sin(a) * d * etire;
      final q = c + Offset(x * math.cos(tourne) - y * math.sin(tourne), x * math.sin(tourne) + y * math.cos(tourne));
      i == 0 ? p.moveTo(q.dx, q.dy) : p.lineTo(q.dx, q.dy);
    }
    p.close();
    canvas.save();
    canvas.clipPath(p);
    final cadre = Rect.fromCircle(center: c, radius: r * 1.3);
    canvas.drawRect(cadre, Paint()..color = coul);
    for (var i = 0; i < 16; i++) {
      final a = h.nextDouble() * 6.28, d = r * math.sqrt(h.nextDouble());
      final q = c + Offset(math.cos(a) * d, math.sin(a) * d), rc = r * (.05 + .2 * math.pow(h.nextDouble(), 2.2));
      canvas.drawCircle(q + Offset(rc * .16, rc * .18), rc, Paint()..color = Color.lerp(coul, Colors.white, .4)!.withValues(alpha: .7));
      canvas.drawCircle(q, rc, Paint()..color = Color.lerp(coul, Colors.black, .38)!);
      canvas.drawCircle(q + Offset(rc * .2, rc * .22), rc * .74, Paint()..color = Color.lerp(coul, Colors.black, .2)!);
    }
    // lumière du Soleil en haut à gauche, ombre en bas à droite
    canvas.drawRect(
        cadre,
        Paint()
          ..shader = RadialGradient(center: const Alignment(-.5, -.55), radius: 1.05, colors: [
            Colors.white.withValues(alpha: .34), Colors.transparent, Colors.black.withValues(alpha: .82)
          ], stops: const [0, .42, 1]).createShader(cadre));
    canvas.restore();
  }

  void _planete(Canvas canvas, Offset c, double r, math.Random h) {
    final t = h.nextDouble() * 360, base = HSVColor.fromAHSV(1, t, .5, .85).toColor();
    final cercle = Rect.fromCircle(center: c, radius: r);
    final anneau = h.nextInt(4) == 0;
    void demiAnneau(double debut) {
      if (!anneau) return;
      canvas.save();
      canvas.translate(c.dx, c.dy);
      canvas.rotate(-.35);
      canvas.drawArc(Rect.fromCenter(center: Offset.zero, width: r * 3.5, height: r * .85), debut, math.pi, false,
          Paint()..style = PaintingStyle.stroke..strokeWidth = r * .17..color = Color.lerp(base, Colors.white, .5)!.withValues(alpha: .75));
      canvas.restore();
    }

    demiAnneau(math.pi);
    canvas.save();
    canvas.clipPath(Path()..addOval(cercle));
    canvas.translate(c.dx, c.dy);
    canvas.rotate(-.3);
    canvas.drawRect(Rect.fromCircle(center: Offset.zero, radius: r * 1.5), Paint()..color = base);
    var y = -r;
    while (y < r) {
      final e = r * (.06 + .2 * h.nextDouble());
      canvas.drawRect(Rect.fromLTWH(-r * 1.5, y, r * 3, e), Paint()..color = HSVColor.fromAHSV(1, (t + (h.nextDouble() - .5) * 50) % 360, .3 + .4 * h.nextDouble(), .6 + .4 * h.nextDouble()).toColor().withValues(alpha: .65));
      y += e;
    }
    canvas.restore();
    canvas.drawCircle(c, r, Paint()..shader = RadialGradient(center: const Alignment(.55, -.6), radius: 1.25, colors: [Colors.white.withValues(alpha: .3), Colors.transparent, Colors.black.withValues(alpha: .85)], stops: const [0, .4, 1]).createShader(cercle));
    demiAnneau(0);
  }

  void _ellipseFloue(Canvas canvas, Offset c, double r, double aplat, double angle, Color coul) {
    canvas.save();
    canvas.translate(c.dx, c.dy);
    canvas.rotate(angle);
    canvas.scale(1, aplat);
    canvas.drawCircle(Offset.zero, r, Paint()..blendMode = BlendMode.plus..shader = RadialGradient(colors: [Colors.white, coul.withValues(alpha: .55), coul.withValues(alpha: 0)], stops: const [0, .3, 1]).createShader(Rect.fromCircle(center: Offset.zero, radius: r)));
    canvas.restore();
  }

  void _galaxie(Canvas canvas, Offset c, double r, math.Random h) {
    canvas.save();
    canvas.translate(c.dx, c.dy);
    canvas.rotate(h.nextDouble() * math.pi);
    canvas.scale(1, .35 + .5 * h.nextDouble());
    _ellipseFloue(canvas, Offset.zero, r * 1.15, 1, 0, const Color(0xFF7F8FE8));
    final bras = 2 + h.nextInt(2), serre = 2.6 + 1.4 * h.nextDouble();
    for (var i = 0; i < 520; i++) {
      final t = math.sqrt(h.nextDouble()), a = (i % bras) * 2 * math.pi / bras + t * serre + (h.nextDouble() - .5) * .75;
      final d = r * (.08 + .92 * t);
      canvas.drawCircle(Offset(math.cos(a) * d, math.sin(a) * d), r * (.006 + .016 * h.nextDouble()),
          Paint()..color = [const Color(0xFFCFDBFF), const Color(0xFFFFFFFF), const Color(0xFFFF9FC4), const Color(0xFF9FB8FF)][h.nextInt(4)].withValues(alpha: .75 * (1.15 - t).clamp(0, 1)));
    }
    _ellipseFloue(canvas, Offset.zero, r * .42, 1, 0, const Color(0xFFFFD58A));
    canvas.restore();
  }

  void _satellite(Canvas canvas, Size size, Offset c, math.Random h) {
    final w = size.width;
    // la Terre en bas, le satellite au-dessus
    final terre = Offset(w * .5, size.height * 1.32), rt = size.height * .72;
    _lueur(canvas, terre, rt * 1.18, const Color(0xFF4FA8FF));
    canvas.drawCircle(terre, rt, Paint()..shader = const RadialGradient(colors: [Color(0xFF0D3B78), Color(0xFF1B62B8), Color(0xFF7CC4FF)], stops: [0, .85, 1]).createShader(Rect.fromCircle(center: terre, radius: rt)));
    canvas.save();
    canvas.translate(c.dx, c.dy);
    canvas.rotate(-.5 + h.nextDouble() * .5);
    final corps = Rect.fromCenter(center: Offset.zero, width: w * .17, height: w * .24);
    for (final s in [-1.0, 1.0]) {
      canvas.drawLine(Offset(s * w * .08, 0), Offset(s * w * .14, 0), Paint()..color = const Color(0xFFC9CED8)..strokeWidth = w * .02);
      final pan = Rect.fromLTRB(math.min(s * w * .13, s * w * .43), -w * .085, math.max(s * w * .13, s * w * .43), w * .085);
      canvas.drawRect(pan, Paint()..shader = const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFF5B8CFF), Color(0xFF16306E)]).createShader(pan));
      final trait = Paint()..color = const Color(0x99DCE6FF)..strokeWidth = math.max(.6, w * .005);
      for (var i = 0; i <= 5; i++) {
        final x = pan.left + pan.width * i / 5;
        canvas.drawLine(Offset(x, pan.top), Offset(x, pan.bottom), trait);
      }
      canvas.drawLine(pan.centerLeft, pan.centerRight, trait);
    }
    canvas.drawRRect(RRect.fromRectAndRadius(corps, Radius.circular(w * .02)), Paint()..shader = const LinearGradient(colors: [Color(0xFFFFE7A3), Color(0xFFC98E22)]).createShader(corps));
    canvas.drawArc(Rect.fromCenter(center: Offset(0, w * .15), width: w * .2, height: w * .13), 0, math.pi, true, Paint()..color = const Color(0xFFE9EDF5));
    canvas.restore();
  }

  @override
  bool shouldRepaint(PeintreCiel ancien) => ancien.graine != graine || ancien.genre != genre;
}
