// L'écran « Mon musée » (23/12/2026, maquettes validées par Maxime), dans Collection : une salle par page, 4 tableaux
// éclairés, une seule récolte pour tout le musée. Rien ne défile ; la pub fixe est en bas de l'écran Collection.
// Les règles (gains, prix, réserve d'un jour) sont dans musee.dart.

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/foundation.dart' show listEquals;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../dates.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show nombre;
import '../nova.dart';
import 'collection.dart';
import 'ecrans_cartes.dart';
import 'etat_cartes.dart';
import 'musee.dart';

const _or = Color(0xFFE9C46A), _orFonce = Color(0xFFB8862B), _violet = Color(0xFF8A4CF0);

/// Violet de la poussière, lisible sur fond clair ou sombre.
Color _violetTexte(BuildContext context) => estSombre(context) ? const Color(0xFFC9A8FF) : const Color(0xFF6A2FD0);

bool _court(BuildContext context) => MediaQuery.sizeOf(context).height < 700;

/// Icône et nom d'une catégorie, les éléments compris.
(IconData, String) _categorie(String album) =>
    album == albumElements ? (Icons.grid_view_rounded, tr('Les 118 éléments')) : (infoAlbum(album).$1, infoAlbum(album).$3);

/// Le mur prend la couleur de la catégorie quand la salle est complète ; bleu ardoise sinon.
Color _couleurMur(String? categorie) => switch (categorie) {
      'vivant' => const Color(0xFF1F6B52),
      'savants' => const Color(0xFF6B2D73),
      'ciel' => const Color(0xFF26337E),
      'matiere' => const Color(0xFF1C6A86),
      'decouvertes' => const Color(0xFF9A3B32),
      albumElements => const Color(0xFF7A5A12),
      _ => const Color(0xFF46507A),
    };

/// Récolte, avec une petite vibration. Renvoie ce qui a été ramassé.
int recolterMusee() {
  final n = cartes.museeRecolter();
  if (n > 0) HapticFeedback.mediumImpact();
  return n;
}

String _plus(int n) => avecSigne('+', nombre(n), etat.langue);

// ------------------------------------------------------------------ « Mes cartes | Mon musée »

class BasculeCollection extends StatelessWidget {
  final bool musee;
  final ValueChanged<bool> onChange;
  const BasculeCollection({super.key, required this.musee, required this.onChange});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget cote(IconData icone, String texte, bool valeur) {
      final choisi = valeur == musee;
      final encre = choisi ? p.surEncre : p.texteDiscret;
      return Expanded(
        child: Semantics(
          button: true,
          selected: choisi,
          child: GestureDetector(
            behavior: HitTestBehavior.opaque,
            onTap: () => onChange(valeur),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 180),
              height: _court(context) ? 34 : 40,
              padding: const EdgeInsets.symmetric(horizontal: 10),
              alignment: Alignment.center,
              decoration: BoxDecoration(color: choisi ? p.encre : p.encre.withValues(alpha: 0), borderRadius: BorderRadius.circular(22)),
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Icon(icone, size: 18, color: encre),
                  const SizedBox(width: 7),
                  Text(texte, style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: encre)),
                ]),
              ),
            ),
          ),
        ),
      );
    }

    return Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(25)),
      child: Row(children: [
        cote(Icons.style_rounded, tr('Mes cartes'), false),
        cote(Icons.museum_rounded, tr('Mon musée'), true),
      ]),
    );
  }
}

/// La poussière de la personne, en haut à droite.
class SoldePoussiere extends StatelessWidget {
  const SoldePoussiere({super.key});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: cartes,
        builder: (context, _) => Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
          decoration: BoxDecoration(color: _violet.withValues(alpha: estSombre(context) ? .28 : .12), borderRadius: BorderRadius.circular(30)),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Icon(Icons.auto_awesome_rounded, size: 16, color: _violetTexte(context)),
            const SizedBox(width: 5),
            TweenAnimationBuilder<double>(
              tween: Tween(end: cartes.poussiere.toDouble()),
              duration: const Duration(milliseconds: 900),
              curve: Curves.easeOutCubic,
              builder: (context, v, _) => Text(nombre(v.round()),
                  style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: _violetTexte(context))),
            ),
          ]),
        ),
      );
}

// ------------------------------------------------------------------ le musée

class VueMusee extends StatefulWidget {
  const VueMusee({super.key});

  @override
  State<VueMusee> createState() => _VueMuseeState();
}

class _VueMuseeState extends State<VueMusee> with TickerProviderStateMixin {
  final PageController _pages = PageController();
  late final AnimationController _chute = AnimationController(vsync: this, duration: const Duration(seconds: 7));
  late final AnimationController _envol = AnimationController(vsync: this, duration: const Duration(milliseconds: 1300));
  late final Timer _seconde;
  int _salle = 0, _ramasse = 0;

  @override
  void initState() {
    super.initState();
    cartes.charger();
    _seconde = Timer.periodic(const Duration(seconds: 1), (_) {
      cartes.museeActualiser();
      setState(() {});
    });
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    // animations réduites dans les réglages du téléphone : pas de poussière qui bouge
    MediaQuery.disableAnimationsOf(context) ? _chute.stop() : _chute.repeat();
  }

  @override
  void dispose() {
    _seconde.cancel();
    _chute.dispose();
    _envol.dispose();
    _pages.dispose();
    super.dispose();
  }

