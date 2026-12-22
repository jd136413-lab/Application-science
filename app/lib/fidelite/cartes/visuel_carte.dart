// La carte « Affiche » (22/12/2026, planche 10 choisie par Maxime : « sur l'appli les images sont zoomées, on ne les voit
// pas bien »). La photo garde toute sa largeur en haut et se fond dans sa propre couleur ; dessous, la rareté, le nom et
// deux infos. Le cadre s'enrichit avec la rareté et la lumière bouge (reflets.dart).

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../memoire.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../elements.dart';
import 'collection.dart';
import 'dessins.dart';
import 'ecrans_cartes.dart' show couleurRarete, iconeGroupe, infoAlbum, irise, nomRarete, texteLien;
import 'infos_cartes.dart';
import 'reflets.dart';

String get _langue => etat.langue;

/// Hauteur d'une carte pour une largeur donnée (les grilles s'en servent).
double hauteurCarte(double largeur) => largeur * 1.36;

/// Épaisseur du cadre et arrondi d'une carte (les reflets doivent tomber juste dessus).
double cadreCarte(double largeur, int rarete) => largeur * (rarete >= 6 ? .040 : rarete >= rareteReflets ? .034 : .026);
double rayonCarte(double largeur) => largeur * .10;

/// Sur le site, certaines photos peuvent être montrées par le navigateur mais pas lues : impossible d'en faire une image fixe.
bool photoIllisible(CarteCollection c) => kIsWeb && ((c.image ?? '').contains('api.gbif.org') || (c.image ?? '').contains('Special:FilePath'));

/// Une carte : [largeur] sans la marge de 5 autour. [inclinaison] et [temps] : donnés par CarteVivante (la grande carte) ;
/// sinon les reflets suivent la lumière commune.
class VisuelCarte extends StatefulWidget {
  final CarteCollection carte;
  final double largeur;
  final String? badge;
  final Color? couleurBadge;
  final int? exemplaires;
  final bool vignette; // petite image (grandes grilles)
  final bool marge;
  final bool reflets; // faux : carte pas encore gagnée, sans lumière
  final ValueListenable<Offset>? inclinaison;
  final ValueListenable<double>? temps;
  final VoidCallback? onPret; // la photo est là (ou il n'y en aura pas)
  const VisuelCarte(
      {super.key,
      required this.carte,
      required this.largeur,
      this.badge,
      this.couleurBadge,
      this.exemplaires,
      this.vignette = false,
      this.marge = true,
      this.reflets = true,
      this.inclinaison,
      this.temps,
      this.onPret});

  @override
  State<VisuelCarte> createState() => _VisuelCarteState();
}

class _VisuelCarteState extends State<VisuelCarte> {
  bool _parBalise = false;

