// « Le Juste Chiffre » (maquette 124, choix de Maxime du 18/12/2026) : une question d'estimation,
// une réglette (logarithmique pour les ordres de grandeur), saisie exacte possible, puis la
// révélation animée : ta réponse et la vraie valeur sur la réglette, l'écart, les points sur 100.
// 20/12 : réglette élargie (zones extrêmes aux deux bouts, voir EchelleReglette), boutons − / +
// pour régler finement, une seule question par jour.
// 22/12 : interface « Grandes tuiles » (tuiles.dart), règle graduée qu'on fait glisser (regle_graduee.dart), rien ne défile.

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../langues.dart';
import '../../nombres.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'chrono.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'regle_graduee.dart';
import 'tuiles.dart';

/// Une partie de Juste Chiffre (la question du jour).
class JeuChiffre extends StatefulWidget {
  final QuestionChiffre question;
  /// Partie déjà jouée : le résultat s'affiche directement (sans animation).
  final PartieChiffre? dejaJoue;
  /// Enregistre la réponse et renvoie les points.
  final int Function(double proposition) jouer;
  /// Sous le résultat : les scores, les boutons (partager, jeu suivant) et « Nouveau défi dans… ».
  final List<(String, String)> Function() stats;
  final Widget boutons;
  final String compteur;
  final String surTitre;
  const JeuChiffre({
    super.key,
    required this.question,
    this.dejaJoue,
    required this.jouer,
    required this.stats,
    required this.boutons,
    required this.compteur,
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
  Timer? _repetition; // appui long sur − / +
  bool _feuille = false; // « Écrire un nombre exact » est ouverte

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
      // Nouvelle question (changement de jour pendant que l'écran est ouvert) : on repart de zéro.
      _t = q.positionDepart;
      _touche = false;
      _saisie = null;
      _partie = widget.dejaJoue;
      _revele.value = _partie == null ? 0 : 1;
      if (_partie != null) _t = q.positionDe(_partie!.proposition);
    } else if (_partie == null && widget.dejaJoue != null) {
      // Temps écoulé : le nombre choisi est validé tout seul (ou rien, si la réglette n'a pas bougé).
      _repetition?.cancel();
      _partie = widget.dejaJoue;
      if (!_partie!.sansReponse) _t = q.positionDe(_partie!.proposition);
      HapticFeedback.mediumImpact();
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted) return;
        if (_feuille) Navigator.of(context).pop();
        _revele.forward(from: 0);
      });
    }
  }

  @override
  void dispose() {
    _repetition?.cancel();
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

  /// Bouton − / + : la valeur ronde suivante (un cran de l'affichage), pour régler finement.
  void _ajuster(int sens) {
    if (_partie != null) return;
    final avant = _proposition;
    var t = _t;
    for (var i = 0; i < 2000; i++) {
      t = (t + sens * 0.0005).clamp(0.0, 1.0);
      if (q.arrondir(q.valeurA(t)) != avant || t == 0 || t == 1) break;
    }
    HapticFeedback.selectionClick();
    setState(() {
      _t = t;
      _saisie = null;
      _touche = true;
    });
    jeux.brouillon = _proposition;
  }

  Widget _boutonPas(BuildContext context, int sens) {
    final p = palette(context);
    return Semantics(
      button: true,
      label: sens < 0 ? tr('Un peu moins') : tr('Un peu plus'),
      child: GestureDetector(
        onLongPressStart: (_) => _repetition = Timer.periodic(const Duration(milliseconds: 90), (_) => _ajuster(sens)),
        onLongPressEnd: (_) => _repetition?.cancel(),
        child: Material(
          color: p.pastille,
          shape: const CircleBorder(),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: () => _ajuster(sens),
            child: SizedBox(
              width: 48,
              height: 48,
              child: Icon(sens < 0 ? Icons.remove_rounded : Icons.add_rounded, color: bleuJeu, size: 25),
            ),
          ),
        ),
      ),
    );
  }

  Future<void> _ecrire() async {
    _feuille = true;
    final v = await _demanderNombre(context, q);
    _feuille = false;
    if (!mounted || _partie != null) return;
    jeux.brouillon = v ?? (_touche ? _proposition : null);
    if (v == null) return;
    setState(() {
      _saisie = v;
      _t = q.positionDe(v);
      _touche = true;
    });
  }

  @override
  Widget build(BuildContext context) => _partie == null ? _jeu(context) : _resultat(context, _partie!);

  Widget _jeu(BuildContext context) {
    final p = palette(context);
    final langue = langueJeux;
    final t = q.texte(langue);
    final f = familleDe(q.famille);
    return LayoutBuilder(builder: (context, c) {
      final petit = c.maxHeight < 460;
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Chrono(jeu: MemoireJeux.jeuChiffre, question: q.id),
        const SizedBox(height: 8),
        Expanded(
          child: HautCentre(
            haut: Row(mainAxisSize: MainAxisSize.min, children: [
              PastilleJeu(tr(f.nom), icone: f.symbole),
              const SizedBox(width: 8),
              PastilleJeu(widget.surTitre),
            ]),
            hauteurHaut: 30,
            question: insecables(t.question),
            max: 33,
          ),
        ),
        SizedBox(height: petit ? 10 : 16),
        Container(
          padding: EdgeInsets.fromLTRB(12, petit ? 8 : 16, 12, 6),
          decoration: BoxDecoration(
              color: p.carte,
              borderRadius: BorderRadius.circular(28),
              boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .2), offset: const Offset(0, 5))]),
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            _valeur(context, t.unite, langue),
            SizedBox(height: petit ? 2 : 8),
            RegleGraduee(
              question: q,
              position: _t,
              actif: _touche,
              langue: langue,
              hauteur: petit ? 64 : 78,
              onChange: (v) {
                setState(() {
                  _t = v;
                  _touche = true;
                  _saisie = null;
                });
                jeux.brouillon = _proposition;
              },
            ),
          ]),
        ),
        SizedBox(height: petit ? 13 : 19),
        BoutonTuile(
            texte: tr('Valider'),
            icone: Icons.check_rounded,
            couleur: couleursChiffre.pour(context).bouton,
            onPressed: _touche ? _valider : null),
      ]);
    });
  }

  Widget _resultat(BuildContext context, PartieChiffre partie) {
    final p = palette(context);
    final langue = langueJeux;
    final t = q.texte(langue);
    return LayoutBuilder(
      builder: (context, c) => AjusteHauteur(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
          Text(insecables(t.question),
              textAlign: TextAlign.center,
              style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.2)),
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(26)),
            child: Column(children: [
              _score(context, partie, langue),
              const SizedBox(height: 10),
              AnimatedBuilder(
                animation: _revele,
                builder: (context, _) => _Reglette(
                  question: q,
                  position: _t,
                  revele: Curves.easeInOutCubic.transform((_revele.value / 0.55).clamp(0.0, 1.0)),
                  couleur: couleurPoints(partie.points),
                  sansReponse: partie.sansReponse,
                ),
              ),
            ]),
          ),
          const SizedBox(height: 12),
          // Le reste apparaît en douceur, après le glissement du repère « Réponse ».
          AnimatedBuilder(
            animation: _revele,
            builder: (context, enfant) => Opacity(
                opacity: Curves.easeOut.transform(((_revele.value - 0.5) / 0.5).clamp(0.0, 1.0)), child: enfant),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              CarteExplication(texte: t.explication, source: q.source),
              if (c.maxHeight >= 480) ...[const SizedBox(height: 12), BandeStats(widget.stats())],
              const SizedBox(height: 14),
              widget.boutons,
              const SizedBox(height: 10),
              Text(widget.compteur,
                  textAlign: TextAlign.center,
                  style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white.withValues(alpha: .92))),
            ]),
          ),
        ]),
      ),
    );
  }

  /// Avant la réponse : le nombre choisi, en grand (touchable pour l'écrire exactement), entre les
  /// boutons − et + qui le règlent finement.
  Widget _valeur(BuildContext context, String unite, String langue) {
    final p = palette(context);
    final v = _proposition;
    final auMoins = _saisie != null ? 2 : 0;
    final (n, mot) = q.ecrireEnGrand(v, langue, auMoins: auMoins);
    final reste = q.annee ? '' : q.ecrire(v, langue, auMoins: auMoins).replaceFirst(n, '').trim();
    final nombre = Semantics(
      button: true,
      label: tr('Écrire un nombre exact'),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: _ecrire,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
          child: Column(children: [
            FittedBox(
              fit: BoxFit.scaleDown,
              child: Text.rich(
              TextSpan(children: [
                // Tant que la personne n'a pas bougé : « ? » (le milieu de la réglette n'est pas un indice).
                TextSpan(
                    text: _touche ? n : '?',
                    style: police(policeTitres,
                        taille: 44,
                        graisse: FontWeight.w800,
                        couleur: _touche ? p.texte : p.texteDiscret,
                        hauteur: 1.1)),
                if (!_touche ? unite.isNotEmpty : (reste.isNotEmpty || mot.isNotEmpty))
                  TextSpan(
                      text: ' ${!_touche ? unite : (reste.isEmpty ? mot : reste)}',
                      style: police(policeTexte, taille: 18, graisse: FontWeight.w700, couleur: p.texteDiscret)),
              ]),
              textAlign: TextAlign.center,
              ),
            ),
            const SizedBox(height: 2),
            Row(mainAxisSize: MainAxisSize.min, children: [
              const Icon(Icons.edit_rounded, size: 14, color: bleuJeu),
              const SizedBox(width: 4),
              Flexible(
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(tr('Écrire un nombre exact'),
                      style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: bleuJeu)),
                ),
              ),
            ]),
          ]),
        ),
      ),
    );
    // « − » à gauche et « + » à droite dans toutes les langues, comme la règle juste en dessous
    final sens = Directionality.of(context);
    return Directionality(
      textDirection: TextDirection.ltr,
      child: Row(children: [
        _boutonPas(context, -1),
        Expanded(child: Directionality(textDirection: sens, child: nombre)),
        _boutonPas(context, 1),
      ]),
    );
  }

  /// Après la réponse : les points (qui défilent), l'écart et la vraie valeur.
  Widget _score(BuildContext context, PartieChiffre partie, String langue) {
    final p = palette(context);
    final c = couleurPoints(partie.points);
    final (sens, x) = ecartPour(q, partie.proposition);
    final ecartTexte = partie.sansReponse ? tr('Temps écoulé !') : switch (sens) {
      'pile' => tr('Pile dans le mille !'),
      'plus' => tr('{n} % de trop', n: x.round()),
      'moins' => tr('{n} % de moins', n: x.round()),
      'grand' => trv('{x} fois trop grand', {'x': _fois(x, langue)}),
      'petit' => trv('{x} fois trop petit', {'x': _fois(x, langue)}),
      'tard' => tr('{n} ans trop tard', n: x.round()),
      'tot' => tr('{n} ans trop tôt', n: x.round()),
      'dessus' => trv('{x} au-dessus', {'x': q.ecrire(x, langue)}),
      _ => trv('{x} en dessous', {'x': q.ecrire(x, langue)}),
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
                  Text(tr('points', n: partie.points), style: police(policeTexte, taille: 11, couleur: p.texteDiscret)),
                ]),
              ]),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(partie.sansReponse ? tr('Trop tard !') : _bravo(partie.points, sens),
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
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: _case(context, tr('Réponse'), q.ecrire(q.reponse, langue), vertJuste)),
            const SizedBox(width: 10),
            Expanded(child: _case(context, tr('Toi'), partie.sansReponse ? '–' : q.ecrire(partie.proposition, langue, auMoins: 2), p.texte)),
          ]),
        ]);
      },
    );
  }

  Widget _case(BuildContext context, String libelle, String valeur, Color couleur) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
        decoration: BoxDecoration(color: couleur.withValues(alpha: .1), borderRadius: BorderRadius.circular(14)),
        child: Column(children: [
          Text(libelle, style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: palette(context).texteDiscret)),
          FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(valeur, style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: couleur))),
        ]),
      );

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

