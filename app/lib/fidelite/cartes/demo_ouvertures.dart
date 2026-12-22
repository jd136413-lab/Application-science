// Page d'essai des ouvertures de pochettes (22/12/2026), sur le site seulement : jouer/index.html?demo=ouvertures.
// Demande de Maxime : « change le système d'ouverture de carte pour qu'elle soit plus mise en valeur (plus grosse taille
// de carte), propose-moi 6 systèmes différents, innove ». Une seule carte à la fois, presque toute la largeur de l'écran.
// Les six gestes : retourner, épousseter, mettre au point, éclairer, charger, tirer. Absente de l'appli Android tant
// qu'il n'a pas choisi ; chaque système est un widget indépendant, prêt à passer dans EcranOuvertureCartes.

import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'demo_reflets.dart' show cartesDemo;
import 'ecrans_cartes.dart' show couleurRarete, dureeAnimation, nomRarete;
import 'reflets.dart';
import 'visuel_carte.dart';

const _nuit = Color(0xFF0B0D1E);
const _or = Color(0xFFE0A800);

class _Systeme {
  final String nom, resume, consigne;
  final IconData icone;
  final Color couleur;
  const _Systeme(this.nom, this.resume, this.consigne, this.icone, this.couleur);
}

const _systemes = [
  _Systeme('La carte lourde', 'Tu retournes la carte du doigt, à ton rythme. Une lumière s’échappe de la tranche, et plus la carte est rare, plus elle pèse.',
      'Glisse le doigt sur le côté pour la retourner', Icons.flip_rounded, Color(0xFF3D5AFE)),
  _Systeme('Les fouilles', 'La carte est ensevelie sous le sable. Tu frottes comme un archéologue et la photo apparaît morceau par morceau.',
      'Frotte pour enlever le sable', Icons.cleaning_services_rounded, Color(0xFFC98A3A)),
  _Systeme('Le télescope', 'La carte est floue et lointaine. Tu tournes la molette, elle grossit, devient nette et traverse l’oculaire.',
      'Fais glisser la molette pour mettre au point', Icons.travel_explore_rounded, Color(0xFF2AA7C9)),
  _Systeme('La lampe torche', 'La carte est dans le noir. Ta lampe en montre un petit bout : trouve les 3 indices et essaie de deviner avant que tout s’allume.',
      'Promène la lampe et trouve les 3 indices', Icons.flashlight_on_rounded, Color(0xFFE0A800)),
  _Systeme('Le réacteur', 'Tu gardes le doigt appuyé, l’énergie monte et la rareté grimpe : Commune, Rare, Épique… Où va-t-elle s’arrêter ?',
      'Garde le doigt appuyé pour charger', Icons.bolt_rounded, Color(0xFF8A4CF0)),
  _Systeme('La grande pochette', 'La pochette remplit l’écran. Tu la déchires, puis tu tires chaque carte vers le haut. Son nom n’apparaît qu’à la fin.',
      'Tire la carte vers le haut', Icons.redeem_rounded, Color(0xFFF0466B)),
];

// ------------------------------------------------------------------ le menu

class DemoOuvertures extends StatelessWidget {
  const DemoOuvertures({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: ListView(padding: const EdgeInsets.fromLTRB(16, 22, 16, 32), children: [
              Text('6 façons d’ouvrir une pochette', textAlign: TextAlign.center, style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(height: 6),
              Text('Une carte à la fois, en grand. Touche un système pour l’essayer en entier.',
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.35)),
              const SizedBox(height: 18),
              for (final (i, s) in _systemes.indexed)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Material(
                    color: p.carte,
                    borderRadius: BorderRadius.circular(20),
                    clipBehavior: Clip.antiAlias,
                    child: InkWell(
                      onTap: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => EssaiOuverture(systeme: i), fullscreenDialog: true)),
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Row(children: [
                          Container(
                            width: 52,
                            height: 66,
                            decoration: BoxDecoration(
                              gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [s.couleur, Color.lerp(s.couleur, Colors.black, .4)!]),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Icon(s.icone, color: Colors.white, size: 27),
                          ),
                          const SizedBox(width: 14),
                          Expanded(
                            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Text('${i + 1}. ${s.nom}', style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
                              const SizedBox(height: 3),
                              Text(s.resume, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.35)),
                            ]),
                          ),
                        ]),
                      ),
                    ),
                  ),
                ),
            ]),
          ),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ l'écran commun : 5 cartes, une par une

/// Une pochette d'essai : quatre cartes qui montent en rareté, puis une très belle, différente à chaque fois.
List<CarteCollection> _pochette(int n) => [
      cartesDemo[n.isEven ? 12 : 11],
      cartesDemo[10],
      cartesDemo[n.isEven ? 9 : 8],
      cartesDemo[n.isEven ? 7 : 6],
      cartesDemo[const [1, 4, 2, 5, 0, 3][n % 6]],
    ];

/// La scène donnée à chaque système : où poser la carte, et sa taille.
class _Scene {
  final Size ecran;
  final Offset centre;
  final double largeur;
  const _Scene(this.ecran, this.centre, this.largeur);
  double get hauteur => hauteurCarte(largeur);
  Rect get carte => Rect.fromCenter(center: centre, width: largeur, height: hauteur);
}

class EssaiOuverture extends StatefulWidget {
  final int systeme;
  const EssaiOuverture({super.key, required this.systeme});

  @override
  State<EssaiOuverture> createState() => _EssaiOuvertureState();
}

class _EssaiOuvertureState extends State<EssaiOuverture> with TickerProviderStateMixin {
  late int _tour = widget.systeme;
  late List<CarteCollection> _cartes = _pochette(_tour);
  int _i = 0;
  bool _revelee = false, _bilan = false, _dechiree = false;
  int _choisie = 4;
  late final AnimationController _eclat = AnimationController(vsync: this);
  late final AnimationController _depart = AnimationController(vsync: this, duration: const Duration(milliseconds: 420));

  static const _bas = 172.0; // consigne ou nom de la rareté, puis les 5 petites cartes
  static const _petite = 44.0;

  @override
  void dispose() {
    _eclat.dispose();
    _depart.dispose();
    super.dispose();
  }

  void _revele() {
    if (_revelee) return;
    final r = _cartes[_i].rarete;
    r >= 6 ? HapticFeedback.heavyImpact() : HapticFeedback.mediumImpact();
    setState(() => _revelee = true);
    _eclat
      ..duration = Duration(milliseconds: math.max(900, dureeAnimation(r).inMilliseconds))
      ..forward(from: 0);
  }

  Future<void> _suivante() async {
    if (!_revelee || _depart.isAnimating) return;
    await _depart.forward(from: 0);
    if (!mounted) return;
    setState(() {
      if (_i == _cartes.length - 1) {
        _bilan = true;
        _choisie = _i;
      } else {
        _i++;
        _revelee = false;
      }
      _depart.value = 0;
      _eclat.value = 0;
    });
  }

  void _rejouer() => setState(() {
        _tour++;
        _cartes = _pochette(_tour);
        _i = 0;
        _revelee = _bilan = _dechiree = false;
      });

  Offset _case(Size t, int k) => Offset(t.width / 2 + (k - 2) * (_petite + 9), t.height - 12 - hauteurCarte(_petite) / 2);

  Widget _systeme(_Scene s) {
    final cle = ValueKey('$_tour-$_i'), c = _cartes[_i];
    return switch (widget.systeme) {
      0 => _Lourde(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante, reste: _cartes.length - 1 - _i),
      1 => _Fouilles(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante),
      2 => _Telescope(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante, rang: _i),
      3 => _Torche(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante, rang: _i),
      4 => _Reacteur(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante),
      _ => _GrandePochette(key: cle, scene: s, carte: c, onRevele: _revele, onSuite: _suivante, aDechirer: _i == 0, onOuverte: () => setState(() => _dechiree = true)),
    };
  }

