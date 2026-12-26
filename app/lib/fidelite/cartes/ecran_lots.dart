// « Acheter des cartes » (23/12/2026, demande de Maxime : « acheter en gros des cartes par catégorie ») : on choisit une
// catégorie, la taille du lot, et on paie en poussière. Tout tient sans défiler, la pub fixe est en bas. À l'ouverture :
// les 5 plus belles cartes une à une dans l'animation des pochettes, puis tout le lot d'un coup.

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show nombre;
import 'collection.dart';
import 'ecran_catalogue.dart' show ouvrirCatalogue;
import 'ecran_musee.dart' show SoldePoussiere;
import 'ecrans_cartes.dart';
import 'etat_cartes.dart';
import 'lots.dart';
import 'ouverture_paquet.dart';

Future<void> ouvrirLots(BuildContext context, {String? album}) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranLots(album: album)));

class EcranLots extends StatefulWidget {
  final String? album;
  final int lot;
  const EcranLots({super.key, this.album, this.lot = 1});

  @override
  State<EcranLots> createState() => _EcranLotsState();
}

class _EcranLotsState extends State<EcranLots> {
  late String _album = widget.album ?? 'vivant';
  late int _lot = widget.lot;
  bool _enCours = false;

  @override
  void initState() {
    super.initState();
    cartes.charger();
  }

