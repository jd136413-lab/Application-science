// Écran du tableau périodique des découvertes (maquette 129, 19/12/2026).
// Vue d'ensemble dans la vraie disposition (couleurs par famille chimique, cases verrouillées en
// filigrane), zoom au doigt, avancement, « le plus proche », fusions, et le détail de chaque case
// (comment l'obtenir). Les règles sont dans tableau_periodique.dart.

import 'package:flutter/material.dart';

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

// ------------------------------------------------------------------ aperçu (Mon parcours)

/// Petit tableau sans texte, pour « Mon parcours ».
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
  _PeintreApercu(this.t, this.bordure, this.sombre) : _empreinte = t.points;

  @override
  void paint(Canvas canvas, Size taille) {
    final c = tailleCase(taille.width);
    for (final e in elements) {
      final (li, co) = e.place;
      final r = RRect.fromRectAndRadius(rectCase(li, co, c), Radius.circular(c * 0.22));
      switch (t.niveau(e)) {
        case Niveau.verrouille:
          canvas.drawRRect(
              r.deflate(0.5),
              Paint()
                ..color = bordure
                ..style = PaintingStyle.stroke
                ..strokeWidth = 1);
        case Niveau.decouvert:
          canvas.drawRRect(r, Paint()..color = e.couleur.withValues(alpha: sombre ? 0.38 : 0.3));
        case Niveau.etudie:
          canvas.drawRRect(r, Paint()..color = e.couleur);
        case Niveau.maitrise:
          canvas.drawRRect(r, Paint()..color = e.couleur);
          canvas.drawRRect(
              r.deflate(c * 0.045),
              Paint()
                ..color = couleurEtoiles
                ..style = PaintingStyle.stroke
                ..strokeWidth = c * 0.09);
      }
    }
  }

  @override
  bool shouldRepaint(_PeintreApercu ancien) => ancien._empreinte != _empreinte || ancien.sombre != sombre;
}