  @override
  Widget build(BuildContext context) {
    final VisuelCarte(:carte, :largeur, :badge, :couleurBadge, :exemplaires, :vignette, :marge, :reflets, :inclinaison, :temps) = widget;
    final r = carte.rarete;
    final cr = couleurRarete(r);
    final L = largeur, h = hauteurCarte(largeur);
    final cadre = cadreCarte(L, r), rayon = rayonCarte(L);
    final grande = L >= 150;
    final corps = Container(
      width: L,
      height: h,
      decoration: BoxDecoration(
        gradient: r >= rareteMega
            ? const SweepGradient(colors: [...irise, Color(0xFF00B8D9)])
            : r >= rareteReflets
                // métal : la lumière dessinée par les reflets passe dessus
                ? LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [
                    Color.lerp(cr, Colors.white, .30)!,
                    cr,
                    Color.lerp(cr, Colors.black, .28)!,
                    Color.lerp(cr, Colors.white, .12)!,
                  ])
                : LinearGradient(colors: [cr, cr]),
        borderRadius: BorderRadius.circular(rayon),
      ),
      padding: EdgeInsets.all(cadre),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(rayon - cadre),
        child: _Affiche(onPret: widget.onPret, carte: carte, largeur: L - 2 * cadre, hauteur: h - 2 * cadre, vignette: vignette, grande: grande, echelle: L, parBalise: () => setState(() => _parBalise = true)),
      ),
    );
    final avecReflets = reflets && r >= rareteReflets
        ? Reflets(film: inclinaison != null && !_parBalise, rarete: r, cadre: cadre, rayon: rayon, inclinaison: inclinaison, temps: temps, enfant: RepaintBoundary(child: corps))
        : corps;
    if (!marge) return SizedBox(width: L, height: h, child: avecReflets);
    return SizedBox(
      width: L + 10,
      height: h + 10,
      child: Stack(clipBehavior: Clip.none, children: [
        Positioned(
          left: 5,
          top: 5,
          child: DecoratedBox(
            decoration: BoxDecoration(borderRadius: BorderRadius.circular(rayon), boxShadow: [
              if (r >= 3) BoxShadow(color: cr.withValues(alpha: math.min(.7, .2 + .05 * r)), blurRadius: 3.0 + 1.6 * math.min(r, 9)),
              if (r >= rareteMega) BoxShadow(color: const Color(0xFFFF5A8A).withValues(alpha: .4), blurRadius: 16),
            ]),
            child: RepaintBoundary(child: avecReflets),
          ),
        ),
        if ((exemplaires ?? 0) > 1)
          Positioned(
            left: 5 + cadre + 3,
            top: 5 + cadre + 3,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 1),
              decoration: BoxDecoration(color: Colors.black.withValues(alpha: .6), borderRadius: BorderRadius.circular(6)),
              child: Text('×$exemplaires', style: police(policeTexte, taille: 10, graisse: FontWeight.w800, couleur: Colors.white)),
            ),
          ),
        if (badge != null)
          Positioned(
            right: 0,
            top: 0,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
              decoration: BoxDecoration(color: couleurBadge ?? const Color(0xFFFF5A8A), borderRadius: BorderRadius.circular(99)),
              child: Text(badge, style: police(policeTexte, taille: 9, graisse: FontWeight.w800, couleur: Colors.white)),
            ),
          ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ la grande carte de la fiche

/// La grande carte : en relief, avec sa lumière ; on la touche pour voir la photo entière en plein écran.
class GrandeCarte extends StatelessWidget {
  final CarteCollection carte;
  final double largeur;
  const GrandeCarte({super.key, required this.carte, required this.largeur});

  @override
  Widget build(BuildContext context) => CarteVivante(
        key: ValueKey('${carte.id}-${largeur.round()}-$_langue'),
        largeur: largeur,
        hauteur: hauteurCarte(largeur),
        rayon: largeur * .10,
        ombre: couleurRarete(carte.rarete),
        rarete: carte.rarete,
        onTap: carte.image == null
            ? null
            : () => Navigator.of(context).push(PageRouteBuilder<void>(
                  opaque: false,
                  transitionsBuilder: (_, a, __, e) => FadeTransition(opacity: a, child: e),
                  pageBuilder: (_, __, ___) => EcranPhoto(carte: carte),
                )),
        carte: (i, t) => VisuelCarte(carte: carte, largeur: largeur, marge: false, inclinaison: i, temps: t),
      );
}

/// La photo entière, en plein écran : on pince pour zoomer, on touche pour fermer.
class EcranPhoto extends StatelessWidget {
  final CarteCollection carte;
  const EcranPhoto({super.key, required this.carte});

  @override
  Widget build(BuildContext context) {
    final adresse = carte.image!, secours = carte.imageSecours;
    Widget balise(String a) => Image.network(a, fit: BoxFit.contain, webHtmlElementStrategy: WebHtmlElementStrategy.prefer);
    final schema = RegExp(r'\.(svg|gif)').hasMatch(adresse.toLowerCase());
    final lien = carte.lienImage(_langue);
    return Scaffold(
      backgroundColor: Colors.black.withValues(alpha: .94),
      body: GestureDetector(
        onTap: () => Navigator.of(context).pop(),
        child: SafeArea(
          child: Stack(fit: StackFit.expand, children: [
            InteractiveViewer(
              maxScale: 6,
              child: Center(
                child: ColoredBox(
                  color: schema ? const Color(0xFFF4F6FB) : Colors.transparent,
                  child: kIsWeb && adresse.contains('api.gbif.org')
                      ? balise(adresse)
                      : CachedNetworkImage(
                          imageUrl: adresse,
                          cacheManager: cacheImages,
                          httpHeaders: kIsWeb ? null : enteteImages,
                          fit: BoxFit.contain,
                          placeholder: (c, u) => const SizedBox(width: 60, height: 60, child: Padding(padding: EdgeInsets.all(14), child: CircularProgressIndicator(color: Colors.white))),
                          errorWidget: (c, u, e) => secours == null
                              ? const Icon(Icons.broken_image_outlined, color: Colors.white54, size: 48)
                              : (kIsWeb ? balise(secours) : CachedNetworkImage(imageUrl: secours, cacheManager: cacheImages, httpHeaders: enteteImages)),
                        ),
                ),
              ),
            ),
            Positioned(
              top: 4,
              right: 8,
              child: IconButton(
                  tooltip: tr('Fermer'), icon: const Icon(Icons.close_rounded, color: Colors.white, size: 28), onPressed: () => Navigator.of(context).pop()),
            ),
            Positioned(
              left: 16,
              right: 16,
              bottom: 12,
              child: IgnorePointer(
                child: Text(
                    [
                      carte.nom(_langue),
                      if (lien != null) texteLien(lien),
                      if (carte.credit != null) trv('Photo : {c}', {'c': carte.credit!}),
                    ].join('\n'),
                    textAlign: TextAlign.center,
                    style: police(policeTexte, taille: 12.5, graisse: FontWeight.w600, couleur: Colors.white70, hauteur: 1.35)),
              ),
            ),
          ]),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ l'affiche : photo, fondu, textes

/// Ce qu'on a appris d'une photo en l'ouvrant : ses proportions et la couleur de son bas, assombrie (le fond de la carte).
class _Photo {
  final ui.Image image;
  final Color teinte;
  _Photo(this.image, this.teinte);
}

final Map<String, Color> _teintes = {};

/// La couleur moyenne du bas de la photo, ravivée et assombrie pour que le texte blanc se lise bien.
Future<Color?> _teinteDe(ui.Image image) async {
  final enregistreur = ui.PictureRecorder();
  final src = Rect.fromLTWH(0, image.height * .55, image.width.toDouble(), image.height * .45);
  Canvas(enregistreur).drawImageRect(image, src, const Rect.fromLTWH(0, 0, 12, 6), Paint()..filterQuality = FilterQuality.medium);
  final dessin = enregistreur.endRecording();
  final petite = await dessin.toImage(12, 6);
  dessin.dispose();
  final octets = await petite.toByteData();
  petite.dispose();
  if (octets == null) return null;
  var r = 0.0, g = 0.0, b = 0.0;
  const n = 72;
  for (var i = 0; i < n; i++) {
    r += octets.getUint8(i * 4);
    g += octets.getUint8(i * 4 + 1);
    b += octets.getUint8(i * 4 + 2);
  }
  final hsl = HSLColor.fromColor(Color.fromARGB(255, (r / n).round(), (g / n).round(), (b / n).round()));
  // une photo grise reste grise ; une photo colorée l'est un peu plus
  final sat = hsl.saturation < .06 ? hsl.saturation : math.min(.62, hsl.saturation * 1.35 + .06);
  return hsl.withSaturation(sat).withLightness(hsl.lightness.clamp(.09, .20)).toColor();
}

class _Affiche extends StatefulWidget {
  final CarteCollection carte;
  final double largeur, hauteur, echelle;
  final bool vignette, grande;
  final VoidCallback parBalise;
  final VoidCallback? onPret;
  const _Affiche(
      {this.onPret, required this.parBalise, required this.carte, required this.largeur, required this.hauteur, required this.vignette, required this.grande, required this.echelle});

  @override
  State<_Affiche> createState() => _AfficheState();
}

class _AfficheState extends State<_Affiche> {
  ImageStream? _flux;
  ImageStreamListener? _oreille;
  _Photo? _photo;
  bool _parBalise = false; // site : images qu'un navigateur laisse montrer, mais pas lire
  String? _adresse;

  String? get _voulue => widget.vignette ? widget.carte.vignette : widget.carte.image;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_adresse == null) _charger(_voulue);
  }

  @override
  void didUpdateWidget(_Affiche o) {
    super.didUpdateWidget(o);
    if (_voulue != (o.vignette ? o.carte.vignette : o.carte.image)) {
      _photo?.image.dispose();
      _photo = null;
      _parBalise = false;
      _charger(_voulue);
    }
  }

  void _arreter() {
    if (_oreille != null) _flux?.removeListener(_oreille!);
    _flux = null;
    _oreille = null;
  }

  void _signaler() {
    if (widget.onPret != null) WidgetsBinding.instance.addPostFrameCallback((_) => widget.onPret?.call());
  }

  void _charger(String? adresse, {bool secours = false}) {
    _arreter();
    _adresse = adresse;
    if (adresse == null) return _signaler();
    if (kIsWeb && (adresse.contains('api.gbif.org') || adresse.contains('Special:FilePath'))) {
      _parBalise = true;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted) return;
        setState(() {});
        widget.parBalise();
        widget.onPret?.call();
      });
      return;
    }
    final image = CachedNetworkImageProvider(adresse, cacheManager: cacheImages, headers: kIsWeb ? null : enteteImages);
    _flux = image.resolve(createLocalImageConfiguration(context));
    _oreille = ImageStreamListener((info, _) async {
      final copie = info.image.clone();
      info.dispose();
      var teinte = _teintes[adresse];
      if (teinte == null) {
        try {
          teinte = await _teinteDe(copie);
        } catch (_) {
          // couleur illisible : on garde celle de la catégorie
        }
        if (teinte != null) _teintes[adresse] = teinte;
      }
      if (!mounted || _adresse != adresse) return copie.dispose();
      _photo?.image.dispose();
      setState(() => _photo = _Photo(copie, teinte ?? _teinteAlbum));
      _signaler();
    }, onError: (Object e, StackTrace? s) {
      final autre = widget.carte.imageSecours;
      if (mounted && !secours && autre != null) {
        _charger(autre, secours: true);
      } else {
        _signaler();
      }
    });
    _flux!.addListener(_oreille!);
  }

  @override
  void dispose() {
    _arreter();
    _photo?.image.dispose();
    super.dispose();
  }

  Color get _teinteAlbum {
    if (widget.carte.album == 'ciel') return const Color(0xFF0B0E26);
    final el = _element;
    final c = HSLColor.fromColor(el?.couleur ?? infoAlbum(widget.carte.album).$2);
    return c.withLightness(.17).withSaturation(math.min(c.saturation, .6)).toColor();
  }

  ElementChimique? get _element {
    final z = widget.carte.z;
    return z != null && z >= 1 && z <= 118 ? elements[z - 1] : null;
  }

  /// Sans photo : la case de l'élément, le dessin de l'appli (molécule, astre…) ou l'icône de la catégorie.
  Widget _dessin(double L) {
    final c = widget.carte, el = _element;
    final (icone, coul, _) = infoAlbum(c.album);
    BoxDecoration degrade(Color k) => BoxDecoration(
        gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color.lerp(k, Colors.white, .18)!, Color.lerp(k, Colors.black, .38)!]));
    if (el != null) {
      return Container(
        decoration: degrade(el.couleur),
        child: Stack(children: [
          Positioned(left: L * .07, top: L * .05, child: Text('${el.z}', style: police(policeTexte, taille: L * .11, graisse: FontWeight.w800, couleur: Colors.white))),
          Align(
            alignment: const Alignment(0, -.2),
            child: Text(el.symbole, style: police(policeTitres, taille: L * .46, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)),
          ),
        ]),
      );
    }
    return dessinCarte(c, L, coul) ??
        Container(
          decoration: degrade(coul),
          child: Align(
              alignment: const Alignment(0, -.15),
              child: Icon(c.album == 'vivant' ? iconeGroupe(c.groupe) : icone, size: L * .36, color: Colors.white.withValues(alpha: .9))),
        );
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.carte, L = widget.largeur, H = widget.hauteur, e = widget.echelle;
    final photo = _photo;
    final adresse = (_adresse ?? '').toLowerCase().split('?').first;
    final schema = photo != null && (adresse.contains('.svg') || adresse.contains('.gif'));
    final teinte = photo?.teinte ?? _teinteAlbum;
    // Hauteur de la photo : la sienne, entre 0,62 et 1 fois la largeur. Une photo plus haute que large (portrait) est
    // montrée entière au-dessus du nom, posée sur elle-même agrandie et floue.
    final double hp;
    final Widget visuel;
    if (photo != null) {
      final ratio = photo.image.height / photo.image.width;
      hp = schema ? L * .80 : (L * ratio).clamp(L * .62, widget.grande ? L * .94 : L * 1.02);
      visuel = schema
          ? ColoredBox(
              color: const Color(0xFFF4F6FB),
              child: Padding(padding: EdgeInsets.all(L * .07), child: RawImage(image: photo.image, fit: BoxFit.contain, filterQuality: FilterQuality.medium)))
          : ratio > 1.12
              ? Stack(fit: StackFit.expand, children: [
                  ClipRect(
                    child: ImageFiltered(
                        imageFilter: ui.ImageFilter.blur(sigmaX: L * .06, sigmaY: L * .06, tileMode: TileMode.mirror),
                        child: RawImage(image: photo.image, fit: BoxFit.cover, alignment: const Alignment(0, -.4))),
                  ),
                  ColoredBox(color: teinte.withValues(alpha: .30)),
                  // bords fondus : pas de rectangle posé sur le flou
                  ShaderMask(
                    blendMode: BlendMode.dstIn,
                    shaderCallback: (z) {
                      final part = math.min(1.0, photo.image.width / photo.image.height * z.height / z.width);
                      final g = (1 - part) / 2;
                      return LinearGradient(
                          colors: const [Colors.transparent, Colors.black, Colors.black, Colors.transparent],
                          stops: [g, math.min(.5, g + .07), math.max(.5, 1 - g - .07), 1 - g]).createShader(z);
                    },
                    child: RawImage(image: photo.image, fit: BoxFit.contain, filterQuality: FilterQuality.medium),
                  ),
                ])
              : RawImage(image: photo.image, fit: BoxFit.cover, alignment: const Alignment(0, -.4), filterQuality: FilterQuality.medium);
    } else if (_parBalise) {
      hp = L * .75;
      visuel = Image.network(_adresse!,
          fit: BoxFit.cover, webHtmlElementStrategy: WebHtmlElementStrategy.prefer, errorBuilder: (x, y, z) => _dessin(L));
    } else {
      hp = c.album == 'ciel' ? H : L * 1.02;
      visuel = _dessin(L);
    }
    final lien = c.lienImage(_langue);
    final (sous, infos) = resumeCarte(c);
    final cr = couleurRarete(c.rarete);
    // Une carte de pochette est figée dès que sa photo arrive : pas de fondu, sinon on fige l'instant où la photo est encore
    // invisible (Maxime, 22/12 : « l'image apparaît que quand on va dans le détail »).
    final fondu = widget.onPret != null ? Duration.zero : const Duration(milliseconds: 260);
    return AnimatedContainer(
      duration: fondu,
      color: teinte,
      child: Stack(fit: StackFit.expand, children: [
        Positioned(
          left: 0,
          right: 0,
          top: 0,
          height: hp,
          child: AnimatedSwitcher(
            duration: fondu,
            layoutBuilder: (actuel, anciens) => Stack(fit: StackFit.expand, children: [...anciens, if (actuel != null) actuel]),
            child: KeyedSubtree(key: ValueKey(photo != null || _parBalise), child: visuel),
          ),
        ),
        // la photo se fond dans sa couleur
        Positioned(
          left: 0,
          right: 0,
          top: math.min(hp * (schema ? .80 : .70), H * .60),
          bottom: 0,
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, stops: [
                0,
                _part(hp, H, schema) * .55,
                _part(hp, H, schema),
              ], colors: [
                teinte.withValues(alpha: 0),
                teinte.withValues(alpha: .62),
                teinte,
              ]),
            ),
          ),
        ),
        // image liée : on écrit toujours ce que c'est (jamais présentée comme la carte elle-même)
        if (lien != null && e >= 84 && (photo != null || _parBalise))
          Positioned(
            left: 0,
            right: 0,
            top: 0,
            child: Container(
              color: Colors.black.withValues(alpha: .5),
              padding: EdgeInsets.symmetric(horizontal: 5, vertical: e * .018),
              child: Text(texteLien(lien),
                  maxLines: widget.grande ? 1 : 2,
                  overflow: TextOverflow.ellipsis,
                  textAlign: TextAlign.center,
                  style: police(policeTexte, taille: math.max(7.5, e * .05), graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.15)),
            ),
          ),
        Positioned(
          left: e * .065,
          right: e * .065,
          bottom: e * (widget.grande ? .06 : .05),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
            if (widget.grande) ...[
              Text(nomRarete(c.rarete).toUpperCase(),
                  style: police(policeTexte, taille: e * .046, graisse: FontWeight.w800, couleur: Color.lerp(cr, Colors.white, .42)).copyWith(letterSpacing: .8)),
              SizedBox(height: e * .012),
            ],
            Text(c.nom(_langue),
                maxLines: widget.grande ? 3 : 2,
                overflow: TextOverflow.ellipsis,
                style: police(policeTitres,
                    taille: _tailleNom(c.nom(_langue), e),
                    graisse: FontWeight.w800,
                    couleur: Colors.white,
                    hauteur: 1.06)
                    .copyWith(shadows: const [Shadow(color: Color(0x80000000), blurRadius: 5)])),
            if (widget.grande) ...[
              if (sous != null) ...[
                SizedBox(height: e * .018),
                Text(sous,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: e * .056, graisse: FontWeight.w600, couleur: Colors.white.withValues(alpha: .78))),
              ],
              if (infos.isNotEmpty) ...[
                SizedBox(height: e * .036),
                Row(children: [
                  for (final (k, t) in infos.indexed) ...[
                    if (k > 0) SizedBox(width: e * .025),
                    Flexible(
                      child: Container(
                        padding: EdgeInsets.symmetric(horizontal: e * .038, vertical: e * .017),
                        decoration: BoxDecoration(color: Colors.white.withValues(alpha: .17), borderRadius: BorderRadius.circular(99)),
                        child: Text.rich(formuleSansSignes(t, e * .036),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: police(policeTexte, taille: e * .05, graisse: FontWeight.w800, couleur: Colors.white)),
                      ),
                    ),
                  ],
                ]),
              ],
            ],
          ]),
        ),
      ]),
    );
  }

  /// Taille du nom : un mot très long (« Méthylphénidate ») rétrécit un peu au lieu d'être coupé en deux.
  double _tailleNom(String nom, double e) {
    final base = widget.grande ? e * (nom.length > 26 ? .082 : .10) : math.max(9.0, e * .097);
    final mot = nom.split(RegExp(r'[\s\-]')).fold<int>(0, (m, x) => math.max(m, x.length));
    final place = e * .87 / math.max(1, mot) / .62; // une lettre large ≈ 0,62 fois la taille
    return place >= base ? base : math.max(base * .68, place);
  }

  /// Où le fondu devient plein, dans la zone qui commence à la même hauteur que lui.
  static double _part(double hp, double H, bool schema) {
    final haut = math.min(hp * (schema ? .80 : .70), H * .60);
    return ((math.min(hp, H * .94) - haut) / (H - haut)).clamp(.05, 1.0);
  }
}

