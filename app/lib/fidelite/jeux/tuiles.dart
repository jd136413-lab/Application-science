// Interface « Grandes tuiles » des jeux (maquette 1, choix de Maxime du 22/12/2026) : une couleur par jeu, la question
// en grand, de grosses réponses sous le pouce, le bandeau de pub fixe en bas. Rien ne défile jamais :
//  • QuestionEtTuiles partage la hauteur entre la question et les réponses et choisit la plus grande écriture qui tient ;
//  • AjusteHauteur (résultats, fin de partie) réduit un peu l'ensemble si le téléphone est petit.

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';

import '../../langues.dart';
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';

/// Les deux couleurs du fond (haut, bas) et la couleur foncée des boutons d'un jeu.
class CouleursJeu {
  final Color haut, bas, bouton;
  const CouleursJeu(this.haut, this.bas, this.bouton);

  CouleursJeu pour(BuildContext context) => !estSombre(context)
      ? this
      : CouleursJeu(Color.lerp(haut, Colors.black, .42)!, Color.lerp(bas, Colors.black, .55)!, Color.lerp(bouton, Colors.black, .2)!);
}

const couleursChiffre = CouleursJeu(Color(0xFF4480F5), Color(0xFF2347C4), Color(0xFF0F1B45));
const couleursJour = CouleursJeu(Color(0xFFD96F2C), Color(0xFFA23E0B), Color(0xFF3D1604));
const couleursMots = CouleursJeu(Color(0xFF8A6BF5), Color(0xFF5232CC), Color(0xFF24125F));

/// Pastilles des lettres A, B, C, D (ni vert ni rouge : ces couleurs disent juste ou faux).
const List<Color> _couleursLettres = [Color(0xFF3D7BFF), Color(0xFF8A4CF0), Color(0xFF0F8F8F), Color(0xFFC77700)];

/// L'écran d'un jeu : fond de couleur, titre, contenu sans défilement, bandeau de pub fixe en bas.
class CadreJeu extends StatelessWidget {
  final CouleursJeu couleurs;
  final String titre;
  final Widget? droite;
  final Widget child;
  const CadreJeu({super.key, required this.couleurs, required this.titre, this.droite, required this.child});

  @override
  Widget build(BuildContext context) {
    final c = couleurs.pour(context);
    // Tout est déjà écrit aussi grand que la place le permet : au-delà de 1,5, l'agrandissement du téléphone ne sert plus.
    return MediaQuery.withClampedTextScaling(
      maxScaleFactor: 1.5,
      child: _cadre(context, c),
    );
  }

  Widget _cadre(BuildContext context, CouleursJeu c) {
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: Scaffold(
        backgroundColor: c.bas,
        bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
        body: DecoratedBox(
          decoration: BoxDecoration(
              gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [c.haut, c.bas])),
          child: SafeArea(
            bottom: false,
            child: Center(
              // page du site sur ordinateur : une colonne, pas des tuiles géantes
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 560),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  SizedBox(
                    height: 48,
                    child: Row(children: [
                      const SizedBox(width: 4),
                      IconButton(
                          tooltip: tr('Retour'),
                          icon: const Icon(Icons.arrow_back_rounded, color: Colors.white),
                          onPressed: () => Navigator.of(context).maybePop()),
                      Expanded(
                        child: FittedBox(
                          fit: BoxFit.scaleDown,
                          alignment: AlignmentDirectional.centerStart,
                          child: Text(titre, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: Colors.white)),
                        ),
                      ),
                      if (droite != null) ...[const SizedBox(width: 10), droite!],
                      const SizedBox(width: 16),
                    ]),
                  ),
                  // l'espace du bas éloigne les réponses de la pub (pas de clic par erreur)
                  Expanded(child: Padding(padding: const EdgeInsets.fromLTRB(16, 4, 16, 18), child: child)),
                ]),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Petite pastille claire sur le fond de couleur (« Espace », « Quel mot correspond ? »).
class PastilleJeu extends StatelessWidget {
  final String texte;
  final IconData? icone;
  const PastilleJeu(this.texte, {super.key, this.icone});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
        decoration: BoxDecoration(color: Colors.white.withValues(alpha: .18), borderRadius: BorderRadius.circular(20)),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          if (icone != null) ...[Icon(icone, size: 15, color: Colors.white), const SizedBox(width: 6)],
          Flexible(
            child: Text(texte,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: Colors.white)),
          ),
        ]),
      );
}