// ------------------------------------------------------------------ l'écran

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
            final jour = cleJour(journal.maintenant());
            return ListView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
              children: [
                EnTeteEcran(
                  titre: tr('Tableau périodique'),
                  action: IconButton(
                    tooltip: tr('Comment ça marche ?'),
                    icon: Icon(Icons.help_outline_rounded, color: p.texte),
                    onPressed: () => _commentCaMarche(context),
                  ),
                ),
                const SizedBox(height: 12),
                _avancement(context, t),
                const SizedBox(height: 12),
                _grille(context, t, jour),
                const SizedBox(height: 10),
                _legendeNiveaux(context),
                const SizedBox(height: 14),
                _proche(context, t, jour),
                const SizedBox(height: 12),
                _fusions(context, t, jour),
                const SizedBox(height: 12),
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
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
          Text(texteAvancement(t.avancement),
              style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1)),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
                trv('{d} éléments découverts sur 118 · {m} maîtrisés',
                    {'d': '${t.nombreDecouverts}', 'm': '${t.nombreMaitrises}'}),
                style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.3)),
          ),
        ]),
        const SizedBox(height: 10),
        ClipRRect(
          borderRadius: BorderRadius.circular(5),
          child: SizedBox(
            height: 8,
            child: Stack(fit: StackFit.expand, children: [
              ColoredBox(color: p.pastille),
              FractionallySizedBox(
                alignment: Alignment.centerLeft,
                widthFactor: t.avancement.clamp(0.0, 1.0),
                child: const DecoratedBox(
                  decoration: BoxDecoration(gradient: LinearGradient(colors: [bleuNova, roseNova])),
                ),
              ),
            ]),
          ),
        ),
        const SizedBox(height: 8),
        Text(tr('Tout maîtriser demande environ deux ans et demi de visites presque quotidiennes.'),
            style: police(policeTexte, taille: 12, couleur: p.texteDiscret, hauteur: 1.35)),
      ]),
    );
  }

  Widget _grille(BuildContext context, Tableau t, String jour) {
    final p = palette(context);
    final prochain = t.prochainALire;
    final fusionsPretes = t.joursAvantFusion(jour) == 0 ? t.fusionsPossibles().toSet() : <String>{};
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
                        niveau: t.niveau(e),
                        taille: cs,
                        detail: _detail,
                        prochain: e == prochain,
                        fusionPrete: fusionsPretes.contains(e.symbole),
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
            child: Text(tr('Écarte deux doigts pour zoomer · touche une case'),
                style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
          ),
        ]),
      ]),
    );
  }

  Widget _legendeNiveaux(BuildContext context) {
    final p = palette(context);
    final exemple = parSymbole['Fe']!;
    Widget item(Niveau n, String texte) => Row(mainAxisSize: MainAxisSize.min, children: [
          CaseMini(element: exemple, niveau: n, taille: 20),
          const SizedBox(width: 5),
          Text(texte, style: police(policeTexte, taille: 12, graisse: FontWeight.w600, couleur: p.texteDiscret)),
        ]);
    return Wrap(alignment: WrapAlignment.center, spacing: 10, runSpacing: 8, children: [
      item(Niveau.verrouille, tr('à trouver')),
      item(Niveau.decouvert, tr('découvert')),
      item(Niveau.etudie, tr('étudié')),
      item(Niveau.maitrise, tr('maîtrisé')),
    ]);
  }

  Widget _proche(BuildContext context, Tableau t, String jour) {
    final p = palette(context);
    final proche = t.prochainProche(jour);
    final etude = t.enEtude;
    if (proche == null && etude == null) {
      return _CarteInfo(
        icone: Icons.emoji_events_rounded,
        couleur: couleurEtoiles,
        titre: tr('Tableau complet !'),
        texte: tr('Tu as maîtrisé les 118 éléments. Nova n’en revient pas.'),
      );
    }
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Text(tr('Le plus proche'), style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: p.texte)),
        if (proche != null) ...[
          const SizedBox(height: 10),
          _LigneElement(
            element: proche.$1,
            niveau: t.niveau(proche.$1),
            titre: proche.$1.nom,
            texte: '${tr(_infosVoie(proche.$2).$3)} · ${texteReste(proche)}',
            progres: _progresProche(t, proche),
            onTap: () => ouvrirCase(context, proche.$1),
          ),
        ],
        if (etude != null) ...[
          const SizedBox(height: 10),
          Builder(builder: (context) {
            final (fait, total) = t.progresNiveau(etude)!;
            final n = t.niveau(etude);
            return _LigneElement(
              element: etude,
              niveau: n,
              titre: etude.nom,
              texte: n == Niveau.decouvert
                  ? trv('En étude · {f} sur {t} rencontres', {'f': '$fait', 't': '$total'})
                  : trv('Vers la maîtrise · {f} sur {t} rencontres', {'f': '$fait', 't': '$total'}),
              progres: fait / total,
              onTap: () => ouvrirCase(context, etude),
            );
          }),
        ],
      ]),
    );
  }

  double? _progresProche(Tableau t, (ElementChimique, Voie, int) proche) {
    final (e, voie, reste) = proche;
    switch (voie) {
      case Voie.lecture:
        final s = seuilDecouvert(e);
        return (s - reste) / s;
      case Voie.noble:
        final s = joursNobles[e.symbole]!;
        return (s - reste) / s;
      case Voie.rare:
        final i = elementsRares.indexOf(e.symbole);
        final base = i == 0 ? 0 : eclatsPourRare(i - 1);
        final total = eclatsPourRare(i) - base;
        return ((t.eclats - base) / total).clamp(0.0, 1.0);
      case Voie.fusion:
        return (joursEntreFusions - reste) / joursEntreFusions;
    }
  }

  Widget _fusions(BuildContext context, Tableau t, String jour) {
    final p = palette(context);
    final possibles = t.fusionsPossibles();
    final attente = t.joursAvantFusion(jour);
    final creees = elements.where((e) => voieDe(e.symbole) == Voie.fusion && t.decouvert(e.symbole)).length;
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          const Icon(Icons.join_inner_rounded, color: bleuNova, size: 20),
          const SizedBox(width: 8),
          Expanded(
            child: Text(tr('Laboratoire de fusion'),
                style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          Text('$creees/${fusions.length}', style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 4),
        Text(
            possibles.isEmpty
                ? tr('Découvre d’autres éléments pour préparer une fusion.')
                : attente == 0
                    ? tr('Une fusion possible cette semaine : choisis-la.')
                    : tr('Prochaine fusion possible dans {n} jours.', n: attente),
            style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
        for (final s in possibles.take(3)) ...[
          const SizedBox(height: 10),
          _LigneFusion(cible: parSymbole[s]!, permise: attente == 0),
        ],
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

  void _commentCaMarche(BuildContext context) {
    final p = palette(context);
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      backgroundColor: p.carte,
      builder: (context) => SafeArea(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.85),
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Text(tr('Comment ça marche ?'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(height: 6),
              Text(tr('Chaque élément a trois niveaux : découvert, étudié, maîtrisé. Chaque visite fait avancer quelque chose.'),
                  style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.4)),
              const SizedBox(height: 14),
              for (final v in Voie.values) ...[
                _ExplicationVoie(voie: v),
                const SizedBox(height: 12),
              ],
              _ExplicationProgres(),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Une case du grand tableau.
class _Case extends StatelessWidget {
  final ElementChimique element;
  final Niveau niveau;
  final double taille;
  final bool detail, prochain, fusionPrete;
  final VoidCallback onTap;
  const _Case({
    required this.element,
    required this.niveau,
    required this.taille,
    required this.detail,
    required this.prochain,
    required this.fusionPrete,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final c = taille;
    final plein = niveau == Niveau.etudie || niveau == Niveau.maitrise;
    final encre = switch (niveau) {
      Niveau.verrouille => p.texteDiscret.withValues(alpha: 0.42),
      Niveau.decouvert => _encreTeinte(context, e.couleur),
      _ => _encrePleine(e),
    };
    Border? bord;
    if (niveau == Niveau.verrouille) {
      bord = Border.all(
          color: fusionPrete ? bleuNova : (prochain ? e.couleur.withValues(alpha: 0.8) : p.bordure),
          width: fusionPrete || prochain ? c * 0.07 : 0.8);
    } else if (niveau == Niveau.maitrise) {
      bord = Border.all(color: couleurEtoiles, width: c * 0.055);
    }
    return Semantics(
      button: true,
      label: '${e.nom}, ${tr(_nomNiveau(niveau))}',
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          decoration: BoxDecoration(
            color: switch (niveau) {
              Niveau.verrouille => Colors.transparent,
              Niveau.decouvert => e.couleur.withValues(alpha: estSombre(context) ? 0.3 : 0.2),
              _ => e.couleur,
            },
            gradient: plein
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
                child: Text('${e.z}', style: police(policeTexte, taille: c * 0.17, graisse: FontWeight.w700, couleur: encre)),
              ),
            Align(
              alignment: detail ? const Alignment(0, -0.1) : Alignment.center,
              child: Text(e.symbole,
                  style: police(policeTitres, taille: c * (detail ? 0.36 : 0.44), graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
            ),
            if (detail)
              Positioned(
                left: 1,
                right: 1,
                bottom: c * 0.07,
                child: Text(e.nom,
                    textAlign: TextAlign.center,
                    maxLines: 1,
                    overflow: TextOverflow.clip,
                    style: police(policeTexte, taille: c * 0.12, graisse: FontWeight.w600, couleur: encre)),
              ),
          ]),
        ),
      ),
    );
  }
}

String _nomNiveau(Niveau n) => switch (n) {
      Niveau.verrouille => 'à trouver',
      Niveau.decouvert => 'découvert',
      Niveau.etudie => 'étudié',
      Niveau.maitrise => 'maîtrisé',
    };

class _LigneElement extends StatelessWidget {
  final ElementChimique element;
  final Niveau niveau;
  final String titre, texte;
  final double? progres;
  final VoidCallback onTap;
  const _LigneElement(
      {required this.element, required this.niveau, required this.titre, required this.texte, this.progres, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(14),
      child: Row(children: [
        CaseMini(element: element, niveau: niveau == Niveau.verrouille ? Niveau.decouvert : niveau, taille: 46),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Text(titre, style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 2),
            Text(texte, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
            if (progres != null) ...[
              const SizedBox(height: 6),
              ClipRRect(
                borderRadius: BorderRadius.circular(3),
                child: LinearProgressIndicator(
                  value: progres!.clamp(0.0, 1.0),
                  minHeight: 5,
                  color: element.couleur,
                  backgroundColor: p.pastille,
                ),
              ),
            ],
          ]),
        ),
        Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
      ]),
    );
  }
}

class _LigneFusion extends StatelessWidget {
  final ElementChimique cible;
  final bool permise;
  const _LigneFusion({required this.cible, required this.permise});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final (a, b) = fusions[cible.symbole]!;
    final t = habitude.tableau;
    Widget plus(String x) => Padding(
        padding: const EdgeInsets.symmetric(horizontal: 4),
        child: Text(x, style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texteDiscret)));
    return Row(children: [
      CaseMini(element: parSymbole[a]!, niveau: t.niveau(parSymbole[a]!), taille: 34),
      plus('+'),
      CaseMini(element: parSymbole[b]!, niveau: t.niveau(parSymbole[b]!), taille: 34),
      plus('→'),
      CaseMini(element: cible, niveau: Niveau.verrouille, taille: 34),
      const SizedBox(width: 8),
      Expanded(
        child: Text(cible.nom,
            maxLines: 1, overflow: TextOverflow.ellipsis, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte)),
      ),
      FilledButton(
        onPressed: permise ? () => lancerFusion(context, cible) : null,
        style: FilledButton.styleFrom(
          backgroundColor: bleuNova,
          foregroundColor: Colors.white,
          visualDensity: VisualDensity.compact,
          shape: const StadiumBorder(),
          textStyle: police(policeTexte, taille: 13, graisse: FontWeight.w800),
        ),
        child: Text(tr('Fusionner')),
      ),
    ]);
  }
}