  void _aller(int s) => MediaQuery.disableAnimationsOf(context)
      ? _pages.jumpToPage(s)
      : _pages.animateToPage(s, duration: const Duration(milliseconds: 320), curve: Curves.easeOutCubic);

  void _recolter() {
    final n = recolterMusee();
    if (n == 0) return;
    setState(() => _ramasse = n);
    _envol.forward(from: 0);
  }

  void _toucher(int rang) {
    final m = cartes.col.musee;
    if (rang == m.ouverts) {
      _feuille(context, (_) => const _FeuilleAchat());
    } else if (rang < m.ouverts) {
      cartes.col.carteExposee(rang) == null ? choisirCarteMusee(context, rang) : _feuille(context, (_) => _FeuilleCarte(rang));
    }
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          if (!cartes.charge) return const Center(child: CircularProgressIndicator());
          final col = cartes.col;
          final tombe = col.museeAvantPlein != Duration.zero; // la réserve est pleine : la poussière s'arrête
          return Stack(children: [
            Center(
              // page du site sur ordinateur : une colonne
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 640),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  _Portes(salle: _salle, onTap: _aller),
                  SizedBox(height: _court(context) ? 5 : 8),
                  Expanded(
                    child: PageView.builder(
                      controller: _pages,
                      itemCount: sallesMusee,
                      onPageChanged: (s) => setState(() => _salle = s),
                      itemBuilder: (context, s) => _Salle(numero: s, onTap: _toucher, chute: tombe ? _chute : null),
                    ),
                  ),
                  _Caisse(onRecolter: _recolter),
                ]),
              ),
            ),
            Positioned.fill(
              child: IgnorePointer(
                child: AnimatedBuilder(
                  animation: _envol,
                  builder: (context, _) => !_envol.isAnimating
                      ? const SizedBox.shrink()
                      : Stack(children: [
                          Positioned.fill(child: CustomPaint(painter: _Envol(_envol.value, Directionality.of(context)))),
                          Align(
                            alignment: Alignment(0, .62 - _envol.value * .25),
                            child: Opacity(
                              opacity: (4 * (1 - _envol.value)).clamp(0.0, 1.0),
                              child: Transform.scale(scale: Curves.elasticOut.transform((_envol.value * 2).clamp(0.0, 1.0)), child: _Gagne(_ramasse)),
                            ),
                          ),
                        ]),
                ),
              ),
            ),
          ]);
        },
      );
}

class _Gagne extends StatelessWidget {
  final int n;
  const _Gagne(this.n);

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
        decoration: BoxDecoration(
            color: _violet, borderRadius: BorderRadius.circular(40), boxShadow: [BoxShadow(color: _violet.withValues(alpha: .6), blurRadius: 24)]),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          const Icon(Icons.auto_awesome_rounded, color: Colors.white, size: 26),
          const SizedBox(width: 8),
          Text(_plus(n), style: police(policeTitres, taille: 30, graisse: FontWeight.w800, couleur: Colors.white)),
        ]),
      );
}

/// Le plan : une porte par salle, avec ses 4 points (remplis, vides, fermés).
class _Portes extends StatelessWidget {
  final int salle;
  final ValueChanged<int> onTap;
  const _Portes({required this.salle, required this.onTap});

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16),
        child: Row(children: [
          for (var k = 0; k < sallesMusee; k++) ...[
            if (k > 0) const SizedBox(width: 6),
            Expanded(child: _porte(context, k)),
          ],
        ]),
      );

  Widget _porte(BuildContext context, int k) {
    final p = palette(context);
    final cartesIci = cartes.col.cartesSalle(k), ouverts = cartes.col.musee.ouverts;
    final ici = k == salle, ouverte = ouverts > k * parSalle;
    final encre = ici ? Colors.white : (ouverte ? p.texte : p.texteDiscret.withValues(alpha: .7));
    return Semantics(
      button: true,
      selected: ici,
      label: tr('Salle {n}', n: k + 1),
      excludeSemantics: true,
      child: GestureDetector(
        onTap: () => onTap(k),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 220),
          height: 42,
          decoration: BoxDecoration(
            color: ici ? _couleurMur(categorieSalle(cartesIci)) : (ouverte ? p.carte : p.pastille.withValues(alpha: .6)),
            borderRadius: const BorderRadius.vertical(top: Radius.circular(21), bottom: Radius.circular(9)),
          ),
          child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
            if (ouverte)
              Text('${k + 1}',
                  textScaler: TextScaler.noScaling, style: police(policeTitres, taille: 16, graisse: FontWeight.w800, couleur: encre, hauteur: 1.1))
            else
              Icon(Icons.lock_rounded, size: 17, color: encre),
            const SizedBox(height: 4),
            Row(mainAxisAlignment: MainAxisAlignment.center, children: [
              for (var j = 0; j < parSalle; j++)
                Container(
                  width: 5,
                  height: 5,
                  margin: const EdgeInsets.symmetric(horizontal: 1.3),
                  decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: cartesIci[j] != null ? (ici ? _or : _orFonce) : encre.withValues(alpha: k * parSalle + j < ouverts ? .45 : .16)),
                ),
            ]),
          ]),
        ),
      ),
    );
  }
}