/// Trois petits points : facile, moyen, difficile.
class DifficulteChiffre extends StatelessWidget {
  final int niveau;
  const DifficulteChiffre(this.niveau, {super.key});

  @override
  Widget build(BuildContext context) {
    final nom = const ['Facile', 'Moyen', 'Difficile'][niveau - 1];
    return Row(mainAxisSize: MainAxisSize.min, children: [
      for (var i = 1; i <= 3; i++)
        Container(
          margin: const EdgeInsetsDirectional.only(start: 3),
          width: 7,
          height: 7,
          decoration: BoxDecoration(color: Colors.white.withValues(alpha: i <= niveau ? 1 : .35), shape: BoxShape.circle),
        ),
      const SizedBox(width: 6),
      Text(tr(nom), style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: Colors.white)),
    ]);
  }
}

// ------------------------------------------------------------------ la réglette du résultat

/// Après la réponse : toute l'échelle, avec « Toi » et « Réponse » (le repère « Réponse » glisse jusqu'à sa place).
class _Reglette extends StatelessWidget {
  final QuestionChiffre question;
  final double position;
  final double revele; // 0 à 1
  final Color couleur;
  final bool sansReponse;
  const _Reglette({this.sansReponse = false, required this.question, required this.position, required this.revele, required this.couleur});