  @override
  Widget build(BuildContext context) {
    final sys = _systemes[widget.systeme];
    final montree = _bilan ? _cartes[_choisie] : _cartes[_i];
    final r = montree.rarete, cr = couleurRarete(r);
    final allumee = _revelee || _bilan;
    return Scaffold(
      backgroundColor: _nuit,
      body: SafeArea(
        child: LayoutBuilder(builder: (context, c) {
          final t = c.biggest;
          final hautScene = 50.0, basScene = t.height - _bas;
          final largeur = math.min(math.min(t.width - 36, 400.0), (basScene - hautScene - 16) / 1.36);
          final scene = _Scene(t, Offset(t.width / 2, (hautScene + basScene) / 2), largeur);
          return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
            // les photos de toute la pochette se chargent dès l'ouverture : aucune carte n'apparaît vide
            for (final k in _cartes)
              for (final petite in [false, true])
                Offstage(
                    key: ValueKey('$_tour-${k.id}-$petite'),
                    child: VisuelCarte(carte: k, largeur: petite ? _petite : largeur, vignette: petite, marge: false, reflets: false)),
            Positioned.fill(
              child: TweenAnimationBuilder<double>(
                tween: Tween(end: allumee ? 1 : 0),
                duration: const Duration(milliseconds: 700),
                builder: (_, v, __) => CustomPaint(painter: _Ambiance(centre: scene.centre, couleur: cr, force: v * (.25 + .06 * r))),
              ),
            ),
            if (!_bilan && r >= 5)
              Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _Rayonnement(_eclat, scene.centre, cr, r)))),
            if (_bilan)
              Positioned.fromRect(
                rect: scene.carte,
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 320),
                  transitionBuilder: (e, a) => ScaleTransition(scale: Tween(begin: .82, end: 1.0).animate(a), child: FadeTransition(opacity: a, child: e)),
                  child: KeyedSubtree(key: ValueKey(_choisie), child: GrandeCarte(carte: montree, largeur: largeur)),
                ),
              )
            else
              Positioned.fill(
                child: AnimatedBuilder(
                  animation: _depart,
                  child: _systeme(scene),
                  builder: (_, e) {
                    final v = Curves.easeInCubic.transform(_depart.value);
                    final cible = Offset.lerp(scene.centre, _case(t, _i), v)!;
                    final k = 1 + (_petite / largeur - 1) * v;
                    return Transform(
                      transform: Matrix4.identity()
                        ..translateByDouble(cible.dx, cible.dy, 0, 1)
                        ..scaleByDouble(k, k, 1, 1)
                        ..translateByDouble(-scene.centre.dx, -scene.centre.dy, 0, 1),
                      child: e,
                    );
                  },
                ),
              ),
            if (!_bilan) Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _Etincelles(_eclat, scene.carte, cr, r)))),
            // les cartes déjà sorties
            for (var k = 0; k < _cartes.length; k++)
              Positioned.fromRect(
                rect: Rect.fromCenter(center: _case(t, k), width: _petite, height: hauteurCarte(_petite)),
                child: GestureDetector(
                  onTap: _bilan ? () => setState(() => _choisie = k) : null,
                  child: _bilan || k < _i
                      ? AnimatedScale(
                          scale: _bilan && k == _choisie ? 1.14 : 1,
                          duration: const Duration(milliseconds: 200),
                          child: VisuelCarte(carte: _cartes[k], largeur: _petite, vignette: true, marge: false))
                      : _Emplacement(actuel: k == _i, derniere: k == _cartes.length - 1),
                ),
              ),
            // consigne, puis rareté et suite
            Positioned(
              left: 16,
              right: 16,
              top: basScene + 2,
              height: _bas - hauteurCarte(_petite) - 22,
              child: _bilan
                  ? Row(children: [
                      Expanded(child: _Bouton(texte: 'Rejouer', icone: Icons.replay_rounded, onTap: _rejouer)),
                      const SizedBox(width: 10),
                      Expanded(child: _Bouton(texte: 'Autre système', icone: Icons.apps_rounded, plein: true, onTap: () => Navigator.of(context).pop())),
                    ])
                  : AnimatedSwitcher(
                      duration: const Duration(milliseconds: 260),
                      child: _revelee
                          ? Column(key: const ValueKey('nom'), mainAxisAlignment: MainAxisAlignment.center, children: [
                              Text(r >= 6 ? '${nomRarete(r)} !' : nomRarete(r),
                                  style: police(policeTitres, taille: r >= 6 ? 27 : 22, graisse: FontWeight.w800, couleur: Color.lerp(cr, Colors.white, .35))),
                              const SizedBox(height: 2),
                              Text('Touche la carte pour continuer', style: police(policeTexte, taille: 13.5, couleur: Colors.white70)),
                            ])
                          : Center(
                              key: const ValueKey('consigne'),
                              child: Text(widget.systeme == 5 && !_dechiree ? 'Glisse le doigt de gauche à droite pour déchirer' : sys.consigne,
                                  textAlign: TextAlign.center, style: police(policeTitres, taille: 17, graisse: FontWeight.w700, couleur: Colors.white))),
                    ),
            ),
            Positioned(
              left: 4,
              right: 16,
              top: 0,
              height: 48,
              child: Row(children: [
                IconButton(tooltip: 'Fermer', icon: const Icon(Icons.close_rounded, color: Colors.white), onPressed: () => Navigator.of(context).pop()),
                Expanded(child: Text(_bilan ? 'Ta pochette' : sys.nom, style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: Colors.white))),
                if (!_bilan) Text('${_i + 1} / ${_cartes.length}', style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white70)),
              ]),
            ),
          ]);
        }),
      ),
    );
  }
}

class _Emplacement extends StatelessWidget {
  final bool actuel, derniere;
  const _Emplacement({required this.actuel, required this.derniere});

  @override
  Widget build(BuildContext context) => DecoratedBox(
        decoration: BoxDecoration(
          color: Colors.white.withValues(alpha: actuel ? .14 : .05),
          borderRadius: BorderRadius.circular(6),
          border: Border.all(color: derniere ? _or : Colors.white.withValues(alpha: actuel ? .7 : .22), width: 1.4),
        ),
        child: derniere ? const Icon(Icons.star_rounded, size: 18, color: _or) : null,
      );
}

class _Bouton extends StatelessWidget {
  final String texte;
  final IconData icone;
  final bool plein;
  final VoidCallback onTap;
  const _Bouton({required this.texte, required this.icone, required this.onTap, this.plein = false});

  @override
  Widget build(BuildContext context) => SizedBox(
        height: 48,
        child: FilledButton.icon(
          style: FilledButton.styleFrom(
            backgroundColor: plein ? Colors.white : Colors.white.withValues(alpha: .14),
            foregroundColor: plein ? _nuit : Colors.white,
            shape: const StadiumBorder(),
            padding: const EdgeInsets.symmetric(horizontal: 10),
            textStyle: police(policeTexte, taille: 14.5, graisse: FontWeight.w700),
          ),
          onPressed: onTap,
          icon: Icon(icone, size: 19),
          label: Text(texte, maxLines: 1, overflow: TextOverflow.ellipsis),
        ),
      );
}

// ------------------------------------------------------------------ lumières communes

/// Fond de nuit qui prend la couleur de la rareté quand la carte est révélée.
class _Ambiance extends CustomPainter {
  final Offset centre;
  final Color couleur;
  final double force;
  _Ambiance({required this.centre, required this.couleur, required this.force});

  @override
  void paint(Canvas canvas, Size s) {
    final zone = (Offset.zero & s).inflate(80);
    canvas.drawRect(
        zone,
        Paint()
          ..shader = ui.Gradient.radial(centre, s.longestSide * .62, [
            Color.lerp(const Color(0xFF252B5C), couleur, force.clamp(0, .8))!,
            Color.lerp(_nuit, couleur, force * .12)!,
          ]));
    final h = math.Random(7), pt = Paint();
    for (var k = 0; k < 70; k++) {
      pt.color = Colors.white.withValues(alpha: .08 + .30 * h.nextDouble());
      canvas.drawCircle(Offset(h.nextDouble() * s.width, h.nextDouble() * s.height), .5 + h.nextDouble(), pt);
    }
  }

  @override
  bool shouldRepaint(_Ambiance o) => o.force != force || o.couleur != couleur || o.centre != centre;
}

/// Faisceaux derrière la carte, à partir de Super rare : plus nombreux et plus longs avec la rareté.
class _Rayonnement extends CustomPainter {
  final Animation<double> t;
  final Offset centre;
  final Color couleur;
  final int rarete;
  _Rayonnement(this.t, this.centre, this.couleur, this.rarete) : super(repaint: t);

  @override
  void paint(Canvas canvas, Size s) {
    if (t.value <= 0) return;
    final v = t.value, entree = Curves.easeOutCubic.transform((v * 5).clamp(0, 1));
    final n = 6 + 3 * (rarete - 4), long = s.longestSide * (.35 + .06 * rarete) * entree;
    final force = (.55 - .30 * v) * (.5 + .06 * rarete);
    final trace = Path(), h = math.Random(rarete);
    for (var k = 0; k < n; k++) {
      final a = 2 * math.pi * k / n + h.nextDouble() * .3 + v * .5, e = .025 + .045 * h.nextDouble();
      trace
        ..moveTo(centre.dx, centre.dy)
        ..lineTo(centre.dx + math.cos(a - e) * long, centre.dy + math.sin(a - e) * long)
        ..lineTo(centre.dx + math.cos(a + e) * long, centre.dy + math.sin(a + e) * long)
        ..close();
    }
    canvas.drawPath(
        trace,
        Paint()
          ..shader = ui.Gradient.radial(centre, math.max(long, 1), [couleur.withValues(alpha: force), Color.lerp(couleur, Colors.white, .4)!.withValues(alpha: force * .6), couleur.withValues(alpha: 0)],
              const [0, .5, 1]));
  }