/// Charge d'avance la photo d'une carte, pour qu'elle soit déjà là quand on ouvrira la pochette.
Future<void> prechargerCarte(BuildContext context, CarteCollection c) async {
  for (final adresse in [c.image, c.imageSecours].nonNulls) {
    if (photoIllisible(c) && adresse == c.image) return;
    var rate = false;
    await precacheImage(CachedNetworkImageProvider(adresse, cacheManager: cacheImages, headers: kIsWeb ? null : enteteImages), context, onError: (e, s) => rate = true);
    if (!rate || !context.mounted) return;
  }
}

/// « C₈H₁₀N₄O₂ » avec de vrais petits chiffres : le signe ₈ manque dans nos polices, et la carte devient une image avant que le
/// navigateur ait trouvé une police de secours (on verrait des carrés).
TextSpan formuleSansSignes(String t, double petite) {
  const petits = '₀₁₂₃₄₅₆₇₈₉';
  if (!t.split('').any(petits.contains)) return TextSpan(text: t);
  return TextSpan(children: [
    for (final m in RegExp('[$petits]+|[^$petits]+').allMatches(t))
      if (petits.contains(m[0]![0])) TextSpan(text: m[0]!.split('').map(petits.indexOf).join(), style: TextStyle(fontSize: petite)) else TextSpan(text: m[0]),
  ]);
}