  static const double _marge = 16;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return LayoutBuilder(
      builder: (context, c) => CustomPaint(
        size: Size(c.maxWidth, 74),
        painter: _PeintreReglette(
          q: question,
          t: position,
          revele: revele,
          sansReponse: sansReponse,
          couleurPoints: couleur,
          p: p,
          libelleVous: tr('Toi'),
          libelleReponse: tr('Réponse'),
          styleRepere: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texte),
        ),
      ),
    );
  }
}

/// Bornes de la réglette, en court : « 1 000 », « 10 millions », « 100 000 milliards », « 1820 ».
String ecrireGrandCourt(double v, String langue) {
  final (n, mot) = ecrireGrand(v, langue);
  return collerMot(n, mot, langue);
}

const _exposants = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻'};

/// Borne d'une réglette : en mots (« 10 milliards »), ou, si [court] et que le nombre est très grand ou
/// très petit, en puissance de 10 (« 10¹⁰ », « 3 × 10⁻⁷ ») pour tenir sur un petit écran.
String ecrireBorne(QuestionChiffre q, double v, String langue, {bool court = false}) {
  if (q.annee) return '${v.round()}';
  v *= q.facteur(langue);
  final a = v.abs();
  if (!court || a == 0 || (a >= 0.01 && a < 1e6)) {
    return a < 1e6 ? ecrireNombre(v, langue, decimales: q.decimalesPour(v)) : ecrireGrandCourt(v, langue);
  }
  var e = (math.log(a) / math.ln10).floor();
  var m = (a / math.pow(10, e) * 10).round() / 10;
  if (m >= 10) (e, m) = (e + 1, m / 10); // 10⁶ et non « 10 × 10⁵ »
  final puissance = '10${'$e'.split('').map((c) => _exposants[c]).join()}';
  final signe = v < 0 ? '-' : '';
  return m == 1 ? '$signe$puissance' : '$signe${ecrireNombre(m, langue, decimales: 1)} × $puissance';
}

