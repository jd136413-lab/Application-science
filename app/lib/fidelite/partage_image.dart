// Partager une découverte en image (planche 116, 19/12/2026).
//
// Le bouton « Partager » de la fiche ouvre une feuille du bas : « Image » (recommandé) ou « Lien ».
// L'image est une carte dessinée SUR LE TÉLÉPHONE (aucun serveur, aucune IA) : couleur et icône de la
// famille, titre, étoiles + mot, « En bref » ou 1-2 chiffres clés, logo NovaSTEM et « Disponible sur
// Google Play ». Deux formats : carré 1080×1080 (WhatsApp…) et vertical 1080×1920 (stories), avec aperçu.
// Texte long : la taille baisse jusqu'à ce que tout tienne, sans jamais couper un mot en deux.
// Version web : l'image est téléchargée. Le partage du lien reste celui d'avant.

import 'dart:ui' as ui;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:share_plus/share_plus.dart';

import '../langues.dart';
import '../modele.dart';
import '../reglages.dart';
import '../stats.dart';
import '../texte_article.dart' show texteDansLaLangue;
import '../widgets.dart';

/// Les deux formats d'image : taille logique de la carte (×3 = pixels de l'image).
enum FormatImage {
  carre(Size(360, 360), 'Carré', Icons.crop_square_rounded),
  vertical(Size(360, 640), 'Vertical', Icons.crop_portrait_rounded);

  final Size taille;
  final String libelle;
  final IconData icone;
  const FormatImage(this.taille, this.libelle, this.icone);
}

/// Pixels par point logique : 360 → 1080.
const double _echelleImage = 3;

/// Partage du lien (comme avant le 19/12) : titre, lien vers la page web de la fiche, signature.
Future<void> partagerLien(Avancee a, {String valeur = 'fiche'}) async {
  final r = await SharePlus.instance.share(
    ShareParams(text: '${texteDansLaLangue(a.titre)}\n${lienPartage(a.id)}\n\n${tr('Découvert sur NovaSTEM')}'),
  );
  if (r.status == ShareResultStatus.success) stat('partage', a: a, valeur: valeur);
}

/// Bouton « Partager » de la fiche : feuille « Image / Lien ».
Future<void> ouvrirPartage(BuildContext context, Avancee a) async {
  final choix = await showModalBottomSheet<String>(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    backgroundColor: palette(context).carte,
    builder: (context) => _FeuillePartage(avancee: a),
  );
  if (!context.mounted) return;
  if (choix == 'image') {
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranApercuPartage(avancee: a)));
  } else if (choix == 'lien') {
    await partagerLien(a);
  }
}

class _FeuillePartage extends StatelessWidget {
  final Avancee avancee;
  const _FeuillePartage({required this.avancee});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final f = familleDe(avancee.famille);
    final encre = estSombre(context) ? f.encreSombre : f.encreClaire;

    Widget option({
      required Widget vignette,
      required String titre,
      required String detail,
      String? badge,
      required String valeur,
      bool principale = false,
    }) => Material(
      color: principale ? p.fond : Colors.transparent,
      borderRadius: BorderRadius.circular(20),
      child: InkWell(
        borderRadius: BorderRadius.circular(20),
        onTap: () => Navigator.of(context).pop(valeur),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(20),
            border: Border.all(color: principale ? f.couleur.withValues(alpha: 0.55) : p.bordure, width: 1.5),
          ),
          child: Row(
            children: [
              vignette,
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Wrap(
                      spacing: 8,
                      runSpacing: 4,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Text(
                          titre,
                          style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: p.texte),
                        ),
                        if (badge != null)
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                            decoration: BoxDecoration(
                              color: f.couleur.withValues(alpha: estSombre(context) ? 0.25 : 0.14),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(
                              badge,
                              style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: encre),
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 3),
                    Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
                  ],
                ),
              ),
              Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            ],
          ),
        ),
      ),
    );

    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              tr('Partager cette découverte'),
              style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte),
            ),
            const SizedBox(height: 16),
            option(
              principale: true,
              valeur: 'image',
              vignette: ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: SizedBox(
                  width: 50,
                  height: 88,
                  child: FittedBox(
                    child: CarteImagePartage(avancee: avancee, format: FormatImage.vertical),
                  ),
                ),
              ),
              titre: tr('Image'),
              badge: tr('Recommandé'),
              detail: tr('Une belle carte à envoyer sur WhatsApp, Instagram, Snapchat…'),
            ),
            const SizedBox(height: 10),
            option(
              valeur: 'lien',
              vignette: Container(
                width: 50,
                height: 50,
                decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(14)),
                child: Icon(Icons.link_rounded, color: p.texte),
              ),
              titre: tr('Lien'),
              detail: tr('Le lien vers la fiche, à coller où tu veux.'),
            ),
          ],
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------------- aperçu

