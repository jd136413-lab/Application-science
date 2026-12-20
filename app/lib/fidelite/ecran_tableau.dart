// Écran du tableau périodique des découvertes, version 3 « pochettes et défis » (20/12/2026).
// Ma collection : avancement, poussière d'étoile, pochettes à ouvrir, le grand tableau (cases gagnées aux
// couleurs de leur famille chimique ; cases vides avec un trait de la couleur de leur rareté), raretés,
// défis. Toucher une case ouvre sa carte : ce qu'elle apprend (quantité dans la roche, découverte, usage,
// pourquoi si rare) et, si elle manque, la fabrication avec la poussière. Règles : tableau_periodique.dart.

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../etat.dart';
import '../langues.dart';
import '../modele.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'elements.dart';
import 'habitude.dart';
import 'jeux/jeux_commun.dart' show BoutonJeu;
import 'journal.dart';
import 'ecran_defis.dart';
import 'nova.dart';
import 'parcours.dart';
import 'pochettes_ui.dart';
import 'production.dart';
import 'raretes.dart';
import 'tableau_periodique.dart';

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

// ------------------------------------------------------------------ l'icône « atome »

/// Petite icône d'atome (noyau et trois orbites), dessinée : Material Icons n'en a pas.
class IconeAtome extends StatelessWidget {
  final double taille;
  final Color? couleur;
  const IconeAtome({super.key, this.taille = 18, this.couleur});

  @override
  Widget build(BuildContext context) => SizedBox(
        width: taille,
        height: taille,
        child: CustomPaint(painter: _PeintreAtome(couleur ?? bleuNova)),
      );
}

class _PeintreAtome extends CustomPainter {
  final Color couleur;
  _PeintreAtome(this.couleur);

  @override
  void paint(Canvas canvas, Size s) {
    final c = s.center(Offset.zero);
    final trait = Paint()
      ..color = couleur
      ..style = PaintingStyle.stroke
      ..strokeWidth = s.width * 0.085;
    for (var i = 0; i < 3; i++) {
      canvas.save();
      canvas.translate(c.dx, c.dy);
      canvas.rotate(i * math.pi / 3);
      canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: s.width * 0.92, height: s.height * 0.36), trait);
      canvas.restore();
    }
    canvas.drawCircle(c, s.width * 0.12, Paint()..color = couleur);
  }

  @override
  bool shouldRepaint(_PeintreAtome ancien) => ancien.couleur != couleur;
}

// ------------------------------------------------------------------ aperçu (Mon parcours, onglet Jouer)

/// Petit tableau sans texte : cases gagnées en couleur, cases vides avec un trait de leur rareté.
class ApercuTableau extends StatelessWidget {
  final Tableau tableau;
  const ApercuTableau({super.key, required this.tableau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return LayoutBuilder(builder: (context, c) {
      final l = c.maxWidth;
      return SizedBox(
        width: l,
        height: hauteurTableau(l),
        child: CustomPaint(painter: _PeintreApercu(tableau, p.bordure, estSombre(context))),
      );
    });
  }
}

class _PeintreApercu extends CustomPainter {
  final Tableau t;
  final Color bordure;
  final bool sombre;
  final int _empreinte;
  _PeintreApercu(this.t, this.bordure, this.sombre) : _empreinte = t.nombreGagnes;

