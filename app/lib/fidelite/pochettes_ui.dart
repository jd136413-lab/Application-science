// Pochettes du tableau périodique (20/12/2026) : icône, carte d'élément « à collectionner », écran
// d'ouverture (3 cartes qui se retournent une à une, les rares brillent). Règles : tableau_periodique.dart.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../langues.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'ecran_tableau.dart' show ouvrirCase;
import 'elements.dart';
import 'habitude.dart';
import 'jeux/jeux_commun.dart' show BoutonJeu;
import 'journal.dart';
import 'nova.dart';
import 'raretes.dart';
import 'tableau_periodique.dart';

const Color violetPoussiere = Color(0xFF8A4CF0);

/// Couleurs d'une pochette selon son type (dégradé).
List<Color> couleursPochette(TypePochette t) => switch (t) {
      TypePochette.normale => const [bleuNova, roseNova],
      TypePochette.rare => const [Color(0xFF6A3CF0), Color(0xFFC24CF0)],
      TypePochette.labo => const [Color(0xFFFFD35A), Color(0xFFC98A00)],
    };

String nomPochette(Pochette p) => switch (p.type) {
      TypePochette.labo => tr('Pochette Laboratoire'),
      TypePochette.rare => tr('Pochette rare'),
      TypePochette.normale => p.deLaSemaine ? tr('Pochette de la semaine') : tr('Pochette'),
    };

/// D'où vient une pochette, en clair : « Pochette de la semaine », « Défi Lecteur · palier 3 »…
String texteOrigine(Pochette p) {
  final o = p.origine;
  if (o == 'semaine') return tr('Pochette de la semaine');
  if (o == 'bienvenue') return tr('Pochette de bienvenue');
  if (o == 'defis_semaine') return tr('Les 3 défis de la semaine réussis');
  final i = o.indexOf(':');
  if (i > 0) {
    final d = grandDefiDe[o.substring(0, i)];
    if (d != null) return trv('Défi « {d} » · palier {n}', {'d': tr(d.titre), 'n': o.substring(i + 1)});
  }
  return nomPochette(p);
}

/// Petite pochette dessinée (dégradé, coin plié, icône cadeau).
class IconePochette extends StatelessWidget {
  final double taille;
  final TypePochette type;
  const IconePochette({super.key, this.taille = 40, this.type = TypePochette.normale});

  @override
  Widget build(BuildContext context) {
    final c = couleursPochette(type);
    return Container(
      width: taille,
      height: taille,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(taille * 0.26),
        gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: c),
        boxShadow: [BoxShadow(color: c.last.withValues(alpha: 0.35), blurRadius: taille * 0.25, offset: Offset(0, taille * 0.06))],
      ),
      alignment: Alignment.center,
      child: Icon(type == TypePochette.labo ? Icons.science_rounded : Icons.redeem_rounded,
          color: type == TypePochette.labo ? const Color(0xFF3A2600) : Colors.white, size: taille * 0.56),
    );
  }
}

/// « ✦ 37 » : poussière d'étoile.
class Poussiere extends StatelessWidget {
  final String texte;
  final double taille;
  const Poussiere(this.texte, {super.key, this.taille = 14});

  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.auto_awesome_rounded, size: taille * 1.05, color: violetPoussiere),
        SizedBox(width: taille * 0.25),
        Text(texte, style: police(policeTexte, taille: taille, graisse: FontWeight.w800, couleur: violetPoussiere)),
      ]);
}

/// Pastille de rareté : point de couleur + nom.
class PastilleRarete extends StatelessWidget {
  final Rarete rarete;
  final double taille;
  const PastilleRarete(this.rarete, {super.key, this.taille = 12});

  @override
  Widget build(BuildContext context) {
    final c = couleursRaretes[rarete]!;
    final sombre = estSombre(context);
    return Container(
      padding: EdgeInsets.symmetric(horizontal: taille * 0.75, vertical: taille * 0.25),
      decoration: BoxDecoration(color: c.withValues(alpha: sombre ? 0.22 : 0.13), borderRadius: BorderRadius.circular(99)),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Container(width: taille * 0.6, height: taille * 0.6, decoration: BoxDecoration(color: c, shape: BoxShape.circle)),
        SizedBox(width: taille * 0.4),
        Text(tr(nomRarete(rarete)),
            style: police(policeTexte,
                taille: taille, graisse: FontWeight.w800, couleur: sombre ? Color.lerp(c, Colors.white, 0.35) : Color.lerp(c, Colors.black, 0.25))),
      ]),
    );
  }
}

