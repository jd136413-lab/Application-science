// Écran du tableau périodique des découvertes, version 2 (20/12/2026 : plus simple, plus long).
// Une seule règle : on gagne des atomes en lisant et en jouant ; le prochain élément apparaît dès qu'on
// en a assez ; les légendaires (liseré doré) se gagnent par un exploit écrit sur leur case.
// Vraie disposition, couleurs par famille chimique, cases à gagner en filigrane (avec leur prix quand on
// zoome), avancement, prochain élément, exploits, et le détail de chaque case. Règles :
// tableau_periodique.dart.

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
import 'journal.dart';
import 'nova.dart';
import 'parcours.dart';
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

/// Atomes gagnés par jour par une personne très régulière (simulation) : sert aux estimations « environ N jours ».
const int atomesParJourRegulier = 65;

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

/// Petit tableau sans texte : cases gagnées en couleur, légendaires à gagner cerclées d'or.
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
              ..color = estLegendaire(e.symbole) ? couleurEtoiles.withValues(alpha: 0.9) : bordure
              ..style = PaintingStyle.stroke
              ..strokeWidth = estLegendaire(e.symbole) ? 1.4 : 0.8);
      }
    }
  }

  @override
  bool shouldRepaint(_PeintreApercu ancien) => ancien._empreinte != _empreinte || ancien.sombre != sombre;
}

/// « Prochain : Bore · encore 35 atomes » (Mon parcours, onglet Jouer). Null si tout est gagné à prix.
String? texteProchain(Tableau t) {
  final e = t.prochain;
  if (e == null) return null;
  return '${trv('Prochain : {nom}', {'nom': e.nom})} · ${trv('encore {n} atomes', {'n': nombre(t.resteAtomes(e))})}';
}