/// Une salle : mur éclairé, 4 tableaux, plinthe, parquet et Nova.
class _Salle extends StatelessWidget {
  final int numero;
  final ValueChanged<int> onTap;
  final Animation<double>? chute;
  const _Salle({required this.numero, required this.onTap, required this.chute});

  @override
  Widget build(BuildContext context) {
    final ici = cartes.col.cartesSalle(numero);
    final poses = ici.where((c) => c != null).length;
    final categorie = categorieSalle(ici);
    final mur = Color.lerp(_couleurMur(categorie), Colors.black, estSombre(context) ? .3 : 0)!;
    return LayoutBuilder(builder: (context, c) {
      final court = c.maxHeight < 440; // petit téléphone
      const titre = 40.0;
      final sol = court ? 32.0 : math.min(56.0, c.maxHeight * .12), plaque = court ? 24.0 : 27.0, ecart = court ? 5.0 : 9.0;
      final hautTableaux = c.maxHeight - sol - titre - (court ? 4 : 14);
      final l = math.max(40.0, math.min((c.maxWidth - 58) / 2, (hautTableaux / 2 - plaque - ecart) / 1.36));
      final hCase = l * 1.36 + plaque + ecart;
      final gauche = (c.maxWidth - 2 * l - 26) / 2;
      Offset place(int k) => Offset(gauche + (k % 2) * (l + 26), titre + (hautTableaux - 2 * hCase) / 2 + (k ~/ 2) * hCase);
      final cadres = [for (var k = 0; k < parSalle; k++) place(k) & Size(l, l * 1.36)];
      return ClipRect(
        child: Stack(children: [
          Positioned.fill(child: CustomPaint(painter: _Mur(mur, sol, [for (var k = 0; k < parSalle; k++) if (ici[k] != null) cadres[k]]))),
          Positioned(
            left: 16,
            right: 16,
            top: 8,
            height: titre - 8,
            child: Row(children: [
              Icon(categorie == null ? Icons.museum_rounded : _categorie(categorie).$1, size: 20, color: _or),
              const SizedBox(width: 7),
              Expanded(
                child: Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Text(categorie == null ? tr('Salle {n}', n: numero + 1) : _categorie(categorie).$2,
                        style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: Colors.white)),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              if (categorie != null)
                Container(
                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                    decoration: BoxDecoration(color: _or, borderRadius: BorderRadius.circular(20)),
                    child: Text(tr('Bonus +20 %'), style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: const Color(0xFF3A2600))))
              else if (poses > 0)
                Text(trv('{a} sur {b}', {'a': '$poses', 'b': '$parSalle'}),
                    style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: Colors.white.withValues(alpha: .85))),
            ]),
          ),
          for (var k = 0; k < parSalle; k++)
            Positioned(
              left: place(k).dx,
              top: place(k).dy,
              width: l,
              height: hCase,
              child: ici[k] != null ? _tableau(ici[k]!, numero * parSalle + k, l, plaque) : _vide(numero * parSalle + k, l),
            ),
          if (chute != null && poses > 0)
            Positioned.fill(
              child: IgnorePointer(
                child: RepaintBoundary(
                  child: CustomPaint(
                    painter: _Chute(chute!, [
                      for (var k = 0; k < parSalle; k++)
                        if (ici[k] != null) (cadres[k], ici[k]!.rarete),
                    ]),
                  ),
                ),
              ),
            ),
          PositionedDirectional(
              end: 16,
              bottom: 3,
              child: Nova(taille: math.max(44, sol * 1.02), humeur: poses == parSalle ? HumeurNova.fiere : HumeurNova.contente)),
        ]),
      );
    });
  }

  Widget _tableau(CarteCollection c, int rang, double l, double plaque) => Semantics(
        button: true,
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTap: () => onTap(rang),
          child: Column(children: [
            SizedBox(width: l, height: l * 1.36, child: VisuelCarte(carte: c, largeur: l, marge: false, vignette: true)),
            const SizedBox(height: 5),
            Container(
              height: plaque - 5,
              constraints: BoxConstraints(maxWidth: l),
              padding: EdgeInsets.symmetric(horizontal: l >= 110 ? 11 : 9),
              decoration: BoxDecoration(
                  gradient: const LinearGradient(colors: [Color(0xFFF6DC92), Color(0xFFD9A93F)], begin: Alignment.topCenter, end: Alignment.bottomCenter),
                  borderRadius: BorderRadius.circular(5),
                  boxShadow: const [BoxShadow(color: Color(0x55000000), blurRadius: 3, offset: Offset(0, 2))]),
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Text(_plus(gainMusee[c.rarete]), style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: const Color(0xFF3A2600))),
                  const SizedBox(width: 3),
                  const Icon(Icons.auto_awesome_rounded, size: 13, color: Color(0xFF6A2FD0)),
                  if (l >= 110) ...[
                    const SizedBox(width: 4),
                    Text(tr('par jour'), style: police(policeTexte, taille: 11.5, graisse: FontWeight.w700, couleur: const Color(0xFF5B4310))),
                  ],
                ]),
              ),
            ),
          ]),
        ),
      );

  Widget _vide(int rang, double l) {
    final m = cartes.col.musee;
    final ouvert = rang < m.ouverts, prochain = rang == m.ouverts, petit = l < 90; // petit téléphone : sans les mots
    return Align(
      alignment: Alignment.topCenter,
      child: Semantics(
        button: ouvert || prochain,
        label: ouvert ? tr('Poser une carte') : prochain ? tr('Ouvrir un emplacement') : null,
        excludeSemantics: true,
        child: GestureDetector(
          behavior: HitTestBehavior.opaque,
          onTap: ouvert || prochain ? () => onTap(rang) : null,
          child: CustomPaint(
            painter: _Pointille(Colors.white.withValues(alpha: ouvert ? .75 : prochain ? .5 : .2), l * .1),
            child: SizedBox(
              width: l,
              height: l * 1.36,
              child: Padding(
                padding: const EdgeInsets.all(8),
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                    Container(
                      width: l * .34,
                      height: l * .34,
                      decoration: BoxDecoration(shape: BoxShape.circle, color: ouvert ? Colors.white : Colors.white.withValues(alpha: prochain ? .2 : .08)),
                      child: Icon(ouvert ? Icons.add_rounded : Icons.lock_rounded,
                          size: l * (ouvert ? .24 : .17), color: ouvert ? const Color(0xFF2B2F55) : Colors.white.withValues(alpha: prochain ? 1 : .4)),
                    ),
                    if (!petit && (ouvert || prochain)) const SizedBox(height: 10),
                    if (ouvert && !petit)
                      SizedBox(
                        width: math.max(80, l - 20),
                        child: Text(tr('Poser une carte'),
                            textAlign: TextAlign.center, style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.25)),
                      ),
                    if (prochain && petit) const SizedBox(height: 6),
                    if (prochain)
                      Container(
                        padding: EdgeInsets.symmetric(horizontal: petit ? 9 : 14, vertical: petit ? 3 : 7),
                        decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(30)),
                        child: Row(mainAxisSize: MainAxisSize.min, children: [
                          if (!petit) ...[
                            Text(tr('Ouvrir'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: const Color(0xFF17161F))),
                            const SizedBox(width: 8),
                          ],
                          Poussiere(nombre(m.prixSuivant ?? 0), taille: 14.5),
                        ]),
                      ),
                  ]),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// En bas : ce que le musée rapporte, la réserve qui se remplit en un jour, et « Récolter ». Tout est centré, l'un sous
/// l'autre, avec un bouton sur toute la largeur, sous le pouce (Maxime, 23/12).
class _Caisse extends StatelessWidget {
  final VoidCallback onRecolter;
  const _Caisse({required this.onRecolter});

  @override
  Widget build(BuildContext context) {
    final p = palette(context), court = _court(context);
    final col = cartes.col;
    final avant = col.museeAvantPlein, plein = avant == Duration.zero;
    return Container(
      color: p.carte,
      alignment: Alignment.center,
      padding: court ? const EdgeInsets.fromLTRB(16, 6, 16, 8) : const EdgeInsets.fromLTRB(20, 11, 20, 14),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 460),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          FittedBox(
            fit: BoxFit.scaleDown,
            child: Text.rich(
              TextSpan(children: [
                TextSpan(text: '${_plus(col.museeParJour.round())} ', style: police(policeTitres, taille: court ? 19 : 23, graisse: FontWeight.w800, couleur: p.texte)),
                TextSpan(text: tr('par jour'), style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texte)),
                TextSpan(text: '   ·   ', style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
                TextSpan(
                    text: avant == null
                        ? tr('Expose une carte pour commencer')
                        : plein
                            ? tr('Réserve pleine')
                            : trv('Pleine dans {temps}', {'temps': dureeCourte(avant + const Duration(seconds: 59))}),
                    style: police(policeTexte, taille: 14, graisse: plein ? FontWeight.w800 : FontWeight.w500, couleur: plein ? _violetTexte(context) : p.texteDiscret)),
              ]),
              maxLines: 1,
            ),
          ),
          SizedBox(height: court ? 5 : 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(5),
            child: LinearProgressIndicator(value: col.museeRemplie, minHeight: court ? 6 : 8, color: _violet, backgroundColor: p.pastille),
          ),
          SizedBox(height: court ? 7 : 11),
          SizedBox(width: double.infinity, child: BoutonRecolter(onTap: onRecolter, hauteur: court ? 42 : 52)),
        ]),
      ),
    );
  }
}