Color encreSurFamille(ElementChimique e) =>
    categoriesClaires.contains(e.categorie) ? const Color(0xFF2A1A00) : Colors.white;

/// Carte « à collectionner » d'un élément : couleur de sa famille (dorée pour un artificiel), numéro,
/// symbole, nom, rareté. Les rares et plus brillent d'un halo de la couleur de leur rareté.
class CarteElement extends StatelessWidget {
  final ElementChimique element;
  final double largeur;
  final String? badge;
  final Color? couleurBadge;
  final bool estompee;
  const CarteElement({super.key, required this.element, this.largeur = 96, this.badge, this.couleurBadge, this.estompee = false});

  @override
  Widget build(BuildContext context) {
    final e = element;
    final r = rareteDe(e.z);
    final rc = couleursRaretes[r]!;
    final artificiel = r == Rarete.artificiel;
    final fond = artificiel ? const [Color(0xFFFFE08A), Color(0xFFC98A00)] : [Color.lerp(e.couleur, Colors.white, 0.18)!, e.couleur, Color.lerp(e.couleur, Colors.black, 0.18)!];
    final encre = artificiel ? const Color(0xFF2A1A00) : encreSurFamille(e);
    final w = largeur, h = largeur * 1.38;
    return Opacity(
      opacity: estompee ? 0.7 : 1,
      child: SizedBox(
        width: w,
        height: h + (badge != null ? 10 : 0),
        child: Stack(clipBehavior: Clip.none, children: [
          Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            height: h,
            child: Container(
              padding: EdgeInsets.all(w * 0.09),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(w * 0.15),
                gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: fond),
                border: Border.all(color: Colors.white, width: math.max(2, w * 0.032)),
                boxShadow: [
                  if (r.index >= Rarete.rare.index) BoxShadow(color: rc.withValues(alpha: 0.55), blurRadius: w * 0.24, spreadRadius: w * 0.02),
                  BoxShadow(color: Colors.black.withValues(alpha: 0.16), blurRadius: w * 0.14, offset: Offset(0, w * 0.06)),
                ],
              ),
              child: Column(children: [
                Row(children: [
                  Text('${e.z}', style: police(policeTexte, taille: w * 0.11, graisse: FontWeight.w800, couleur: encre)),
                  const Spacer(),
                  if (r.index >= Rarete.tresRare.index) Icon(Icons.star_rounded, size: w * 0.13, color: encre),
                ]),
                const Spacer(),
                Text(e.symbole, style: police(policeTitres, taille: w * 0.4, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
                const Spacer(),
                Text(e.nom,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: w * 0.11, graisse: FontWeight.w700, couleur: encre)),
                SizedBox(height: w * 0.04),
                Container(
                  padding: EdgeInsets.symmetric(horizontal: w * 0.07, vertical: w * 0.012),
                  decoration: BoxDecoration(color: Colors.white.withValues(alpha: 0.93), borderRadius: BorderRadius.circular(99)),
                  child: Text(tr(nomRarete(r)),
                      maxLines: 1,
                      style: police(policeTexte, taille: w * 0.088, graisse: FontWeight.w800, couleur: Color.lerp(rc, Colors.black, 0.2))),
                ),
              ]),
            ),
          ),
          if (badge != null)
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              child: Center(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2.5),
                  decoration: BoxDecoration(color: couleurBadge ?? roseNova, borderRadius: BorderRadius.circular(99)),
                  child: Text(badge!,
                      maxLines: 1, style: police(policeTexte, taille: 10, graisse: FontWeight.w800, couleur: Colors.white)),
                ),
              ),
            ),
        ]),
      ),
    );
  }
}

/// Dos d'une carte (avant d'être retournée).
class _DosCarte extends StatelessWidget {
  final double largeur;
  final TypePochette type;
  const _DosCarte({required this.largeur, required this.type});

  @override
  Widget build(BuildContext context) {
    final w = largeur, h = largeur * 1.38;
    return Padding(
      padding: const EdgeInsets.only(top: 10),
      child: Container(
        width: w,
        height: h,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(w * 0.15),
          gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: couleursPochette(type)),
          border: Border.all(color: Colors.white, width: math.max(2, w * 0.032)),
          boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.16), blurRadius: w * 0.14, offset: Offset(0, w * 0.06))],
        ),
        alignment: Alignment.center,
        child: Icon(Icons.auto_awesome_rounded, color: Colors.white.withValues(alpha: 0.9), size: w * 0.36),
      ),
    );
  }
}