  @override
  bool shouldRepaint(_Rayonnement o) => o.rarete != rarete || o.centre != centre;
}

/// Éclair bref puis étincelles qui jaillissent des bords de la carte. Elles ne passent pas devant la photo.
class _Etincelles extends CustomPainter {
  final Animation<double> t;
  final Rect carte;
  final Color couleur;
  final int rarete;
  _Etincelles(this.t, this.carte, this.couleur, this.rarete) : super(repaint: t);

  @override
  void paint(Canvas canvas, Size s) {
    final v = t.value;
    if (v <= 0 || v >= 1) return;
    final sec = v * (t is AnimationController ? (t as AnimationController).duration!.inMilliseconds / 1000 : 1);
    if (rarete >= 3 && sec < .35) {
      canvas.drawRect((Offset.zero & s).inflate(80), Paint()..color = Colors.white.withValues(alpha: (1 - sec / .35) * math.min(.85, .08 * rarete)));
    }
    final h = math.Random(rarete * 31), pt = Paint();
    final n = math.min(180, 10 + (6 * math.pow(1.5, rarete)).round());
    for (var k = 0; k < n; k++) {
      final a = h.nextDouble() * 2 * math.pi, retard = h.nextDouble() * (rarete >= 6 ? .45 : .1), vie = ((v - retard) / (1 - retard)).clamp(0.0, 1.0);
      final loin = 30 + (60 + 16 * rarete) * h.nextDouble(), taille = 1.2 + 2.4 * h.nextDouble();
      if (vie <= 0) continue;
      final bx = carte.width / 2 / math.max(math.cos(a).abs(), .001), by = carte.height / 2 / math.max(math.sin(a).abs(), .001);
      final d = math.min(bx, by) + loin * Curves.easeOutCubic.transform(vie);
      final o = carte.center + Offset(math.cos(a) * d, math.sin(a) * d + 40 * vie * vie);
      pt.color = (k.isEven ? Colors.white : Color.lerp(couleur, Colors.white, .25)!).withValues(alpha: (1 - vie) * .95);
      canvas.drawCircle(o, taille * (1 - vie * .5), pt);
    }
  }

  @override
  bool shouldRepaint(_Etincelles o) => o.rarete != rarete || o.carte != carte;
}

/// La carte en grand. [vive] : révélée, en relief, elle suit le doigt et le téléphone ; on la touche pour continuer.
class _Grande extends StatelessWidget {
  final CarteCollection carte;
  final double largeur;
  final bool vive;
  final VoidCallback? onTap;
  const _Grande({required this.carte, required this.largeur, required this.vive, this.onTap});

  @override
  Widget build(BuildContext context) => vive
      ? CarteVivante(
          largeur: largeur,
          hauteur: hauteurCarte(largeur),
          rayon: largeur * .10,
          ombre: couleurRarete(carte.rarete),
          rarete: carte.rarete,
          onTap: onTap,
          carte: (i, t) => VisuelCarte(carte: carte, largeur: largeur, marge: false, inclinaison: i, temps: t))
      : VisuelCarte(carte: carte, largeur: largeur, marge: false);
}

/// Le dos des cartes en grand : nuit étoilée, double filet d'or et le N. [couleur] : énergie du réacteur.
class _GrandDos extends StatelessWidget {
  final double largeur;
  final Color? couleur;
  const _GrandDos({required this.largeur, this.couleur});

  @override
  Widget build(BuildContext context) => SizedBox(
        width: largeur,
        height: hauteurCarte(largeur),
        child: CustomPaint(
          painter: _PeintreDos(couleur),
          child: Center(
            child: Text('N',
                style: police(policeTitres, taille: largeur * .36, graisse: FontWeight.w800, couleur: couleur == null ? _or : Color.lerp(couleur, Colors.white, .55), hauteur: 1)
                    .copyWith(shadows: [Shadow(color: (couleur ?? _or).withValues(alpha: .7), blurRadius: 26)])),
          ),
        ),
      );
}

class _PeintreDos extends CustomPainter {
  final Color? couleur;
  _PeintreDos(this.couleur);

  @override
  void paint(Canvas canvas, Size s) {
    final L = s.width, trait = couleur ?? _or;
    final bord = RRect.fromRectAndRadius(Offset.zero & s, Radius.circular(L * .10));
    canvas.drawRRect(
        bord,
        Paint()
          ..shader = ui.Gradient.linear(Offset.zero, Offset(L, s.height), [
            Color.lerp(const Color(0xFF20265E), trait, couleur == null ? 0 : .30)!,
            const Color(0xFF14163A),
            Color.lerp(const Color(0xFF3A2A86), trait, couleur == null ? 0 : .35)!,
          ], const [0, .5, 1]));
    canvas.save();
    canvas.clipRRect(bord);
    final h = math.Random(19), pt = Paint();
    // une constellation : quelques étoiles reliées, autour du N
    final etoiles = [for (var k = 0; k < 16; k++) Offset(L * (.10 + .80 * h.nextDouble()), s.height * (k.isEven ? .07 + .24 * h.nextDouble() : .69 + .24 * h.nextDouble()))];
    final fil = Paint()
      ..color = trait.withValues(alpha: .22)
      ..strokeWidth = 1;
    for (final moitie in [0, 1]) {
      final l = [for (var k = moitie; k < 16; k += 2) etoiles[k]]..sort((a, b) => a.dx.compareTo(b.dx));
      for (var k = 1; k < l.length; k++) {
        canvas.drawLine(l[k - 1], l[k], fil);
      }
    }
    for (final e in etoiles) {
      canvas.drawCircle(e, L * .008 + L * .006 * h.nextDouble(), pt..color = Color.lerp(trait, Colors.white, .5)!);
    }
    for (var k = 0; k < 90; k++) {
      canvas.drawCircle(Offset(h.nextDouble() * L, h.nextDouble() * s.height), .4 + h.nextDouble(), pt..color = Colors.white.withValues(alpha: .10 + .25 * h.nextDouble()));
    }
    canvas.restore();
    for (final (m, e, a) in [(L * .012, L * .012, 1.0), (L * .045, L * .004, .55)]) {
      canvas.drawRRect(
          bord.deflate(m),
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = e
            ..color = trait.withValues(alpha: a));
    }
  }

  @override
  bool shouldRepaint(_PeintreDos o) => o.couleur != couleur;
}

abstract class _Ouvreur extends StatefulWidget {
  final _Scene scene;
  final CarteCollection carte;
  final VoidCallback onRevele, onSuite;
  const _Ouvreur({super.key, required this.scene, required this.carte, required this.onRevele, required this.onSuite});
}

// ------------------------------------------------------------------ 1. la carte lourde

class _Lourde extends _Ouvreur {
  final int reste;
  const _Lourde({super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite, required this.reste});

  @override
  State<_Lourde> createState() => _LourdeState();
}

class _LourdeState extends State<_Lourde> with SingleTickerProviderStateMixin {
  // angle en tours de π : 0 = dos, ±1 = face
  late final AnimationController _a = AnimationController.unbounded(vsync: this, value: 0);
  bool _finie = false;
  int _cran = 0;

  int get _r => widget.carte.rarete;
  double get _poids => 1 + .07 * _r;

  @override
  void dispose() {
    _a.dispose();
    super.dispose();
  }

  void _tirer(DragUpdateDetails d) {
    if (_finie) return;
    _a.value = (_a.value + d.delta.dx / widget.scene.largeur / _poids * 1.25).clamp(-1.0, 1.0);
    final c = (_a.value.abs() * 10).floor();
    if (c != _cran) {
      _cran = c;
      HapticFeedback.selectionClick();
    }
  }