/// « Récolter 128 » : gris tant qu'il n'y a rien à ramasser.
class BoutonRecolter extends StatelessWidget {
  final VoidCallback onTap;
  final double hauteur;
  const BoutonRecolter({super.key, required this.onTap, this.hauteur = 54});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = cartes.col.musee.reserve.floor();
    final encre = n > 0 ? Colors.white : p.texteDiscret;
    return DecoratedBox(
      decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(30),
          boxShadow: [if (n > 0) BoxShadow(color: _violet.withValues(alpha: .4), blurRadius: hauteur / 4, offset: const Offset(0, 4))]),
      child: Material(
        color: n > 0 ? _violet : p.pastille,
        borderRadius: BorderRadius.circular(30),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: n > 0 ? onTap : null,
          child: Container(
            height: hauteur,
            padding: EdgeInsets.symmetric(horizontal: hauteur * .36),
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Text(n > 0 ? trv('Récolter {n}', {'n': nombre(n)}) : tr('Récolter'),
                    style: police(policeTexte, taille: hauteur * .315, graisse: FontWeight.w800, couleur: encre)),
                const SizedBox(width: 6),
                Icon(Icons.auto_awesome_rounded, size: hauteur * .37, color: encre),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

/// Dans l'onglet Jouer, sous la collection : le musée et sa récolte. Rien tant qu'il n'y a aucune carte.
class LigneMusee extends StatelessWidget {
  /// Petit téléphone : ligne plus basse.
  final bool serre;
  const LigneMusee({super.key, this.serre = false});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final p = palette(context), col = cartes.col;
          if (!cartes.charge || col.total == 0) return const SizedBox.shrink();
          final vide = col.musee.nombre == 0;
          return Padding(
            padding: EdgeInsets.only(top: serre ? 7 : 11),
            child: Material(
              color: p.carte,
              borderRadius: BorderRadius.circular(serre ? 18 : 24),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () => ouvrirCollection(context, musee: true),
                child: Padding(
                  padding: serre ? const EdgeInsetsDirectional.fromSTEB(12, 6, 8, 6) : const EdgeInsetsDirectional.fromSTEB(16, 10, 11, 10),
                  child: Row(children: [
                    Container(
                        width: serre ? 36 : 44,
                        height: serre ? 36 : 44,
                        decoration: BoxDecoration(color: _couleurMur('vivant'), shape: BoxShape.circle),
                        child: Icon(Icons.museum_rounded, color: _or, size: serre ? 20 : 24)),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        surUneLigne(Text(tr('Mon musée'), maxLines: 1, overflow: TextOverflow.ellipsis, style: police(policeTitres, taille: serre ? 15 : 17, graisse: FontWeight.w800, couleur: p.texte)), mini: .55),
                        Text(
                            vide
                                ? tr('Expose tes cartes : elles rapportent de la poussière')
                                : '${_plus(col.museeParJour.round())} ${tr('par jour')}',
                            maxLines: vide && !serre ? 2 : 1,
                            overflow: TextOverflow.ellipsis,
                            style: police(policeTexte, taille: serre ? 12 : 13, couleur: p.texteDiscret, hauteur: 1.3)),
                      ]),
                    ),
                    const SizedBox(width: 10),
                    if (col.musee.reserve >= 1)
                      ConstrainedBox(constraints: const BoxConstraints(maxWidth: 160), child: BoutonRecolter(onTap: recolterMusee, hauteur: serre ? 38 : 44))
                    else
                      Padding(padding: const EdgeInsetsDirectional.only(end: 6), child: Icon(Icons.chevron_right_rounded, color: p.texteDiscret)),
                  ]),
                ),
              ),
            ),
          );
        },
      );
}