/// Avancement vers le prochain élément (0 à 1).
double progresProchain(Tableau t) {
  final e = t.prochain;
  if (e == null) return 1;
  return (t.atomes / prix(e)).clamp(0.0, 1.0);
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

class EcranTableau extends StatefulWidget {
  const EcranTableau({super.key});

  @override
  State<EcranTableau> createState() => _EcranTableauState();
}

class _EcranTableauState extends State<EcranTableau> {
  final _zoom = TransformationController();
  bool _detail = false;
  bool _tousExploits = false;

  @override
  void initState() {
    super.initState();
    habitude.charger();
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
                _grille(context, t),
                const SizedBox(height: 10),
                _legende(context),
                const SizedBox(height: 14),
                _exploits(context, t),
                const SizedBox(height: 14),
                _familles(context),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _avancement(BuildContext context, Tableau t) {
    final p = palette(context);
    final prochain = t.prochain;
    final jour = cleJour(journal.maintenant());
    final duJour = [for (final e in t.gagnes.entries) if (e.value == jour) parSymbole[e.key]!]..sort((a, b) => a.z.compareTo(b.z));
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
          Text(texteAvancement(t.avancement),
              style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1)),
          const SizedBox(width: 10),
          Expanded(
            child: Text(trv('{n} éléments sur 118', {'n': '${t.nombreGagnes}'}),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w600, couleur: p.texteDiscret, hauteur: 1.3)),
          ),
        ]),
        const SizedBox(height: 10),
        BarreProgres(valeur: t.avancement),
        if (prochain != null) ...[
          const SizedBox(height: 14),
          InkWell(
            borderRadius: BorderRadius.circular(14),
            onTap: () => ouvrirCase(context, prochain),
            child: Row(children: [
              _CaseHalo(element: prochain),
              const SizedBox(width: 12),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(trv('Prochain : {nom}', {'nom': prochain.nom}),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 6),
                  BarreProgres(valeur: progresProchain(t), hauteur: 6, couleur: prochain.couleur),
                  const SizedBox(height: 5),
                  Row(children: [
                    IconeAtome(taille: 13, couleur: p.texteDiscret),
                    const SizedBox(width: 5),
                    Flexible(
                      child: Text('${nombre(t.atomes)} / ${nombre(prix(prochain))} · ${trv('encore {n} atomes', {'n': nombre(t.resteAtomes(prochain))})}',
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                    ),
                  ]),
                ]),
              ),
            ]),
          ),
        ],
        if (duJour.isNotEmpty) ...[
          const SizedBox(height: 14),
          Row(children: [
            const Icon(Icons.auto_awesome_rounded, size: 16, color: couleurEtoiles),
            const SizedBox(width: 6),
            Text(tr('Gagnés aujourd’hui'), style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(width: 10),
            Expanded(
              child: SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(children: [
                  for (final e in duJour)
                    Padding(
                      padding: const EdgeInsetsDirectional.only(end: 6),
                      child: GestureDetector(onTap: () => ouvrirCase(context, e), child: _Apparition(child: CaseMini(element: e, gagne: true, taille: 30))),
                    ),
                ]),
              ),
            ),
          ]),
        ],
      ]),
    );
  }

  Widget _grille(BuildContext context, Tableau t) {
    final p = palette(context);
    final prochain = t.prochain;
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
                  // Repères des lanthanides et actinides (colonne 3).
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
                        child: Text(texte,
                            style: police(policeTexte, taille: cs * 0.2, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                      ),
                    ),
                  for (final e in elements)
                    Positioned.fromRect(
                      rect: rectCase(e.place.$1, e.place.$2, cs),
                      child: _Case(
                        element: e,
                        gagne: t.gagne(e.symbole),
                        taille: cs,
                        detail: _detail,
                        prochain: e == prochain,
                        onTap: () => ouvrirCase(context, e),
                      ),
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
          Flexible(
            child: Text(tr('Zoome pour voir les prix · touche une case'),
                style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
          ),
        ]),
      ]),
    );
  }

  Widget _legende(BuildContext context) {
    final p = palette(context);
    final exemple = parSymbole['C']!;
    Widget item(Widget w, String texte) => Row(mainAxisSize: MainAxisSize.min, children: [
          w,
          const SizedBox(width: 6),
          Text(texte, style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
        ]);
    return Wrap(spacing: 14, runSpacing: 6, alignment: WrapAlignment.center, children: [
      item(CaseMini(element: exemple, gagne: true, taille: 18), tr('à toi')),
      item(CaseMini(element: exemple, gagne: false, taille: 18), tr('contre des atomes')),
      item(CaseMini(element: parSymbole['Au']!, gagne: false, taille: 18), tr('légendaire : un exploit')),
    ]);
  }

  Widget _exploits(BuildContext context, Tableau t) {
    final p = palette(context);
    final faits = exploits.where((x) => t.gagne(x.symbole)).length;
    // Les exploits pas encore réussis, du plus avancé au moins avancé ; puis ceux réussis.
    final aFaire = exploits.where((x) => !t.gagne(x.symbole)).toList()
      ..sort((a, b) {
        double v(Exploit x) {
          final (f, o) = t.progresExploit(x);
          return f / o;
        }

        return v(b).compareTo(v(a));
      });
    final liste = _tousExploits ? [...aFaire, ...exploits.where((x) => t.gagne(x.symbole))] : aFaire.take(3).toList();
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 8),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          const Icon(Icons.star_rounded, color: couleurEtoiles, size: 22),
          const SizedBox(width: 8),
          Expanded(
            child: Text(tr('Les légendaires'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          Text('$faits/${exploits.length}', style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 2),
        Text(tr('Chacun se gagne par un exploit, surtout dans les jeux.'),
            style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
        const SizedBox(height: 8),
        for (final x in liste) _LigneExploit(exploit: x, tableau: t, onTap: () => ouvrirCase(context, parSymbole[x.symbole]!)),
        TextButton(
          onPressed: () => setState(() => _tousExploits = !_tousExploits),
          child: Text(_tousExploits ? tr('Voir moins') : tr('Voir les {n} exploits', n: exploits.length),
              style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
        ),
      ]),
    );
  }

  Widget _familles(BuildContext context) {
    final p = palette(context);
    return Wrap(spacing: 10, runSpacing: 6, alignment: WrapAlignment.center, children: [
      for (final c in Categorie.values)
        Row(mainAxisSize: MainAxisSize.min, children: [
          Container(width: 10, height: 10, decoration: BoxDecoration(color: couleursCategories[c], borderRadius: BorderRadius.circular(3))),
          const SizedBox(width: 5),
          Text(tr(nomsCategories[c]!), style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret)),
        ]),
    ]);
  }
}