  Future<void> _lacher(double vitesse) async {
    if (_finie) return;
    final v = _a.value;
    if (v.abs() < .30 && vitesse.abs() < 500) {
      _a.animateTo(0, duration: const Duration(milliseconds: 420), curve: Curves.easeOutBack);
      return;
    }
    _finie = true;
    final sens = v.abs() > .05 ? v.sign : (vitesse < 0 ? -1.0 : 1.0);
    await _a.animateTo(sens, duration: Duration(milliseconds: 380 + 90 * _r), curve: _r >= 6 ? Curves.easeInOutCubic : Curves.easeOutCubic);
    if (!mounted) return;
    setState(() {});
    widget.onRevele();
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene, cr = couleurRarete(_r);
    final vive = _finie && !_a.isAnimating;
    final dos = _GrandDos(largeur: s.largeur), face = _Grande(carte: widget.carte, largeur: s.largeur, vive: vive, onTap: widget.onSuite);
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: vive ? null : () => _lacher(900),
      onHorizontalDragUpdate: vive ? null : _tirer,
      onHorizontalDragEnd: vive ? null : (d) => _lacher(d.primaryVelocity ?? 0),
      child: Stack(clipBehavior: Clip.none, children: [
        if (!vive)
          for (var k = math.min(3, widget.reste); k > 0; k--)
            Positioned.fromRect(
              rect: s.carte.shift(Offset(0, -9.0 * k)),
              child: Transform.scale(scale: 1 - .035 * k, alignment: Alignment.topCenter, child: Opacity(opacity: 1 - .22 * k, child: dos)),
            ),
        Positioned.fromRect(
          rect: s.carte,
          child: AnimatedBuilder(
            animation: _a,
            builder: (context, _) {
              if (vive) return face;
              final v = _a.value, deFace = v.abs() > .5;
              final fuite = math.sin(v.abs() * math.pi); // la lumière sort quand la carte est sur la tranche
              return Stack(clipBehavior: Clip.none, fit: StackFit.expand, children: [
                if (fuite > .02)
                  Positioned.fill(
                    left: -s.largeur * .4,
                    right: -s.largeur * .4,
                    top: -s.largeur * .3,
                    bottom: -s.largeur * .3,
                    child: CustomPaint(painter: _Tranche(cr, fuite, _r)),
                  ),
                Transform(
                  alignment: Alignment.center,
                  transform: Matrix4.identity()
                    ..setEntry(3, 2, .0011)
                    ..rotateY((deFace ? v - v.sign : v) * math.pi)
                    ..scaleByDouble(1 + .05 * fuite, 1 + .05 * fuite, 1, 1),
                  child: deFace ? face : dos,
                ),
              ]);
            },
          ),
        ),
      ]),
    );
  }
}

class _Tranche extends CustomPainter {
  final Color couleur;
  final double force;
  final int rarete;
  _Tranche(this.couleur, this.force, this.rarete);

  @override
  void paint(Canvas canvas, Size s) {
    final c = s.center(Offset.zero), large = s.width * (.10 + .04 * rarete);
    canvas.drawOval(
        Rect.fromCenter(center: c, width: large, height: s.height * .92),
        Paint()
          ..color = couleur.withValues(alpha: force * (.35 + .05 * rarete).clamp(0, .85))
          ..maskFilter = MaskFilter.blur(BlurStyle.normal, large * .35));
    canvas.drawOval(
        Rect.fromCenter(center: c, width: large * .28, height: s.height * .80),
        Paint()
          ..color = Colors.white.withValues(alpha: force * .75)
          ..maskFilter = MaskFilter.blur(BlurStyle.normal, large * .12 + 1));
  }

  @override
  bool shouldRepaint(_Tranche o) => o.force != force;
}

// ------------------------------------------------------------------ 2. les fouilles

class _Fouilles extends _Ouvreur {
  const _Fouilles({super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite});

  @override
  State<_Fouilles> createState() => _FouillesState();
}

class _Grain {
  Offset p, v;
  double vie = 1;
  final double taille;
  final Color couleur;
  _Grain(this.p, this.v, this.taille, this.couleur);
}

const _sables = [Color(0xFFE9C98C), Color(0xFFD3A860), Color(0xFFB98945), Color(0xFFF4DDAE), Color(0xFF9A6E35)];

class _FouillesState extends State<_Fouilles> with TickerProviderStateMixin {
  static const _nx = 9, _ny = 12;
  final Path _trace = Path();
  final Set<int> _degagees = {};
  final List<_Grain> _grains = [];
  final ValueNotifier<int> _image = ValueNotifier(0);
  final math.Random _h = math.Random();
  Offset? _avant;
  ui.Image? _sable;
  late final AnimationController _vent = AnimationController(vsync: this, duration: const Duration(milliseconds: 900));
  late final Ticker _horloge = createTicker(_pas);
  Duration _dernier = Duration.zero;

  bool get _finie => _vent.isAnimating || _vent.isCompleted;

  @override
  void initState() {
    super.initState();
    _peindreSable();
  }

  @override
  void dispose() {
    _horloge.dispose();
    _vent.dispose();
    _image.dispose();
    _sable?.dispose();
    super.dispose();
  }

  /// Le sable : dégradé, rides de dune et milliers de grains, dessinés une seule fois.
  Future<void> _peindreSable() async {
    final L = widget.scene.largeur, H = widget.scene.hauteur, e = math.min(2.0, 720 / L); // assez fin pour un téléphone, sans remplir sa mémoire
    final enregistreur = ui.PictureRecorder();
    final c = Canvas(enregistreur)..scale(e);
    c.drawRect(Rect.fromLTWH(0, 0, L, H), Paint()..shader = ui.Gradient.linear(Offset.zero, Offset(L, H), const [Color(0xFFE8C88A), Color(0xFFCB9D55), Color(0xFFDDB873)], const [0, .6, 1]));
    final h = math.Random(5);
    for (var k = 0; k < 15; k++) {
      final y = H * k / 14, ride = Path()..moveTo(-10, y);
      for (var x = 0.0; x <= L + 20; x += 20) {
        ride.lineTo(x, y + math.sin(x / L * 5 + k * 1.3) * 9 + x * .06);
      }
      c.drawPath(ride, Paint()..style = PaintingStyle.stroke..strokeWidth = 7..color = const Color(0xFF8A5E28).withValues(alpha: .16)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
      c.drawPath(ride.shift(const Offset(0, -6)), Paint()..style = PaintingStyle.stroke..strokeWidth = 4..color = Colors.white.withValues(alpha: .20)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3));
    }
    for (final (k, couleur) in _sables.indexed) {
      c.drawPoints(ui.PointMode.points, [for (var n = 0; n < 2600; n++) Offset(h.nextDouble() * L, h.nextDouble() * H)],
          Paint()..color = couleur.withValues(alpha: .75)..strokeWidth = .8 + .35 * k..strokeCap = StrokeCap.round);
    }
    // quelques cailloux
    for (var n = 0; n < 16; n++) {
      final o = Offset(h.nextDouble() * L, h.nextDouble() * H), r = 2.5 + 4 * h.nextDouble();
      c.drawOval(Rect.fromCenter(center: o + const Offset(1.5, 2), width: r * 2.4, height: r * 1.6), Paint()..color = const Color(0x55402A10));
      c.drawOval(Rect.fromCenter(center: o, width: r * 2.4, height: r * 1.6), Paint()..color = Color.lerp(const Color(0xFF8D7350), const Color(0xFFC9B08A), h.nextDouble())!);
    }
    final dessin = enregistreur.endRecording();
    final image = await dessin.toImage((L * e).round(), (H * e).round());
    dessin.dispose();
    if (!mounted) return image.dispose();
    setState(() => _sable = image);
  }

  void _pas(Duration d) {
    final dt = math.min((d - _dernier).inMicroseconds / 1e6, 1 / 30);
    _dernier = d;
    for (final g in _grains) {
      g
        ..v += Offset(0, 620 * dt)
        ..p += g.v * dt
        ..vie -= dt * 1.5;
    }
    _grains.removeWhere((g) => g.vie <= 0);
    _image.value++;
    if (_grains.isEmpty) _horloge.stop();
  }

  void _frotter(Offset global) {
    if (_finie || _sable == null) return;
    final s = widget.scene, o = global - s.carte.topLeft, rayon = s.largeur * .14;
    if (_avant != null && (o - _avant!).distance < 4) return;
    if (_avant == null) {
      _trace
        ..moveTo(o.dx, o.dy)
        ..lineTo(o.dx + .1, o.dy);
    } else {
      _trace.lineTo(o.dx, o.dy);
    }
    final de = _avant ?? o, n = math.max(1, ((o - de).distance / 10).ceil());
    for (var k = 1; k <= n; k++) {
      final q = Offset.lerp(de, o, k / n)!;
      for (var c = 0; c < _nx * _ny; c++) {
        final m = Offset((c % _nx + .5) / _nx * s.largeur, (c ~/ _nx + .5) / _ny * s.hauteur);
        if ((m - q).distance < rayon + 8) _degagees.add(c);
      }
    }
    final elan = o - de;
    if ((Offset.zero & s.carte.size).inflate(10).contains(o)) {
      for (var k = 0; k < 5 && _grains.length < 220; k++) {
        _grains.add(_Grain(global + Offset(_h.nextDouble() * 30 - 15, _h.nextDouble() * 30 - 15), elan * 7 + Offset(_h.nextDouble() * 160 - 80, -60 - _h.nextDouble() * 120),
            1 + 2.2 * _h.nextDouble(), _sables[_h.nextInt(_sables.length)]));
      }
    }
    _avant = o;
    if (!_horloge.isActive) {
      _dernier = Duration.zero;
      _horloge.start();
    }
    _image.value++;
    if (_degagees.length % 6 == 0) HapticFeedback.selectionClick();
    if (_degagees.length > _nx * _ny * .58) _finir();
  }

