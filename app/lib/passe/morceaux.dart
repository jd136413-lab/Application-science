// Les morceaux d'une page de l'onglet « Passé » (28/12/2026). Une forme = un dessin ; chacun s'adapte à la longueur des
// textes, à la largeur de l'écran, à la taille d'écriture du téléphone et aux langues écrites de droite à gauche.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../etat.dart';
import '../nombres.dart';
import '../reglages.dart';
import '../texte_article.dart';
import '../widgets.dart';
import 'bilan.dart';

/// Fond et texte d'un ton, lisibles en clair et en sombre.
(Color, Color) couleursTon(BuildContext context, Ton t) {
  final s = estSombre(context);
  final p = palette(context);
  return switch (t) {
    Ton.bon => s ? (const Color(0xFF0E3A2D), const Color(0xFF86EBCB)) : (const Color(0xFFDDF5EA), const Color(0xFF0A5A42)),
    Ton.moyen => s ? (const Color(0xFF43300C), const Color(0xFFFFD68A)) : (const Color(0xFFFFEBCB), const Color(0xFF6E4300)),
    Ton.mauvais => s ? (const Color(0xFF46151D), const Color(0xFFFFB0B8)) : (const Color(0xFFFBE0E3), const Color(0xFF8F1F2E)),
    Ton.neutre => (p.carte, p.texte),
  };
}

double _contraste(Color c) => 1.05 / (c.computeLuminance() + .05);

/// Couleur du domaine, assombrie juste assez pour porter du texte blanc.
Color fondLisible(Color c) {
  var t = 0.0;
  while (_contraste(Color.lerp(c, Colors.black, t)!) < 4.8 && t < .9) {
    t += .02;
  }
  return Color.lerp(c, Colors.black, t)!;
}

/// Un morceau, avec son titre, dans sa carte.
class VueMorceau extends StatelessWidget {
  final Morceau m;