  Future<void> _acheter() async {
    setState(() => _enCours = true);
    HapticFeedback.mediumImpact();
    Ouverture? o;
    var erreur = false;
    try {
      o = await cartes.acheterLot(lots[_lot], _album, encoreLa: () => mounted); // écran quitté pendant le chargement : rien n'est payé
    } catch (_) {
      erreur = true;
    }
    if (!mounted) return;
    setState(() => _enCours = false);
    if (erreur) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(tr('Pas de connexion : réessaie dans un moment.'))));
    } else if (o != null) {
      Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranOuvertureLot(o!, _album), fullscreenDialog: true));
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final court = MediaQuery.sizeOf(context).height < 700;
    final (icone, coul, nom) = infoAlbum(_album);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        toolbarHeight: court ? 44 : 52,
        title: FittedBox(
            fit: BoxFit.scaleDown,
            child: Text(tr('Acheter des cartes'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte))),
        actions: const [SoldePoussiere(), SizedBox(width: 14)],
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final lot = lots[_lot], manque = lot.prix - cartes.poussiere;
          return Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 560),
              child: Padding(
                padding: EdgeInsets.fromLTRB(16, court ? 0 : 6, 16, court ? 8 : 16),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  PastillesChoix(
                    valeur: _album,
                    // les éléments (Supernova) ne se vendent pas en lot : on les choisit un par un
                    onChange: (a) => a == albumElements ? ouvrirCatalogue(context, album: a) : setState(() => _album = a!),
                    choix: [
                      for (final a in albums) (a, infoAlbum(a).$1, infoAlbum(a).$2, infoAlbum(a).$3),
                      (albumElements, Icons.grid_on_rounded, couleurRarete(rareteMega), tr('Les 118 éléments')),
                    ],
                  ),
                  SizedBox(height: court ? 2 : 8),
                  Expanded(
                    child: Container(
                      clipBehavior: Clip.antiAlias,
                      decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(26),
                          gradient: RadialGradient(
                              radius: 1.1,
                              colors: [Color.lerp(coul, Colors.white, .12)!, Color.lerp(coul, const Color(0xFF14173A), .62)!])),
                      child: Column(children: [
                        const SizedBox(height: 10),
                        Expanded(child: _Pile(album: _album, icone: icone, couleur: coul, paquets: const [1, 3, 5, 7][_lot])),
                        Padding(
                          padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
                          child: Row(children: [
                            Expanded(
                              child: Align(
                                alignment: AlignmentDirectional.centerStart,
                                child: FittedBox(
                                    fit: BoxFit.scaleDown, child: Text(nom, style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.15))),
                              ),
                            ),
                            const SizedBox(width: 10),
                            // n'importe quelle carte, à l'unité
                            Flexible(
                              child: Material(
                                color: Colors.white,
                                borderRadius: BorderRadius.circular(30),
                                clipBehavior: Clip.antiAlias,
                                child: InkWell(
                                  onTap: () => ouvrirCatalogue(context, album: _album),
                                  child: Padding(
                                    padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 8),
                                    child: FittedBox(
                                      fit: BoxFit.scaleDown,
                                      child: Row(mainAxisSize: MainAxisSize.min, children: [
                                        const Icon(Icons.touch_app_rounded, size: 17, color: Color(0xFF17161F)),
                                        const SizedBox(width: 6),
                                        Text(tr('Choisir une carte'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: const Color(0xFF17161F))),
                                      ]),
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          ]),
                        ),
                      ]),
                    ),
                  ),
                  SizedBox(height: court ? 8 : 14),
                  for (var i = 0; i < lots.length; i += 2) ...[
                    if (i > 0) SizedBox(height: court ? 8 : 10),
                    Row(children: [
                      Expanded(child: _tuile(i, coul, court)),
                      SizedBox(width: court ? 8 : 10),
                      Expanded(child: _tuile(i + 1, coul, court)),
                    ]),
                  ],
                  SizedBox(height: court ? 8 : 14),
                  _bouton(lot, manque, court ? 50 : 56),
                ]),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _tuile(int i, Color coul, bool court) {
    final p = palette(context), lot = lots[i], choisi = i == _lot;
    final promesse = lot.garantie == null ? tr('1 pochette') : trv('1 {rarete} minimum', {'rarete': nomRarete(lot.garantie!)});
    return Semantics(
      button: true,
      selected: choisi,
      child: GestureDetector(
        onTap: () {
          HapticFeedback.selectionClick();
          setState(() => _lot = i);
        },
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          height: court ? 78 : 92,
          padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 7),
          decoration: BoxDecoration(
              color: p.carte, borderRadius: BorderRadius.circular(20), border: Border.all(color: choisi ? coul : p.carte, width: 3)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            // trois lignes de hauteur fixe : une grande écriture se réduit au lieu de déborder
            Expanded(flex: 5, child: Row(children: [
              Expanded(
                child: Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Text(trv('{n} cartes', {'n': '${lot.cartes}'}), style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1)),
                  ),
                ),
              ),
              if (lot.remise > 0) ...[
                const SizedBox(width: 6),
                FittedBox(fit: BoxFit.scaleDown, child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                  decoration: BoxDecoration(color: const Color(0xFF12805F), borderRadius: BorderRadius.circular(20)),
                  child: Text(avecSigne('−', pourcentEcrit('${lot.remise}', etat.langue), etat.langue), style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: Colors.white)),
                )),
              ],
            ])),
            Expanded(flex: 4, child: Align(
              alignment: AlignmentDirectional.centerStart,
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  if (lot.garantie case final g?) ...[
                    Container(width: 9, height: 9, decoration: BoxDecoration(color: couleurRarete(g), shape: BoxShape.circle)),
                    const SizedBox(width: 5),
                  ],
                  Text(promesse, style: police(policeTexte, taille: 12.5, graisse: FontWeight.w600, couleur: p.texteDiscret)),
                ]),
              ),
            )),
            Expanded(flex: 4, child: Align(
              alignment: AlignmentDirectional.centerStart,
              child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Opacity(opacity: cartes.col.peutAcheter(lot) ? 1 : .5, child: Poussiere(nombre(lot.prix), taille: 15.5))),
            )),
          ]),
        ),
      ),
    );
  }

  Widget _bouton(Lot lot, int manque, double hauteur) {
    final p = palette(context), possible = manque <= 0;
    final encre = possible ? Colors.white : p.texteDiscret;
    return Material(
      color: possible ? const Color(0xFF8A4CF0) : p.pastille,
      borderRadius: BorderRadius.circular(30),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: possible && !_enCours ? _acheter : null,
        child: Container(
          height: hauteur,
          padding: const EdgeInsets.symmetric(horizontal: 16),
          alignment: Alignment.center,
          child: _enCours
              ? const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(strokeWidth: 3, color: Colors.white))
              : FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(
                      possible
                          ? trv('Acheter {n} cartes pour {p} ✦', {'n': '${lot.cartes}', 'p': nombre(lot.prix)})
                          : trv('Il te manque {p} ✦', {'p': nombre(manque)}),
                      style: police(policeTexte, taille: 17, graisse: FontWeight.w800, couleur: encre))),
        ),
      ),
    );
  }
}