/// Gros bouton arrondi des jeux : foncé, ou clair et transparent ([discret]).
class BoutonTuile extends StatelessWidget {
  final String texte;
  final IconData? icone;
  final Color couleur;
  final bool discret;
  final VoidCallback? onPressed;
  const BoutonTuile({super.key, required this.texte, this.icone, required this.couleur, this.discret = false, this.onPressed});

  @override
  Widget build(BuildContext context) {
    final actif = onPressed != null;
    return Semantics(
      button: true,
      enabled: actif,
      child: Material(
        color: discret ? Colors.white.withValues(alpha: .2) : (actif ? couleur : couleur.withValues(alpha: .38)),
        borderRadius: BorderRadius.circular(28),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onPressed,
          child: Container(
            height: 54,
            padding: const EdgeInsets.symmetric(horizontal: 14),
            alignment: Alignment.center,
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                if (icone != null) ...[Icon(icone, size: 21, color: Colors.white.withValues(alpha: actif ? 1 : .7)), const SizedBox(width: 8)],
                Text(texte,
                    style: police(policeTexte,
                        taille: 16.5, graisse: FontWeight.w800, couleur: Colors.white.withValues(alpha: actif ? 1 : .7))),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

/// Chiffres clés sur le fond de couleur (moyenne, meilleur, jours joués, série).
class BandeStats extends StatelessWidget {
  final List<(String, String)> chiffres; // (valeur, libellé)
  const BandeStats(this.chiffres, {super.key});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 10),
        decoration: BoxDecoration(color: Colors.white.withValues(alpha: .15), borderRadius: BorderRadius.circular(20)),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          for (final (v, l) in chiffres)
            Expanded(
              child: Column(children: [
                FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Text(v, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: Colors.white))),
                Text(l,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 11.5, couleur: Colors.white.withValues(alpha: .9), hauteur: 1.2)),
              ]),
            ),
        ]),
      );
}

// ------------------------------------------------------------------ une écriture qui tient toujours

/// Refait les mesures quand une police finit d'arriver.
mixin EcoutePolices<T extends StatefulWidget> on State<T> {
  void policesChangees() => setState(() {});

  @override
  void initState() {
    super.initState();
    PaintingBinding.instance.systemFonts.addListener(policesChangees);
  }

  @override
  void dispose() {
    PaintingBinding.instance.systemFonts.removeListener(policesChangees);
    super.dispose();
  }
}

/// La plus grande taille d'écriture (entre [min] et [max]) avec laquelle [texte] tient dans [boite], sans couper un mot.
/// Mesure avec le style complet de l'endroit ([context]) : le même que celui du texte affiché.
double tailleQuiTient(BuildContext context, String texte, TextStyle style, Size boite, double max, double min) {
  final complet = DefaultTextStyle.of(context).style.merge(style);
  final echelle = MediaQuery.textScalerOf(context);
  bool tient(double t) {
    final tp = TextPainter(
        text: TextSpan(text: texte, style: complet.copyWith(fontSize: t)),
        textDirection: Directionality.of(context),
        textScaler: echelle,
        locale: Localizations.maybeLocaleOf(context),
        textAlign: TextAlign.center)
      ..layout(maxWidth: math.max(1, boite.width));
    final ok = tp.height <= boite.height && tp.minIntrinsicWidth <= boite.width;
    tp.dispose();
    return ok;
  }

  if (tient(max)) return max;
  var bas = min, haut = max;
  while (haut - bas > .4) {
    final m = (bas + haut) / 2;
    tient(m) ? bas = m : haut = m;
  }
  return bas;
}

/// Un texte centré, écrit aussi grand que la place le permet.
class TexteAjuste extends StatefulWidget {
  final String texte;
  final TextStyle style;
  final double max, min;
  const TexteAjuste(this.texte, {super.key, required this.style, required this.max, this.min = 9});

