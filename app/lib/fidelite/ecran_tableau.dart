// Le tableau périodique des 118 éléments (21/12/2026, demande de Maxime) : la 6e catégorie des cartes à collectionner.
// Chaque élément est une carte « Supernova » qui sort parfois d'une pochette de cartes ; plus de pochettes, de
// défis ni de poussière propres au tableau (versions 1 à 4 du 19-20/12 retirées), et tout le monde repart de zéro.
// L'écran ne montre que le tableau : les cases gagnées aux couleurs de leur famille chimique ; toucher une case
// gagnée ouvre sa carte, toucher une case vide dit simplement qu'elle se gagne dans les pochettes.
// (Ne jamais afficher combien de temps il faut pour le compléter : consigne de Maxime du 20/12.)


import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../etat.dart';
import '../langues.dart';
import '../pubs.dart' show BlocPubJeux;
import '../reglages.dart';
import '../widgets.dart';
import 'cartes/collection.dart' show rareteMega, couleursRaretes;
import 'cartes/ecrans_cartes.dart' show ouvrirFicheCarte, PastilleRareteCarte;
import 'cartes/etat_cartes.dart';
import 'elements.dart';
import 'habitude.dart' show CaseMini;
import 'nova.dart';
import 'parcours.dart' show EnTeteEcran;
import 'production.dart';

// ------------------------------------------------------------------ géométrie commune

const double _ecartRelatif = 0.12; // espace entre deux cases (en fraction de case)
const double _sautRelatif = 0.45; // espace avant les lanthanides et actinides

double tailleCase(double largeur) => largeur / (18 + 17 * _ecartRelatif);
double hauteurTableau(double largeur) {
  final c = tailleCase(largeur);
  return 9 * c + 8 * c * _ecartRelatif + c * _sautRelatif;
}

Rect rectCase(int ligne, int colonne, double c) {
  final pas = c * (1 + _ecartRelatif);
  return Rect.fromLTWH(colonne * pas, ligne * pas + (ligne >= 7 ? c * _sautRelatif : 0), c, c);
}

Color _encrePleine(ElementChimique e) =>
    categoriesClaires.contains(e.categorie) ? const Color(0xFF2A1A00) : Colors.white;

Color _encreTeinte(BuildContext context, Color c) =>
    estSombre(context) ? Color.lerp(c, Colors.white, 0.45)! : Color.lerp(c, Colors.black, 0.3)!;

/// « 1 240 » : nombre écrit dans la langue de l'appli.
String nombre(int n) => NumberFormat.decimalPattern(etat.langue).format(n);

// ------------------------------------------------------------------ aperçu (Mon parcours, Collection)

/// Petit tableau sans texte : cases gagnées en couleur, les autres en filigrane.
class ApercuTableau extends StatelessWidget {
  final Set<int> gagnes;
  const ApercuTableau({super.key, required this.gagnes});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return LayoutBuilder(builder: (context, c) {
      final l = c.maxWidth;
      return SizedBox(
        width: l,
        height: hauteurTableau(l),
        child: CustomPaint(painter: _PeintreApercu(gagnes, p.bordure, estSombre(context))),
      );
    });
  }
}

class _PeintreApercu extends CustomPainter {
  final Set<int> gagnes;
  final Color bordure;
  final bool sombre;
  final int _empreinte;
  _PeintreApercu(this.gagnes, this.bordure, this.sombre) : _empreinte = gagnes.length;

  @override
  void paint(Canvas canvas, Size taille) {
    final c = tailleCase(taille.width);
    for (final e in elements) {
      final (li, co) = e.place;
      final r = RRect.fromRectAndRadius(rectCase(li, co, c), Radius.circular(c * 0.22));
      if (gagnes.contains(e.z)) {
        canvas.drawRRect(r, Paint()..color = e.couleur);
      } else {
        canvas.drawRRect(r, Paint()..color = e.couleur.withValues(alpha: sombre ? 0.12 : 0.08));
        canvas.drawRRect(
            r.deflate(0.5),
            Paint()
              ..color = bordure
              ..style = PaintingStyle.stroke
              ..strokeWidth = 0.8);
      }
    }
  }

  @override
  bool shouldRepaint(_PeintreApercu ancien) => ancien._empreinte != _empreinte || ancien.sombre != sombre;
}