// ------------------------------------------------------------------ les feuilles du bas

Future<T?> _feuille<T>(BuildContext context, WidgetBuilder contenu) {
  final p = palette(context);
  return showModalBottomSheet<T>(
    context: context,
    isScrollControlled: true,
    useSafeArea: true,
    showDragHandle: true,
    backgroundColor: p.fond,
    constraints: BoxConstraints(maxWidth: 640, maxHeight: MediaQuery.sizeOf(context).height * .9),
    builder: (context) => SafeArea(
      top: false,
      child: Padding(padding: const EdgeInsets.fromLTRB(16, 0, 16, 16), child: contenu(context)),
    ),
  );
}

class _Titre extends StatelessWidget {
  final String titre, sous;
  const _Titre(this.titre, this.sous);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(titre, style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.2)),
      const SizedBox(height: 2),
      Text(sous, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.35)),
    ]);
  }
}

class _GrosBouton extends StatelessWidget {
  final String texte;
  final IconData icone;
  final Color fond, encre;
  final VoidCallback? onTap;
  const _GrosBouton(this.texte, this.icone, {required this.fond, required this.encre, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final coul = onTap == null ? p.texteDiscret : encre;
    return Material(
      color: onTap == null ? p.pastille : fond,
      borderRadius: BorderRadius.circular(30),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Container(
          height: 56,
          padding: const EdgeInsets.symmetric(horizontal: 14),
          alignment: Alignment.center,
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Icon(icone, size: 21, color: coul),
              const SizedBox(width: 8),
              Text(texte, style: police(policeTexte, taille: 16.5, graisse: FontWeight.w800, couleur: coul)),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Ouvre le choix d'une carte pour l'emplacement [rang].
Future<void> choisirCarteMusee(BuildContext context, int rang) =>
    _feuille(context, (_) => SizedBox(height: MediaQuery.sizeOf(context).height * .8, child: _FeuilleChoix(rang)));

/// Les cartes libres, celles qui rapportent le plus d'abord.
class _FeuilleChoix extends StatefulWidget {
  final int rang;
  const _FeuilleChoix(this.rang);

  @override
  State<_FeuilleChoix> createState() => _FeuilleChoixState();
}

class _FeuilleChoixState extends State<_FeuilleChoix> {
  String? _album;

  void _remplir() {
    final mieux = cartes.museeRemplir();
    final messages = ScaffoldMessenger.maybeOf(context);
    Navigator.of(context).pop();
    if (!mieux) messages?.showSnackBar(SnackBar(content: Text(tr('Ton musée est déjà au mieux.'))));
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final libres = cartes.col.museeLibres(_album);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _Titre(tr('Quelle carte exposer ?'), tr('Celles qui rapportent le plus sont en premier.')),
      const SizedBox(height: 8),
      PastillesChoix(
        valeur: _album,
        onChange: (a) => setState(() => _album = a),
        choix: [
          (null, Icons.apps_rounded, p.encre, tr('Toutes')),
          for (final a in albums) (a, infoAlbum(a).$1, infoAlbum(a).$2, infoAlbum(a).$3),
          (albumElements, Icons.grid_view_rounded, const Color(0xFF00A0BE), tr('Les 118 éléments')),
        ],
      ),
      const SizedBox(height: 8),
      Expanded(
        child: libres.isEmpty
            ? Center(
                child: Text(tr('Pas encore de carte ici. Ouvre des pochettes !'),
                    textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret)))
            : LayoutBuilder(builder: (context, c) {
                final colonnes = math.max(3, (c.maxWidth / 170).floor());
                final l = (c.maxWidth - 12 * (colonnes - 1)) / colonnes;
                return GridView.builder(
                  gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                      crossAxisCount: colonnes, mainAxisSpacing: 10, crossAxisSpacing: 12, mainAxisExtent: l * 1.36 + 28),
                  itemCount: libres.length,
                  itemBuilder: (context, i) {
                    final x = libres[i].carte;
                    return Semantics(
                      button: true,
                      child: GestureDetector(
                        behavior: HitTestBehavior.opaque,
                        onTap: () {
                          HapticFeedback.lightImpact();
                          cartes.museePoser(widget.rang, x.id);
                          Navigator.of(context).pop();
                        },
                        child: Column(children: [
                          SizedBox(width: l, height: l * 1.36, child: VisuelCarte(carte: x, largeur: l, marge: false, vignette: true)),
                          const SizedBox(height: 4),
                          SizedBox(height: 22, child: FittedBox(fit: BoxFit.scaleDown, child: Poussiere(_plus(gainMusee[x.rarete]), taille: 15))),
                        ]),
                      ),
                    );
                  },
                );
              }),
      ),
      const SizedBox(height: 10),
      _GrosBouton(tr('Remplir avec mes meilleures cartes'), Icons.auto_fix_high_rounded,
          fond: p.encre, encre: p.surEncre, onTap: cartes.col.total == 0 ? null : _remplir),
    ]);
  }
}

/// Ouvrir un emplacement : le prix, ce qu'on a, ce que ça peut rapporter.
class _FeuilleAchat extends StatelessWidget {
  const _FeuilleAchat();

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final p = palette(context), col = cartes.col, prix = col.musee.prixSuivant;
          if (prix == null) return const SizedBox.shrink();
          final manque = prix - col.poussiere, recolte = col.musee.reserve.floor();
          final libre = col.museeLibres().firstOrNull;
          Widget ligne(String a, String b, double taille) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 10),
                child: Row(children: [
                  Expanded(child: Text(a, style: police(policeTexte, taille: 15, couleur: p.texte, hauteur: 1.25))),
                  const SizedBox(width: 10),
                  Poussiere(b, taille: taille),
                ]),
              );
          void ouvrir() {
            if (manque > 0) cartes.museeRecolter();
            if (cartes.museeOuvrir()) HapticFeedback.mediumImpact();
            Navigator.of(context).pop();
          }

          return SingleChildScrollView(
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
              _Titre(tr('Ouvrir un emplacement'),
                  trv('Emplacement {a} sur {b}', {'a': '${col.musee.ouverts + 1}', 'b': '$emplacementsMusee'})),
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
                decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
                child: Column(children: [
                  ligne(tr('Prix'), nombre(prix), 17),
                  Divider(height: 1, color: p.bordure),
                  ligne(tr('Tu as'), nombre(col.poussiere), 17),
                  if (libre != null) ...[
                    Divider(height: 1, color: p.bordure),
                    ligne(tr('Avec ta meilleure carte libre'), '${_plus(gainMusee[libre.carte.rarete])} ${tr('par jour')}', 15),
                  ],
                ]),
              ),
              const SizedBox(height: 16),
              if (manque > recolte) ...[
                Text(trv('Il te manque {n} poussières.', {'n': nombre(manque - recolte)}),
                    textAlign: TextAlign.center, style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                const SizedBox(height: 10),
              ],
              _GrosBouton(manque > 0 && manque <= recolte ? trv('Récolter {n}, puis ouvrir', {'n': nombre(recolte)}) : tr('Ouvrir'),
                  manque > 0 && manque <= recolte ? Icons.auto_awesome_rounded : Icons.lock_open_rounded,
                  fond: _violet, encre: Colors.white, onTap: manque > recolte ? null : ouvrir),
            ]),
          );
        },
      );
}