class _CarteInfo extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String titre, texte;
  const _CarteInfo({required this.icone, required this.couleur, required this.titre, required this.texte});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
          color: Color.alphaBlend(couleur.withValues(alpha: estSombre(context) ? 0.14 : 0.1), p.carte),
          borderRadius: BorderRadius.circular(18)),
      child: Row(children: [
        Icon(icone, color: couleur, size: 28),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(titre, style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
            Text(texte, style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
          ]),
        ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ explications

(IconData, Color, String, String) _infosVoie(Voie v) => switch (v) {
      Voie.lecture => (
          Icons.menu_book_rounded,
          const Color(0xFF12A37F),
          'Par la lecture',
          'Chaque fiche lue fait découvrir le prochain élément du tableau. Une fiche qui cite un élément par son nom le fait découvrir tout de suite.'
        ),
      Voie.noble => (
          Icons.local_fire_department_rounded,
          const Color(0xFFFF7A1A),
          'Par la fidélité',
          'Les gaz nobles arrivent après 3, 7, 30, 100 et 365 jours actifs au total. Ces jours ne se perdent jamais.'
        ),
      Voie.rare => (
          Icons.diamond_rounded,
          couleurEtoiles,
          'Éléments rares',
          'Les fiches importantes donnent des éclats : 1 pour 3 étoiles, 2 pour 4 étoiles, 4 pour 5 étoiles. Les éclats révèlent l’or, le platine et 12 autres raretés.'
        ),
      Voie.fusion => (
          Icons.join_inner_rounded,
          bleuNova,
          'Par fusion',
          'Les éléments artificiels se créent en fusionnant deux éléments découverts : leurs numéros atomiques s’additionnent, comme dans les vrais laboratoires. Une fusion par semaine.'
        ),
    };

class _ExplicationVoie extends StatelessWidget {
  final Voie voie;
  final String? texte;
  const _ExplicationVoie({required this.voie, this.texte});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final (icone, couleur, titre, explication) = _infosVoie(voie);
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: couleur.withValues(alpha: estSombre(context) ? 0.14 : 0.08), borderRadius: BorderRadius.circular(16)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icone, color: couleur, size: 22),
        const SizedBox(width: 10),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr(titre), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 2),
            Text(texte ?? tr(explication), style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.4)),
          ]),
        ),
      ]),
    );
  }
}