  void _finir() {
    setState(() => _vent.forward().whenComplete(() {
          if (mounted) setState(() {});
        }));
    widget.onRevele();
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene, sable = _sable;
    return Listener(
      behavior: HitTestBehavior.opaque,
      onPointerDown: _finie ? null : (e) => _frotter(e.localPosition),
      onPointerMove: _finie ? null : (e) => _frotter(e.localPosition),
      onPointerUp: (_) => _avant = null,
      child: Stack(clipBehavior: Clip.none, children: [
        Positioned.fromRect(rect: s.carte, child: sable == null ? _GrandDos(largeur: s.largeur) : _Grande(carte: widget.carte, largeur: s.largeur, vive: _finie, onTap: widget.onSuite)),
        if (sable != null && !_vent.isCompleted)
          Positioned.fromRect(
            rect: s.carte,
            child: IgnorePointer(
                child: AnimatedBuilder(
                    animation: _vent,
                    builder: (_, __) => Transform.translate(
                        offset: Offset(s.largeur * .35 * Curves.easeIn.transform(_vent.value), 0),
                        child: Opacity(opacity: 1 - Curves.easeIn.transform(_vent.value), child: CustomPaint(painter: _PeintreSable(sable, _trace, s.largeur, _image)))))),
          ),
        Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _PeintreGrains(_grains, _image)))),
      ]),
    );
  }
}

class _PeintreSable extends CustomPainter {
  final ui.Image sable;
  final Path trace;
  final double largeur;
  _PeintreSable(this.sable, this.trace, this.largeur, Listenable image) : super(repaint: image);

  @override
  void paint(Canvas canvas, Size s) {
    final r = RRect.fromRectAndRadius((Offset.zero & s).inflate(1), Radius.circular(largeur * .10));
    canvas.saveLayer((Offset.zero & s).inflate(2), Paint());
    canvas.clipRRect(r);
    canvas.drawImageRect(sable, Offset.zero & Size(sable.width.toDouble(), sable.height.toDouble()), (Offset.zero & s).inflate(1), Paint()..filterQuality = FilterQuality.medium);
    // bord poudreux : des passages de plus en plus fins, sans flou (trop lent sur un petit téléphone)
    for (final (l, a) in const [(.34, .22), (.31, .30), (.28, .45), (.25, 1.0)]) {
      canvas.drawPath(
          trace,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = largeur * l
            ..strokeCap = StrokeCap.round
            ..strokeJoin = StrokeJoin.round
            ..blendMode = BlendMode.dstOut
            ..color = Colors.black.withValues(alpha: a));
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_PeintreSable o) => o.sable != sable;
}

class _PeintreGrains extends CustomPainter {
  final List<_Grain> grains;
  _PeintreGrains(this.grains, Listenable image) : super(repaint: image);

  @override
  void paint(Canvas canvas, Size s) {
    final pt = Paint();
    for (final g in grains) {
      canvas.drawCircle(g.p, g.taille, pt..color = g.couleur.withValues(alpha: g.vie.clamp(0, 1)));
    }
  }

  @override
  bool shouldRepaint(_PeintreGrains o) => false;
}

// ------------------------------------------------------------------ 3. le télescope

class _Telescope extends _Ouvreur {
  final int rang;
  const _Telescope({super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite, required this.rang});

  @override
  State<_Telescope> createState() => _TelescopeState();
}

class _TelescopeState extends State<_Telescope> with SingleTickerProviderStateMixin {
  late final double _net = const [.52, .74, .40, .80, .62][widget.rang % 5];
  double _pos = 0;
  int _cran = 0;
  // la carte traverse l'oculaire : 0 = dans la lunette, 1 = en grand devant nous
  late final AnimationController _sortie = AnimationController(vsync: this, duration: const Duration(milliseconds: 850));

  bool get _finie => _sortie.isAnimating || _sortie.isCompleted;

  @override
  void dispose() {
    _sortie.dispose();
    super.dispose();
  }

  void _tourner(double dx) {
    if (_finie) return;
    setState(() => _pos = (_pos + dx / widget.scene.ecran.width * .85).clamp(0.0, 1.0));
    final c = (_pos * 40).floor();
    if (c != _cran) {
      _cran = c;
      HapticFeedback.selectionClick();
    }
    if ((_pos - _net).abs() < .02) {
      _sortie.forward().whenComplete(() {
        if (!mounted) return;
        setState(() {});
        widget.onRevele();
      });
      setState(() => _pos = _net);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene;
    if (_sortie.isCompleted) {
      return Stack(clipBehavior: Clip.none, children: [Positioned.fromRect(rect: s.carte, child: _Grande(carte: widget.carte, largeur: s.largeur, vive: true, onTap: widget.onSuite))]);
    }
    final carte = _Grande(carte: widget.carte, largeur: s.largeur, vive: false);
    final rOculaire = s.largeur * .5, cy = s.centre.dy - s.largeur * .10;
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onHorizontalDragUpdate: (d) => _tourner(d.delta.dx),
      child: AnimatedBuilder(
        animation: _sortie,
        builder: (context, _) {
          final v = Curves.easeInOutCubic.transform(_sortie.value), ecart = (_pos - _net).abs();
          final flou = (ecart * 46).clamp(0.0, 20.0) * (1 - v);
          final zoom = ui.lerpDouble(.20 + .38 * (1 - (ecart / math.max(_net, 1 - _net))).clamp(0, 1), 1, v)!;
          final centre = Offset.lerp(Offset(s.centre.dx, cy), s.centre, v)!;
          final rayon = ui.lerpDouble(rOculaire, s.ecran.longestSide, v * v)!;
          return Stack(clipBehavior: Clip.none, children: [
            Positioned.fill(child: CustomPaint(painter: _Oculaire(centre, rayon, false, v))),
            Positioned.fill(
              child: ClipPath(
                clipper: _Rond(centre, rayon),
                child: Stack(clipBehavior: Clip.none, children: [
                  Positioned.fromRect(
                    rect: Rect.fromCenter(center: centre, width: s.largeur, height: s.hauteur),
                    child: Transform.scale(
                      scale: zoom,
                      child: flou < .3 ? carte : ImageFiltered(imageFilter: ui.ImageFilter.blur(sigmaX: flou / zoom, sigmaY: flou / zoom, tileMode: TileMode.decal), child: carte),
                    ),
                  ),
                ]),
              ),
            ),
            Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _Oculaire(centre, rayon, true, v)))),
            Positioned(
              left: s.centre.dx - s.largeur * .46,
              width: s.largeur * .92,
              top: cy + rOculaire + 22,
              height: 58,
              child: Opacity(opacity: (1 - v * 3).clamp(0, 1), child: CustomPaint(painter: _Molette(_pos, ecart))),
            ),
          ]);
        },
      ),
    );
  }
}

class _Rond extends CustomClipper<Path> {
  final Offset centre;
  final double rayon;
  _Rond(this.centre, this.rayon);
  @override
  Path getClip(Size size) => Path()..addOval(Rect.fromCircle(center: centre, radius: rayon));
  @override
  bool shouldReclip(_Rond o) => o.rayon != rayon || o.centre != centre;
}

/// L'intérieur de la lunette (ciel étoilé), puis par-dessus son anneau de métal et sa mire.
class _Oculaire extends CustomPainter {
  final Offset centre;
  final double rayon;
  final bool dessus;
  final double sortie;
  _Oculaire(this.centre, this.rayon, this.dessus, this.sortie);

  @override
  void paint(Canvas canvas, Size s) {
    final a = (1 - sortie * 1.6).clamp(0.0, 1.0);
    if (a == 0) return;
    final rond = Rect.fromCircle(center: centre, radius: rayon);
    if (!dessus) {
      canvas.drawOval(rond, Paint()..shader = ui.Gradient.radial(centre, rayon, [const Color(0xFF1B2A63).withValues(alpha: a), const Color(0xFF04050F).withValues(alpha: a)]));
      final h = math.Random(3), pt = Paint();
      for (var k = 0; k < 120; k++) {
        final d = rayon * math.sqrt(h.nextDouble()) * .97, g = h.nextDouble() * 2 * math.pi;
        canvas.drawCircle(centre + Offset(math.cos(g) * d, math.sin(g) * d), .5 + 1.2 * h.nextDouble(), pt..color = Colors.white.withValues(alpha: a * (.25 + .65 * h.nextDouble())));
      }
      return;
    }
    final mire = Paint()
      ..color = const Color(0xFF7FE3FF).withValues(alpha: .35 * a)
      ..strokeWidth = 1;
    for (final d in const [Offset(1, 0), Offset(0, 1), Offset(-1, 0), Offset(0, -1)]) {
      canvas.drawLine(centre + d * (rayon * .80), centre + d * (rayon * .98), mire);
    }
    // vignettage, puis anneau de laiton
    canvas.drawOval(rond, Paint()..shader = ui.Gradient.radial(centre, rayon, [Colors.transparent, Colors.transparent, Colors.black.withValues(alpha: .75 * a)], const [0, .72, 1]));
    canvas.drawOval(
        rond.inflate(6),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 13
          ..color = Colors.white.withValues(alpha: a)
          ..shader = ui.Gradient.linear(rond.topLeft, rond.bottomRight,
              [for (final c in const [Color(0xFFF7E3A1), Color(0xFFA57A2C), Color(0xFFF1D387), Color(0xFF6E4E18)]) c.withValues(alpha: a)], const [0, .35, .6, 1]));
  }