/// Une carte exposée, touchée.
class _FeuilleCarte extends StatelessWidget {
  final int rang;
  const _FeuilleCarte(this.rang);

  @override
  Widget build(BuildContext context) {
    final p = palette(context), col = cartes.col;
    final x = col.musee.places[rang], c = col.carteExposee(rang);
    if (x == null || c == null) return const SizedBox.shrink();
    final bonus = categorieSalle(col.cartesSalle(rang ~/ parSalle)) != null;
    final depuis = DateTime.tryParse(x.depuis);
    Widget info(String a, String b) => Padding(
          padding: const EdgeInsets.only(bottom: 10),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(a, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.25)),
            Text(b, style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.25)),
          ]),
        );
    final l = math.min(172.0, MediaQuery.sizeOf(context).width * .42);
    return SingleChildScrollView(
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
        Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          SizedBox(width: l, height: l * 1.36, child: VisuelCarte(carte: c, largeur: l, marge: false)),
          const SizedBox(width: 16),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(c.nom(etat.langue), style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
              const SizedBox(height: 12),
              info(nomRarete(c.rarete), '${_plus(gainMusee[c.rarete])} ${tr('par jour')}'),
              if (bonus) info(tr('Bonus de la salle'), '+20 %'),
              if (depuis != null) info(tr('Exposée depuis le'), dateJourMois(depuis)),
              info(tr('Poussière déjà rapportée'), nombre(x.rapporte.floor())),
            ]),
          ),
        ]),
        const SizedBox(height: 16),
        _GrosBouton(tr('Changer de carte'), Icons.swap_horiz_rounded, fond: p.encre, encre: p.surEncre, onTap: () {
          final nav = Navigator.of(context);
          nav.pop();
          choisirCarteMusee(nav.context, rang);
        }),
        const SizedBox(height: 10),
        Row(children: [
          Expanded(
              child: _GrosBouton(tr('Voir la fiche'), Icons.menu_book_rounded,
                  fond: p.carte, encre: p.texte, onTap: () => ouvrirFicheCarte(context, c))),
          const SizedBox(width: 10),
          Expanded(
              child: _GrosBouton(tr('Retirer'), Icons.close_rounded, fond: p.carte, encre: p.texte, onTap: () {
            cartes.museeRetirer(rang);
            Navigator.of(context).pop();
          })),
        ]),
      ]),
    );
  }
}

