// « Le Juste Chiffre » (maquette 124, choix de Maxime du 18/12/2026) : une question d'estimation,
// une réglette (logarithmique pour les ordres de grandeur), saisie exacte possible, puis la
// révélation animée : ta réponse et la vraie valeur sur la réglette, l'écart, les points sur 100.

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';

/// Une partie de Juste Chiffre (question du jour ou d'entraînement).
class JeuChiffre extends StatefulWidget {
  final QuestionChiffre question;
  /// Partie déjà jouée : le résultat s'affiche directement (sans animation).
  final PartieChiffre? dejaJoue;
  /// Enregistre la réponse et renvoie les points.
  final int Function(double proposition) jouer;
  /// Ce qui vient sous le résultat (partager, entraînement, statistiques…).
  final List<Widget> Function(BuildContext context, PartieChiffre partie) apres;
  final String surTitre;
  const JeuChiffre({
    super.key,
    required this.question,
    this.dejaJoue,
    required this.jouer,
    required this.apres,
    required this.surTitre,
  });

  @override
  State<JeuChiffre> createState() => _JeuChiffreState();
}

class _JeuChiffreState extends State<JeuChiffre> with SingleTickerProviderStateMixin {
  late double _t = widget.question.positionDepart; // position de la réglette (0 à 1)
  bool _touche = false; // la personne a bougé la réglette ou écrit un nombre
  double? _saisie; // nombre écrit à la main (prioritaire sur la réglette)
  PartieChiffre? _partie;
  late final AnimationController _revele =
      AnimationController(vsync: this, duration: const Duration(milliseconds: 1500));

  QuestionChiffre get q => widget.question;
  double get _proposition => _saisie ?? q.arrondir(q.valeurA(_t));

  @override
  void initState() {
    super.initState();
    _partie = widget.dejaJoue;
    if (_partie != null) {
      _t = q.positionDe(_partie!.proposition);
      _revele.value = 1;
    }
  }

  @override
  void didUpdateWidget(JeuChiffre ancien) {
    super.didUpdateWidget(ancien);
    if (ancien.question.id != widget.question.id) {
      // Question suivante (entraînement) : on repart de zéro.
      _t = q.positionDepart;
      _touche = false;
      _saisie = null;
      _partie = widget.dejaJoue;
      _revele.value = _partie == null ? 0 : 1;
      if (_partie != null) _t = q.positionDe(_partie!.proposition);
    }
  }

  @override
  void dispose() {
    _revele.dispose();
    super.dispose();
  }

  void _valider() {
    final prop = _proposition;
    final pts = widget.jouer(prop);
    HapticFeedback.mediumImpact();
    setState(() => _partie = PartieChiffre(q.id, prop, pts));
    _revele.forward(from: 0);
  }