  @override
  bool shouldRepaint(_Oculaire o) => o.rayon != rayon || o.sortie != sortie;
}

/// La molette crantée ; sa lampe passe du rouge au vert quand on approche du point net.
class _Molette extends CustomPainter {
  final double pos, ecart;
  _Molette(this.pos, this.ecart);

  @override
  void paint(Canvas canvas, Size s) {
    final r = RRect.fromRectAndRadius(Offset.zero & s, const Radius.circular(16));
    canvas.drawRRect(
        r,
        Paint()
          ..shader = ui.Gradient.linear(Offset.zero, Offset(s.width, 0), const [Color(0xFF16182C), Color(0xFF6D7290), Color(0xFF9CA2C0), Color(0xFF6D7290), Color(0xFF16182C)], const [0, .3, .5, .7, 1]));
    canvas.save();
    canvas.clipRRect(r);
    // crans d'un cylindre : ils se resserrent vers les bords
    for (var k = 0; k < 40; k++) {
      final a = ((k / 40 + pos * 2.5) % 1) * math.pi, x = s.width / 2 - math.cos(a) * s.width / 2;
      canvas.drawRect(Rect.fromCenter(center: Offset(x, s.height / 2), width: 1 + 3 * math.sin(a), height: s.height), Paint()..color = Colors.black.withValues(alpha: .45 * math.sin(a)));
    }
    canvas.restore();
    final proche = (1 - ecart * 3.2).clamp(0.0, 1.0);
    final lampe = Color.lerp(const Color(0xFFFF4A4A), const Color(0xFF35E07C), proche)!;
    final o = Offset(s.width / 2, -9);
    canvas.drawCircle(o, 8, Paint()..color = lampe.withValues(alpha: .6)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 6));
    canvas.drawCircle(o, 4.5, Paint()..color = lampe);
  }

  @override
  bool shouldRepaint(_Molette o) => o.pos != pos;
}

// ------------------------------------------------------------------ 4. la lampe torche

class _Torche extends _Ouvreur {
  final int rang;
  const _Torche({super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite, required this.rang});

  @override
  State<_Torche> createState() => _TorcheState();
}

class _TorcheState extends State<_Torche> with TickerProviderStateMixin {
  late final List<Offset> _indices;
  final Set<int> _trouves = {};
  late final AnimationController _allumage = AnimationController(vsync: this, duration: const Duration(milliseconds: 650));
  late final AnimationController _temps = AnimationController(vsync: this, duration: const Duration(seconds: 9))..repeat();
  final ValueNotifier<Offset?> _doigt = ValueNotifier(null);

  bool get _finie => _allumage.isAnimating || _allumage.isCompleted;

  @override
  void initState() {
    super.initState();
    final h = math.Random(widget.rang * 7 + 2);
    Offset pres(double x, double y) => Offset(x + h.nextDouble() * .16 - .08, y + h.nextDouble() * .10 - .05);
    _indices = widget.rang.isEven ? [pres(.24, .20), pres(.76, .44), pres(.34, .84)] : [pres(.76, .16), pres(.22, .48), pres(.70, .82)];
  }

  @override
  void dispose() {
    _allumage.dispose();
    _temps.dispose();
    _doigt.dispose();
    super.dispose();
  }

  void _eclairer(Offset p) {
    if (_finie) return;
    // un peu au-dessus du doigt, pour qu'il ne cache pas ce qu'il éclaire
    final o = p - const Offset(0, 46), s = widget.scene;
    _doigt.value = o;
    for (var k = 0; k < 3; k++) {
      final q = s.carte.topLeft + Offset(_indices[k].dx * s.largeur, _indices[k].dy * s.hauteur);
      if (!_trouves.contains(k) && (q - o).distance < s.largeur * .10) {
        HapticFeedback.mediumImpact();
        setState(() => _trouves.add(k));
      }
    }
    if (_trouves.length == 3) {
      _allumage.forward().whenComplete(() {
        _temps.stop();
        if (mounted) setState(() {});
      });
      setState(() {});
      widget.onRevele();
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene;
    return Listener(
      behavior: HitTestBehavior.opaque,
      onPointerDown: _finie ? null : (e) => _eclairer(e.localPosition),
      onPointerMove: _finie ? null : (e) => _eclairer(e.localPosition),
      child: Stack(clipBehavior: Clip.none, children: [
        Positioned.fromRect(rect: s.carte, child: _Grande(carte: widget.carte, largeur: s.largeur, vive: _finie, onTap: widget.onSuite)),
        if (!_allumage.isCompleted)
          Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: _Noir(s, _doigt, _temps, _allumage, _indices, _trouves)))),
        if (!_finie)
          Positioned(
            left: 0,
            right: 0,
            top: s.ecran.height - _EssaiOuvertureState._bas - 6,
            child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
              for (var k = 0; k < 3; k++)
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 4),
                  child: Icon(k < _trouves.length ? Icons.lightbulb_rounded : Icons.lightbulb_outline_rounded, size: 20, color: k < _trouves.length ? const Color(0xFFFFD75A) : Colors.white38),
                ),
            ]),
          ),
      ]),
    );
  }
}

class _Noir extends CustomPainter {
  final _Scene scene;
  final ValueNotifier<Offset?> doigt;
  final Animation<double> temps, allumage;
  final List<Offset> indices;
  final Set<int> trouves;
  _Noir(this.scene, this.doigt, this.temps, this.allumage, this.indices, this.trouves) : super(repaint: Listenable.merge([doigt, temps, allumage]));

  @override
  void paint(Canvas canvas, Size s) {
    final a = 1 - Curves.easeOut.transform(allumage.value), w = temps.value * 2 * math.pi;
    // sans doigt, la lampe se promène toute seule : on comprend tout de suite
    final o = doigt.value ?? scene.centre + Offset(math.sin(w) * scene.largeur * .26, math.sin(w * 2) * scene.hauteur * .20);
    final r = scene.largeur * (.27 + 2.2 * allumage.value), zone = (Offset.zero & s).inflate(80);
    canvas.saveLayer(zone, Paint());
    canvas.drawRect(zone, Paint()..color = const Color(0xFF030409).withValues(alpha: .996 * a));
    canvas.drawCircle(o, r, Paint()..blendMode = BlendMode.dstOut..shader = ui.Gradient.radial(o, r, [Colors.black, Colors.black, Colors.black.withValues(alpha: .55), Colors.transparent], const [0, .55, .78, 1]));
    canvas.restore();
    canvas.drawCircle(o, r, Paint()..blendMode = BlendMode.plus..shader = ui.Gradient.radial(o, r, [const Color(0xFFFFE9B0).withValues(alpha: .13 * a), Colors.transparent]));
    for (var k = 0; k < indices.length; k++) {
      final q = scene.carte.topLeft + Offset(indices[k].dx * scene.largeur, indices[k].dy * scene.hauteur);
      final vu = trouves.contains(k), pouls = .5 + .5 * math.sin(w * 5 + k * 2);
      final c = (vu ? const Color(0xFFFFD75A) : Colors.white).withValues(alpha: a * (vu ? .95 : .16 + .30 * pouls));
      _etoile(canvas, q, vu ? 13 : 7 + 3 * pouls, c);
    }
  }

  void _etoile(Canvas canvas, Offset o, double r, Color c) {
    final p = Path();
    for (var k = 0; k < 8; k++) {
      final a = k * math.pi / 4, d = k.isEven ? r : r * .28, q = o + Offset(math.sin(a) * d, -math.cos(a) * d);
      k == 0 ? p.moveTo(q.dx, q.dy) : p.lineTo(q.dx, q.dy);
    }
    canvas.drawPath(p..close(), Paint()..color = c.withValues(alpha: c.a * .7)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 6));
    canvas.drawPath(p, Paint()..color = c);
  }

  @override
  bool shouldRepaint(_Noir o) => true;
}

// ------------------------------------------------------------------ 5. le réacteur

class _Reacteur extends _Ouvreur {
  const _Reacteur({super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite});

  @override
  State<_Reacteur> createState() => _ReacteurState();
}