/// Le bouton « i » : ce que rapporte chaque rareté, le bonus et la réserve.
void ouvrirGainsMusee(BuildContext context) => _feuille(context, (_) => const _FeuilleGains());

class _FeuilleGains extends StatelessWidget {
  const _FeuilleGains();

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final h = _court(context) ? 27.0 : 37.0;
    return SingleChildScrollView(
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
        _Titre(tr('Combien rapporte une carte ?'), tr('Poussière par jour, selon la rareté.')),
        const SizedBox(height: 10),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
          child: Column(children: [
            for (var r = rareteMega; r >= 0; r--)
              SizedBox(
                height: h,
                child: Row(children: [
                  SizedBox(
                    width: 108,
                    child: Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: FittedBox(
                        fit: BoxFit.scaleDown,
                        child: Text(nomRarete(r),
                            style: police(policeTexte,
                                taille: 14, graisse: FontWeight.w800, couleur: Color.lerp(couleurRarete(r), estSombre(context) ? Colors.white : Colors.black, .22)!)),
                      ),
                    ),
                  ),
                  Expanded(
                    child: Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: FractionallySizedBox(
                        widthFactor: gainMusee[r] / gainMusee.last,
                        child: Container(height: 12, decoration: BoxDecoration(color: couleurRarete(r), borderRadius: BorderRadius.circular(8))),
                      ),
                    ),
                  ),
                  SizedBox(
                      width: 46,
                      child: Text(_plus(gainMusee[r]),
                          textAlign: TextAlign.end, style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: p.texte))),
                ]),
              ),
          ]),
        ),
        const SizedBox(height: 8),
        for (final (i, t) in [
          (Icons.palette_rounded, tr('4 cartes de la même catégorie dans une salle : bonus de 20 %.')),
          (Icons.hourglass_bottom_rounded, tr('La poussière tombe en continu. La réserve se remplit en un jour, puis attend ta récolte.')),
        ])
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 5),
            child: Row(children: [
              Icon(i, size: 22, color: _violetTexte(context)),
              const SizedBox(width: 10),
              Expanded(child: Text(t, style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.3))),
            ]),
          ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ dessins

class _Mur extends CustomPainter {
  final Color mur;
  final double sol;
  final List<Rect> tableaux; // ceux qui portent une carte : un spot chacun
  _Mur(this.mur, this.sol, this.tableaux);

  @override
  void paint(Canvas canvas, Size t) {
    final bas = t.height - sol;
    final zone = Rect.fromLTWH(0, 0, t.width, bas);
    canvas.drawRect(zone, Paint()..shader = LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color.lerp(mur, Colors.black, .28)!, mur, Color.lerp(mur, Colors.white, .07)!]).createShader(zone));
    // moulures du mur
    final trait = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.2
      ..color = Colors.white.withValues(alpha: .09);
    canvas.drawRect(Rect.fromLTRB(8, 44, t.width - 8, bas - 12), trait);
    canvas.drawRect(Rect.fromLTRB(12, 48, t.width - 12, bas - 16), trait);
    // un spot par tableau
    for (final r in tableaux) {
      final halo = Rect.fromCenter(center: Offset(r.center.dx, r.top + r.height * .32), width: r.width * 1.75, height: r.height * 1.5);
      canvas.drawOval(halo, Paint()..shader = RadialGradient(colors: [const Color(0xFFFFF0C8).withValues(alpha: .5), const Color(0x00FFF0C8)]).createShader(halo));
    }
    // plinthe
    canvas.drawRect(Rect.fromLTWH(0, bas - 9, t.width, 9), Paint()..color = Color.lerp(mur, Colors.white, .22)!);
    canvas.drawRect(Rect.fromLTWH(0, bas - 1.5, t.width, 1.5), Paint()..color = Colors.black26);
    // parquet en perspective
    final s = Rect.fromLTWH(0, bas, t.width, sol);
    canvas.save();
    canvas.clipRect(s);
    canvas.drawRect(s, Paint()..shader = const LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Color(0xFF8A5A34), Color(0xFFC08A54)]).createShader(s));
    final l = Paint()
      ..color = const Color(0x40301804)
      ..strokeWidth = 1.2;
    final fuite = Offset(t.width / 2, bas - sol * 1.5);
    for (var x = -14; x <= 14; x++) {
      final b = Offset(t.width / 2 + x * t.width * .13, t.height);
      canvas.drawLine(fuite, b, l);
    }
    for (final f in [.16, .42, .8]) {
      canvas.drawLine(Offset(0, bas + sol * f), Offset(t.width, bas + sol * f), l);
    }
    final reflet = Rect.fromCenter(center: Offset(t.width / 2, bas), width: t.width * .9, height: sol * 1.5);
    canvas.drawOval(reflet, Paint()..shader = RadialGradient(colors: [const Color(0xFFFFF0C8).withValues(alpha: .35), const Color(0x00FFF0C8)]).createShader(reflet));
    canvas.restore();
  }

  @override
  bool shouldRepaint(_Mur o) => o.mur != mur || o.sol != sol || !listEquals(o.tableaux, tableaux);
}