  Future<void> _ecrire() async {
    final v = await _demanderNombre(context, q);
    if (v == null || !mounted) return;
    setState(() {
      _saisie = v;
      _t = q.positionDe(v);
      _touche = true;
    });
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final langue = langueJeux;
    final t = q.texte(langue);
    final partie = _partie;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Padding(padding: const EdgeInsets.only(left: 4, bottom: 8), child: SurTitre(widget.surTitre)),
      CarteJeu(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          LigneFamille(q.famille, droite: _Difficulte(q.difficulte)),
          const SizedBox(height: 12),
          Text(insecables(t.question),
              style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.2)),
        ]),
      ),
      const SizedBox(height: 14),
      CarteJeu(
        padding: const EdgeInsets.fromLTRB(16, 18, 16, 14),
        child: Column(children: [
          AnimatedSize(
            duration: const Duration(milliseconds: 350),
            curve: Curves.easeOutCubic,
            alignment: Alignment.topCenter,
            child: partie == null ? _valeur(context, t.unite, langue) : _score(context, partie, t.unite, langue),
          ),
          const SizedBox(height: 10),
          AnimatedBuilder(
            animation: _revele,
            builder: (context, _) => _Reglette(
              question: q,
              position: _t,
              actif: _touche,
              revele: partie == null ? null : Curves.easeInOutCubic.transform((_revele.value / 0.55).clamp(0.0, 1.0)),
              pointsCouleur: partie == null ? null : couleurPoints(partie.points),
              langue: langue,
              onChange: partie != null
                  ? null
                  : (v) => setState(() {
                        _t = v;
                        _touche = true;
                        _saisie = null;
                      }),
            ),
          ),
        ]),
      ),
      if (partie == null) ...[
        const SizedBox(height: 16),
        BoutonJeu(
          texte: tr('Valider'),
          icone: Icons.check_rounded,
          couleur: bleuJeu,
          onPressed: _touche ? _valider : null,
        ),
        const SizedBox(height: 10),
        Text(
          _touche
              ? tr('Une seule réponse : prenez votre temps !')
              : tr('Faites glisser la réglette, ou touchez le nombre pour l’écrire.'),
          textAlign: TextAlign.center,
          style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35),
        ),
      ] else
        // Le reste apparaît en douceur, après le glissement du repère « Réponse ».
        AnimatedBuilder(
          animation: _revele,
          builder: (context, enfant) {
            final a = Curves.easeOut.transform(((_revele.value - 0.5) / 0.5).clamp(0.0, 1.0));
            return Opacity(opacity: a, child: Transform.translate(offset: Offset(0, 16 * (1 - a)), child: enfant));
          },
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            const SizedBox(height: 14),
            CarteExplication(texte: t.explication, source: q.source),
            ...widget.apres(context, partie),
          ]),
        ),
    ]);
  }

  /// Avant la réponse : le nombre choisi, en grand (touchable pour l'écrire exactement).
  Widget _valeur(BuildContext context, String unite, String langue) {
    final p = palette(context);
    final v = _proposition;
    final dec = _saisie != null ? math.max(q.decimales, 2) : q.decimales;
    final (n, mot) = ecrireGrand(v, langue, decimales: dec);
    final reste = ecrireAvecUnite(v, unite, langue, decimales: dec).replaceFirst(n, '').trim();
    return Semantics(
      button: true,
      label: tr('Écrire un nombre exact'),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: _ecrire,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          child: Column(children: [
            Text.rich(
              TextSpan(children: [
                // Tant que la personne n'a pas bougé : « ? » (le milieu de la réglette n'est pas un indice).
                TextSpan(
                    text: _touche ? n : '?',
                    style: police(policeTitres,
                        taille: 38, graisse: FontWeight.w800, couleur: _touche ? p.texte : p.texteDiscret, hauteur: 1.1)),
                if (!_touche ? unite.isNotEmpty : (reste.isNotEmpty || mot.isNotEmpty))
                  TextSpan(
                      text: ' ${!_touche ? unite : (reste.isEmpty ? mot : reste)}',
                      style: police(policeTexte, taille: 17, graisse: FontWeight.w700, couleur: p.texteDiscret)),
              ]),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 4),
            Row(mainAxisSize: MainAxisSize.min, children: [
              const Icon(Icons.edit_rounded, size: 14, color: bleuJeu),
              const SizedBox(width: 4),
              Text(tr('Écrire un nombre exact'),
                  style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: bleuJeu)),
            ]),
          ]),
        ),
      ),
    );
  }

  /// Après la réponse : les points (qui défilent), l'écart et la vraie valeur.
  Widget _score(BuildContext context, PartieChiffre partie, String unite, String langue) {
    final p = palette(context);
    final c = couleurPoints(partie.points);
    final (sens, x) = ecart(partie.proposition, q.reponse);
    final ecartTexte = switch (sens) {
      'pile' => tr('Pile dans le mille !'),
      'plus' => tr('{n} % de trop', n: x.round()),
      'moins' => tr('{n} % de moins', n: x.round()),
      'grand' => trv('{x} fois trop grand', {'x': _fois(x, langue)}),
      _ => trv('{x} fois trop petit', {'x': _fois(x, langue)}),
    };
    return AnimatedBuilder(
      animation: _revele,
      builder: (context, _) {
        final a = Curves.easeOutCubic.transform(((_revele.value - 0.25) / 0.6).clamp(0.0, 1.0));
        final pts = (partie.points * a).round();
        return Column(children: [
          Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
            // Le score dans un anneau qui se remplit.
            SizedBox(
              width: 84,
              height: 84,
              child: Stack(alignment: Alignment.center, children: [
                SizedBox.expand(
                  child: CircularProgressIndicator(
                    value: pts / 100,
                    strokeWidth: 7,
                    strokeCap: StrokeCap.round,
                    backgroundColor: p.pastille,
                    color: c,
                  ),
                ),
                Column(mainAxisSize: MainAxisSize.min, children: [
                  Text('$pts', style: police(policeTitres, taille: 28, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1)),
                  Text(tr('points'), style: police(policeTexte, taille: 11, couleur: p.texteDiscret)),
                ]),
              ]),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(_bravo(partie.points, sens),
                    style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
                const SizedBox(height: 4),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
                  decoration: BoxDecoration(color: c.withValues(alpha: 0.16), borderRadius: BorderRadius.circular(8)),
                  child: Text(ecartTexte,
                      style: police(policeTexte,
                          taille: 13, graisse: FontWeight.w800, couleur: estSombre(context) ? c : _foncer(c))),
                ),
              ]),
            ),
          ]),
          const SizedBox(height: 14),
          _LigneValeur(
              libelle: tr('Réponse'),
              valeur: ecrireAvecUnite(q.reponse, unite, langue, decimales: q.decimales),
              couleur: vertJuste,
              gras: true),
          const SizedBox(height: 4),
          _LigneValeur(
              libelle: tr('Vous'),
              valeur: ecrireAvecUnite(partie.proposition, unite, langue, decimales: math.max(q.decimales, 2)),
              couleur: p.texte),
        ]);
      },
    );
  }

  String _bravo(int pts, String sens) {
    if (sens == 'pile' || pts >= 97) return tr('Incroyable !');
    if (pts >= 80) return tr('Excellent !');
    if (pts >= 60) return tr('Très bien !');
    if (pts >= 35) return tr('Pas mal !');
    return tr('Pas facile, celle-là !');
  }
}