class _ExplicationProgres extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: p.fond, borderRadius: BorderRadius.circular(16)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(Icons.trending_up_rounded, color: p.texte, size: 22),
        const SizedBox(width: 10),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Étudier et maîtriser'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 2),
            Text(
                tr('Les « 3 du jour » terminées et chaque jeu du jour donnent une rencontre à un élément déjà découvert (le moins avancé d’abord). Plus l’atome est lourd, plus il faut de rencontres.'),
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.4)),
          ]),
        ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ détail d'une case

/// Feuille de détail d'un élément : niveau, progression, comment l'obtenir.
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
    final n = t.niveau(e);
    final voie = voieDe(e.symbole);
    final jour = cleJour(journal.maintenant());
    final decouvertLe = t.decouvertLe[e.symbole];
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _GrandeCase(element: e, niveau: n),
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
            if (decouvertLe != null) ...[
              const SizedBox(height: 6),
              Text(trv('Découvert le {date}', {'date': dateLongue(DateTime.parse(decouvertLe))}),
                  style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
            ],
          ]),
        ),
      ]),
      const SizedBox(height: 18),
      _Etapes(element: e, niveau: n),
      const SizedBox(height: 16),
      if (n == Niveau.verrouille)
        _ExplicationVoie(voie: voie, texte: _commentObtenir(e, t, jour))
      else if (n != Niveau.maitrise)
        _ExplicationVoie(
          voie: voie,
          texte: tr('Les « 3 du jour » terminées, les jeux du jour et les fiches qui le citent le font progresser.'),
        )
      else
        _CarteInfo(
          icone: Icons.workspace_premium_rounded,
          couleur: couleurEtoiles,
          titre: tr('Maîtrisé'),
          texte: tr('Bravo : cet élément n’a plus de secret pour toi.'),
        ),
      if (voie == Voie.fusion && n == Niveau.verrouille) ...[
        const SizedBox(height: 14),
        _BlocFusion(element: e, jour: jour),
      ],
    ]);
  }

  String _commentObtenir(ElementChimique e, Tableau t, String jour) {
    switch (voieDe(e.symbole)) {
      case Voie.lecture:
        var reste = 0;
        for (final x in elements) {
          if (x.z > e.z) break;
          if (voieDe(x.symbole) == Voie.lecture) reste += (seuilDecouvert(x) - t.r(x.symbole)).clamp(0, 99);
        }
        return '${tr('Chaque fiche lue fait découvrir le prochain élément du tableau.')} '
            '${reste <= 1 ? tr('C’est le prochain : encore une fiche.') : tr('Encore environ {n} fiches.', n: reste)} '
            '${trv('Une fiche qui parle du {nom} le fait découvrir tout de suite.', {'nom': e.nomFr.toLowerCase()})}';
      case Voie.noble:
        return trv('Il arrive après {j} jours actifs au total (tu en es à {k}). Ces jours ne se perdent jamais.',
            {'j': '${joursNobles[e.symbole]}', 'k': '${t.joursActifs}'});
      case Voie.rare:
        final i = elementsRares.indexOf(e.symbole);
        return trv('Élément rare : lis des fiches importantes (3 étoiles ou plus) pour gagner des éclats. Encore {n} éclats pour celui-ci (tu en as {e}).',
            {'n': '${eclatsPourRare(i) - t.eclats}', 'e': '${t.eclats}'});
      case Voie.fusion:
        final (a, b) = fusions[e.symbole]!;
        return trv('Fusion de deux noyaux : {a} ({za}) + {b} ({zb}) = {nom} ({z}). Une fusion par semaine au plus.', {
          'a': parSymbole[a]!.nom,
          'za': '${parSymbole[a]!.z}',
          'b': parSymbole[b]!.nom,
          'zb': '${parSymbole[b]!.z}',
          'nom': e.nom,
          'z': '${e.z}',
        });
    }
  }
}