  @override
  State<TexteAjuste> createState() => _TexteAjusteState();
}

class _TexteAjusteState extends State<TexteAjuste> with EcoutePolices {
  (String, Size, TextScaler)? _cle;
  double _taille = 0;

  @override
  void policesChangees() {
    _cle = null;
    super.policesChangees();
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, c) {
        final echelle = MediaQuery.textScalerOf(context);
        final cle = (widget.texte, c.biggest, echelle);
        if (cle != _cle) {
          _cle = cle;
          _taille = tailleQuiTient(context, widget.texte, widget.style, c.biggest, widget.max, widget.min);
        }
        return Center(
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: ConstrainedBox(
              constraints: BoxConstraints(maxWidth: c.maxWidth),
              child: Text(widget.texte, textAlign: TextAlign.center, style: widget.style.copyWith(fontSize: _taille)),
            ),
          ),
        );
      });
}

/// Fait tenir [child] dans la hauteur disponible, sans défiler : s'il est trop haut, il est dessiné un peu plus petit
/// (et mis en page plus large d'autant, pour garder toute la largeur).
class AjusteHauteur extends SingleChildRenderObjectWidget {
  const AjusteHauteur({super.key, required Widget super.child});

  @override
  RenderObject createRenderObject(BuildContext context) => _RenduAjuste();
}

class _RenduAjuste extends RenderProxyBox {
  double _echelle = 1;
  Offset _decalage = Offset.zero;

  @override
  void performLayout() {
    size = constraints.biggest;
    final enfant = child;
    if (enfant == null) return;
    for (_echelle = 1;; _echelle -= .03) {
      final l = size.width / _echelle;
      enfant.layout(BoxConstraints(minWidth: l, maxWidth: l), parentUsesSize: true);
      if (enfant.size.height * _echelle <= size.height || _echelle < .45) break;
    }
    _decalage = Offset(0, math.max(0, (size.height - enfant.size.height * _echelle) / 2));
  }

  @override
  double computeMinIntrinsicHeight(double width) => 0;
  @override
  double computeMaxIntrinsicHeight(double width) => child?.getMaxIntrinsicHeight(width) ?? 0;
  @override
  Size computeDryLayout(BoxConstraints constraints) => constraints.biggest;

  Matrix4 get _transformation => Matrix4.identity()
    ..translateByDouble(_decalage.dx, _decalage.dy, 0, 1)
    ..scaleByDouble(_echelle, _echelle, 1, 1);

  @override
  void applyPaintTransform(RenderBox child, Matrix4 transform) => transform.multiply(_transformation);

  @override
  bool hitTestChildren(BoxHitTestResult result, {required Offset position}) => result.addWithPaintTransform(
      transform: _transformation, position: position, hitTest: (r, p) => child?.hitTest(r, position: p) ?? false);

  @override
  void paint(PaintingContext context, Offset offset) {
    final enfant = child;
    if (enfant == null) return;
    layer = context.pushTransform(needsCompositing, offset, _transformation, (c, o) => c.paintChild(enfant, o),
        oldLayer: layer as TransformLayer?);
  }
}

// ------------------------------------------------------------------ les tuiles

enum EtatTuile { libre, juste, faux, eteint }

/// Une réponse : tuile blanche épaisse, qui s'enfonce sous le doigt.
class TuileReponse extends StatefulWidget {
  final String texte;

  /// Rang de la réponse, pour la pastille A, B, C, D ; null : pas de pastille.
  final int? lettre;

  /// Pastille à gauche du texte (une réponse par ligne) plutôt qu'au-dessus.
  final bool enLigne;
  final EtatTuile etat;
  final double taille;
  final FontWeight graisse;
  final VoidCallback? onTap;
  const TuileReponse(
      {super.key,
      required this.texte,
      this.lettre,
      this.enLigne = false,
      this.etat = EtatTuile.libre,
      required this.taille,
      this.graisse = FontWeight.w700,
      this.onTap});

  static const double pastille = 28, ecart = 6;
  static const EdgeInsets marges = EdgeInsets.symmetric(horizontal: 11, vertical: 9);

  @override
  State<TuileReponse> createState() => _TuileReponseState();
}