/// Barre d'avancement arrondie (dégradé bleu → rose de Nova, ou une couleur).
class BarreProgres extends StatelessWidget {
  final double valeur;
  final double hauteur;
  final Color? couleur;
  const BarreProgres({super.key, required this.valeur, this.hauteur = 8, this.couleur});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ClipRRect(
      borderRadius: BorderRadius.circular(hauteur),
      child: SizedBox(
        height: hauteur,
        child: Stack(fit: StackFit.expand, children: [
          ColoredBox(color: p.pastille),
          TweenAnimationBuilder<double>(
            tween: Tween(end: valeur.clamp(0.0, 1.0)),
            duration: const Duration(milliseconds: 700),
            curve: Curves.easeOutCubic,
            builder: (context, v, _) => FractionallySizedBox(
              alignment: AlignmentDirectional.centerStart,
              widthFactor: v,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(hauteur),
                  color: couleur,
                  gradient: couleur == null ? const LinearGradient(colors: [bleuNova, roseNova]) : null,
                ),
              ),
            ),
          ),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ l'écran

void ouvrirTableau(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranTableau()));

const Color vertSucces = Color(0xFF12A37F);

class EcranTableau extends StatefulWidget {
  const EcranTableau({super.key});

  @override
  State<EcranTableau> createState() => _EcranTableauState();
}

class _EcranTableauState extends State<EcranTableau> {
  final _zoom = TransformationController();
  bool _detail = false;

  @override
  void initState() {
    super.initState();
    cartes.charger();
    _zoom.addListener(() {
      final d = _zoom.value.getMaxScaleOnAxis() > 1.7;
      if (d != _detail) setState(() => _detail = d);
    });
  }

  @override
  void dispose() {
    _zoom.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: palette(context).fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: cartes,
          builder: (context, _) {
            final gagnes = cartes.col.elementsGagnes;
            return ListView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
              children: [
                EnTeteEcran(titre: tr('Les 118 éléments')),
                const SizedBox(height: 12),
                _avancement(context, gagnes.length),
                const SizedBox(height: 12),
                _grille(context, gagnes),
                const BlocPubJeux(petit: true, marge: EdgeInsets.only(top: 24)), // loin des cases du tableau
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _avancement(BuildContext context, int n) {
    final p = palette(context);
    if (n >= 118) {
      return _CarteCouleur(
        couleur: couleurEtoiles,
        child: Row(children: [
          const Nova(taille: 56, humeur: HumeurNova.fiere),
          const SizedBox(width: 14),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr('Tableau complet !'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(height: 4),
              Text(tr('Les 118 éléments sont à toi. Nova n’en revient pas.'),
                  style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.35)),
            ]),
          ),
        ]),
      );
    }
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 16),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
          Text('$n', style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(tr('éléments sur 118'),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w600, couleur: p.texteDiscret, hauteur: 1.3)),
          ),
          const PastilleRareteCarte(rareteMega),
        ]),
        const SizedBox(height: 10),
        BarreProgres(valeur: n / 118, couleur: Color(couleursRaretes[rareteMega])),
        const SizedBox(height: 10),
        Text(tr('Chaque élément est une carte Supernova, la plus rare de toutes : elle sort parfois d’une pochette de cartes.'),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.35)),
      ]),
    );
  }

  Widget _grille(BuildContext context, Set<int> gagnes) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.fromLTRB(8, 10, 8, 8),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        LayoutBuilder(builder: (context, c) {
          final l = c.maxWidth;
          final cs = tailleCase(l);
          return ClipRRect(
            borderRadius: BorderRadius.circular(10),
            child: InteractiveViewer(
              transformationController: _zoom,
              minScale: 1,
              maxScale: 5,
              child: SizedBox(
                width: l,
                height: hauteurTableau(l),
                child: Stack(children: [
                  for (final (li, texte) in [(5, '57–71'), (6, '89–103')])
                    Positioned.fromRect(
                      rect: rectCase(li, 2, cs),
                      child: Container(
                        alignment: Alignment.center,
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(cs * 0.22),
                          color: (li == 5 ? couleursCategories[Categorie.lanthanide]! : couleursCategories[Categorie.actinide]!)
                              .withValues(alpha: 0.12),
                        ),
                        child: Text(texte, style: police(policeTexte, taille: cs * 0.2, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                      ),
                    ),
                  for (final e in elements)
                    Positioned.fromRect(
                      rect: rectCase(e.place.$1, e.place.$2, cs),
                      child: _Case(element: e, gagne: gagnes.contains(e.z), taille: cs, detail: _detail, onTap: () => toucherElement(context, e)),
                    ),
                ]),
              ),
            ),
          );
        }),
        const SizedBox(height: 8),
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          Icon(Icons.pinch_rounded, size: 15, color: p.texteDiscret),
          const SizedBox(width: 6),
          Flexible(child: Text(tr('Zoome pour voir les noms · touche une case'), style: police(policeTexte, taille: 12, couleur: p.texteDiscret))),
        ]),
      ]),
    );
  }

}

/// Un élément touché (tableau, ou ligne « Fait de » d'une molécule) : sa carte si on l'a, sinon comment l'avoir.
void toucherElement(BuildContext context, ElementChimique e) {
  final possedee = cartes.col.cartes.values.where((x) => x.carte.z == e.z).firstOrNull;
  if (possedee != null) {
    ouvrirFicheCarte(context, possedee.carte);
  } else {
    _manquant(context, e);
  }
}