  /// Couleur du domaine, lisible sur la carte.
  final Color couleur;
  const VueMorceau(this.m, {super.key, required this.couleur});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final corps = switch (m.forme) {
      'etapes' => _etapes(context),
      'liste' => _liste(context),
      'fiche' => _fiche(context),
      'chiffres' => _chiffres(context),
      'barres' => _barres(context),
      'parts' => _parts(context),
      'colonnes' => _colonnes(context),
      'classement' => _classement(context),
      'score' => _score(context),
      'jauge' => _jauge(context),
      'courbe' => _courbe(context),
      'citation' => _citation(context),
      'personnes' => _personnes(context),
      'lieux' => _lieux(context),
      'alerte' => _alerte(context),
      'mots' => _mots(context),
      _ => _t(context, m.texte, taille: 15.5),
    };
    final titre = m.titre.isEmpty
        ? null
        : TexteArticle(m.titre, style: police(policeTitres, taille: 18, graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.2));
    // Ces formes ont déjà leurs propres fonds : pas de carte autour.
    final nu = m.forme == 'colonnes' || m.forme == 'alerte' || (m.forme == 'chiffres' && m.elements.length > 1);
    final contenu = Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (titre != null) ...[
        nu ? Padding(padding: const EdgeInsetsDirectional.only(start: 4), child: titre) : titre,
        SizedBox(height: nu ? 8 : 10),
      ],
      corps,
      if (m.texte.isNotEmpty && !const {'texte', 'citation', 'alerte', 'jauge'}.contains(m.forme)) ...[
        const SizedBox(height: 10),
        Padding(padding: EdgeInsets.symmetric(horizontal: nu ? 4 : 0), child: _t(context, m.texte, discret: true, taille: 14)),
      ],
    ]);
    if (nu) return contenu;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 15, 16, 16),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
      child: contenu,
    );
  }

  // ------------------------------------------------------------------ outils

  Widget _t(BuildContext context, String texte,
      {double taille = 15, bool gras = false, bool discret = false, Color? couleur, TextAlign? align, double hauteur = 1.4, String? pol}) {
    final p = palette(context);
    return TexteArticle(texte,
        textAlign: align,
        style: police(pol ?? policeTexte,
            taille: taille,
            graisse: gras ? FontWeight.w800 : FontWeight.w500,
            couleur: couleur ?? (discret ? p.texteDiscret : p.texte),
            hauteur: hauteur));
  }

  Color get _pale => couleur.withValues(alpha: .16);

  /// Le titre puis le détail, l'un sous l'autre.
  Widget _deux(BuildContext context, ElementBilan e) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        if (e.titre.isNotEmpty) _t(context, e.titre, gras: true, hauteur: 1.3),
        if (e.valeur.isNotEmpty) _t(context, e.valeur, gras: true, couleur: couleur, hauteur: 1.3),
        if (e.detail.isNotEmpty) ...[
          if (e.titre.isNotEmpty) const SizedBox(height: 1),
          _t(context, e.detail, taille: 14, discret: e.titre.isNotEmpty || e.valeur.isNotEmpty),
        ],
        for (final l in e.lignes) _t(context, l, taille: 14, discret: true),
      ]);

  double _largeurTexte(BuildContext context, String t, TextStyle style) {
    final peintre = TextPainter(
        text: TextSpan(text: texteDansLaLangue(t), style: style),
        textDirection: Directionality.of(context),
        textScaler: MediaQuery.textScalerOf(context),
        maxLines: 1)
      ..layout();
    final l = peintre.width;
    peintre.dispose();
    return l;
  }

  // ------------------------------------------------------------------ formes

  Widget _etapes(BuildContext context) {
    final p = palette(context);
    final n = m.elements.length;
    Widget pastille(ElementBilan e) => switch (e.etat) {
          'attente' => Container(
              width: 16,
              height: 16,
              decoration: BoxDecoration(color: p.carte, shape: BoxShape.circle, border: Border.all(color: p.texteDiscret, width: 2.5))),
          'rate' => Container(
              width: 18,
              height: 18,
              decoration: const BoxDecoration(color: Color(0xFFD64550), shape: BoxShape.circle),
              child: const Icon(Icons.close_rounded, size: 13, color: Colors.white)),
          'ici' => Container(
              width: 26,
              height: 26,
              alignment: Alignment.center,
              decoration: BoxDecoration(color: couleur.withValues(alpha: .28), shape: BoxShape.circle),
              child: Container(width: 14, height: 14, decoration: BoxDecoration(color: couleur, shape: BoxShape.circle))),
          _ => Container(width: 14, height: 14, decoration: BoxDecoration(color: couleur, shape: BoxShape.circle)),
        };
    return Column(children: [
      for (var i = 0; i < n; i++)
        IntrinsicHeight(
          child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            SizedBox(
              width: 26,
              child: Stack(alignment: Alignment.topCenter, children: [
                if (n > 1)
                  Positioned(
                      top: i == 0 ? 12 : 0,
                      bottom: i == n - 1 ? null : 0,
                      height: i == n - 1 ? 12 : null,
                      child: Container(width: 2.5, color: p.bordure)),
                Padding(
                    padding: EdgeInsets.only(top: m.elements[i].etat == 'ici' ? 0 : (m.elements[i].etat == 'rate' ? 3 : 5)),
                    child: pastille(m.elements[i])),
              ]),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Padding(
                padding: EdgeInsets.only(top: 1, bottom: i == n - 1 ? 0 : 14),
                child: _deux(context, m.elements[i]),
              ),
            ),
          ]),
        ),
    ]);
  }

  Widget _liste(BuildContext context) {
    final p = palette(context);
    Widget icone(String etat) => switch (etat) {
          'oui' => const Icon(Icons.check_circle_rounded, color: Color(0xFF12A37F), size: 24),
          'non' => const Icon(Icons.cancel_rounded, color: Color(0xFFD64550), size: 24),
          'attente' => Icon(Icons.hourglass_empty_rounded, color: p.texteDiscret, size: 22),
          _ => Padding(
              padding: const EdgeInsets.all(8),
              child: Container(width: 8, height: 8, decoration: BoxDecoration(color: couleur, shape: BoxShape.circle))),
        };
    return Column(children: [
      for (final (i, e) in m.elements.indexed) ...[
        if (i > 0) const SizedBox(height: 12),
        Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          SizedBox(width: 24, height: 24, child: icone(e.etat)),
          const SizedBox(width: 10),
          Expanded(child: Padding(padding: const EdgeInsets.only(top: 1), child: _deux(context, e))),
        ]),
      ],
    ]);
  }

  /// Étiquette à gauche, valeur à droite ; l'une sous l'autre dès que les deux ne tiennent pas bien sur une ligne.
  Widget _fiche(BuildContext context) {
    final p = palette(context);
    final sNom = police(policeTexte, taille: 14.5, graisse: FontWeight.w500, couleur: p.texteDiscret, hauteur: 1.35);
    final sVal = police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.35);
    return LayoutBuilder(builder: (context, c) {
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        for (final (i, e) in m.elements.indexed) ...[
          if (i > 0) Padding(padding: const EdgeInsets.symmetric(vertical: 9), child: Container(height: 1, color: p.bordure)),
          () {
            final valeur = e.valeur.isEmpty ? e.detail : e.valeur;
            final detail = e.valeur.isEmpty ? '' : e.detail;
            final tient =
                _largeurTexte(context, e.titre, sNom) + _largeurTexte(context, valeur, sVal) + 20 <= c.maxWidth;
            final haut = e.titre.isEmpty
                ? TexteArticle(valeur, style: sVal)
                : tient
                    ? Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        TexteArticle(e.titre, style: sNom),
                        const SizedBox(width: 14),
                        Expanded(child: TexteArticle(valeur, textAlign: TextAlign.end, style: sVal)),
                      ])
                    : Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        TexteArticle(e.titre, style: sNom),
                        if (valeur.isNotEmpty) TexteArticle(valeur, style: sVal),
                      ]);
            return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              haut,
              if (detail.isNotEmpty) _t(context, detail, taille: 13.5, discret: true),
              for (final l in e.lignes) _t(context, l, taille: 14),
            ]);
          }(),
        ],
      ]);
    });
  }

  /// Un seul chiffre : en très grand. Plusieurs : deux par ligne, ou un par ligne s'ils sont longs.
  Widget _chiffres(BuildContext context) {
    final p = palette(context);
    TextStyle s(double t) => police(policeTitres, taille: t, graisse: FontWeight.w800, couleur: couleur, hauteur: 1.05);
    // Sur une ligne, plus petit s'il le faut (pas de « surUneLigne » : interdit dans IntrinsicHeight).
    Widget valeur(ElementBilan e, double t) => FittedBox(
        fit: BoxFit.scaleDown,
        alignment: AlignmentDirectional.centerStart,
        child: TexteArticle(e.valeur.isEmpty ? e.titre : e.valeur, maxLines: 1, style: s(t)));
    Widget sens(ElementBilan e) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          if (e.valeur.isNotEmpty && e.titre.isNotEmpty) _t(context, e.titre, gras: true, taille: 14.5),
          if (e.detail.isNotEmpty) _t(context, e.detail, taille: 14, discret: true),
        ]);
    if (m.elements.length == 1) {
      final e = m.elements.first;
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [valeur(e, 46), const SizedBox(height: 5), sens(e)]);
    }
    return LayoutBuilder(builder: (context, c) {
      final demi = (c.maxWidth - 9) / 2;
      final deux = demi >= 130 && m.elements.every((e) => _largeurTexte(context, e.valeur, s(26)) <= (demi - 26) * 1.5);
      Widget case_(ElementBilan e) => Container(
            padding: const EdgeInsets.all(13),
            decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(18)),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [valeur(e, 26), const SizedBox(height: 4), sens(e)]),
          );
      final l = m.elements;
      if (!deux) return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [for (final (i, e) in l.indexed) ...[if (i > 0) const SizedBox(height: 9), case_(e)]]);
      return Column(children: [
        for (var i = 0; i < l.length; i += 2) ...[
          if (i > 0) const SizedBox(height: 9),
          if (i + 1 == l.length)
            SizedBox(width: double.infinity, child: case_(l[i]))
          else
            IntrinsicHeight(
              child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                Expanded(child: case_(l[i])),
                const SizedBox(width: 9),
                Expanded(child: case_(l[i + 1])),
              ]),
            ),
        ],
      ]);
    });
  }

  Widget _barres(BuildContext context) {
    final p = palette(context);
    final grand = m.elements.map((e) => e.nombre!).reduce(math.max);
    // Sans barre désignée, la plus grande est mise en couleur.
    final designee = m.elements.any((e) => e.fort);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      for (final (i, e) in m.elements.indexed) ...[
        if (i > 0) const SizedBox(height: 13),
        Wrap(spacing: 8, crossAxisAlignment: WrapCrossAlignment.end, children: [
          _t(context, e.valeur.isEmpty ? _ecrit(e.nombre!) : e.valeur, gras: true, taille: 17, pol: policeTitres),
          if (e.titre.isNotEmpty) _t(context, e.titre, taille: 14.5),
        ]),
        const SizedBox(height: 4),
        Align(
          alignment: AlignmentDirectional.centerStart,
          child: FractionallySizedBox(
            widthFactor: grand <= 0 ? .015 : (e.nombre! / grand).clamp(.015, 1.0),
            child: Container(
                height: 24,
                decoration: BoxDecoration(
                    color: (designee ? e.fort : e.nombre == grand) ? couleur : p.texteDiscret.withValues(alpha: .38),
                    borderRadius: BorderRadius.circular(8))),
          ),
        ),
        if (e.detail.isNotEmpty) ...[const SizedBox(height: 3), _t(context, e.detail, taille: 13.5, discret: true)],
      ],
    ]);
  }

  String _ecrit(double n) => [nombreEcrit(n, etat.langue, decimales: 2), if (m.unite.isNotEmpty) m.unite].join(' ');

  /// Un tout partagé : une case par voix, siège ou objet quand on peut les compter (100 au plus), sinon une bande.
  Widget _parts(BuildContext context) {
    final p = palette(context);
    final total = m.elements.fold(0.0, (s, e) => s + e.nombre!);
    final cases = total <= 100 && m.elements.every((e) => e.nombre! == e.nombre!.roundToDouble()) && m.unite != '%';
    const libres = [1.0, .5, .28, .16];
    final designee = m.elements.any((e) => e.fort);
    var rang = 0;
    final teintes = [
      for (final e in m.elements)
        switch (e.ton) {
          Ton.bon => const Color(0xFF12A37F),
          Ton.mauvais => const Color(0xFFD64550),
          Ton.moyen => const Color(0xFFE09A1F),
          Ton.neutre => e.nombre == 0
              ? p.texteDiscret
              : designee
                  ? (e.fort ? couleur : p.bordure)
                  : Color.lerp(p.carte, couleur, libres[math.min(rang++, 3)])!,
        },
    ];
    final Widget dessin;
    if (cases) {
      final tout = [for (final (i, e) in m.elements.indexed) for (var k = 0; k < e.nombre!; k++) teintes[i]];
      dessin = LayoutBuilder(builder: (context, c) {
        final parLigne = math.max(5, math.min(tout.length <= 12 ? tout.length : 10, 20));
        final colonnes = tout.length > 50 ? 15 : parLigne;
        final cote = math.min(34.0, (c.maxWidth - 5 * (colonnes - 1)) / colonnes);
        return Wrap(spacing: 5, runSpacing: 5, children: [
          for (final t in tout)
            Container(
                width: cote.floorToDouble(),
                height: cote.floorToDouble(),
                decoration: BoxDecoration(color: t, borderRadius: BorderRadius.circular(cote * .24))),
        ]);
      });
    } else {
      dessin = ClipRRect(
        borderRadius: BorderRadius.circular(10),
        child: SizedBox(
          height: 34,
          child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            for (final (i, e) in m.elements.indexed)
              if (e.nombre! > 0)
                Expanded(
                    flex: math.max(1, (e.nombre! / total * 1000).round()),
                    child: Container(margin: EdgeInsetsDirectional.only(end: i == m.elements.length - 1 ? 0 : 2), color: teintes[i])),
          ]),
        ),
      );
    }
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      dessin,
      const SizedBox(height: 11),
      Wrap(spacing: 18, runSpacing: 7, children: [
        for (final (i, e) in m.elements.indexed)
          Row(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Padding(
              padding: const EdgeInsets.only(top: 5),
              child: Container(width: 12, height: 12, decoration: BoxDecoration(color: teintes[i], borderRadius: BorderRadius.circular(4))),
            ),
            const SizedBox(width: 7),
            Flexible(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
                _t(context, e.valeur.isEmpty ? _ecrit(e.nombre!) : e.valeur, gras: true, taille: 16.5, pol: policeTitres, hauteur: 1.25),
                _t(context, e.titre, taille: 14, discret: true, hauteur: 1.25),
              ]),
            ),
          ]),
      ]),
    ]);
  }

  /// Deux ou trois points de vue (adopté / bloqué, avant / après, les plus / les moins).
  Widget _colonnes(BuildContext context) {
    Widget boite(ElementBilan e) {
      final (fond, texte) = couleursTon(context, e.ton);
      final corps = [if (e.valeur.isNotEmpty) e.valeur, if (e.detail.isNotEmpty) e.detail, ...e.lignes];
      return Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(color: fond, borderRadius: BorderRadius.circular(18)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          if (e.titre.isNotEmpty) _t(context, e.titre, gras: true, taille: 15.5, couleur: texte, hauteur: 1.25),
          for (final x in corps) Padding(padding: const EdgeInsets.only(top: 6), child: _t(context, x, taille: 14.5, couleur: texte)),
        ]),
      );
    }

    return LayoutBuilder(builder: (context, c) {
      final long = m.elements.map((e) => [e.detail, ...e.lignes].fold(0, (s, x) => s + x.length)).fold(0, math.max);
      final mot = [for (final e in m.elements) ...'${e.titre} ${e.detail} ${e.lignes.join(' ')}'.split(' ')].fold(0, (s, x) => math.max(s, x.length));
      final cote = m.elements.length == 2 && long <= 150 && mot <= 17 && MediaQuery.textScalerOf(context).scale(15) / 15 * 330 <= c.maxWidth + 20;
      if (cote) {
        return IntrinsicHeight(
          child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Expanded(child: boite(m.elements[0])),
            const SizedBox(width: 9),
            Expanded(child: boite(m.elements[1])),
          ]),
        );
      }
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        for (final (i, e) in m.elements.indexed) ...[if (i > 0) const SizedBox(height: 9), boite(e)],
      ]);
    });
  }

  Widget _classement(BuildContext context) {
    final p = palette(context);
    const metaux = [Color(0xFFFFC857), Color(0xFFC9CED8), Color(0xFFDFA072)];
    return Column(children: [
      for (final (i, e) in m.elements.indexed) ...[
        if (i > 0) const SizedBox(height: 12),
        Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Container(
            width: 30,
            height: 30,
            alignment: Alignment.center,
            decoration: BoxDecoration(color: i < 3 ? metaux[i] : p.pastille, borderRadius: BorderRadius.circular(10)),
            child: MediaQuery.withNoTextScaling(
              child: Text('${i + 1}',
                  style: police(policeTitres, taille: 16, graisse: FontWeight.w800, couleur: i < 3 ? const Color(0xFF17161F) : p.texte, hauteur: 1)),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(child: Padding(padding: const EdgeInsets.only(top: 3), child: _deux(context, e))),
        ]),
      ],
    ]);
  }

  /// Deux camps face à face (match, partie d'échecs, humain contre machine).
  Widget _score(BuildContext context) {
    final p = palette(context);
    Widget camp(ElementBilan e) => Column(mainAxisAlignment: MainAxisAlignment.end, children: [
          _t(context, e.titre, gras: true, taille: 15, align: TextAlign.center, hauteur: 1.2),
          const SizedBox(height: 6),
          surUneLigne(
              TexteArticle(e.valeur,
                  maxLines: 1,
                  textAlign: TextAlign.center,
                  style: police(policeTitres, taille: 44, graisse: FontWeight.w800, couleur: e.fort ? couleur : p.texteDiscret, hauteur: 1)),
              mini: .4,
              alignement: Alignment.center),
          if (e.detail.isNotEmpty) ...[
            const SizedBox(height: 5),
            _t(context, e.detail, taille: 13.5, discret: true, align: TextAlign.center, hauteur: 1.25),
          ],
        ]);
    return Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
      Expanded(child: camp(m.elements[0])),
      Container(width: 2, height: 64, margin: const EdgeInsets.symmetric(horizontal: 12), color: p.bordure),
      Expanded(child: camp(m.elements[1])),
    ]);
  }

  /// Une valeur sur une échelle (magnitude, note sur 100, degrés), avec ses repères.
  Widget _jauge(BuildContext context) {
    final p = palette(context);
    final part = ((m.nombre! - m.min!) / (m.max! - m.min!)).clamp(0.0, 1.0);
    final reperes = [for (final e in m.elements) if (e.nombre != null && e.nombre! >= m.min! && e.nombre! <= m.max!) e]
      ..sort((a, b) => a.nombre!.compareTo(b.nombre!));
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      surUneLigne(
          TexteArticle(m.valeur, maxLines: 1, style: police(policeTitres, taille: 44, graisse: FontWeight.w800, couleur: couleur, hauteur: 1.05)),
          mini: .4),
      if (m.texte.isNotEmpty) ...[const SizedBox(height: 3), _t(context, m.texte, taille: 14.5)],
      const SizedBox(height: 12),
      LayoutBuilder(builder: (context, c) {
        const h = 16.0;
        return SizedBox(
          height: h + 8,
          child: Stack(clipBehavior: Clip.none, alignment: AlignmentDirectional.centerStart, children: [
            Container(height: h, decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(8))),
            Container(
                height: h,
                width: math.max(h, c.maxWidth * part),
                decoration: BoxDecoration(color: couleur, borderRadius: BorderRadius.circular(8))),
            for (final e in reperes)
              PositionedDirectional(
                start: (c.maxWidth - 3) * (e.nombre! - m.min!) / (m.max! - m.min!),
                top: 0,
                bottom: 0,
                child: Container(width: 3, decoration: BoxDecoration(color: p.texte, borderRadius: BorderRadius.circular(2))),
              ),
          ]),
        );
      }),
      const SizedBox(height: 5),
      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        _t(context, _ecrit(m.min!), taille: 13, discret: true),
        _t(context, _ecrit(m.max!), taille: 13, discret: true),
      ]),
      for (final e in reperes)
        Padding(
          padding: const EdgeInsets.only(top: 6),
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Padding(
                padding: const EdgeInsets.only(top: 3),
                child: Container(width: 3, height: 14, decoration: BoxDecoration(color: p.texte, borderRadius: BorderRadius.circular(2)))),
            const SizedBox(width: 9),
            Expanded(
              child: Wrap(spacing: 7, children: [
                _t(context, e.valeur.isEmpty ? _ecrit(e.nombre!) : e.valeur, gras: true, taille: 14),
                _t(context, e.titre.isEmpty ? e.detail : e.titre, taille: 14, discret: true),
              ]),
            ),
          ]),
        ),
    ]);
  }

  /// Une évolution dans le temps : au moins trois points, dans l'ordre.
  Widget _courbe(BuildContext context) {
    final p = palette(context);
    final l = m.elements;
    Widget bout(ElementBilan e, CrossAxisAlignment a) => Column(crossAxisAlignment: a, children: [
          FittedBox(
              fit: BoxFit.scaleDown,
              child: _t(context, e.valeur.isEmpty ? _ecrit(e.nombre!) : e.valeur, gras: true, taille: 17, pol: policeTitres, hauteur: 1.2)),
          _t(context, e.titre, taille: 13.5, discret: true, hauteur: 1.25, align: a == CrossAxisAlignment.end ? TextAlign.end : null),
        ]);
    final haut = l.reduce((a, b) => b.nombre! > a.nombre! ? b : a), bas = l.reduce((a, b) => b.nombre! < a.nombre! ? b : a);
    final autres = {haut, bas}.where((e) => e.nombre != l.first.nombre && e.nombre != l.last.nombre).toList();
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      SizedBox(
        height: 120,
        child: CustomPaint(
            painter: _PeintreCourbe([for (final e in l) e.nombre!], couleur, p.bordure, p.carte,
                droiteAGauche: Directionality.of(context) == TextDirection.rtl)),
      ),
      const SizedBox(height: 8),
      Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Expanded(child: bout(l.first, CrossAxisAlignment.start)),
        const SizedBox(width: 12),
        Expanded(child: bout(l.last, CrossAxisAlignment.end)),
      ]),
      for (final e in autres)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Icon(e == haut ? Icons.north_rounded : Icons.south_rounded, size: 17, color: couleur),
            const SizedBox(width: 6),
            Expanded(
              child: Wrap(spacing: 7, children: [
                _t(context, e.valeur.isEmpty ? _ecrit(e.nombre!) : e.valeur, gras: true, taille: 14),
                _t(context, e.titre, taille: 14, discret: true),
              ]),
            ),
          ]),
        ),
    ]);
  }

  Widget _citation(BuildContext context) => Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(Icons.format_quote_rounded, size: 30, color: couleur),
        const SizedBox(width: 9),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            const SizedBox(height: 3),
            _t(context, m.texte, taille: 17, hauteur: 1.4),
            if (m.valeur.isNotEmpty) ...[const SizedBox(height: 7), _t(context, m.valeur, taille: 14, discret: true, gras: true)],
          ]),
        ),
      ]);

  Widget _personnes(BuildContext context) {
    // Première lettre de deux mots au plus : « Bo Bragason » → BB. Rien pour une équipe sans nom propre.
    String initiales(String nom) => [
          for (final x in nom.split(RegExp(r'[\s\-]+')).where((x) => x.isNotEmpty && x[0].toUpperCase() == x[0]).take(2)) x.characters.first,
        ].join();
    return Column(children: [
      for (final (i, e) in m.elements.indexed) ...[
        if (i > 0) const SizedBox(height: 11),
        Row(children: [
          Container(
            width: 42,
            height: 42,
            alignment: Alignment.center,
            decoration: BoxDecoration(color: _pale, shape: BoxShape.circle),
            child: initiales(e.titre).isEmpty
                ? Icon(Icons.person_rounded, color: couleur, size: 22)
                : MediaQuery.withNoTextScaling(
                    child: Text(initiales(e.titre), style: police(policeTitres, taille: 16, graisse: FontWeight.w800, couleur: couleur, hauteur: 1))),
          ),
          const SizedBox(width: 12),
          Expanded(child: _deux(context, e)),
        ]),
      ],
    ]);
  }

  Widget _lieux(BuildContext context) => Column(children: [
        for (final (i, e) in m.elements.indexed) ...[
          if (i > 0) const SizedBox(height: 12),
          Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Icon(Icons.place_rounded, color: couleur, size: 24),
            const SizedBox(width: 10),
            Expanded(child: Padding(padding: const EdgeInsets.only(top: 2), child: _deux(context, e))),
          ]),
        ],
      ]);

  Widget _alerte(BuildContext context) {
    final (fond, texte) = couleursTon(context, m.ton == Ton.neutre ? Ton.moyen : m.ton);
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: fond, borderRadius: BorderRadius.circular(18)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(m.ton == Ton.bon ? Icons.verified_rounded : Icons.warning_amber_rounded, color: texte, size: 24),
        const SizedBox(width: 10),
        Expanded(child: Padding(padding: const EdgeInsets.only(top: 1), child: _t(context, m.texte.isEmpty ? m.valeur : m.texte, taille: 15, couleur: texte))),
      ]),
    );
  }

  Widget _mots(BuildContext context) => Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        for (final (i, e) in m.elements.indexed) ...[if (i > 0) const SizedBox(height: 10), _deux(context, e)],
      ]);
}