class _PeintreReglette extends CustomPainter {
  final QuestionChiffre q;
  final double t, revele;
  final Color couleurPoints;
  final Palette p;
  final String libelleVous, libelleReponse;
  final TextStyle styleRepere;
  final bool sansReponse; // temps écoulé : pas de repère « Toi »
  _PeintreReglette({
    required this.q,
    required this.t,
    required this.revele,
    required this.couleurPoints,
    required this.p,
    required this.libelleVous,
    required this.libelleReponse,
    required this.styleRepere,
    required this.sansReponse,
  });

  static const double _yPiste = 34, _hPiste = 10;

  /// Positions des graduations : chaque ordre de grandeur (×10) sur une réglette logarithmique ;
  /// 10 pas dans la zone plausible d'une réglette linéaire, puis ×10, ×100… dans les zones extrêmes.
  /// Elles se resserrent vers les bouts : on voit que la réglette y accélère.
  List<double> _graduations(double largeur) {
    final e = q.echelle;
    final valeurs = <double>[];
    if (q.log) {
      for (var k = (math.log(q.borneBasse) / math.ln10).ceil(); k <= (math.log(q.borneHaute) / math.ln10).floor(); k++) {
        valeurs.add(math.pow(10, k).toDouble());
      }
    } else {
      final pas = (q.max - q.min) / 10;
      for (var i = 0; i <= 10; i++) {
        valeurs.add(q.min + pas * i);
      }
      for (var f = 10.0; f <= 1e9; f *= 10) {
        if (e.extD > 0 && pas * f <= e.extD) valeurs.add(q.max + pas * f);
        if (e.extG > 0 && pas * f <= e.extG) valeurs.add(q.min - pas * f);
      }
    }
    final pos = valeurs.map(q.positionDe).toList()..sort();
    final gardees = <double>[];
    for (final x in pos) {
      if (gardees.isEmpty || (x - gardees.last) * largeur >= 6) gardees.add(x);
    }
    return gardees;
  }