/// « Comment ça marche ? » : la règle en 4 lignes, avec icônes.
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
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Text(tr('Comment ça marche ?'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
          const SizedBox(height: 16),
          ligne(const IconeAtome(taille: 22),
              tr('Gagne des atomes : 10 par fiche lue, jusqu’à 20 par jeu du jour, 2 par mot trouvé au jeu de vocabulaire.')),
          ligne(Icon(Icons.grid_view_rounded, color: p.texte, size: 21),
              tr('Dès que tu en as assez, le prochain élément apparaît, dans l’ordre du tableau. Chaque case affiche son prix.')),
          ligne(const Icon(Icons.star_rounded, color: couleurEtoiles, size: 23),
              tr('Les 17 légendaires (liseré doré) se gagnent par un exploit écrit sur leur case, comme « Pile dans le mille » au Juste Chiffre pour l’or.')),
          ligne(Icon(Icons.hourglass_bottom_rounded, color: p.texte, size: 21),
              trv('Tout compléter demande {duree} en venant chaque jour. Rien ne se perd jamais.', {'duree': tr(dureeReguliere)})),
        ]),
      ),
    ),
  );
}

/// Case « prochain élément » avec un halo doux de la couleur de sa famille.
class _CaseHalo extends StatelessWidget {
  final ElementChimique element;
  const _CaseHalo({required this.element});

  @override
  Widget build(BuildContext context) => Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(14),
          boxShadow: [BoxShadow(color: element.couleur.withValues(alpha: 0.35), blurRadius: 14, spreadRadius: 1)],
        ),
        child: CaseMini(element: element, gagne: false, taille: 50),
      );
}

/// Petite apparition (grossit en rebondissant) : les éléments gagnés aujourd'hui.
class _Apparition extends StatelessWidget {
  final Widget child;
  const _Apparition({required this.child});

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
        tween: Tween(begin: 0.4, end: 1),
        duration: const Duration(milliseconds: 650),
        curve: Curves.elasticOut,
        builder: (context, v, enfant) => Transform.scale(scale: v, child: enfant),
        child: child,
      );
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

/// Une ligne d'exploit : case, texte, avancement.
class _LigneExploit extends StatelessWidget {
  final Exploit exploit;
  final Tableau tableau;
  final VoidCallback onTap;
  const _LigneExploit({required this.exploit, required this.tableau, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = parSymbole[exploit.symbole]!;
    final fait = tableau.gagne(e.symbole);
    final (f, o) = tableau.progresExploit(exploit);
    return InkWell(
      borderRadius: BorderRadius.circular(12),
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 7),
        child: Row(children: [
          CaseMini(element: e, gagne: fait, taille: 38),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr(exploit.texte),
                  style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.25)),
              const SizedBox(height: 5),
              Row(children: [
                Expanded(child: BarreProgres(valeur: f / o, hauteur: 5, couleur: fait ? vertSucces : couleurEtoiles)),
                const SizedBox(width: 8),
                if (fait)
                  const Icon(Icons.check_circle_rounded, size: 16, color: vertSucces)
                else
                  Text('${nombre(f)}/${nombre(o)}', style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: p.texteDiscret)),
              ]),
            ]),
          ),
        ]),
      ),
    );
  }
}

const Color vertSucces = Color(0xFF12A37F);