class _TuileReponseState extends State<TuileReponse> {
  bool _appui = false;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = widget.etat;
    final colore = e == EtatTuile.juste || e == EtatTuile.faux;
    final fond = switch (e) { EtatTuile.juste => vertFort, EtatTuile.faux => rougeFort, _ => p.carte };
    final encre = colore ? Colors.white : p.texte;
    final k = widget.lettre;
    final marque = k == null && !colore
        ? null
        : Container(
            width: TuileReponse.pastille,
            height: TuileReponse.pastille,
            alignment: Alignment.center,
            decoration: BoxDecoration(
                color: colore ? Colors.white.withValues(alpha: .25) : _couleursLettres[k! % 4], shape: BoxShape.circle),
            child: colore
                ? Icon(e == EtatTuile.juste ? Icons.check_rounded : Icons.close_rounded, size: 19, color: Colors.white)
                : Text(String.fromCharCode(65 + k!),
                    textScaler: TextScaler.noScaling,
                    style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white)),
          );
    final texte = Text(widget.texte,
        textAlign: widget.enLigne ? TextAlign.start : TextAlign.center,
        style: styleTuile(widget.graisse).copyWith(fontSize: widget.taille, color: encre));
    // La place de la pastille est gardée dès le départ seulement si la tuile a une lettre ; sinon la coche se pose en coin.
    final contenu = k == null
        ? Center(child: texte)
        : widget.enLigne
            ? Row(children: [marque!, const SizedBox(width: 10), Expanded(child: texte)])
            : Column(mainAxisAlignment: MainAxisAlignment.center, children: [marque!, const SizedBox(height: TuileReponse.ecart), texte]);
    return Semantics(
      button: widget.onTap != null,
      child: GestureDetector(
        onTapDown: widget.onTap == null ? null : (_) => setState(() => _appui = true),
        onTapCancel: () => setState(() => _appui = false),
        onTapUp: (_) => setState(() => _appui = false),
        onTap: widget.onTap,
        child: AnimatedOpacity(
          duration: const Duration(milliseconds: 250),
          opacity: e == EtatTuile.eteint ? .42 : 1,
          child: AnimatedContainer(
            duration: Duration(milliseconds: _appui ? 60 : 220),
            transform: Matrix4.translationValues(0, _appui ? 4 : 0, 0),
            decoration: BoxDecoration(
              color: fond,
              borderRadius: BorderRadius.circular(20),
              boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .2), offset: Offset(0, _appui ? 1 : 5))],
            ),
            child: Stack(children: [
              Positioned.fill(child: Padding(padding: TuileReponse.marges, child: contenu)),
              if (k == null && colore) PositionedDirectional(top: 4, end: 4, child: Transform.scale(scale: .72, child: marque)),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Vert et rouge des réponses, assez foncés pour un texte blanc.
const Color vertFort = Color(0xFF0B8063);
const Color rougeFort = Color(0xFFC93A55);

TextStyle styleTuile(FontWeight graisse) => police(policeTexte, graisse: graisse, hauteur: 1.2);

/// La question et ses réponses, sur toute la place disponible et sans jamais défiler.
class QuestionEtTuiles extends StatefulWidget {
  /// Au-dessus de la question (date, consigne…) et sa hauteur.
  final Widget? haut;
  final double hauteurHaut;
  final String question;

  /// Partie de la question écrite en jaune (la date).
  final RegExp? accent;
  final double questionMax;
  final List<String> reponses;
  final double reponseMax;
  final FontWeight graisse;
  final bool lettres;
  final EtatTuile Function(int k) etat;
  final void Function(int k)? onTap;
  const QuestionEtTuiles({
    super.key,
    this.haut,
    double hauteurHaut = 30,
    this.accent,
    required this.question,
    this.questionMax = 30,
    required this.reponses,
    this.reponseMax = 18,
    this.graisse = FontWeight.w700,
    this.lettres = false,
    required this.etat,
    required this.onTap,
  }) : hauteurHaut = haut == null ? 0 : hauteurHaut;

  @override
  State<QuestionEtTuiles> createState() => _QuestionEtTuilesState();
}

class _QuestionEtTuilesState extends State<QuestionEtTuiles> with EcoutePolices {
  static const double _ecart = 11, _entre = 14;
  Object? _cle;
  int _colonnes = 2;
  double _hauteurTuiles = 300, _tailleReponses = 16;

  @override
  void policesChangees() {
    _cle = null;
    super.policesChangees();
  }

  /// Essaie plusieurs partages de la hauteur, et 2 ou 1 colonne ; garde celui où tout est écrit le plus gros.
  void _mesurer(Size s) {
    final n = widget.reponses.length;
    final styleQ = police(policeTitres, graisse: FontWeight.w800, hauteur: 1.17), styleR = styleTuile(widget.graisse);
    var meilleur = -1.0;
    for (final colonnes in [2, if (n <= 4) 1]) {
      final lignes = (n / colonnes).ceil();
      final ideal = math.min(s.height * .5, lignes * (colonnes == 1 ? 72.0 : (widget.lettres ? 150.0 : 92.0)));
      for (final part in const [0.0, .05, .1, .15, .2, -.05, -.1, -.15]) {
        final h = math.max(lignes * 40.0 + (lignes - 1) * _ecart, ideal + part * s.height);
        final hQuestion = s.height - h - _entre - widget.hauteurHaut - 10;
        if (hQuestion < 30) continue;
        final lTuile = (s.width - (colonnes - 1) * _ecart) / colonnes, hTuile = (h - (lignes - 1) * _ecart) / lignes;
        var boite = Size(lTuile - TuileReponse.marges.horizontal, hTuile - TuileReponse.marges.vertical);
        if (widget.lettres) {
          boite = colonnes == 1
              ? Size(boite.width - TuileReponse.pastille - 10, boite.height)
              : Size(boite.width, boite.height - TuileReponse.pastille - TuileReponse.ecart);
        }
        if (boite.height < 12) continue;
        final r = widget.reponses.map((t) => tailleQuiTient(context, t, styleR, boite, widget.reponseMax, 7)).reduce(math.min);
        final q = tailleQuiTient(context, widget.question, styleQ, Size(s.width, hQuestion), widget.questionMax, 7);
        // la question peut rapetisser un peu avant les réponses ; 2 colonnes préférées à égalité (plus faciles à toucher)
        final note = math.min(math.min(q / widget.questionMax * 1.25, 1.0), r / widget.reponseMax) + (colonnes == 2 ? .08 : 0);
        if (note > meilleur + .015) {
          meilleur = note;
          _colonnes = colonnes;
          _hauteurTuiles = h;
          _tailleReponses = r;
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, c) {
        final echelle = MediaQuery.textScalerOf(context);
        final cle = '${c.biggest}|$echelle|${widget.question}|${widget.reponses.join('|')}';
        if (cle != _cle) {
          _cle = cle;
          _mesurer(c.biggest);
        }
        final n = widget.reponses.length;
        return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Expanded(
            child: HautCentre(
              haut: widget.haut,
              hauteurHaut: widget.hauteurHaut,
              question: widget.question,
              accent: widget.accent,
              max: widget.questionMax,
            ),
          ),
          const SizedBox(height: _entre),
          SizedBox(
            height: _hauteurTuiles,
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              for (var i = 0; i < n; i += _colonnes) ...[
                if (i > 0) const SizedBox(height: _ecart),
                Expanded(
                  child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    for (var k = i; k < math.min(n, i + _colonnes); k++) ...[
                      if (k > i) const SizedBox(width: _ecart),
                      Expanded(
                        child: TuileReponse(
                          texte: widget.reponses[k],
                          lettre: widget.lettres ? k : null,
                          enLigne: widget.lettres && _colonnes == 1,
                          etat: widget.etat(k),
                          taille: _tailleReponses,
                          graisse: widget.graisse,
                          onTap: widget.onTap == null ? null : () => widget.onTap!(k),
                        ),
                      ),
                    ],
                  ]),
                ),
              ],
            ]),
          ),
        ]);
      });
}