String _fois(double x, String langue) =>
    x.isInfinite ? '∞' : ecrireNombre(x, langue, decimales: x < 10 ? 1 : 0);

Color _foncer(Color c) {
  final h = HSLColor.fromColor(c);
  return h.withLightness((h.lightness * 0.62).clamp(0.0, 1.0)).toColor();
}

class _LigneValeur extends StatelessWidget {
  final String libelle, valeur;
  final Color couleur;
  final bool gras;
  const _LigneValeur({required this.libelle, required this.valeur, required this.couleur, this.gras = false});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Container(
        margin: const EdgeInsets.only(top: 5, right: 8),
        width: 10,
        height: 10,
        decoration: BoxDecoration(color: couleur, shape: BoxShape.circle),
      ),
      SizedBox(
        width: 78,
        child: Text(libelle, style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
      ),
      Expanded(
        child: Text(valeur,
            style: police(policeTexte,
                taille: gras ? 16 : 14.5, graisse: gras ? FontWeight.w800 : FontWeight.w600, couleur: p.texte)),
      ),
    ]);
  }
}

/// Trois petits points : facile, moyen, difficile.
class _Difficulte extends StatelessWidget {
  final int niveau;
  const _Difficulte(this.niveau);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final nom = const ['Facile', 'Moyen', 'Difficile'][niveau - 1];
    return Row(mainAxisSize: MainAxisSize.min, children: [
      for (var i = 1; i <= 3; i++)
        Container(
          margin: const EdgeInsets.only(left: 3),
          width: 7,
          height: 7,
          decoration: BoxDecoration(color: i <= niveau ? p.texte : p.bordure, shape: BoxShape.circle),
        ),
      const SizedBox(width: 6),
      Text(tr(nom), style: police(policeTexte, taille: 12, graisse: FontWeight.w600, couleur: p.texteDiscret)),
    ]);
  }
}

// ------------------------------------------------------------------ la réglette

class _Reglette extends StatelessWidget {
  final QuestionChiffre question;
  final double position;
  final bool actif;
  /// null pendant le jeu ; 0 → 1 pendant la révélation (le repère « Réponse » glisse jusqu'à sa place).
  final double? revele;
  final Color? pointsCouleur;
  final String langue;
  final ValueChanged<double>? onChange;
  const _Reglette({
    required this.question,
    required this.position,
    required this.actif,
    required this.revele,
    required this.pointsCouleur,
    required this.langue,
    this.onChange,
  });