class _PeintreCourbe extends CustomPainter {
  final List<double> v;
  final Color couleur, grille, fond;
  final bool droiteAGauche;
  _PeintreCourbe(this.v, this.couleur, this.grille, this.fond, {required this.droiteAGauche});

  @override
  void paint(Canvas canvas, Size t) {
    final mini = v.reduce(math.min), maxi = v.reduce(math.max);
    final ecart = maxi - mini == 0 ? 1.0 : maxi - mini;
    final g = Paint()
      ..color = grille
      ..strokeWidth = 1;
    for (var i = 0; i < 4; i++) {
      final y = 8 + (t.height - 16) * i / 3;
      canvas.drawLine(Offset(0, y), Offset(t.width, y), g);
    }
    final pts = [
      for (var i = 0; i < v.length; i++)
        Offset(
            () {
              final x = 7 + (t.width - 14) * i / (v.length - 1);
              return droiteAGauche ? t.width - x : x;
            }(),
            maxi == mini ? t.height / 2 : t.height - 8 - (t.height - 16) * (v[i] - mini) / ecart),
    ];
    final chemin = Path()..addPolygon(pts, false);
    final aire = Path.from(chemin)
      ..lineTo(pts.last.dx, t.height)
      ..lineTo(pts.first.dx, t.height)
      ..close();
    canvas.drawPath(aire, Paint()..color = couleur.withValues(alpha: .14));
    canvas.drawPath(
        chemin,
        Paint()
          ..color = couleur
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3.5
          ..strokeCap = StrokeCap.round
          ..strokeJoin = StrokeJoin.round);
    if (pts.length <= 14) {
      for (final o in pts) {
        canvas.drawCircle(o, 5.5, Paint()..color = fond);
        canvas.drawCircle(o, 4, Paint()..color = couleur);
      }
    }
  }

  @override
  bool shouldRepaint(_PeintreCourbe a) => a.v != v || a.couleur != couleur || a.fond != fond;
}