/// Grande case de la feuille de détail (comme la maquette : « Sc » doré).
class _GrandeCase extends StatelessWidget {
  final ElementChimique element;
  final Niveau niveau;
  const _GrandeCase({required this.element, required this.niveau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final e = element;
    final plein = niveau == Niveau.etudie || niveau == Niveau.maitrise;
    final encre = switch (niveau) {
      Niveau.verrouille => p.texteDiscret.withValues(alpha: 0.5),
      Niveau.decouvert => _encreTeinte(context, e.couleur),
      _ => _encrePleine(e),
    };
    const taille = 116.0;
    return Container(
      width: taille,
      height: taille,
      padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(22),
        color: niveau == Niveau.verrouille
            ? p.fond
            : (niveau == Niveau.decouvert ? e.couleur.withValues(alpha: estSombre(context) ? 0.3 : 0.18) : null),
        gradient: plein
            ? LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [Color.lerp(e.couleur, Colors.white, 0.25)!, e.couleur, Color.lerp(e.couleur, Colors.black, 0.2)!])
            : null,
        border: niveau == Niveau.verrouille
            ? Border.all(color: p.bordure, width: 1.5)
            : niveau == Niveau.maitrise
                ? Border.all(color: couleurEtoiles, width: 3)
                : null,
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Text('${e.z}', style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: encre)),
          const Spacer(),
          for (var i = 1; i <= 3; i++)
            Icon(Icons.star_rounded,
                size: 12, color: niveau.index >= i ? (plein ? Colors.white : couleurEtoiles) : encre.withValues(alpha: 0.3)),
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

/// Les trois niveaux, avec la progression vers le suivant.
class _Etapes extends StatelessWidget {
  final ElementChimique element;
  final Niveau niveau;
  const _Etapes({required this.element, required this.niveau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = habitude.tableau;
    final prog = t.progresNiveau(element);
    Widget etape(Niveau n, String texte) {
      final fait = niveau.index >= n.index;
      final enCours = niveau.index == n.index - 1;
      return Expanded(
        child: Column(children: [
          Row(children: [
            Expanded(
              child: ClipRRect(
                borderRadius: BorderRadius.circular(3),
                child: LinearProgressIndicator(
                  value: fait ? 1 : (enCours && prog != null ? prog.$1 / prog.$2 : 0),
                  minHeight: 6,
                  color: n == Niveau.maitrise ? couleurEtoiles : element.couleur,
                  backgroundColor: p.pastille,
                ),
              ),
            ),
          ]),
          const SizedBox(height: 6),
          Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            if (fait) Icon(Icons.check_rounded, size: 14, color: p.texte),
            Flexible(
              child: Text(texte,
                  overflow: TextOverflow.ellipsis,
                  style: police(policeTexte, taille: 12.5, graisse: fait ? FontWeight.w800 : FontWeight.w600, couleur: fait ? p.texte : p.texteDiscret)),
            ),
          ]),
        ]),
      );
    }

    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Row(children: [
        etape(Niveau.decouvert, tr('découvert')),
        const SizedBox(width: 6),
        etape(Niveau.etudie, tr('étudié')),
        const SizedBox(width: 6),
        etape(Niveau.maitrise, tr('maîtrisé')),
      ]),
      if (prog != null && niveau != Niveau.verrouille) ...[
        const SizedBox(height: 8),
        Text(trv('{f} sur {t} rencontres pour le niveau suivant', {'f': '${prog.$1}', 't': '${prog.$2}'}),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
      ],
    ]);
  }
}