class _ReacteurState extends State<_Reacteur> with TickerProviderStateMixin {
  int get _r => widget.carte.rarete;
  late final AnimationController _charge =
      AnimationController(vsync: this, duration: Duration(milliseconds: 750 + 300 * _r), reverseDuration: const Duration(milliseconds: 900))
        ..addListener(_suivre)
        ..addStatusListener((e) {
          if (e == AnimationStatus.completed) _liberer();
        });
  late final AnimationController _arrivee = AnimationController(vsync: this, duration: const Duration(milliseconds: 520));
  bool _finie = false;
  int _palier = 0;

  @override
  void dispose() {
    _charge.dispose();
    _arrivee.dispose();
    super.dispose();
  }

  void _suivre() {
    final p = math.min(_r, (_charge.value * (_r + 1)).floor());
    if (p == _palier) return;
    if (p > _palier) p >= 6 ? HapticFeedback.heavyImpact() : HapticFeedback.lightImpact();
    setState(() => _palier = p);
  }

  void _liberer() {
    setState(() => _finie = true);
    _arrivee.forward();
    widget.onRevele();
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene, cr = couleurRarete(_palier);
    if (_finie) {
      return Stack(clipBehavior: Clip.none, children: [
        Positioned.fromRect(
          rect: s.carte,
          child: ScaleTransition(
              scale: Tween(begin: 1.0 + .025 * _r, end: 1.0).animate(CurvedAnimation(parent: _arrivee, curve: Curves.easeOutBack)),
              child: _Grande(carte: widget.carte, largeur: s.largeur, vive: true, onTap: widget.onSuite)),
        ),
      ]);
    }
    final dos = _GrandDos(largeur: s.largeur, couleur: _charge.value > 0 ? cr : null);
    return Listener(
      behavior: HitTestBehavior.opaque,
      onPointerDown: (_) => _charge.forward(),
      onPointerUp: (_) => _finie ? null : _charge.reverse(),
      onPointerCancel: (_) => _finie ? null : _charge.reverse(),
      child: AnimatedBuilder(
        animation: _charge,
        builder: (context, _) {
          final v = _charge.value, w = v * 90;
          final secousse = Offset(math.sin(w * 1.7), math.cos(w * 2.3)) * (v * v * (1 + .55 * _palier));
          return Stack(clipBehavior: Clip.none, children: [
            Positioned.fill(child: CustomPaint(painter: _Energie(s, v, cr, _palier, _r))),
            Positioned.fromRect(
              rect: s.carte.shift(secousse),
              child: Transform.scale(scale: .90 + .06 * v, child: Stack(fit: StackFit.expand, children: [dos, CustomPaint(painter: _Jauge(v, cr, s.largeur))])),
            ),
            if (v > .02)
              Positioned(
                left: s.carte.left,
                width: s.largeur,
                top: s.carte.top + s.hauteur * .70,
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 160),
                  transitionBuilder: (e, a) => ScaleTransition(scale: Tween(begin: 1.5, end: 1.0).animate(a), child: FadeTransition(opacity: a, child: e)),
                  child: Text(nomRarete(_palier),
                      key: ValueKey(_palier),
                      textAlign: TextAlign.center,
                      style: police(policeTitres, taille: 24.0 + _palier, graisse: FontWeight.w800, couleur: Colors.white)
                          .copyWith(shadows: [Shadow(color: cr, blurRadius: 18), Shadow(color: cr, blurRadius: 6)])),
                ),
              ),
          ]);
        },
      ),
    );
  }
}

/// L'énergie : une lueur qui grossit et des particules aspirées par la carte.
class _Energie extends CustomPainter {
  final _Scene scene;
  final double v;
  final Color couleur;
  final int palier, rarete;
  _Energie(this.scene, this.v, this.couleur, this.palier, this.rarete);

  @override
  void paint(Canvas canvas, Size s) {
    if (v <= 0) return;
    canvas.drawRRect(
        RRect.fromRectAndRadius(scene.carte.deflate(8), Radius.circular(scene.largeur * .12)),
        Paint()
          ..color = couleur.withValues(alpha: .35 + .45 * v)
          ..maskFilter = MaskFilter.blur(BlurStyle.normal, 18 + 34 * v));
    final h = math.Random(11), n = 24 + 13 * palier;
    final duree = .75 + .30 * rarete; // secondes de charge : les particules gardent la même vitesse
    for (var k = 0; k < n; k++) {
      final a = h.nextDouble() * 2 * math.pi, phase = (h.nextDouble() + v * duree * (.9 + h.nextDouble())) % 1;
      final d = ui.lerpDouble(s.longestSide * .62, scene.largeur * .42, Curves.easeIn.transform(phase))!;
      final u = Offset(math.cos(a), math.sin(a)), o = scene.centre + u * d;
      canvas.drawLine(
          o,
          o + u * (8 + 26 * phase),
          Paint()
            ..strokeWidth = 1 + 1.6 * h.nextDouble()
            ..strokeCap = StrokeCap.round
            ..color = Color.lerp(couleur, Colors.white, .4 * h.nextDouble())!.withValues(alpha: math.sin(phase * math.pi) * .9));
    }
  }

  @override
  bool shouldRepaint(_Energie o) => o.v != v || o.couleur != couleur;
}

/// Le cadre de la carte se remplit de lumière, des deux côtés, de bas en haut.
class _Jauge extends CustomPainter {
  final double v, largeur;
  final Color couleur;
  _Jauge(this.v, this.couleur, this.largeur);

  @override
  void paint(Canvas canvas, Size s) {
    if (v <= 0) return;
    final cadre = RRect.fromRectAndRadius((Offset.zero & s).deflate(3), Radius.circular(largeur * .09));
    canvas.save();
    canvas.clipRect(Rect.fromLTRB(-30, s.height * (1 - v), s.width + 30, s.height + 30));
    for (final (e, flou, c) in [(12.0, 8.0, couleur), (5.0, 0.0, Color.lerp(couleur, Colors.white, .65)!)]) {
      canvas.drawRRect(
          cadre,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = e
            ..color = c
            ..maskFilter = flou > 0 ? MaskFilter.blur(BlurStyle.normal, flou) : null);
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_Jauge o) => o.v != v || o.couleur != couleur;
}

// ------------------------------------------------------------------ 6. la grande pochette

class _GrandePochette extends _Ouvreur {
  final bool aDechirer;
  final VoidCallback onOuverte;
  const _GrandePochette({required this.onOuverte, super.key, required super.scene, required super.carte, required super.onRevele, required super.onSuite, required this.aDechirer});

  @override
  State<_GrandePochette> createState() => _GrandePochetteState();
}

class _GrandePochetteState extends State<_GrandePochette> with TickerProviderStateMixin {
  late final AnimationController _dechirure = AnimationController(vsync: this, duration: const Duration(milliseconds: 420), value: widget.aDechirer ? 0 : 1);
  // la pochette ouverte descend et laisse la place à la carte
  late final AnimationController _descente = AnimationController(vsync: this, duration: const Duration(milliseconds: 520), value: widget.aDechirer ? 0 : .35);
  late final AnimationController _tirage = AnimationController(vsync: this, duration: const Duration(milliseconds: 460));
  late final AnimationController _chute = AnimationController(vsync: this, duration: const Duration(milliseconds: 620));
  int _cran = 0;

  bool get _ouverte => _dechirure.isCompleted;
  bool get _finie => _chute.isAnimating || _chute.isCompleted;

  @override
  void initState() {
    super.initState();
    if (!widget.aDechirer) _descente.forward();
  }

  @override
  void dispose() {
    _dechirure.dispose();
    _descente.dispose();
    _tirage.dispose();
    _chute.dispose();
    super.dispose();
  }

  void _cranter(double v) {
    final c = (v * 14).floor();
    if (c != _cran) {
      _cran = c;
      HapticFeedback.selectionClick();
    }
  }

  void _glisser(DragUpdateDetails d) {
    if (_finie || _dechirure.isAnimating) return;
    if (!_ouverte) {
      _dechirure.value = math.min(.99, _dechirure.value + math.max(0, d.delta.dx) / widget.scene.largeur);
      _cranter(_dechirure.value);
      if (_dechirure.value > .85) _ouvrir();
    } else if (!_descente.isAnimating && !_tirage.isAnimating) {
      _tirage.value = (_tirage.value - d.delta.dy / (widget.scene.hauteur * .75)).clamp(0.0, 1.0);
      _cranter(_tirage.value);
      if (_tirage.value >= .97) _sortir();
    }
  }

  void _lacher() {
    if (_finie) return;
    if (!_ouverte) {
      if (!_dechirure.isAnimating) _dechirure.value > .45 ? _ouvrir() : _dechirure.animateBack(0);
    } else if (_tirage.value > .45) {
      _sortir();
    } else if (!_tirage.isAnimating) {
      _tirage.animateBack(0, curve: Curves.easeOut);
    }
  }