/// Une pile de pochettes de la catégorie, plus haute quand le lot est plus gros.
class _Pile extends StatelessWidget {
  final String album;
  final IconData icone;
  final Color couleur;
  final int paquets;
  const _Pile({required this.album, required this.icone, required this.couleur, required this.paquets});

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, c) {
        final h = math.max(20.0, c.maxHeight * .8), l = h / 1.5;
        // l'éventail reste dans le cadre
        final pas = math.min(l * .42, (c.maxWidth * .92 - l * 1.35) / 6);
        return Stack(alignment: Alignment.center, children: [
          // du fond vers l'avant : les plus écartées d'abord
          for (var k = 6; k >= 0; k--)
            () {
              final cote = k == 0 ? 0 : (k.isOdd ? -1 : 1) * ((k + 1) ~/ 2);
              final la = k < paquets;
              return AnimatedOpacity(
                key: ValueKey(k),
                duration: const Duration(milliseconds: 220),
                opacity: la ? 1 : 0,
                child: TweenAnimationBuilder<double>(
                  tween: Tween(end: la ? 1 : 0),
                  duration: const Duration(milliseconds: 380),
                  curve: Curves.easeOutBack,
                  builder: (context, t, enfant) => Transform.translate(
                    offset: Offset(cote * pas * t, (cote * cote * .008 - .01) * h * t),
                    child: Transform.rotate(angle: cote * .07 * t, child: enfant),
                  ),
                  child: SizedBox(width: l, height: h, child: CustomPaint(painter: _Sachet(couleur, icone, cote.abs()))),
                ),
              );
            }(),
        ]);
      });
}

/// Une pochette aux couleurs de la catégorie : sachet brillant, soudures striées, icône et « N » doré.
class _Sachet extends CustomPainter {
  final Color couleur;
  final IconData icone;
  final int recul;
  _Sachet(this.couleur, this.icone, this.recul);

  @override
  void paint(Canvas canvas, Size s) {
    final r = Offset.zero & s, bord = s.height * .07, dents = s.width / 18;
    final f = Path()..moveTo(0, dents * .6);
    for (var i = 0; i < 18; i++) {
      f.lineTo((i + .5) * dents, 0);
      f.lineTo((i + 1) * dents, dents * .6);
    }
    f.lineTo(s.width, s.height - dents * .6);
    for (var i = 17; i >= 0; i--) {
      f.lineTo((i + .5) * dents, s.height);
      f.lineTo(i * dents, s.height - dents * .6);
    }
    f.close();
    canvas.drawShadow(f, Colors.black, 7, false);
    final sombre = Color.lerp(couleur, const Color(0xFF0B0D24), .35 + .1 * recul)!, clair = Color.lerp(couleur, Colors.white, .28 - .07 * recul)!;
    canvas.save();
    canvas.clipPath(f);
    canvas.drawRect(
        r, Paint()..shader = LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [clair, couleur, sombre], stops: const [0, .42, 1]).createShader(r));
    // reflet du plastique
    canvas.drawPath(
        Path()
          ..moveTo(s.width * .08, 0)
          ..lineTo(s.width * .34, 0)
          ..lineTo(s.width * .02, s.height)
          ..lineTo(-s.width * .24, s.height)
          ..close(),
        Paint()..color = Colors.white.withValues(alpha: .16));
    // les deux soudures
    for (final y in [0.0, s.height - bord]) {
      canvas.drawRect(Rect.fromLTWH(0, y, s.width, bord), Paint()..color = Colors.black.withValues(alpha: .16));
      for (var x = 0.0; x < s.width; x += dents * .5) {
        canvas.drawRect(Rect.fromLTWH(x, y, dents * .16, bord), Paint()..color = Colors.white.withValues(alpha: .22));
      }
    }
    canvas.restore();
    const or = Color(0xFFFFE3A0);
    final centre = Offset(s.width / 2, s.height * .45), rayon = s.width * .3;
    canvas.drawCircle(centre, rayon, Paint()..color = const Color(0xFF14173A).withValues(alpha: .38));
    canvas.drawCircle(
        centre,
        rayon,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = s.width * .014
          ..color = or);
    void ecrire(TextSpan t, Offset c) {
      final tp = TextPainter(text: t, textDirection: TextDirection.ltr)..layout();
      tp.paint(canvas, c - Offset(tp.width / 2, tp.height / 2));
      tp.dispose();
    }