class _BlocFusion extends StatelessWidget {
  final ElementChimique element;
  final String jour;
  const _BlocFusion({required this.element, required this.jour});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = habitude.tableau;
    final (a, b) = fusions[element.symbole]!;
    final manquants = [a, b].where((s) => !t.decouvert(s)).map((s) => parSymbole[s]!.nom).toList();
    final attente = t.joursAvantFusion(jour);
    final pret = manquants.isEmpty && attente == 0;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
        CaseMini(element: parSymbole[a]!, niveau: t.niveau(parSymbole[a]!), taille: 48),
        Padding(
            padding: const EdgeInsets.symmetric(horizontal: 10),
            child: Text('+', style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texteDiscret))),
        CaseMini(element: parSymbole[b]!, niveau: t.niveau(parSymbole[b]!), taille: 48),
        Padding(
            padding: const EdgeInsets.symmetric(horizontal: 10),
            child: Text('→', style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texteDiscret))),
        CaseMini(element: element, niveau: Niveau.verrouille, taille: 48),
      ]),
      const SizedBox(height: 12),
      if (manquants.isNotEmpty)
        Text(trv('Il te manque : {liste}', {'liste': manquants.join(', ')}),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texteDiscret))
      else if (attente > 0)
        Text(tr('Prochaine fusion possible dans {n} jours.', n: attente),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texteDiscret)),
      if (pret)
        SizedBox(
          height: 50,
          child: FilledButton.icon(
            onPressed: () {
              Navigator.of(context).pop();
              lancerFusion(context, element);
            },
            style: FilledButton.styleFrom(
              backgroundColor: bleuNova,
              foregroundColor: Colors.white,
              shape: const StadiumBorder(),
              textStyle: police(policeTexte, taille: 15.5, graisse: FontWeight.w800),
            ),
            icon: const Icon(Icons.join_inner_rounded),
            label: Text(tr('Lancer la fusion')),
          ),
        ),
    ]);
  }
}

