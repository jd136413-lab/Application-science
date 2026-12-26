// La pochette de cartes : un sachet métallisé en relief (22/12/2026). Le dessin (nuit étoilée, N, les cinq catégories
// en orbite) et le relief sont peints une seule fois dans des images ; shaders/pochette.frag y fait glisser la lumière.
// Elle peut être dessinée entière, de dos, ou déchirée le long de la soudure du haut, la languette qui s'enroule.
// Fluidité (22/12, Maxime : « ça saccade ») : ni découpe ni flou pendant l'animation, deux dessins par image au plus.

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart' show cartesParPochette;
import 'ecrans_cartes.dart' show infoAlbum;

/// Hauteur d'une pochette pour une largeur de 1.
const double ratioPochette = 1.66;

/// Où passe la déchirure (part de la hauteur).
const double ligneDechirure = .092;

/// Langues dont les lettres manquent dans nos polices : sur le site, le navigateur va en chercher une de secours.
const _alphabetSecours = {'ru', 'uk', 'ar', 'hi', 'bn', 'ur', 'zh', 'ja', 'ko'};

/// À attendre avant de figer [textes] dans une image, sinon on y verrait des carrés (site seulement).
Future<void> attendrePoliceSecours([List<String> textes = const []]) async {
  if (!kIsWeb || !_alphabetSecours.contains(etat.langue)) return;
  for (final t in textes) {
    TextPainter(text: TextSpan(text: t, style: police(policeTitres, graisse: FontWeight.w800)), textDirection: TextDirection.ltr)
      ..layout()
      ..dispose();
  }
  await Future<void>.delayed(const Duration(milliseconds: 1500));
}

class PochetteBrillante {
  final ui.FragmentProgram _programme;
  final ui.Image devant, dos, relief;
  PochetteBrillante._(this._programme, this.devant, this.dos, this.relief);

  static Future<PochetteBrillante>? _pret;
  static String? _langue; // ses textes sont dessinés : on la refait si la langue change

  /// La pochette d'un lot acheté : couleur et icône de la catégorie, nombre de cartes. À libérer après usage.
  static Future<PochetteBrillante> duLot(String album, int cartes) => _preparer(album: album, cartes: cartes);

  void liberer() {
    for (final i in [devant, dos, relief]) {
      i.dispose();
    }
    _corps.dispose();
    _ruban.dispose();
  }

  /// Préparée une fois pour toute l'appli (environ 6 Mo d'images).
  static Future<PochetteBrillante> charger() {
    if (_langue != etat.langue) _pret = null;
    _langue = etat.langue;
    return _pret ??= _preparer().catchError((Object e) {
      _pret = null;
      debugPrint('Pochette indisponible : $e');
      throw e;
    });
  }

  static const _l = 560.0, _h = _l * ratioPochette;

  static Future<PochetteBrillante> _preparer({String? album, int cartes = cartesParPochette}) async {
    final p = await ui.FragmentProgram.fromAsset('shaders/pochette.frag');
    // le dessin est figé dans une image : attendre la vraie police (deux secondes au plus, sans réseau tant pis)
    for (final g in const [FontWeight.w700, FontWeight.w800]) {
      police(policeTitres, graisse: g);
    }
    await GoogleFonts.pendingFonts().timeout(const Duration(seconds: 2), onTimeout: () => const []).catchError((Object _) => const <void>[]);
    await attendrePoliceSecours([tr('Cartes à collectionner'), tr('5 CARTES'), tr('NOUVEAU')]);
    Future<ui.Image> image(void Function(Canvas) peindre, double l) async {
      final e = ui.PictureRecorder();
      peindre(Canvas(e)..scale(l / _l));
      final dessin = e.endRecording();
      final i = await dessin.toImage(l.round(), (l * ratioPochette).round());
      dessin.dispose();
      return i;
    }

    final devant = await image((c) => _dessiner(c, true, album, cartes), _l), dos = await image((c) => _dessiner(c, false, album, cartes), _l / 2);
    final s = p.fragmentShader();
    _regler(s, const Size(_l, _h), Offset.zero, 0, 0, 1, devant, devant);
    final relief = await image((c) => c.drawRect(const Rect.fromLTWH(0, 0, _l, _h), Paint()..shader = s), _l);
    s.dispose();
    return PochetteBrillante._(p, devant, dos, relief);
  }