class _Pointille extends CustomPainter {
  final Color couleur;
  final double rayon;
  _Pointille(this.couleur, this.rayon);
  @override
  void paint(Canvas canvas, Size t) {
    final r = RRect.fromRectAndRadius((Offset.zero & t).deflate(1), Radius.circular(rayon));
    canvas.drawRRect(r, Paint()..color = Colors.black.withValues(alpha: .13));
    final m = (Path()..addRRect(r)).computeMetrics().first;
    final trait = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round
      ..color = couleur;
    for (var d = 0.0; d < m.length; d += 13) {
      canvas.drawPath(m.extractPath(d, d + 7), trait);
    }
  }

  @override
  bool shouldRepaint(_Pointille o) => o.couleur != couleur;
}

/// Une petite étoile à 4 branches.
void _etoile(Canvas canvas, Offset p, double r, Color coul, double alpha) {
  canvas.drawCircle(p, r * 2.3, Paint()..color = coul.withValues(alpha: .2 * alpha));
  final e = Path();
  for (var k = 0; k < 8; k++) {
    final d = k.isEven ? r * 1.5 : r * .45, g = k * math.pi / 4;
    final q = p + Offset(math.cos(g) * d, math.sin(g) * d);
    k == 0 ? e.moveTo(q.dx, q.dy) : e.lineTo(q.dx, q.dy);
  }
  canvas.drawPath(e..close(), Paint()..color = coul.withValues(alpha: alpha));
}

const _couleursPoussiere = [Color(0xFFD9BCFF), Color(0xFFFFE9A8), Colors.white];

/// La poussière qui tombe en continu des tableaux vers le parquet : plus la carte est rare, plus il y en a.
class _Chute extends CustomPainter {
  final Animation<double> temps;
  final List<(Rect, int)> tableaux;
  _Chute(this.temps, this.tableaux) : super(repaint: temps);

  @override
  void paint(Canvas canvas, Size t) {
    for (final (k, (r, rarete)) in tableaux.indexed) {
      final h = math.Random(31 * k + rarete);
      for (var i = 0; i < 2 + rarete; i++) {
        final x = r.left + r.width * (.04 + .92 * h.nextDouble()), dep = h.nextDouble(), taille = 1.3 + 1.7 * h.nextDouble();
        final tours = 1 + h.nextInt(2); // nombre entier : la boucle se referme sans saut
        final a = (temps.value * tours + dep) % 1;
        final y = r.top + r.height * .55 + (t.height - 14 - r.top - r.height * .55) * a * a;
        final alpha = (math.sin(math.pi * a) * 1.3).clamp(0.0, 1.0);
        _etoile(canvas, Offset(x + math.sin(a * 7 + dep * 6) * 5, y), taille, _couleursPoussiere[i % 3], alpha * .9);
      }
    }
  }

  @override
  bool shouldRepaint(_Chute o) => true;
}

/// La récolte : la poussière s'envole vers le compteur, en haut.
class _Envol extends CustomPainter {
  final double t;
  final TextDirection sens;
  _Envol(this.t, this.sens);

  @override
  void paint(Canvas canvas, Size s) {
    final h = math.Random(5), droite = sens == TextDirection.ltr;
    final but = Offset(droite ? s.width - 82 : 82, -80);
    for (var i = 0; i < 70; i++) {
      final dep = Offset(s.width * (.12 + .76 * h.nextDouble()), s.height * (.35 + .5 * h.nextDouble()));
      final retard = h.nextDouble() * .4, r = 2.0 + 4 * h.nextDouble();
      final a = Curves.easeInCubic.transform(((t - retard) / .6).clamp(0.0, 1.0));
      if (a >= 1) continue;
      final c = Offset(s.width * (droite ? .3 : .7), s.height * .15);
      _etoile(canvas, dep * ((1 - a) * (1 - a)) + c * (2 * a * (1 - a)) + but * (a * a), r, _couleursPoussiere[i % 3], math.min(1, t * 8));
    }
  }

  @override
  bool shouldRepaint(_Envol o) => o.t != t;
}