// ------------------------------------------------------------------ ouverture

/// Ouvre l'écran des pochettes en attente (rien s'il n'y en a pas).
Future<void> ouvrirPochettes(BuildContext context) async {
  if (habitude.tableau.aOuvrir.isEmpty) return;
  await Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranPochette(), fullscreenDialog: true));
}

class EcranPochette extends StatefulWidget {
  const EcranPochette({super.key});

  @override
  State<EcranPochette> createState() => _EcranPochetteState();
}

class _EcranPochetteState extends State<EcranPochette> {
  Pochette? _pochette;
  List<Carte> _cartes = const [];
  int _retournees = 0;

  @override
  void initState() {
    super.initState();
    _pochette = habitude.tableau.aOuvrir.isEmpty ? null : habitude.tableau.aOuvrir.first;
  }

  void _ouvrir() {
    final p = _pochette;
    if (p == null || _cartes.isNotEmpty) return;
    final t = habitude.tableau;
    final cartes = t.ouvrir(cleJour(journal.maintenant()), p);
    habitude.apresTableau(t.gainOuverture);
    setState(() {
      _cartes = cartes;
      _retournees = 0;
    });
    // Les cartes se retournent une à une ; on peut aussi les toucher pour aller plus vite.
    for (var i = 0; i < cartes.length; i++) {
      Future.delayed(Duration(milliseconds: 450 + 650 * i), () {
        if (mounted && _cartes == cartes && _retournees <= i) setState(() => _retournees = i + 1);
      });
    }
  }