/// Une case du grand tableau. Gagnée : pleine, couleur de sa famille. À gagner : en filigrane ;
/// zoomée, elle montre son prix (ou une étoile pour un légendaire).
class _Case extends StatelessWidget {
  final ElementChimique element;
  final bool gagne, detail, prochain;
  final double taille;
  final VoidCallback onTap;
  const _Case({
    required this.element,
    required this.gagne,
    required this.taille,
    required this.detail,
    required this.prochain,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final c = taille;
    final legendaire = estLegendaire(e.symbole);
    final encre = gagne ? _encrePleine(e) : _encreTeinte(context, e.couleur).withValues(alpha: 0.55);
    Border? bord;
    if (legendaire) {
      bord = Border.all(color: couleurEtoiles.withValues(alpha: gagne ? 1 : 0.85), width: c * 0.06);
    } else if (!gagne) {
      bord = Border.all(color: prochain ? e.couleur : p.bordure, width: prochain ? c * 0.07 : 0.7);
    }
    return Semantics(
      button: true,
      label: '${e.nom}, ${gagne ? tr('à toi') : (legendaire ? tr(exploitDe[e.symbole]!.texte) : trv('{n} atomes', {'n': nombre(prix(e))}))}',
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          decoration: BoxDecoration(
            color: gagne ? null : e.couleur.withValues(alpha: estSombre(context) ? 0.13 : 0.08),
            gradient: gagne
                ? LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [Color.lerp(e.couleur, Colors.white, 0.18)!, e.couleur])
                : null,
            borderRadius: BorderRadius.circular(c * 0.2),
            border: bord,
          ),
          child: Stack(children: [
            if (detail)
              Positioned(
                left: c * 0.08,
                top: c * 0.05,
                child: Text('${e.z}', style: police(policeTexte, taille: c * 0.16, graisse: FontWeight.w700, couleur: encre)),
              ),
            if (detail && legendaire)
              Positioned(
                right: c * 0.06,
                top: c * 0.05,
                child: Icon(Icons.star_rounded, size: c * 0.2, color: gagne ? Colors.white : couleurEtoiles),
              ),
            Align(
              alignment: detail ? const Alignment(0, -0.12) : Alignment.center,
              child: Text(e.symbole,
                  style: police(policeTitres, taille: c * (detail ? 0.36 : 0.44), graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
            ),
            if (detail)
              Positioned(
                left: 1,
                right: 1,
                bottom: c * 0.07,
                child: Text(
                    gagne ? e.nom : (legendaire ? tr('exploit') : nombre(prix(e))),
                    textAlign: TextAlign.center,
                    maxLines: 1,
                    overflow: TextOverflow.clip,
                    style: police(policeTexte, taille: c * 0.12, graisse: FontWeight.w700, couleur: encre)),
              ),
          ]),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ détail d'une case

void ouvrirCase(BuildContext context, ElementChimique e) {
  final p = palette(context);
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.carte,
    builder: (context) => ListenableBuilder(
      listenable: habitude,
      builder: (context, _) => SafeArea(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.88),
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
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
    final legendaire = estLegendaire(e.symbole);
    final le = t.gagnes[e.symbole];
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _GrandeCase(element: e, gagne: gagne),
        const SizedBox(width: 16),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(e.nom, style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1)),
            const SizedBox(height: 6),
            Row(children: [
              Container(width: 10, height: 10, decoration: BoxDecoration(color: e.couleur, borderRadius: BorderRadius.circular(3))),
              const SizedBox(width: 6),
              Flexible(
                child: Text(tr(nomsCategories[e.categorie]!),
                    style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: _encreTeinte(context, e.couleur))),
              ),
            ]),
            const SizedBox(height: 8),
            Text(e.usage, style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.35)),
            if (le != null) ...[
              const SizedBox(height: 6),
              Text(trv('Gagné le {date}', {'date': dateLongue(DateTime.parse(le))}),
                  style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
            ],
          ]),
        ),
      ]),
      const SizedBox(height: 18),
      if (legendaire) _blocExploit(context, t, e, gagne) else if (!gagne) _blocPrix(context, t, e),
    ]);
  }

  Widget _blocExploit(BuildContext context, Tableau t, ElementChimique e, bool gagne) {
    final p = palette(context);
    final x = exploitDe[e.symbole]!;
    final (f, o) = t.progresExploit(x);
    return _CarteCouleur(
      couleur: couleurEtoiles,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          const Icon(Icons.star_rounded, color: couleurEtoiles, size: 22),
          const SizedBox(width: 6),
          Text(tr('Élément légendaire'), style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 6),
        Text(tr(x.texte), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.25)),
        const SizedBox(height: 10),
        BarreProgres(valeur: f / o, couleur: gagne ? vertSucces : couleurEtoiles),
        const SizedBox(height: 6),
        Text(
            gagne
                ? tr('Exploit réussi !')
                : (x.compteur == Compteur.moyenneMois
                    ? trv('Ce mois-ci : {m} points de moyenne sur {n} parties (20 parties au moins).',
                        {'m': '$f', 'n': '${t.partiesDuMois}'})
                    : '${nombre(f)} / ${nombre(o)}'),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.35)),
      ]),
    );
  }

  Widget _blocPrix(BuildContext context, Tableau t, ElementChimique e) {
    final p = palette(context);
    final reste = t.resteAtomes(e);
    final estProchain = t.prochain == e;
    final jours = (reste / atomesParJourRegulier).ceil();
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: p.fond, borderRadius: BorderRadius.circular(18)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          const IconeAtome(taille: 20),
          const SizedBox(width: 8),
          Text(trv('Prix : {n} atomes', {'n': nombre(prix(e))}),
              style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
        ]),
        const SizedBox(height: 8),
        if (estProchain) ...[
          BarreProgres(valeur: progresProchain(t), couleur: e.couleur),
          const SizedBox(height: 8),
        ],
        Text(
            estProchain
                ? trv('C’est le prochain : encore {n} atomes.', {'n': nombre(reste)})
                : trv('Encore {n} atomes en comptant les éléments avant lui (environ {j} jours en venant chaque jour).',
                    {'n': nombre(reste), 'j': nombre(jours)}),
            style: police(policeTexte, taille: 13.5, couleur: p.texte, hauteur: 1.4)),
        const SizedBox(height: 6),
        Text(tr('Une fiche lue : 10 atomes · un jeu du jour : jusqu’à 20 · un mot trouvé : 2.'),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.35)),
      ]),
    );
  }
}