  static void _regler(ui.FragmentShader s, Size t, Offset i, double temps, double passe, double lum, ui.Image dessin, ui.Image relief, [double de = 0, double a = 0]) {
    var k = 0;
    for (final v in [t.width, t.height, i.dx, i.dy, temps, passe, lum, de, a]) {
      s.setFloat(k++, v);
    }
    s
      ..setImageSampler(0, dessin)
      ..setImageSampler(1, relief);
  }

  late final ui.FragmentShader _corps = _programme.fragmentShader(), _ruban = _programme.fragmentShader();

  /// La pochette entière, coin haut gauche à l'origine. [dos] : vue de derrière.
  void entiere(Canvas c, Size t, {Offset incl = Offset.zero, double temps = 0, bool dos = false}) {
    _regler(_corps, t, incl, temps, 1, 1, dos ? this.dos : devant, relief);
    c.drawRect(Offset.zero & t, Paint()..shader = _corps);
  }

  /// La pochette en train d'être déchirée. [part] : 0..1, [sens] : 1 de gauche à droite, -1 de droite à gauche.
  /// [envol] : 0..1, la languette détachée s'envole. Aucune découpe : tout est calculé par la puce graphique.
  void dechiree(Canvas c, Size t, {required double part, required int sens, double envol = 0, Offset incl = Offset.zero, double temps = 0}) {
    final L = t.width, y = t.height * ligneDechirure;
    _regler(_corps, t, incl, temps, 2, 1, devant, relief, sens > 0 ? -1 : 1 - part, sens > 0 ? part : 2);
    c.drawRect(Offset.zero & t, Paint()..shader = _corps);
    if (part <= 0 || envol >= 1) return;
    // la languette arrachée : des tranches fines qui tournent chacune un peu plus, comme un ruban qui s'enroule
    const n = 18;
    final x = sens > 0 ? L * part : L * (1 - part), long = L * part, l = long / n;
    final courbe = (.042 + .060 * part) * (1 + 1.2 * envol) * sens;
    _regler(_ruban, t, incl + Offset(.25 * sens, -.35 - envol), temps, 3, 1.05, devant, relief);
    final pinceau = Paint()..shader = _ruban;
    c.save();
    if (envol > 0) {
      c.translate(sens * L * .55 * envol, -L * 1.25 * envol);
      c.translate(L / 2, y);
      c.rotate(sens * 2.6 * envol);
      c.scale(1 - .35 * envol);
      c.translate(-L / 2, -y);
    }
    for (var j = 0; j < n; j++) {
      final charniere = x - sens * l * j;
      c.translate(charniere, y);
      c.rotate(courbe * (.35 + 1.3 * j / n));
      c.translate(-charniere, -y);
      final b = charniere - sens * (l + .8);
      c.drawRect(Rect.fromLTRB(math.min(charniere, b), 0, math.max(charniere, b), y + t.height * .008), pinceau);
    }
    c.restore();
  }

  /// L'intérieur du sachet, derrière les cartes : seulement là où il est ouvert.
  static void interieur(Canvas c, Size t, {required double part, required int sens}) {
    final L = t.width, de = sens > 0 ? L * .02 : L * (1 - part), a = sens > 0 ? L * part : L * .98, y = t.height * ligneDechirure;
    if (a <= de) return;
    c.drawRect(Rect.fromLTRB(de, y - L * .018, a, y + L * .12),
        Paint()..shader = ui.Gradient.linear(Offset(0, y - L * .02), Offset(0, y + L * .10), const [Color(0xFFB9BEDA), Color(0xFF4A4E78), Color(0xFF14152C)], const [0, .35, 1]));
  }

  // ---------------------------------------------------------------- le dessin