  @override
  void paint(Canvas canvas, Size taille) {
    final c = tailleCase(taille.width);
    for (final e in elements) {
      final (li, co) = e.place;
      final r = RRect.fromRectAndRadius(rectCase(li, co, c), Radius.circular(c * 0.22));
      if (t.gagne(e.symbole)) {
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
    habitude.charger().then((_) => habitude.verifierSemaine());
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
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: habitude,
          builder: (context, _) {
            final t = habitude.tableau;
            return ListView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
              children: [
                EnTeteEcran(
                  titre: tr('Tableau périodique'),
                  action: IconButton(
                    tooltip: tr('Comment ça marche ?'),
                    icon: Icon(Icons.help_outline_rounded, color: p.texte),
                    onPressed: () => commentCaMarche(context),
                  ),
                ),
                const SizedBox(height: 12),
                _avancement(context, t),
                const SizedBox(height: 12),
                _pochettes(context, t),
                const SizedBox(height: 12),
                _grille(context, t),
                const SizedBox(height: 10),
                const LegendeRaretes(),
                const SizedBox(height: 14),
                CarteDefisResume(tableau: t),
                const SizedBox(height: 12),
                _raretes(context, t),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _avancement(BuildContext context, Tableau t) {
    final p = palette(context);
    if (t.complet) {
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
          Text('${t.nombreGagnes}', style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(tr('éléments sur 118'),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w600, couleur: p.texteDiscret, hauteur: 1.3)),
          ),
          Tooltip(message: tr('Poussière d’étoile'), child: Poussiere(nombre(t.poussiere), taille: 17)),
        ]),
        const SizedBox(height: 10),
        BarreProgres(valeur: t.avancement),
      ]),
    );
  }

  Widget _pochettes(BuildContext context, Tableau t) {
    final p = palette(context);
    if (t.aOuvrir.isNotEmpty) {
      final n = t.aOuvrir.length;
      final premiere = t.aOuvrir.first;
      return Material(
        borderRadius: BorderRadius.circular(20),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: () => ouvrirPochettes(context),
          child: Ink(
            padding: const EdgeInsets.fromLTRB(14, 12, 12, 12),
            decoration: BoxDecoration(gradient: LinearGradient(colors: couleursPochette(premiere.type))),
            child: Row(children: [
              const Icon(Icons.redeem_rounded, color: Colors.white, size: 32),
              const SizedBox(width: 12),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(n == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: n),
                      style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: Colors.white)),
                  Text(texteOrigine(premiere),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 12.5, couleur: Colors.white.withValues(alpha: 0.9))),
                ]),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(99)),
                child: Text(tr('Ouvrir'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: const Color(0xFF17161F))),
              ),
            ]),
          ),
        ),
      );
    }
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
      child: Row(children: [
        const IconePochette(taille: 36),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Prochaine pochette lundi'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: p.texte)),
            Text(tr('Les défis peuvent t’en faire gagner avant.'),
                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
          ]),
        ),
      ]),
    );
  }

  Widget _grille(BuildContext context, Tableau t) {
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
                      child: _Case(element: e, gagne: t.gagne(e.symbole), taille: cs, detail: _detail, onTap: () => ouvrirCase(context, e)),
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

  Widget _raretes(BuildContext context, Tableau t) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Text(tr('Par rareté'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
        const SizedBox(height: 10),
        for (final r in Rarete.values) ...[
          Row(children: [
            SizedBox(width: 92, child: Text(tr(nomRarete(r)), style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte))),
            Expanded(child: BarreProgres(valeur: t.gagnesDe(r) / elements.where((e) => rareteDe(e.z) == r).length, hauteur: 6, couleur: couleursRaretes[r])),
            const SizedBox(width: 10),
            SizedBox(
              width: 44,
              child: Text('${t.gagnesDe(r)}/${elements.where((e) => rareteDe(e.z) == r).length}',
                  textAlign: TextAlign.end, style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
            ),
          ]),
          const SizedBox(height: 8),
        ],
      ]),
    );
  }
}