  static const double _marge = 16;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final q = question;
    return LayoutBuilder(builder: (context, c) {
      final largeur = c.maxWidth;
      void toucher(double x) {
        final t = ((x - _marge) / (largeur - 2 * _marge)).clamp(0.0, 1.0);
        // Petit « clic » quand on passe un ordre de grandeur (×10).
        if (q.log) {
          final avant = (math.log(q.valeurA(position)) / math.ln10).floor();
          final apres = (math.log(q.valeurA(t)) / math.ln10).floor();
          if (avant != apres) HapticFeedback.selectionClick();
        }
        onChange?.call(t);
      }

      final peinture = CustomPaint(
        size: Size(largeur, 84),
        painter: _PeintreReglette(
          q: q,
          t: position,
          actif: actif,
          revele: revele,
          couleurPoints: pointsCouleur,
          p: p,
          libelleVous: tr('Vous'),
          libelleReponse: tr('Réponse'),
          bornes: (ecrireGrandCourt(q.min, langue), ecrireGrandCourt(q.max, langue)),
          styleBornes: police(policeTexte, taille: 11.5, graisse: FontWeight.w600, couleur: p.texteDiscret),
          styleRepere: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texte),
        ),
      );
      if (onChange == null) return peinture;
      return Semantics(
        slider: true,
        label: tr('Votre estimation'),
        value: ecrireAvecUnite(q.arrondir(q.valeurA(position)), q.texte(langue).unite, langue),
        onIncrease: () => onChange!((position + 0.02).clamp(0.0, 1.0)),
        onDecrease: () => onChange!((position - 0.02).clamp(0.0, 1.0)),
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTapDown: (d) => toucher(d.localPosition.dx),
          onHorizontalDragStart: (d) => toucher(d.localPosition.dx),
          onHorizontalDragUpdate: (d) => toucher(d.localPosition.dx),
          child: peinture,
        ),
      );
    });
  }
}

/// Bornes de la réglette, en court : « 1 000 », « 10 millions », « 100 000 milliards ».
String ecrireGrandCourt(double v, String langue) {
  final (n, mot) = ecrireGrand(v, langue);
  return mot.isEmpty ? n : '$n $mot';
}

class _PeintreReglette extends CustomPainter {
  final QuestionChiffre q;
  final double t;
  final bool actif;
  final double? revele;
  final Color? couleurPoints;
  final Palette p;
  final String libelleVous, libelleReponse;
  final (String, String) bornes;
  final TextStyle styleBornes, styleRepere;
  _PeintreReglette({
    required this.q,
    required this.t,
    required this.actif,
    required this.revele,
    required this.couleurPoints,
    required this.p,
    required this.libelleVous,
    required this.libelleReponse,
    required this.bornes,
    required this.styleBornes,
    required this.styleRepere,
  });

  static const double _yPiste = 34, _hPiste = 10;