  static void _dessiner(Canvas c, bool face, String? album, int nombre) {
    // [album] : la nuit prend la couleur de la catégorie
    final teinte = album == null ? null : HSLColor.fromColor(infoAlbum(album).$2);
    Color t(Color k, [double part = .82]) {
      if (teinte == null) return k;
      final h = HSLColor.fromColor(k);
      return Color.lerp(k, teinte.withLightness(h.lightness * .74).withSaturation(math.min(1, math.max(teinte.saturation, .55))).toColor(), part)!;
    }

    const L = _l, H = _h;
    final tout = Offset.zero & const Size(L, H), h = math.Random(12);
    c.clipRect(tout);
    c.drawRect(tout, Paint()..shader = ui.Gradient.linear(Offset.zero, const Offset(L * .5, H), [t(const Color(0xFF1B2FB8)), t(const Color(0xFF4A1FA8)), t(const Color(0xFF8A1E9A)), t(const Color(0xFF240B52), .6)], const [0, .38, .70, 1]));
    void nuage(double x, double y, double r, Color k, double a) =>
        c.drawCircle(Offset(L * x, H * y), L * r, Paint()..shader = ui.Gradient.radial(Offset(L * x, H * y), L * r, [k.withValues(alpha: a), k.withValues(alpha: a * .35), k.withValues(alpha: 0)], const [0, .5, 1]));
    nuage(.12, .20, .60, t(const Color(0xFF00B7FF), .7), .55);
    nuage(.95, .33, .55, t(const Color(0xFFFF3FA4), .7), .50);
    nuage(.08, .72, .55, t(const Color(0xFFFF7A3C), .7), .38);
    nuage(.85, .84, .60, t(const Color(0xFF2AD4FF), .7), .34);
    nuage(.50, .47, .52, const Color(0xFFFFE9C4), face ? .55 : .20);
    final pt = Paint();
    for (var k = 0; k < 420; k++) {
      final o = Offset(h.nextDouble() * L, h.nextDouble() * H), r = .5 + 1.5 * math.pow(h.nextDouble(), 3);
      c.drawCircle(o, r, pt..color = Colors.white.withValues(alpha: .25 + .7 * h.nextDouble()));
    }
    for (var k = 0; k < 15; k++) {
      _etoile(c, Offset(L * (.05 + .90 * h.nextDouble()), H * (.10 + .80 * h.nextDouble())), 5 + 9 * h.nextDouble(), Colors.white.withValues(alpha: .85));
    }
    void texte(String t, double y, double taille, FontWeight g, {double espace = 0, List<Color> couleurs = const [Colors.white, Colors.white], Color halo = const Color(0x99000022)}) {
      // écritures aux lettres liées (arabe, hindi…) : surtout pas d'espace entre elles
      if (RegExp(r'[\u0590-\u09FF]').hasMatch(t)) espace = 0;
      final sens = const {'ar', 'ur'}.contains(etat.langue) ? TextDirection.rtl : TextDirection.ltr;
      TextPainter p(TextStyle s) => TextPainter(text: TextSpan(text: t, style: s), textDirection: sens)..layout();
      TextStyle taillee(double k) => police(policeTitres, taille: taille * k, graisse: g, hauteur: 1).copyWith(letterSpacing: espaceLettres(espace * k));
      final style = taillee(math.min(1, L * .80 / p(taillee(1)).width));
      final ombre = p(style.copyWith(foreground: Paint()
        ..color = halo
        ..maskFilter = MaskFilter.blur(BlurStyle.normal, taille * .12)));
      final x = (L - ombre.width + espace) / 2;
      ombre.paint(c, Offset(x, y + taille * .04));
      p(style.copyWith(foreground: Paint()..shader = ui.Gradient.linear(Offset(0, y), Offset(0, y + taille), couleurs))).paint(c, Offset(x, y));
    }

    const or = [Color(0xFFFFF6D0), Color(0xFFFFC531)];
    // soudures
    for (final y in const [0.0, H * .948]) {
      c.drawRect(Rect.fromLTWH(0, y, L, H * .052), Paint()..shader = ui.Gradient.linear(Offset(0, y), Offset(L, y), const [Color(0xFFD9DEF5), Color(0xFF9AA2CC), Color(0xFFEFF2FF), Color(0xFF9AA2CC)], const [0, .3, .6, 1]));
    }
    if (!face) {
      // dos : une constellation et le rappel de ce qu'il y a dedans
      texte('NovaSTEM', H * .16, L * .13, FontWeight.w800);
      final pts = [for (var k = 0; k < 9; k++) Offset(L * (.12 + .095 * k), H * (.38 + .10 * math.sin(k * 1.9)))];
      for (var k = 1; k < pts.length; k++) {
        c.drawLine(pts[k - 1], pts[k], Paint()..color = Colors.white54..strokeWidth = 2);
      }
      for (final o in pts) {
        _etoile(c, o, 14, const Color(0xFFFFE08A));
      }
      texte(nombreEcrit(1000000, etat.langue), H * .56, L * .15, FontWeight.w800, couleurs: or);
      texte(tr('de cartes à découvrir'), H * .66, L * .066, FontWeight.w700);
      return;
    }
    // orbites : la moitié arrière, la lettre, la moitié avant, puis les catégories dessus
    const centre = Offset(L * .5, H * .485);
    const orbites = [(-.42, .44, .17), (.42, .44, .17), (1.5708, .40, .16)];
    void moitie(bool avant) {
      for (final (angle, a, b) in orbites) {
        c.save();
        c.translate(centre.dx, centre.dy);
        c.rotate(angle);
        final r = Rect.fromCenter(center: Offset.zero, width: L * a * 2, height: L * b * 2);
        for (final (e, k, f) in [(9.0, const Color(0x6600D5FF), 7.0), (3.4, const Color(0xFFFFE9A8), 0.0)]) {
          c.drawArc(r, avant ? 0 : math.pi, math.pi, false, Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = e
            ..color = k
            ..maskFilter = f > 0 ? MaskFilter.blur(BlurStyle.normal, f) : null);
        }
        c.restore();
      }
    }

    c.drawCircle(centre, L * .36, Paint()..shader = ui.Gradient.radial(centre, L * .36, [const Color(0xFFFFFBEA), const Color(0xCCFFC65A), const Color(0x55FF5A9A), const Color(0x00FF5A9A)], const [0, .22, .55, 1]));
    for (var k = 0; k < 28; k++) {
      final a = k * 2 * math.pi / 28, r = L * (k.isEven ? .56 : .42), e = k.isEven ? .030 : .016;
      c.drawPath(
          Path()
            ..moveTo(centre.dx, centre.dy)
            ..lineTo(centre.dx + math.cos(a - e) * r, centre.dy + math.sin(a - e) * r)
            ..lineTo(centre.dx + math.cos(a + e) * r, centre.dy + math.sin(a + e) * r)
            ..close(),
          Paint()..shader = ui.Gradient.radial(centre, r, [const Color(0xB3FFF3C8), const Color(0x00FFD27A)]));
    }
    moitie(false);
    texte('N', centre.dy - L * .235, L * .47, FontWeight.w800, couleurs: const [Colors.white, Color(0xFFFFD873)], halo: const Color(0xCC2A0A66));
    moitie(true);
    const albums = ['decouvertes', 'savants', 'vivant', 'ciel', 'matiere'];
    const places = [(0, 2.75), (1, -.10), (0, -.35), (1, 3.55), (2, -.02)];
    for (final (k, (o, t)) in places.indexed) {
      final (angle, a, b) = orbites[o];
      final u = Offset(math.cos(t) * L * a, math.sin(t) * L * b);
      final q = centre + Offset(u.dx * math.cos(angle) - u.dy * math.sin(angle), u.dx * math.sin(angle) + u.dy * math.cos(angle));
      final (icone, couleur, _) = infoAlbum(album ?? albums[k]);
      const r = L * .072;
      c.drawCircle(q, r * 1.7, Paint()..shader = ui.Gradient.radial(q, r * 1.7, [couleur.withValues(alpha: .9), couleur.withValues(alpha: 0)]));
      c.drawCircle(q, r, Paint()..shader = ui.Gradient.radial(q - const Offset(r * .35, r * .4), r * 1.5, [Color.lerp(couleur, Colors.white, .65)!, couleur, Color.lerp(couleur, Colors.black, .45)!], const [0, .5, 1]));
      c.drawCircle(q, r, Paint()..style = PaintingStyle.stroke..strokeWidth = 2.6..color = Colors.white);
      final p = TextPainter(
          text: TextSpan(text: String.fromCharCode(icone.codePoint), style: TextStyle(fontFamily: icone.fontFamily, package: icone.fontPackage, fontSize: r * 1.2, height: 1, color: Colors.white)),
          textDirection: TextDirection.ltr)
        ..layout();
      p.paint(c, q - Offset(p.width / 2, p.height / 2));
    }
    texte('NovaSTEM', H * .125, L * .165, FontWeight.w800, couleurs: const [Colors.white, Color(0xFFBFE6FF)]);
    texte(tr('Cartes à collectionner').enMajuscules, H * .222, L * .046, FontWeight.w700, espace: 3);
    texte(nombre == cartesParPochette ? tr('5 CARTES') : trv('{n} cartes', {'n': '$nombre'}).enMajuscules, H * .815, L * .098, FontWeight.w800, espace: 4, couleurs: or);
  }

  static void _etoile(Canvas c, Offset o, double r, Color k) {
    final p = Path();
    for (var i = 0; i < 8; i++) {
      final a = i * math.pi / 4, d = i.isEven ? r : r * .20;
      final q = o + Offset(math.sin(a) * d, -math.cos(a) * d);
      i == 0 ? p.moveTo(q.dx, q.dy) : p.lineTo(q.dx, q.dy);
    }
    c.drawPath(p..close(), Paint()..color = k);
  }
}