/// Légende des raretés (petits carrés de couleur).
class LegendeRaretes extends StatelessWidget {
  const LegendeRaretes({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Wrap(spacing: 12, runSpacing: 6, alignment: WrapAlignment.center, crossAxisAlignment: WrapCrossAlignment.center, children: [
      Text(tr('Trait sous les cases vides : leur rareté'),
          style: police(policeTexte, taille: 11.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
      for (final r in Rarete.values)
        Row(mainAxisSize: MainAxisSize.min, children: [
          Container(width: 14, height: 4, decoration: BoxDecoration(color: couleursRaretes[r], borderRadius: BorderRadius.circular(2))),
          const SizedBox(width: 5),
          Text(tr(nomRarete(r)), style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret)),
        ]),
    ]);
  }
}

/// « Comment ça marche ? » : la règle en 3 lignes, puis les 6 raretés avec de vrais exemples.
void commentCaMarche(BuildContext context) {
  final p = palette(context);
  Widget ligne(Widget icone, String texte) => Padding(
        padding: const EdgeInsets.only(bottom: 14),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Container(
            width: 38,
            height: 38,
            alignment: Alignment.center,
            decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(12)),
            child: icone,
          ),
          const SizedBox(width: 12),
          Expanded(child: Text(texte, style: police(policeTexte, taille: 14.5, couleur: p.texte, hauteur: 1.4))),
        ]),
      );
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.carte,
    builder: (context) => SafeArea(
      child: ConstrainedBox(
        constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.88),
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Text(tr('Comment ça marche ?'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 16),
            ligne(const IconePochette(taille: 26), tr('Chaque lundi, une pochette t’attend. Les défis t’en font gagner d’autres.')),
            ligne(Icon(Icons.style_rounded, color: p.texte, size: 21), tr('Une pochette = 3 cartes, parfois avec un nouvel élément. Au plus tard toutes les {n} pochettes, il y en a un.', n: garantieNouveau)),
            ligne(const Icon(Icons.auto_awesome_rounded, color: violetPoussiere, size: 21),
                tr('Les doubles deviennent de la poussière d’étoile pour fabriquer un élément qui manque.')),
            const SizedBox(height: 4),
            SurTitreTableau(tr('Les raretés : la vraie abondance sur Terre')),
            const SizedBox(height: 10),
            for (final r in Rarete.values)
              Padding(
                padding: const EdgeInsets.only(bottom: 10),
                child: Row(children: [
                  Container(width: 10, height: 34, decoration: BoxDecoration(color: couleursRaretes[r], borderRadius: BorderRadius.circular(4))),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text('${tr(nomRarete(r))} · ${tr('{n} éléments', n: elements.where((e) => rareteDe(e.z) == r).length)}',
                          style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
                      Text(tr(exemplesRarete(r)), style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
                    ]),
                  ),
                ]),
              ),
            const SizedBox(height: 4),
            ligne(Icon(Icons.lock_open_rounded, color: p.texte, size: 21), tr('Rien ne se perd jamais : tout ce que tu gagnes reste à toi.')),
          ]),
        ),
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

/// Une case du grand tableau. Gagnée : pleine, couleur de sa famille. Vide : discrète, avec un trait de la
/// couleur de sa rareté ; zoomée, elle montre son nom (gagnée) ou sa rareté (vide).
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
    final r = rareteDe(e.z);
    final rc = couleursRaretes[r]!;
    final artificiel = r == Rarete.artificiel;
    final encre = gagne ? (artificiel ? const Color(0xFF2A1A00) : _encrePleine(e)) : _encreTeinte(context, e.couleur).withValues(alpha: 0.45);
    return Semantics(
      button: true,
      label: '${e.nom}, ${tr(nomRarete(r))}, ${gagne ? tr('à toi') : tr('pas encore')}',
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: gagne ? null : (estSombre(context) ? Colors.white.withValues(alpha: 0.04) : p.carte),
            gradient: gagne
                ? LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: artificiel ? const [Color(0xFFFFE08A), Color(0xFFC98A00)] : [Color.lerp(e.couleur, Colors.white, 0.18)!, e.couleur])
                : null,
            borderRadius: BorderRadius.circular(c * 0.2),
            border: gagne ? null : Border.all(color: p.bordure, width: 0.7),
          ),
          child: Stack(children: [
            if (!gagne) Positioned(left: 0, right: 0, bottom: 0, height: math.max(1.5, c * 0.1), child: ColoredBox(color: rc.withValues(alpha: 0.8))),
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
                child: Text(gagne ? e.nom : tr(nomRarete(r)),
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

// ------------------------------------------------------------------ la carte d'un élément

void ouvrirCase(BuildContext context, ElementChimique e) {
  final p = palette(context);
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.fond,
    builder: (context) => ListenableBuilder(
      listenable: habitude,
      builder: (context, _) => SafeArea(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.9),
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(18, 0, 18, 20),
            child: _DetailCase(element: e),
          ),
        ),
      ),
    ),
  );
}