  @override
  void paint(Canvas canvas, Size size) {
    const m = _Reglette._marge;
    final w = size.width - 2 * m;
    double x(double pos) => m + w * pos;
    final piste = RRect.fromRectAndRadius(Rect.fromLTWH(m, _yPiste - _hPiste / 2, w, _hPiste), const Radius.circular(5));
    canvas.drawRRect(piste, Paint()..color = p.pastille);

    // Graduations : chaque ordre de grandeur (×10) sur une réglette logarithmique, 10 pas sinon.
    final graduations = <double>[];
    if (q.log) {
      var e = (math.log(q.min) / math.ln10).ceil();
      while (math.pow(10, e) <= q.max * 1.0001) {
        graduations.add(q.positionDe(math.pow(10, e).toDouble()));
        e++;
      }
      if (graduations.length > 14) {
        // Très grande plage : une graduation sur deux.
        final l = [for (var i = 0; i < graduations.length; i += 2) graduations[i]];
        graduations
          ..clear()
          ..addAll(l);
      }
    } else {
      for (var i = 0; i <= 10; i++) {
        graduations.add(i / 10);
      }
    }
    final trait = Paint()
      ..color = p.texteDiscret.withValues(alpha: 0.35)
      ..strokeWidth = 1.2
      ..strokeCap = StrokeCap.round;
    for (final g in graduations) {
      canvas.drawLine(Offset(x(g), _yPiste + 9), Offset(x(g), _yPiste + 14), trait);
    }

    if (revele == null) {
      // Pendant le jeu : la piste se remplit jusqu'au curseur.
      if (actif) {
        final plein = RRect.fromRectAndRadius(
            Rect.fromLTWH(m, _yPiste - _hPiste / 2, math.max(_hPiste, w * t), _hPiste), const Radius.circular(5));
        canvas.drawRRect(
            plein,
            Paint()
              ..shader = const LinearGradient(colors: [Color(0xFF7AA7FF), bleuJeu])
                  .createShader(Rect.fromLTWH(m, 0, math.max(1, w * t), 1)));
      }
      final cx = x(t);
      canvas.drawCircle(Offset(cx, _yPiste + 1.5), 15, Paint()..color = const Color(0x33000000)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3));
      canvas.drawCircle(Offset(cx, _yPiste), 15, Paint()..color = Colors.white);
      canvas.drawCircle(Offset(cx, _yPiste), 9, Paint()..color = actif ? bleuJeu : p.texteDiscret);
      // Bornes
      _texte(canvas, bornes.$1, styleBornes, Offset(m, 58), alignement: 0);
      _texte(canvas, bornes.$2, styleBornes, Offset(size.width - m, 58), alignement: 1);
      return;
    }

    // Révélation : bande entre la réponse donnée et la vraie valeur, deux repères.
    final a = revele!;
    final xVous = x(t);
    final xVraie = x(t + (q.positionDe(q.reponse) - t) * a);
    final c = couleurPoints ?? vertJuste;
    final gauche = math.min(xVous, xVraie), droite = math.max(xVous, xVraie);
    canvas.drawRRect(
        RRect.fromRectAndRadius(Rect.fromLTRB(gauche - 5, _yPiste - _hPiste / 2, droite + 5, _yPiste + _hPiste / 2),
            const Radius.circular(5)),
        Paint()..color = c.withValues(alpha: 0.35));
    // Vous : rond foncé, libellé en dessous.
    canvas.drawCircle(Offset(xVous, _yPiste), 9, Paint()..color = p.carte);
    canvas.drawCircle(Offset(xVous, _yPiste), 7, Paint()..color = p.texte);
    _texte(canvas, libelleVous, styleRepere, Offset(xVous.clamp(m + 14, size.width - m - 14), 54), alignement: 0.5);
    // Réponse : rond vert plus grand, libellé au-dessus (apparaît avec le glissement).
    canvas.drawCircle(Offset(xVraie, _yPiste), 13, Paint()..color = p.carte);
    canvas.drawCircle(Offset(xVraie, _yPiste), 11, Paint()..color = vertJuste);
    final coche = Paint()
      ..color = Colors.white
      ..strokeWidth = 2.4
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    canvas.drawPath(
        Path()
          ..moveTo(xVraie - 4.5, _yPiste + 0.2)
          ..lineTo(xVraie - 1.2, _yPiste + 3.4)
          ..lineTo(xVraie + 4.8, _yPiste - 3.2),
        coche);
    _texte(canvas, libelleReponse, styleRepere.copyWith(color: vertJuste),
        Offset(xVraie.clamp(m + 26, size.width - m - 26), 2),
        alignement: 0.5, opacite: a);
  }

  /// Écrit un texte ; [alignement] 0 = à gauche de [o], 0,5 = centré, 1 = à droite.
  void _texte(Canvas canvas, String s, TextStyle style, Offset o, {double alignement = 0, double opacite = 1}) {
    final tp = TextPainter(
        text: TextSpan(text: s, style: style.copyWith(color: style.color?.withValues(alpha: opacite))),
        textDirection: TextDirection.ltr,
        maxLines: 1)
      ..layout();
    tp.paint(canvas, Offset(o.dx - tp.width * alignement, o.dy));
  }

  @override
  bool shouldRepaint(_PeintreReglette old) =>
      old.t != t || old.actif != actif || old.revele != revele || old.p != p || old.bornes != bornes;
}