/// Grande case de la feuille de détail.
class _GrandeCase extends StatelessWidget {
  final ElementChimique element;
  final bool gagne;
  const _GrandeCase({required this.element, required this.gagne});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final legendaire = estLegendaire(e.symbole);
    final encre = gagne ? _encrePleine(e) : _encreTeinte(context, e.couleur).withValues(alpha: 0.6);
    const taille = 116.0;
    return Container(
      width: taille,
      height: taille,
      padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(22),
        color: gagne ? null : Color.alphaBlend(e.couleur.withValues(alpha: 0.08), p.fond),
        gradient: gagne
            ? LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [Color.lerp(e.couleur, Colors.white, 0.25)!, e.couleur, Color.lerp(e.couleur, Colors.black, 0.2)!])
            : null,
        border: legendaire
            ? Border.all(color: couleurEtoiles, width: 3)
            : (gagne ? null : Border.all(color: p.bordure, width: 1.5)),
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Text('${e.z}', style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: encre)),
          const Spacer(),
          if (legendaire) Icon(Icons.star_rounded, size: 16, color: gagne ? Colors.white : couleurEtoiles),
        ]),
        const Spacer(),
        Text(e.symbole, style: police(policeTitres, taille: 44, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
        const SizedBox(height: 2),
        Text(e.nom,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: police(policeTexte, taille: 11.5, graisse: FontWeight.w700, couleur: encre)),
      ]),
    );
  }
}