/// Case vide touchée : l'élément, sa famille, et comment l'avoir (rien d'autre).
void _manquant(BuildContext context, ElementChimique e) {
  final p = palette(context);
  showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    backgroundColor: p.fond,
    builder: (context) => SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(18, 0, 18, 22),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Center(child: CaseMini(element: e, gagne: false, taille: 88)),
          const SizedBox(height: 12),
          Text('${e.z} · ${e.nom}', textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
          const SizedBox(height: 8),
          Wrap(alignment: WrapAlignment.center, spacing: 6, runSpacing: 6, children: [
            _Pastille(tr(nomsCategories[e.categorie]!), e.couleur),
            const PastilleRareteCarte(rareteMega),
          ]),
          const SizedBox(height: 14),
          Text(tr('Pas encore dans ta collection. Cet élément se gagne en carte Supernova, dans une pochette de cartes.'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.4)),
        ]),
      ),
    ),
  );
}

/// Petit titre en capitales (même style que les jeux).
class SurTitreTableau extends StatelessWidget {
  final String texte;
  const SurTitreTableau(this.texte, {super.key});

  @override
  Widget build(BuildContext context) => Text(texte.toUpperCase(),
      style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: palette(context).texteDiscret).copyWith(letterSpacing: 1.1));
}

class _CarteCouleur extends StatelessWidget {
  final Color couleur;
  final Widget child;
  const _CarteCouleur({required this.couleur, required this.child});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
            color: Color.alphaBlend(couleur.withValues(alpha: estSombre(context) ? 0.16 : 0.12), palette(context).carte),
            borderRadius: BorderRadius.circular(22)),
        child: child,
      );
}

/// Une case du grand tableau. Gagnée : pleine, couleur de sa famille. Vide : discrète ; zoomée, elle montre
/// son numéro et son nom.
class _Case extends StatelessWidget {
  final ElementChimique element;
  final bool gagne, detail;
  final double taille;
  final VoidCallback onTap;
  const _Case({required this.element, required this.gagne, required this.taille, required this.detail, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final c = taille;
    final encre = gagne ? _encrePleine(e) : _encreTeinte(context, e.couleur).withValues(alpha: 0.45);
    return Semantics(
      button: true,
      label: '${e.nom}, ${gagne ? tr('à toi') : tr('pas encore')}',
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: gagne ? null : (estSombre(context) ? Colors.white.withValues(alpha: 0.04) : p.carte),
            gradient: gagne
                ? LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color.lerp(e.couleur, Colors.white, 0.18)!, e.couleur])
                : null,
            borderRadius: BorderRadius.circular(c * 0.2),
            border: gagne ? null : Border.all(color: p.bordure, width: 0.7),
          ),
          child: Stack(children: [
            if (detail)
              Positioned(
                left: c * 0.08,
                top: c * 0.05,
                child: Text('${e.z}', style: police(policeTexte, taille: c * 0.16, graisse: FontWeight.w700, couleur: encre)),
              ),
            Align(
              alignment: detail ? const Alignment(0, -0.12) : Alignment.center,
              child: Text(e.symbole, style: police(policeTitres, taille: c * (detail ? 0.36 : 0.44), graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
            ),
            if (detail)
              Positioned(
                left: 1,
                right: 1,
                bottom: c * 0.12,
                child: Text(e.nom,
                    textAlign: TextAlign.center,
                    maxLines: 1,
                    overflow: TextOverflow.clip,
                    style: police(policeTexte, taille: c * 0.11, graisse: FontWeight.w700, couleur: encre)),
              ),
          ]),
        ),
      ),
    );
  }
}

/// Bloc « Produit dans le monde chaque année » (maquette 146 F) : la quantité, le cube, et le fer pour comparer.
class BlocProduction extends StatelessWidget {
  final ElementChimique element;
  const BlocProduction({super.key, required this.element});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = texteProduction(element);
    final c = element.couleur;
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SurTitreTableau(tr('Produit dans le monde chaque année')),
        const SizedBox(height: 8),
        Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
          if (t.cube) ...[
            // petit cube en perspective, aux couleurs de la famille de l'élément
            SizedBox(
              width: 46,
              height: 46,
              child: Stack(children: [
                Positioned(
                    left: 6,
                    top: 0,
                    child: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(color: Color.lerp(c, Colors.white, .35), borderRadius: BorderRadius.circular(6)))),
                Positioned(
                    left: 0,
                    top: 6,
                    child: Container(
                      width: 38,
                      height: 38,
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(6),
                        gradient: LinearGradient(
                            begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [c, Color.lerp(c, Colors.black, .25)!]),
                      ),
                    )),
              ]),
            ),
            const SizedBox(width: 12),
          ],
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(t.valeur, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
              const SizedBox(height: 3),
              Text(t.phrase, style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
            ]),
          ),
        ]),
        if (t.cube) ...[
          const SizedBox(height: 8),
          Text(texteComparaison(element), style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
        ],
      ]),
    );
  }
}

class _Pastille extends StatelessWidget {
  final String texte;
  final Color couleur;
  const _Pastille(this.texte, this.couleur);

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
        decoration: BoxDecoration(color: palette(context).pastille, borderRadius: BorderRadius.circular(99)),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          Container(width: 7, height: 7, decoration: BoxDecoration(color: couleur, shape: BoxShape.circle)),
          const SizedBox(width: 5),
          Text(texte, style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: palette(context).texte)),
        ]),
      );
}