// ------------------------------------------------------------------ saisie exacte

/// Feuille « Écrire un nombre exact » : un champ + des multiplicateurs (million, milliard…)
/// pour ne pas taper 12 zéros. Renvoie la valeur, ou null si on ferme.
Future<double?> _demanderNombre(BuildContext context, QuestionChiffre q) {
  final p = palette(context);
  final langue = langueJeux;
  final fr = langue == 'fr';
  final unite = q.texte(langue).unite;
  final multiplicateurs = <(double, String)>[
    (1, '×1'),
    if (q.max >= 1e5 && q.min < 1e6) (1e3, fr ? 'mille' : 'thousand'),
    if (q.max >= 1e7 && q.min < 1e9) (1e6, fr ? 'millions' : 'million'),
    if (q.max >= 1e10 && q.min < 1e12) (1e9, fr ? 'milliards' : 'billion'),
    if (q.max >= 1e13) (1e12, fr ? '000 milliards' : 'trillion'),
  ];
  final champ = TextEditingController();
  var mult = 1.0;
  return showModalBottomSheet<double>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.carte,
    builder: (context) => StatefulBuilder(builder: (context, maj) {
      final brut = champ.text.replaceAll(RegExp(r'[\s\u00A0\u202F]'), '').replaceAll(',', '.');
      final n = double.tryParse(brut);
      final v = n == null ? null : n * mult;
      final dedans = v != null && v >= q.min && v <= q.max;
      return Padding(
        padding: EdgeInsets.fromLTRB(20, 0, 20, 16 + MediaQuery.of(context).viewInsets.bottom),
        child: SafeArea(
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Text(tr('Écrire un nombre exact'),
                style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 14),
            TextField(
              controller: champ,
              autofocus: true,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              inputFormatters: [FilteringTextInputFormatter.allow(RegExp(r'[0-9 ,.]'))],
              onChanged: (_) => maj(() {}),
              style: police(policeTitres, taille: 26, graisse: FontWeight.w800, couleur: p.texte),
              decoration: InputDecoration(
                hintText: '0',
                suffixText: mult == 1 ? unite : null,
                suffixStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700, couleur: p.texteDiscret),
                filled: true,
                fillColor: p.pastille,
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(16), borderSide: BorderSide.none),
              ),
            ),
            if (multiplicateurs.length > 1) ...[
              const SizedBox(height: 10),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final (m, nom) in multiplicateurs)
                  ChoiceChip(
                    label: Text(nom),
                    selected: mult == m,
                    showCheckmark: false,
                    labelStyle: police(policeTexte,
                        taille: 13.5, graisse: FontWeight.w700, couleur: mult == m ? Colors.white : p.texte),
                    selectedColor: bleuJeu,
                    backgroundColor: p.pastille,
                    side: BorderSide.none,
                    shape: const StadiumBorder(),
                    onSelected: (_) => maj(() => mult = m),
                  ),
              ]),
            ],
            const SizedBox(height: 12),
            Text(
              v == null
                  ? trv('Entre {min} et {max}', {
                      'min': ecrireAvecUnite(q.min, unite, langue, decimales: 2),
                      'max': ecrireAvecUnite(q.max, unite, langue, decimales: 2),
                    })
                  : dedans
                      ? '= ${ecrireAvecUnite(v, unite, langue, decimales: math.max(q.decimales, 2))}'
                      : trv('Entre {min} et {max}', {
                          'min': ecrireAvecUnite(q.min, unite, langue, decimales: 2),
                          'max': ecrireAvecUnite(q.max, unite, langue, decimales: 2),
                        }),
              style: police(policeTexte,
                  taille: 14,
                  graisse: FontWeight.w600,
                  couleur: v != null && !dedans ? rougeDoux : p.texteDiscret),
            ),
            const SizedBox(height: 14),
            BoutonJeu(
              texte: tr('Choisir ce nombre'),
              couleur: bleuJeu,
              onPressed: dedans ? () => Navigator.of(context).pop(v) : null,
            ),
          ]),
        ),
      );
    }),
  );
}