/// La question en grand, avec sa ligne du dessus, au milieu de la place qui reste.
class HautCentre extends StatelessWidget {
  final Widget? haut;
  final double hauteurHaut;
  final String question;
  final RegExp? accent;
  final double max;
  const HautCentre({super.key, required this.haut, required this.hauteurHaut, required this.question, this.accent, required this.max});

  @override
  Widget build(BuildContext context) => LayoutBuilder(
        builder: (context, c) => Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            if (haut != null) ...[SizedBox(height: hauteurHaut, child: FittedBox(fit: BoxFit.scaleDown, child: haut)), const SizedBox(height: 10)],
            ConstrainedBox(
              constraints: BoxConstraints(maxHeight: math.max(0, c.maxHeight - hauteurHaut - 10)),
              child: QuestionEnGrand(question, max: max, accent: accent),
            ),
          ]),
        ),
      );
}

/// Le texte d'une question, blanc, le plus grand possible, sans prendre plus de hauteur que nécessaire.
class QuestionEnGrand extends StatefulWidget {
  final String texte;
  final double max;
  final RegExp? accent;
  const QuestionEnGrand(this.texte, {super.key, this.max = 30, this.accent});

  @override
  State<QuestionEnGrand> createState() => _QuestionEnGrandState();
}

class _QuestionEnGrandState extends State<QuestionEnGrand> with EcoutePolices {
  Object? _cle;
  double _taille = 20;