class EcranApercuPartage extends StatefulWidget {
  final Avancee avancee;
  const EcranApercuPartage({super.key, required this.avancee});

  @override
  State<EcranApercuPartage> createState() => _EcranApercuPartageState();
}

class _EcranApercuPartageState extends State<EcranApercuPartage> {
  final _cle = GlobalKey();
  FormatImage _format = FormatImage.carre;
  bool _enCours = false;
  bool _policesPretes = false;

  @override
  void initState() {
    super.initState();
    // Polices prêtes avant de mesurer les textes (sinon la taille est calculée avec la police de secours,
    // et le texte réel, plus large, finit coupé). Les polices de la carte ne sont demandées qu'à son
    // premier dessin : on attend donc après la première image, puis on recalcule.
    WidgetsBinding.instance.addPostFrameCallback((_) => _attendrePolices());
  }

  Future<void> _attendrePolices() async {
    await GoogleFonts.pendingFonts();
    if (mounted) setState(() => _policesPretes = true);
  }

  /// Dessine la carte en PNG (1080 px de large).
  Future<XFile?> _image() async {
    await GoogleFonts.pendingFonts();
    await Future<void>.delayed(const Duration(milliseconds: 50));
    final rendu = _cle.currentContext?.findRenderObject() as RenderRepaintBoundary?;
    if (rendu == null) return null;
    final image = await rendu.toImage(pixelRatio: _echelleImage);
    final octets = await image.toByteData(format: ui.ImageByteFormat.png);
    image.dispose();
    if (octets == null) return null;
    return XFile.fromData(octets.buffer.asUint8List(), mimeType: 'image/png', name: _nomFichier);
  }

  String get _nomFichier => 'novastem-${_format.name}.png';