// ------------------------------------------------------------------ fusion animée

/// Lance la fusion : petite animation (les deux noyaux se rejoignent, éclair), puis le nouvel élément.
Future<void> lancerFusion(BuildContext context, ElementChimique cible) async {
  final ev = habitude.fusionner(cible.symbole);
  if (ev == null) return;
  await showDialog<void>(
    context: context,
    barrierColor: Colors.black54,
    builder: (context) => _DialogueFusion(cible: cible),
  );
}

class _DialogueFusion extends StatefulWidget {
  final ElementChimique cible;
  const _DialogueFusion({required this.cible});

  @override
  State<_DialogueFusion> createState() => _DialogueFusionState();
}

class _DialogueFusionState extends State<_DialogueFusion> with SingleTickerProviderStateMixin {
  late final AnimationController _a = AnimationController(vsync: this, duration: const Duration(milliseconds: 1500))..forward();

  @override
  void dispose() {
    _a.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final (sa, sb) = fusions[widget.cible.symbole]!;
    final t = habitude.tableau;
    return Dialog(
      backgroundColor: p.carte,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(26)),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 24, 20, 16),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          SizedBox(
            height: 130,
            child: AnimatedBuilder(
              animation: _a,
              builder: (context, _) {
                final v = _a.value;
                final rapproche = Curves.easeInCubic.transform((v / 0.5).clamp(0.0, 1.0));
                final eclair = v < 0.5 ? 0.0 : (1 - ((v - 0.5) / 0.25 - 1).abs()).clamp(0.0, 1.0);
                final apparition = Curves.easeOutBack.transform(((v - 0.6) / 0.4).clamp(0.0, 1.0));
                return Stack(alignment: Alignment.center, children: [
                  if (v < 0.55) ...[
                    Transform.translate(
                      offset: Offset(-90 * (1 - rapproche), 0),
                      child: CaseMini(element: parSymbole[sa]!, niveau: t.niveau(parSymbole[sa]!), taille: 48),
                    ),
                    Transform.translate(
                      offset: Offset(90 * (1 - rapproche), 0),
                      child: CaseMini(element: parSymbole[sb]!, niveau: t.niveau(parSymbole[sb]!), taille: 48),
                    ),
                  ],
                  Container(
                    width: 40 + 100 * eclair,
                    height: 40 + 100 * eclair,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: RadialGradient(colors: [
                        Colors.white.withValues(alpha: eclair),
                        couleurEtoiles.withValues(alpha: eclair * 0.6),
                        couleurEtoiles.withValues(alpha: 0),
                      ]),
                    ),
                  ),
                  // Halo doux qui reste derrière le nouvel élément.
                  Container(
                    width: 130 * apparition,
                    height: 130 * apparition,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: RadialGradient(colors: [
                        widget.cible.couleur.withValues(alpha: 0.35),
                        widget.cible.couleur.withValues(alpha: 0),
                      ]),
                    ),
                  ),
                  Transform.scale(
                    scale: apparition,
                    // Montré en couleur pleine pour la révélation (il commence au niveau « découvert »).
                    child: CaseMini(element: widget.cible, niveau: Niveau.etudie, taille: 84),
                  ),
                ]);
              },
            ),
          ),
          const SizedBox(height: 12),
          Text(trv('Nouvel élément : {nom}', {'nom': widget.cible.nom}),
              textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
          const SizedBox(height: 6),
          Text(
              trv('{a} + {b} : {z} protons. {usage}.', {
                'a': parSymbole[sa]!.nom,
                'b': parSymbole[sb]!.nom,
                'z': '${widget.cible.z}',
                'usage': widget.cible.usage,
              }),
              textAlign: TextAlign.center,
              style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.4)),
          const SizedBox(height: 16),
          SizedBox(
            width: double.infinity,
            height: 48,
            child: FilledButton(
              onPressed: () => Navigator.of(context).pop(),
              style: FilledButton.styleFrom(backgroundColor: p.encre, foregroundColor: p.surEncre, shape: const StadiumBorder()),
              child: Text(tr('Super !')),
            ),
          ),
        ]),
      ),
    );
  }
}