class _DetailCase extends StatelessWidget {
  final ElementChimique element;
  const _DetailCase({required this.element});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final t = habitude.tableau;
    final gagne = t.gagne(e.symbole);
    final r = rareteDe(e.z);
    final le = t.gagnes[e.symbole];
    Widget bloc(String titre, Widget enfant) => Container(
          width: double.infinity,
          padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [SurTitreTableau(titre), const SizedBox(height: 6), enfant]),
        );
    final texte = police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.4);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Center(
        child: gagne
            ? CarteElement(element: e, largeur: 132)
            : Padding(padding: const EdgeInsets.only(top: 6), child: CaseMini(element: e, gagne: false, taille: 104)),
      ),
      const SizedBox(height: 12),
      Text(e.nom, textAlign: TextAlign.center, style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte)),
      const SizedBox(height: 8),
      Wrap(alignment: WrapAlignment.center, spacing: 6, runSpacing: 6, children: [
        PastilleRarete(r),
        _Pastille(tr(nomsCategories[e.categorie]!), e.couleur),
        _Pastille(trv('Découvert : {a}', {'a': texteAnneeDecouverte(e.z)}), p.texteDiscret),
        if (gagne) _Pastille(trv('Possédé × {n}', {'n': '${t.exemplairesDe(e.symbole)}'}), p.texteDiscret),
      ]),
      const SizedBox(height: 14),
      _Production(element: e),
      const SizedBox(height: 10),
      bloc(tr('À quoi il sert'), Text(e.usage, style: texte)),
      const SizedBox(height: 10),
      bloc(r == Rarete.commun ? tr('Pourquoi si commun ?') : tr('Pourquoi si rare ?'), Text(tr(pourquoiRarete(r)), style: texte)),
      const SizedBox(height: 10),
      if (gagne && le != null)
        Text(trv('Dans ta collection depuis le {date}', {'date': dateLongue(DateTime.parse(le))}),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret))
      else if (!gagne)
        _Fabriquer(element: e),
    ]);
  }
}

/// Bloc « Produit dans le monde chaque année » (maquette 146 F) : la quantité, le cube, et le fer pour comparer.
class _Production extends StatelessWidget {
  final ElementChimique element;
  const _Production({required this.element});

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

/// Bloc « Fabriquer » d'un élément qui manque : prix, poussière, bouton.
class _Fabriquer extends StatelessWidget {
  final ElementChimique element;
  const _Fabriquer({required this.element});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = habitude.tableau;
    final e = element;
    final prix = prixDe(e);
    final ok = t.fabricable(e);
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Text(tr('Pas encore dans ta collection. Tu peux l’avoir dans une pochette, ou le fabriquer avec ta poussière d’étoile.'),
            style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.4)),
        const SizedBox(height: 12),
        Row(children: [
          Expanded(child: Text(tr('Prix'), style: police(policeTexte, taille: 13.5, couleur: p.texte))),
          Poussiere(nombre(prix)),
        ]),
        const SizedBox(height: 4),
        Row(children: [
          Expanded(child: Text(tr('Ta poussière'), style: police(policeTexte, taille: 13.5, couleur: p.texte))),
          Poussiere(nombre(t.poussiere)),
        ]),
        const SizedBox(height: 8),
        BarreProgres(valeur: t.poussiere / prix, hauteur: 7, couleur: violetPoussiere),
        const SizedBox(height: 12),
        if (ok)
          BoutonJeu(
            texte: trv('Fabriquer · {n} poussières', {'n': nombre(prix)}),
            icone: Icons.auto_fix_high_rounded,
            couleur: violetPoussiere,
            onPressed: () {
              final g = t.fabriquer(e, cleJour(journal.maintenant()));
              if (g != null) habitude.apresTableau(g);
            },
          )
        else
          BoutonJeu(
              texte: trv('Encore {n} poussières pour le fabriquer', {'n': nombre(prix - t.poussiere)}), contour: true, onPressed: null),
        if (rareteDe(e.z) == Rarete.artificiel) ...[
          const SizedBox(height: 8),
          Text(tr('Les éléments artificiels sortent surtout des pochettes Laboratoire, gagnées aux derniers paliers des grands défis.'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 12, couleur: p.texteDiscret, hauteur: 1.35)),
        ],
      ]),
    );
  }
}