  Future<void> _partager() async {
    if (_enCours) return;
    setState(() => _enCours = true);
    try {
      final fichier = await _image();
      if (fichier == null) throw 'image';
      final a = widget.avancee;
      if (kIsWeb) {
        await fichier.saveTo(_nomFichier); // version web : téléchargement
        stat('partage', a: a, valeur: 'image_${_format.name}');
        if (mounted) afficherMessage(context, tr('Image téléchargée'), icone: Icons.download_done_rounded);
      } else {
        final r = await SharePlus.instance.share(
          ShareParams(
            files: [fichier],
            fileNameOverrides: [_nomFichier],
            text: '${texteDansLaLangue(a.titre)}\n${lienPartage(a.id)}',
          ),
        );
        if (r.status == ShareResultStatus.success) stat('partage', a: a, valeur: 'image_${_format.name}');
      }
    } catch (_) {
      if (mounted) afficherMessage(context, tr('Impossible de créer l’image'), icone: Icons.error_outline_rounded);
    } finally {
      if (mounted) setState(() => _enCours = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        foregroundColor: p.texte,
        elevation: 0,
        scrolledUnderElevation: 0,
        title: Text(
          tr('Partager en image'),
          style: police(policeTexte, taille: 18, graisse: FontWeight.w800, couleur: p.texte),
        ),
      ),
      body: SafeArea(
        top: false,
        child: Column(
          children: [
            // Choix du format : Carré / Vertical
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 12),
              child: Container(
                padding: const EdgeInsets.all(4),
                decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(16)),
                child: Row(
                  children: [
                    for (final fm in FormatImage.values)
                      Expanded(
                        child: Material(
                          color: _format == fm ? p.carte : Colors.transparent,
                          borderRadius: BorderRadius.circular(12),
                          child: InkWell(
                            borderRadius: BorderRadius.circular(12),
                            onTap: () => setState(() => _format = fm),
                            child: SizedBox(
                              height: 42,
                              child: Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Icon(fm.icone, size: 18, color: _format == fm ? p.texte : p.texteDiscret),
                                  const SizedBox(width: 6),
                                  Flexible(
                                    child: Text(
                                      tr(fm.libelle),
                                      overflow: TextOverflow.ellipsis,
                                      style: police(
                                        policeTexte,
                                        taille: 14,
                                        graisse: FontWeight.w700,
                                        couleur: _format == fm ? p.texte : p.texteDiscret,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ),
            // Aperçu : la vraie carte, réduite pour tenir dans l'écran
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 24),
                child: Center(
                  child: AnimatedSwitcher(
                    duration: const Duration(milliseconds: 220),
                    child: FittedBox(
                      key: ValueKey('${_format.name}-$_policesPretes'), // recalcul quand les polices arrivent
                      child: Container(
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(18),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withValues(alpha: estSombre(context) ? 0.5 : 0.18),
                              blurRadius: 30,
                              offset: const Offset(0, 12),
                            ),
                          ],
                        ),
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(18),
                          child: RepaintBoundary(
                            key: _cle,
                            child: CarteImagePartage(avancee: widget.avancee, format: _format),
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 12, 24, 0),
              child: Text(
                tr('L’image est créée sur ton téléphone, dans la langue de l’appli.'),
                textAlign: TextAlign.center,
                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 12),
              child: SizedBox(
                width: double.infinity,
                height: 52,
                child: FilledButton.icon(
                  style: FilledButton.styleFrom(
                    backgroundColor: p.encre,
                    foregroundColor: p.surEncre,
                    shape: const StadiumBorder(),
                    textStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700),
                  ),
                  onPressed: _enCours ? null : _partager,
                  icon: _enCours
                      ? SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2.2, color: p.surEncre),
                        )
                      : Icon(kIsWeb ? Icons.download_rounded : Icons.ios_share_rounded, size: 20),
                  label: Text(tr(kIsWeb ? 'Télécharger l’image' : 'Partager l’image')),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------------- la carte

/// Contenu de la carte, tiré de la fiche (dans la langue de l'appli quand la traduction existe).
class _ContenuCarte {
  final String titre;
  final String? bref;
  final List<(String, String)> chiffres;
  const _ContenuCarte(this.titre, this.bref, this.chiffres);

  factory _ContenuCarte.de(Avancee a) {
    String? bref;
    var chiffres = <(String, String)>[];
    for (final b in a.blocs) {
      if (b.cle == 'chapo' && bref == null && b.texte.trim().isNotEmpty) bref = b.texte;
      if (b.cle == 'en_chiffres' && chiffres.isEmpty) chiffres = [...b.chiffres];
    }
    bref ??= a.decouverte.isNotEmpty ? a.decouverte : (a.resume.isNotEmpty ? a.resume : null);
    return _ContenuCarte(texteDansLaLangue(a.titre), bref == null ? null : texteDansLaLangue(bref.trim()), [
      for (final (v, s) in chiffres.take(2))
        if (v.trim().isNotEmpty) (texteDansLaLangue(v.trim()), texteDansLaLangue(s.trim())),
    ]);
  }
}

/// L'image partagée, à sa taille logique (360 de large). Indépendante du thème de l'appli
/// et de la taille de texte choisie dans le téléphone : la même image pour tout le monde.
class CarteImagePartage extends StatelessWidget {
  final Avancee avancee;
  final FormatImage format;
  const CarteImagePartage({super.key, required this.avancee, required this.format});

  @override
  Widget build(BuildContext context) {
    final f = familleDe(avancee.famille);
    final c = _ContenuCarte.de(avancee);
    final encre = f.icone; // blanc sur les couleurs foncées, presque noir sur jaune et orange
    final clair = encre.computeLuminance() < 0.5; // fond clair (texte foncé)
    final taille = format.taille;
    final vertical = format == FormatImage.vertical;
    final marge = vertical ? 30.0 : 24.0;

    final fond = BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [
          Color.lerp(f.couleur, Colors.white, clair ? 0.18 : 0.12)!,
          f.couleur,
          Color.lerp(f.couleur, Colors.black, clair ? 0.16 : 0.42)!,
        ],
        stops: const [0, 0.45, 1],
      ),
    );

    final etoiles = Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (var i = 1; i <= 5; i++)
          Icon(
            Icons.star_rounded,
            size: vertical ? 22 : 18,
            color: i <= avancee.importance ? encre : encre.withValues(alpha: 0.28),
          ),
        const SizedBox(width: 6),
        Flexible(
          child: Text(
            tr(motsImportance[avancee.importance.clamp(0, 5)]),
            overflow: TextOverflow.ellipsis,
            style: police(policeTexte, taille: vertical ? 16 : 13.5, graisse: FontWeight.w800, couleur: encre),
          ),
        ),
      ],
    );

    final enTete = Row(
      children: [
        Container(
          width: vertical ? 40 : 32,
          height: vertical ? 40 : 32,
          decoration: BoxDecoration(color: encre.withValues(alpha: 0.16), borderRadius: BorderRadius.circular(10)),
          child: Icon(f.symbole, size: vertical ? 23 : 19, color: encre),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            tr(f.nom).enMajuscules,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: police(
              policeTexte,
              taille: vertical ? 13 : 11.5,
              graisse: FontWeight.w800,
              couleur: encre,
            ).copyWith(letterSpacing: espaceLettres(1.1)),
          ),
        ),
      ],
    );

    final styleTitre = police(policeTitres, graisse: FontWeight.w800, couleur: encre, hauteur: 1.1);
    final styleBref = police(
      policeTexte,
      graisse: FontWeight.w600,
      couleur: encre.withValues(alpha: 0.9),
      hauteur: 1.38,
    );

    Widget chiffre((String, String) ch, {required double grand}) => Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        SizedBox(
          height: grand * 1.15,
          child: TexteAjuste(
            ch.$1,
            style: police(policeTitres, graisse: FontWeight.w800, couleur: encre, hauteur: 1.05),
            max: grand,
            min: grand * 0.5,
            maxLignes: 1,
          ),
        ),
        if (ch.$2.isNotEmpty) ...[
          const SizedBox(height: 3),
          SizedBox(
            height: vertical ? 42 : 34,
            child: TexteAjuste(
              ch.$2,
              style: police(
                policeTexte,
                graisse: FontWeight.w600,
                couleur: encre.withValues(alpha: 0.85),
                hauteur: 1.3,
              ),
              max: vertical ? 14.5 : 12.5,
              min: 9.5,
              maxLignes: 2,
            ),
          ),
        ],
      ],
    );

    final pied = Row(
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        Container(
          padding: const EdgeInsets.fromLTRB(9, 6, 9, 5),
          decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(10)),
          child: Theme(
            data: ThemeData(brightness: Brightness.light),
            // Le logo se lit toujours de gauche à droite (« Nova », jamais « va No »).
            child: Directionality(
              textDirection: TextDirection.ltr,
              child: LogoNovaStem(taille: vertical ? 19 : 14),
            ),
          ),
        ),
        const SizedBox(width: 12),
        // « Disponible sur Google Play » sur UNE ligne, rapetissé si la traduction est longue.
        Expanded(
          child: Align(
            alignment: AlignmentDirectional.centerEnd,
            child: Container(
              padding: EdgeInsetsDirectional.fromSTEB(6, vertical ? 8 : 6, 10, vertical ? 8 : 6),
              decoration: BoxDecoration(
                color: encre.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: encre.withValues(alpha: 0.35)),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.play_arrow_rounded, size: vertical ? 22 : 18, color: encre),
                  const SizedBox(width: 3),
                  Flexible(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text(
                        tr('Disponible sur Google Play'),
                        maxLines: 1,
                        style: police(
                          policeTexte,
                          taille: vertical ? 13.5 : 11,
                          graisse: FontWeight.w700,
                          couleur: encre,
                          hauteur: 1.15,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );

    final List<Widget> milieu;
    if (vertical) {
      milieu = [
        const SizedBox(height: 14),
        etoiles,
        const SizedBox(height: 14),
        // « En bref » OU les chiffres clés (pas les deux : le titre doit toujours tenir en entier, en grand).
        Expanded(
          flex: 5,
          child: Align(
            alignment: AlignmentDirectional.bottomStart,
            child: TexteAjuste(c.titre, style: styleTitre, max: c.chiffres.isEmpty ? 40 : 44, min: 20),
          ),
        ),
        if (c.chiffres.isEmpty) ...[
          const SizedBox(height: 18),
          if (c.bref != null)
            Expanded(
              flex: 5,
              child: Align(
                alignment: AlignmentDirectional.topStart,
                child: TexteAjuste(c.bref!, style: styleBref, max: 18, min: 11.5),
              ),
            )
          else
            const Spacer(flex: 3),
        ],
        if (c.chiffres.isNotEmpty) ...[
          const SizedBox(height: 14),
          Container(height: 1, color: encre.withValues(alpha: 0.25)),
          const SizedBox(height: 14),
          // Les chiffres l'un sous l'autre, sur toute la largeur : jamais coupés, même longs (« 100 nanomètres »).
          for (final (i, ch) in c.chiffres.indexed) ...[
            if (i > 0) const SizedBox(height: 12),
            chiffre(ch, grand: c.chiffres.length == 1 ? 44 : 36),
          ],
        ],
        const SizedBox(height: 22),
      ];
    } else {
      // Carré : titre, puis LE chiffre clé (ou « En bref » s'il n'y en a pas).
      milieu = [
        const SizedBox(height: 10),
        etoiles,
        const SizedBox(height: 10),
        Expanded(
          child: Align(
            alignment: AlignmentDirectional.topStart,
            child: TexteAjuste(c.titre, style: styleTitre, max: 30, min: 15),
          ),
        ),
        const SizedBox(height: 10),
        if (c.chiffres.isNotEmpty)
          chiffre(c.chiffres.first, grand: 30)
        else if (c.bref != null)
          SizedBox(height: 76, child: TexteAjuste(c.bref!, style: styleBref, max: 13.5, min: 10, maxLignes: 4)),
        const SizedBox(height: 14),
      ];
    }

    // Sens d'écriture : celui du CONTENU de la fiche (arabe, ourdou… seulement si le titre est vraiment
    // dans ces écritures) ; une fiche pas encore traduite reste de gauche à droite, même appli en arabe.
    return Directionality(
      textDirection: _ecritureDroiteGauche.hasMatch(c.titre) ? TextDirection.rtl : TextDirection.ltr,
      child: MediaQuery(
        data: MediaQuery.of(context).copyWith(textScaler: TextScaler.noScaling),
        // Style de base neutre (pas celui du thème) : la même image partout.
        child: DefaultTextStyle(
          style: const TextStyle(),
          child: SizedBox(
            width: taille.width,
            height: taille.height,
            child: DecoratedBox(
              decoration: fond,
              child: Stack(
                children: [
                  // Grande icône de la famille, très pâle, en filigrane
                  PositionedDirectional(
                    end: -taille.width * 0.16,
                    top: vertical ? taille.height * 0.08 : -taille.width * 0.12,
                    child: Icon(
                      f.symbole,
                      size: taille.width * (vertical ? 0.95 : 0.7),
                      color: encre.withValues(alpha: 0.08),
                    ),
                  ),
                  Padding(
                    padding: EdgeInsets.fromLTRB(marge, marge, marge, marge - 4),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [enTete, ...milieu, pied]),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------------- texte ajusté

/// Écritures de droite à gauche (arabe, ourdou, hébreu…).
final RegExp _ecritureDroiteGauche = RegExp(r'[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufeff]');

/// Écritures sans espaces entre les mots (chinois, japonais, coréen…) : on peut couper n'importe où.
final RegExp _sansEspaces = RegExp(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff]');

/// Plus grande taille (entre [min] et [max]) à laquelle [texte] tient dans [largeur] × [hauteur],
/// sans dépasser [maxLignes] et sans qu'aucun mot ne soit coupé en deux. [min] si rien ne tient.
double tailleQuiTient(
  String texte,
  TextStyle style, {
  required double max,
  required double min,
  required double largeur,
  required double hauteur,
  required TextDirection sens,
  int? maxLignes,
}) {
  final mots = texte.split(RegExp(r'\s+')).where((m) => m.isNotEmpty && !_sansEspaces.hasMatch(m)).toList();
  for (var t = max; t >= min; t -= 0.5) {
    final s = style.copyWith(fontSize: t);
    final tp = TextPainter(
      text: TextSpan(text: texte, style: s),
      textDirection: sens,
      maxLines: maxLignes,
    )..layout(maxWidth: largeur);
    final tient = !tp.didExceedMaxLines && tp.height <= hauteur;
    tp.dispose();
    if (!tient) continue;
    var motsEntiers = true;
    for (final m in mots) {
      final mp = TextPainter(
        text: TextSpan(text: m, style: s),
        textDirection: sens,
        maxLines: 1,
      )..layout();
      final w = mp.width;
      mp.dispose();
      if (w > largeur) {
        motsEntiers = false;
        break;
      }
    }
    if (motsEntiers) return t;
  }
  return min;
}

/// Texte dont la taille s'adapte à la place disponible (voir [tailleQuiTient]).
class TexteAjuste extends StatelessWidget {
  final String texte;
  final TextStyle style;
  final double max, min;
  final int? maxLignes;
  const TexteAjuste(this.texte, {super.key, required this.style, required this.max, required this.min, this.maxLignes});

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, k) {
      final sens = Directionality.of(context);
      // Mesurer avec le style RÉELLEMENT dessiné (fusionné avec le style par défaut du thème, qui ajoute
      // par exemple un espacement des lettres) : sinon le texte dessiné est plus large que mesuré et finit coupé.
      final style = DefaultTextStyle.of(context).style.merge(this.style);
      final t = tailleQuiTient(
        texte,
        style,
        max: max,
        min: min,
        largeur: k.maxWidth,
        hauteur: k.maxHeight,
        sens: sens,
        maxLignes: maxLignes,
      );
      return Text(
        texte,
        maxLines:
            maxLignes ??
            (k.maxHeight.isFinite ? (k.maxHeight / (t * (style.height ?? 1.2))).floor().clamp(1, 40) : null),
        overflow: TextOverflow.ellipsis,
        style: style.copyWith(fontSize: t),
      );
    },
  );
}