  @override
  void paint(Canvas canvas, Size size) {
    const m = _Reglette._marge;
    final w = size.width - 2 * m;
    double x(double pos) => m + w * pos;
    final e = q.echelle;
    final xDebut = x(e.debutPlausible), xFin = x(e.finPlausible);

    // Piste : la zone plausible bien marquée, les zones extrêmes plus pâles, avec des chevrons.
    canvas.save();
    canvas.clipRRect(RRect.fromRectAndRadius(Rect.fromLTWH(m, _yPiste - _hPiste / 2, w, _hPiste), const Radius.circular(5)));
    canvas.drawRect(Rect.fromLTWH(m, _yPiste - _hPiste / 2, w, _hPiste), Paint()..color = p.pastille.withValues(alpha: 0.55));
    canvas.drawRect(Rect.fromLTRB(xDebut, _yPiste - _hPiste / 2, xFin, _yPiste + _hPiste / 2), Paint()..color = p.pastille);
    canvas.restore();
    final trait = Paint()
      ..color = p.texteDiscret.withValues(alpha: 0.35)
      ..strokeWidth = 1.2
      ..strokeCap = StrokeCap.round;
    for (final g in _graduations(w)) {
      canvas.drawLine(Offset(x(g), _yPiste + 9), Offset(x(g), _yPiste + 14), trait);
    }

    // Révélation : bande entre la réponse donnée et la vraie valeur, deux repères.
    final a = revele;
    final xVous = x(t);
    final xVraie = x(sansReponse ? q.positionDe(q.reponse) : t + (q.positionDe(q.reponse) - t) * a);
    final c = couleurPoints;
    final gauche = math.min(xVous, xVraie), droite = math.max(xVous, xVraie);
    if (!sansReponse) {
    canvas.drawRRect(
        RRect.fromRectAndRadius(Rect.fromLTRB(gauche - 5, _yPiste - _hPiste / 2, droite + 5, _yPiste + _hPiste / 2),
            const Radius.circular(5)),
        Paint()..color = c.withValues(alpha: 0.35));
    // Vous : rond foncé, libellé en dessous.
    canvas.drawCircle(Offset(xVous, _yPiste), 9, Paint()..color = p.carte);
    canvas.drawCircle(Offset(xVous, _yPiste), 7, Paint()..color = p.texte);
    _texte(canvas, libelleVous, styleRepere, Offset(xVous.clamp(m + 14, size.width - m - 14), 54), alignement: 0.5);
    }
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
  bool shouldRepaint(_PeintreReglette old) => old.t != t || old.revele != revele || old.p != p;
}

// ------------------------------------------------------------------ saisie exacte

/// Feuille « Écrire un nombre exact » : un champ + des multiplicateurs (million, milliard…)
/// pour ne pas taper 12 zéros. Renvoie la valeur, ou null si on ferme.
Future<double?> _demanderNombre(BuildContext context, QuestionChiffre q) {
  final p = palette(context);
  final langue = langueJeux;
  final unite = q.unite(langue), facteur = q.facteur(langue);
  // Bornes de la réglette élargie : on peut écrire bien plus petit ou bien plus grand que la zone plausible.
  final bas = q.borneBasse, haut = q.borneHaute;
  final mots = <(double, String)>[
    (1, '×1'),
    for (final (m, nom) in multiplicateurs(langue))
      if (haut * facteur >= m * (m == 1e3 ? 100 : 10) && bas * facteur < m * 1000) (m, nom),
  ];
  double? lu(String texte, double mult) {
    final n = nombreTape(texte, langue);
    return n == null ? null : n * mult / facteur;
  }

  final champ = TextEditingController();
  var mult = 1.0;
  return showModalBottomSheet<double>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.carte,
    builder: (context) => StatefulBuilder(builder: (context, maj) {
      final v = lu(champ.text, mult);
      final dedans = v != null && v >= bas && v <= haut;
      return Padding(
        padding: EdgeInsets.fromLTRB(20, 0, 20, 16 + MediaQuery.of(context).viewInsets.bottom),
        child: SafeArea(
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Expanded(
                child: Text(tr('Écrire un nombre exact'),
                    style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte)),
              ),
              Chrono(jeu: MemoireJeux.jeuChiffre, question: q.id, encre: p.texte),
            ]),
            const SizedBox(height: 14),
            TextField(
              controller: champ,
              autofocus: true,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              // Le signe moins seulement si la réglette descend sous zéro (températures).
              inputFormatters: [FilteringTextInputFormatter.allow(RegExp(bas < 0 ? r'[\p{Nd} ,.٫٬\-−]' : r'[\p{Nd} ,.٫٬]', unicode: true))],
              onChanged: (_) {
                maj(() {});
                // si le temps s'écoule ici, le nombre écrit compte
                final x = lu(champ.text, mult);
                if (x != null && x >= bas && x <= haut) jeux.brouillon = x;
              },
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
            if (mots.length > 1) ...[
              const SizedBox(height: 10),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final (m, nom) in mots)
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
              v != null && dedans
                  ? '= ${q.ecrire(v, langue, auMoins: 2)}'
                  : trv('Entre {min} et {max}', {'min': q.ecrire(bas, langue), 'max': q.ecrire(haut, langue)}),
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