  @override
  void policesChangees() {
    _cle = null;
    super.policesChangees();
  }

  @override
  Widget build(BuildContext context) {
    final style = police(policeTitres, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.17);
    return LayoutBuilder(builder: (context, c) {
      final echelle = MediaQuery.textScalerOf(context);
      final cle = (widget.texte, c.biggest, echelle, widget.max);
      if (cle != _cle) {
        _cle = cle;
        _taille = tailleQuiTient(context, widget.texte, style, c.biggest, widget.max, 7);
      }
      final a = widget.accent?.firstMatch(widget.texte), t = widget.texte;
      return Text.rich(
          TextSpan(children: [
            if (a == null) TextSpan(text: t) else ...[
              TextSpan(text: t.substring(0, a.start)),
              TextSpan(text: a[0], style: const TextStyle(color: Color(0xFFFFE27A))),
              TextSpan(text: t.substring(a.end)),
            ],
          ]),
          textAlign: TextAlign.center,
          style: style.copyWith(fontSize: _taille));
    });
  }
}

/// Ligne « Bonne réponse ! » en haut d'un résultat.
class Verdict extends StatelessWidget {
  final bool juste;
  final String texte;
  const Verdict({super.key, required this.juste, required this.texte});

  @override
  Widget build(BuildContext context) => Text.rich(
        textAlign: TextAlign.center,
        TextSpan(children: [
          WidgetSpan(
            alignment: PlaceholderAlignment.middle,
            child: Padding(
              padding: const EdgeInsetsDirectional.only(end: 8),
              child: Icon(juste ? Icons.check_circle_rounded : Icons.lightbulb_rounded,
                  size: 28, color: juste ? const Color(0xFF8DF5CF) : const Color(0xFFFFD36B)),
            ),
          ),
          TextSpan(text: texte),
        ]),
        style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.12),
      );
}

/// La bonne réponse (verte) et, si elle est différente, celle de la personne (rouge).
class ReponsesDonnees extends StatelessWidget {
  final String bonne;
  final String? fausse;
  const ReponsesDonnees({super.key, required this.bonne, this.fausse});

  @override
  Widget build(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _ligne(bonne, true),
        if (fausse != null) ...[const SizedBox(height: 8), _ligne(fausse!, false)],
      ]);

  Widget _ligne(String texte, bool juste) => Container(
        padding: const EdgeInsets.fromLTRB(12, 11, 14, 11),
        decoration: BoxDecoration(color: juste ? vertFort : rougeFort, borderRadius: BorderRadius.circular(18)),
        child: Row(children: [
          Icon(juste ? Icons.check_circle_rounded : Icons.cancel_rounded, color: Colors.white, size: 22),
          const SizedBox(width: 10),
          Expanded(
              child: Text(texte,
                  style: police(policeTexte, taille: juste ? 16.5 : 14.5, graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.25))),
        ]),
      );
}