    ecrire(
        TextSpan(
            text: String.fromCharCode(icone.codePoint),
            style: TextStyle(fontFamily: icone.fontFamily, package: icone.fontPackage, fontSize: rayon * 1.15, color: Colors.white)),
        centre);
    ecrire(TextSpan(text: 'NovaSTEM', style: police(policeTitres, taille: s.width * .125, graisse: FontWeight.w800, couleur: or)), Offset(s.width / 2, s.height * .81));
  }

  @override
  bool shouldRepaint(_Sachet o) => o.couleur != couleur || o.icone != icone || o.recul != recul;
}

// ------------------------------------------------------------------ l'ouverture

/// Les 5 plus belles cartes dans l'animation des pochettes, puis tout le lot.
class EcranOuvertureLot extends StatefulWidget {
  final Ouverture lot;
  final String album;
  const EcranOuvertureLot(this.lot, this.album, {super.key});

  @override
  State<EcranOuvertureLot> createState() => _EcranOuvertureLotState();
}

class _EcranOuvertureLotState extends State<EcranOuvertureLot> {
  bool _ouverte = false;

  @override
  Widget build(BuildContext context) {
    final EcranOuvertureLot(:lot, :album) = widget;
    final debut = math.max(0, lot.cartes.length - cartesParPochette);
    // fermé avant d'avoir ouvert un petit lot : ses cartes, déjà payées, sont montrées quand même
    void suite() => debut == 0 && _ouverte
        ? Navigator.of(context).pop()
        : Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => EcranLot(lot, album)));
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light.copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: const Color(0xFF070816)),
      child: Scaffold(
        backgroundColor: const Color(0xFF070816),
        body: SafeArea(
          child: OuverturePaquet(
            cartes: lot.cartes.sublist(debut),
            nouvelles: lot.nouvelles.sublist(debut),
            album: album,
            lot: lot,
            onFermer: suite,
            onOuvert: () => _ouverte = true,
            onFiche: (c) => ouvrirFicheCarte(context, c),
            boutons: [
              boutonNuit(debut == 0 ? tr('Fermer') : trv('Voir les {n} cartes', {'n': '${lot.cartes.length}'}), Icons.grid_view_rounded, suite),
            ],
          ),
        ),
      ),
    );
  }
}

/// Tout le lot, la plus rare d'abord, avec le compte par rareté.
class EcranLot extends StatelessWidget {
  final Ouverture lot;
  final String album;
  const EcranLot(this.lot, this.album, {super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final liste = lot.cartes.reversed.toList(), nouvelles = lot.nouvelles.reversed.toList();
    final parRarete = {for (var r = 9; r >= 0; r--) r: liste.where((c) => c.rarete == r).length}..removeWhere((_, n) => n == 0);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        title: Text('${infoAlbum(album).$3} · ${trv('{n} cartes', {'n': '${liste.length}'})}',
            style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListenableBuilder(
        listenable: cartes, // les noms dans la langue arrivent après
        builder: (context, _) => LayoutBuilder(builder: (context, c) {
          final colonnes = math.max(2, (c.maxWidth / 200).floor()), l = (c.maxWidth - 32) / colonnes - 12;
          return CustomScrollView(slivers: [
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 2, 16, 12),
              sliver: SliverToBoxAdapter(
                child: Wrap(spacing: 6, runSpacing: 6, children: [
                  if (lot.poussiere > 0)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(color: const Color(0xFF6A2FD0), borderRadius: BorderRadius.circular(99)),
                      child: Text(trv('Doubles : +{n} ✦', {'n': nombre(lot.poussiere)}), style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: Colors.white)),
                    ),
                  for (final e in parRarete.entries)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(color: couleurRarete(e.key), borderRadius: BorderRadius.circular(99)),
                      child: Text('${e.value} · ${nomRarete(e.key)}', style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: Colors.white)),
                    ),
                ]),
              ),
            ),
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
              sliver: SliverGrid.builder(
                gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: colonnes, mainAxisSpacing: 2, crossAxisSpacing: 0, mainAxisExtent: l * 1.36 + 12),
                itemCount: liste.length,
                itemBuilder: (context, i) => GestureDetector(
                  onTap: () => ouvrirFicheCarte(context, liste[i]),
                  child: Center(
                      child: VisuelCarte(
                          carte: liste[i],
                          largeur: l,
                          vignette: true,
                          badge: nouvelles[i] ? null : '${avecSigne('+', '${poussiereDoubleCarte[liste[i].rarete]}', etat.langue)} ✦',
                          couleurBadge: const Color(0xFF6A2FD0))),
                ),
              ),
            ),
          ]);
        }),
      ),
    );
  }
}