  void _suivante() {
    setState(() {
      _pochette = habitude.tableau.aOuvrir.isEmpty ? null : habitude.tableau.aOuvrir.first;
      _cartes = const [];
      _retournees = 0;
    });
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final po = _pochette;
    final t = habitude.tableau;
    final fini = _cartes.isNotEmpty && _retournees >= _cartes.length;
    final reste = t.aOuvrir.length;
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        leading: IconButton(icon: Icon(Icons.close_rounded, color: p.texte), tooltip: tr('Fermer'), onPressed: () => Navigator.of(context).maybePop()),
        title: Text(po == null ? '' : nomPochette(po), style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      body: SafeArea(
        child: po == null
            ? const SizedBox()
            : LayoutBuilder(builder: (context, c) {
                final largeurCarte = math.min(118.0, (c.maxWidth - 32 - 2 * 12) / 3);
                return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 24), children: [
                  if (texteOrigine(po) != nomPochette(po))
                    Text(texteOrigine(po), textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret)),
                  const SizedBox(height: 24),
                  if (_cartes.isEmpty) _fermee(context, po) else _ouverte(context, po, largeurCarte),
                  const SizedBox(height: 22),
                  if (fini) ..._resume(context),
                  const SizedBox(height: 18),
                  if (fini) ...[
                    if (reste > 0)
                      BoutonJeu(texte: tr('Pochette suivante ({n})', n: reste), icone: Icons.redeem_rounded, onPressed: _suivante)
                    else
                      BoutonJeu(texte: tr('Voir ma collection'), icone: Icons.grid_view_rounded, onPressed: () => Navigator.of(context).maybePop()),
                    const SizedBox(height: 8),
                    if (reste > 0)
                      BoutonJeu(texte: tr('Plus tard'), contour: true, onPressed: () => Navigator.of(context).maybePop()),
                  ],
                ]);
              }),
      ),
    );
  }

  Widget _fermee(BuildContext context, Pochette po) {
    final p = palette(context);
    return Column(children: [
      GestureDetector(
        onTap: _ouvrir,
        child: TweenAnimationBuilder<double>(
          tween: Tween(begin: 0.9, end: 1),
          duration: const Duration(milliseconds: 900),
          curve: Curves.elasticOut,
          builder: (context, v, enfant) => Transform.scale(scale: v, child: enfant),
          child: Transform.rotate(angle: -0.06, child: IconePochette(taille: 170, type: po.type)),
        ),
      ),
      const SizedBox(height: 26),
      Text(tr('3 cartes t’attendent'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
      const SizedBox(height: 6),
      Text(
          switch (po.type) {
            TypePochette.labo => tr('Dedans : un élément artificiel que tu n’as pas encore.'),
            TypePochette.rare => tr('Une chance sur deux d’un nouvel élément très rare ou fugace.'),
            TypePochette.normale when po.origine == 'bienvenue' => tr('Dedans : 3 nouveaux éléments pour commencer.'),
            TypePochette.normale when habitude.tableau.chanceProchaine >= 100 => tr('Un nouvel élément est garanti dans celle-ci !'),
            TypePochette.normale => habitude.tableau.garantieDans <= 1
                ? tr('Chance d’un nouvel élément : {n} %', n: habitude.tableau.chanceProchaine)
                : '${tr('Chance d’un nouvel élément : {n} %', n: habitude.tableau.chanceProchaine)}\n'
                    '${tr('Garanti au plus tard dans {n} pochettes', n: habitude.tableau.garantieDans)}',
          },
          textAlign: TextAlign.center,
          style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.35)),
      const SizedBox(height: 22),
      BoutonJeu(texte: tr('Ouvrir'), icone: Icons.auto_awesome_rounded, onPressed: _ouvrir),
    ]);
  }

  Widget _ouverte(BuildContext context, Pochette po, double largeur) {
    return Row(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.end, children: [
      for (var i = 0; i < _cartes.length; i++) ...[
        if (i > 0) const SizedBox(width: 12),
        GestureDetector(
          onTap: () {
            if (i >= _retournees) {
              setState(() => _retournees = i + 1);
            } else {
              ouvrirCase(context, _cartes[i].element);
            }
          },
          child: _Retournement(
            visible: i < _retournees,
            dos: _DosCarte(largeur: largeur, type: po.type),
            face: CarteElement(
              element: _cartes[i].element,
              largeur: largeur,
              badge: _cartes[i].nouveau ? tr('NOUVEAU') : trv('DOUBLE · +{n}', {'n': '${_cartes[i].poussiere}'}),
              couleurBadge: _cartes[i].nouveau ? roseNova : palette(context).texte,
              estompee: !_cartes[i].nouveau,
            ),
          ),
        ),
      ],
    ]);
  }

  List<Widget> _resume(BuildContext context) {
    final p = palette(context);
    final nouveaux = _cartes.where((c) => c.nouveau).toList();
    final meilleure = _cartes.reduce((a, b) => b.rarete.index > a.rarete.index ? b : a);
    final pous = _cartes.fold<int>(0, (s, c) => s + c.poussiere);
    final titre = meilleure.rarete.index >= Rarete.tresRare.index && meilleure.nouveau
        ? switch (meilleure.rarete) {
            Rarete.artificiel => tr('Un élément artificiel !'),
            Rarete.fugace => tr('Un élément fugace !'),
            _ => tr('Un élément très rare !'),
          }
        : nouveaux.isEmpty
            ? tr('Que des doubles cette fois')
            : nouveaux.length == 1
                ? tr('Un nouvel élément !')
                : tr('{n} nouveaux éléments !', n: nouveaux.length);
    final mot = meilleure.rarete.index >= Rarete.tresRare.index && meilleure.nouveau
        ? tr(pourquoiRarete(meilleure.rarete))
        : null;
    return [
      Text(titre, textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
      if (mot != null) ...[
        const SizedBox(height: 6),
        Text(mot, textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.35)),
      ],
      if (pous > 0) ...[
        const SizedBox(height: 14),
        Container(
          padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
          child: Row(children: [
            Expanded(
              child: Text(tr('Les doubles deviennent de la poussière d’étoile, pour fabriquer les éléments qui te manquent.'),
                  style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
            ),
            const SizedBox(width: 10),
            Poussiere('+$pous', taille: 15),
          ]),
        ),
      ],
      const SizedBox(height: 6),
      Text(tr('Touche une carte pour lire sa fiche.'), textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
    ];
  }
}

/// Une carte qui se retourne (rotation autour de l'axe vertical).
class _Retournement extends StatelessWidget {
  final bool visible;
  final Widget dos, face;
  const _Retournement({required this.visible, required this.dos, required this.face});

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
        tween: Tween(end: visible ? 1 : 0),
        duration: const Duration(milliseconds: 520),
        curve: Curves.easeInOutCubic,
        builder: (context, v, _) {
          final face_ = v >= 0.5;
          final angle = face_ ? (1 - v) * math.pi : v * math.pi;
          return Transform(
            alignment: Alignment.center,
            transform: Matrix4.identity()
              ..setEntry(3, 2, 0.0012)
              ..rotateY(angle),
            child: face_ ? face : dos,
          );
        },
      );
}