  /// Un simple toucher fait le geste à la place du doigt.
  void _toucher() {
    if (_finie) return;
    !_ouverte ? _ouvrir() : _sortir();
  }

  Future<void> _ouvrir() async {
    if (_dechirure.isAnimating) return;
    HapticFeedback.mediumImpact();
    await _dechirure.animateTo(1, duration: const Duration(milliseconds: 380));
    if (!mounted) return;
    setState(() {});
    widget.onOuverte();
    _descente.forward();
  }

  Future<void> _sortir() async {
    if (_finie || _descente.isAnimating || _tirage.isAnimating) return;
    await _tirage.animateTo(1, duration: Duration(milliseconds: (420 * (1 - _tirage.value)).round() + 60), curve: Curves.easeOut);
    if (!mounted) return;
    _chute.forward().whenComplete(() {
      if (mounted) setState(() {});
    });
    setState(() {});
    widget.onRevele();
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.scene, r = widget.carte.rarete, cr = couleurRarete(r);
    final carte = _Grande(carte: widget.carte, largeur: s.largeur, vive: _finie, onTap: widget.onSuite);
    final bouche = s.centre.dy + s.hauteur * .20; // le haut de la pochette ouverte : il cache le nom jusqu'au bout
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: _finie ? null : _toucher,
      onPanUpdate: _finie ? null : _glisser,
      onPanEnd: _finie ? null : (_) => _lacher(),
      child: AnimatedBuilder(
        animation: Listenable.merge([_dechirure, _descente, _tirage, _chute]),
        builder: (context, _) {
          final d = Curves.easeInOutCubic.transform(_descente.value), chute = Curves.easeInCubic.transform(_chute.value), t = _tirage.value;
          final hautPochette = ui.lerpDouble(s.carte.top, bouche, d)! + chute * (s.ecran.height - bouche + 80);
          final yCarte = ui.lerpDouble(hautPochette + _bande + 14, s.carte.top, _ouverte ? Curves.easeOutSine.transform(t) : 0)!;
          final attente = _ouverte && t == 0 ? 1.0 : 0.0;
          return Stack(clipBehavior: Clip.none, children: [
            if (_ouverte && !_finie)
              Positioned.fill(child: CustomPaint(painter: _Lueur(Offset(s.centre.dx, hautPochette + _bande), s.largeur, cr, d * (.35 + .065 * r) * (1 - .4 * t)))),
            if (_ouverte) Positioned(left: s.carte.left, top: yCarte - 10 * attente, width: s.largeur, height: s.hauteur, child: carte),
            if (!_chute.isCompleted)
              Positioned(
                left: s.carte.left - 6,
                top: hautPochette,
                width: s.largeur + 12,
                height: math.max(s.hauteur, s.ecran.height - hautPochette + 60),
                child: IgnorePointer(child: CustomPaint(painter: _PeintrePochette(_dechirure.value, s.hauteur, _ouverte ? d : 0))),
              ),
          ]);
        },
      ),
    );
  }

  static const _bande = 34.0;
}

/// La lumière de la rareté monte de la pochette ouverte avant même que la carte sorte.
class _Lueur extends CustomPainter {
  final Offset bouche;
  final double largeur, force;
  final Color couleur;
  _Lueur(this.bouche, this.largeur, this.couleur, this.force);

  @override
  void paint(Canvas canvas, Size s) {
    final h = largeur * 1.25;
    final cone = Path()
      ..moveTo(bouche.dx - largeur * .47, bouche.dy)
      ..lineTo(bouche.dx - largeur * .72, bouche.dy - h)
      ..lineTo(bouche.dx + largeur * .72, bouche.dy - h)
      ..lineTo(bouche.dx + largeur * .47, bouche.dy)
      ..close();
    canvas.drawPath(
        cone,
        Paint()
          ..shader = ui.Gradient.linear(bouche, bouche - Offset(0, h), [Color.lerp(couleur, Colors.white, .5)!.withValues(alpha: force.clamp(0, 1)), couleur.withValues(alpha: (force * .55).clamp(0, 1)), couleur.withValues(alpha: 0)],
              const [0, .35, 1])
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16));
  }

  @override
  bool shouldRepaint(_Lueur o) => o.force != force || o.bouche != bouche;
}

class _PeintrePochette extends CustomPainter {
  final double dechirure, hauteur, ouverte;
  _PeintrePochette(this.dechirure, this.hauteur, this.ouverte);

  static const _bande = 34.0;

  void _dessin(Canvas canvas, Size s) {
    final L = s.width, zone = Rect.fromLTWH(0, 0, L, s.height);
    canvas.drawRect(zone, Paint()..shader = ui.Gradient.linear(Offset.zero, Offset(L, hauteur), const [Color(0xFF3D5AFE), Color(0xFF8A4CF0), Color(0xFFC03BD6)], const [0, .55, 1]));
    // plis brillants du sachet
    for (final (x, l, a) in [(.10, .05, .22), (.30, .16, .12), (.66, .08, .16), (.88, .05, .20)]) {
      canvas.drawRect(Rect.fromLTWH(L * x, 0, L * l, s.height),
          Paint()..shader = ui.Gradient.linear(Offset(L * x, 0), Offset(L * (x + l), 0), [Colors.white.withValues(alpha: 0), Colors.white.withValues(alpha: a), Colors.white.withValues(alpha: 0)], const [0, .5, 1]));
    }
    // soudure du haut
    canvas.drawRect(Rect.fromLTWH(0, 0, L, _bande), Paint()..color = Colors.black.withValues(alpha: .16));
    for (var x = 5.0; x < L; x += 7) {
      canvas.drawLine(Offset(x, 4), Offset(x, _bande - 9), Paint()..color = Colors.white.withValues(alpha: .22)..strokeWidth = 1.4);
    }
    void texte(String t, double y, double taille, FontWeight g, double espace) {
      final p = TextPainter(
          text: TextSpan(text: t, style: police(policeTitres, taille: taille, graisse: g, couleur: Colors.white, hauteur: 1).copyWith(letterSpacing: espace, shadows: const [Shadow(color: Color(0x66000000), blurRadius: 14)])),
          textDirection: TextDirection.ltr)
        ..layout();
      p.paint(canvas, Offset((L - p.width) / 2, y));
      p.dispose();
    }

    if (ouverte > .6) return; // la pochette ouverte sert de fond à la consigne et aux petites cartes
    texte('N', hauteur * .27, L * .42, FontWeight.w800, 0);
    texte('NovaSTEM', hauteur * .63, L * .088, FontWeight.w800, 0);
    texte('5 CARTES', hauteur * .72, L * .046, FontWeight.w700, 3);
  }

  /// Le bord déchiré : une ligne en dents irrégulières.
  Path _bord(double L, double jusqua) {
    final h = math.Random(4), p = Path()..moveTo(-2, _bande);
    for (var x = 0.0; x <= jusqua; x += 9) {
      p.lineTo(x, _bande + h.nextDouble() * 7 - 3.5);
    }
    return p..lineTo(jusqua, _bande);
  }

  @override
  void paint(Canvas canvas, Size s) {
    final L = s.width, x = L * dechirure;
    // le corps
    canvas.save();
    canvas.clipPath(Path.from(_bord(L, L))
      ..lineTo(L + 2, s.height)
      ..lineTo(-2, s.height)
      ..close());
    _dessin(canvas, s);
    canvas.restore();
    if (dechirure > 0) {
      canvas.drawPath(_bord(L, x), Paint()..style = PaintingStyle.stroke..strokeWidth = 2.4..color = Colors.white.withValues(alpha: .9));
    }
    if (ouverte >= 1) return;
    // la languette : encore attachée à droite du doigt, soulevée à gauche ; elle s'envole à la fin
    if (dechirure < 1) {
      canvas.save();
      canvas.clipRect(Rect.fromLTRB(x, -4, L + 2, _bande + 1));
      _dessin(canvas, s);
      canvas.restore();
    }
    if (dechirure > 0) {
      canvas.save();
      if (dechirure >= 1) canvas.translate(L * .5 * ouverte, -260 * ouverte);
      canvas
        ..translate(x, _bande)
        ..rotate(.12 + .30 * dechirure + ouverte)
        ..translate(-x, -_bande)
        ..clipRect(Rect.fromLTRB(-2, -4, x, _bande));
      _dessin(canvas, s);
      canvas.restore();
      if (dechirure < 1) {
        canvas.drawCircle(Offset(x, _bande), 16, Paint()..color = const Color(0xFFFFF3C0).withValues(alpha: .9)..maskFilter = const MaskFilter.blur(BlurStyle.normal, 11));
      }
    }
  }

  @override
  bool shouldRepaint(_PeintrePochette o) => o.dechirure != dechirure || o.ouverte != ouverte || o.hauteur != hauteur;
}
