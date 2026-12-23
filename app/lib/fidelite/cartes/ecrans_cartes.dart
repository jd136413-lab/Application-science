// Écrans des cartes à collectionner (21/12/2026), d'après les planches 153-154 validées par Maxime (« OK, mets-le à la
// place du tableau périodique, dans les jeux ») :
//  • la carte « Ta collection » de l'onglet Jouer ;
//  • l'écran Collection : compteur, pochettes, 6 catégories (les 118 éléments = 6e, cartes
//    « Supernova », 21/12) ;
//  • un album, la fiche d'une carte (résumé Wikipédia), la recherche, les probabilités ;
//  • l'ouverture d'une pochette : 5 cartes qu'on retourne, la plus rare en dernier (la scène est dans
//    ouverture_paquet.dart, les effets par rareté dans montee.dart).

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:intl/intl.dart' show NumberFormat;
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../notifications.dart' show notificationsPossibles;
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show ouvrirTableau, nombre, BlocProduction, toucherElement;
import '../elements.dart';
import '../jeux/jeux_commun.dart' show BoutonJeu, insecables;
import 'alerte_pochettes.dart';
import 'cartes_reseau.dart';
import 'chargement_cartes.dart';
import 'collection.dart';
import 'ecran_catalogue.dart' show ouvrirCatalogue;
import 'ecran_lots.dart';
import 'ecran_musee.dart';
import 'etat_cartes.dart';
import 'infos_cartes.dart';
import 'ouverture_paquet.dart';
import 'visuel_carte.dart';

export 'visuel_carte.dart' show VisuelCarte;

Color couleurRarete(int r) => Color(couleursRaretes[r]);
String nomRarete(int r) => tr(nomsRaretes[r]);

/// Album : icône, couleur, nom.
(IconData, Color, String) infoAlbum(String a) => switch (a) {
      'decouvertes' => (Icons.emoji_objects_rounded, const Color(0xFFF0466B), tr('Découvertes')),
      'savants' => (Icons.person_rounded, const Color(0xFF8A4CF0), tr('Savants')),
      'vivant' => (Icons.pets_rounded, const Color(0xFFD9A400), tr('Le vivant')),
      'ciel' => (Icons.public_rounded, const Color(0xFF5B4CF0), tr('Le ciel')),
      _ => (Icons.diamond_rounded, const Color(0xFF1E8FE0), tr('Terre et matière')),
    };

/// Nombre total de cartes de chaque album (Release « cartes » vérifiée le 22/12/2026 ; l'index exact est lu en ligne).
const Map<String, int> totalAlbum = {'decouvertes': 7860, 'savants': 127243, 'vivant': 679645, 'ciel': 146250, 'matiere': 39002};

/// Groupes du vivant (iNaturalist) pour le filtre de l'album.
const Map<String, String> groupesVivant = {
  'Aves': 'Oiseaux', 'Mammalia': 'Mammifères', 'Reptilia': 'Reptiles', 'Amphibia': 'Amphibiens', 'Actinopterygii': 'Poissons',
  'Insecta': 'Insectes', 'Arachnida': 'Araignées', 'Mollusca': 'Mollusques', 'Plantae': 'Plantes', 'Fungi': 'Champignons',
};

String get _langue => etat.langue;

/// Icône des espèces sans photo, selon leur groupe (iNaturalist).
IconData iconeGroupe(String? g) => switch (g) {
      'Aves' => Icons.flutter_dash_rounded,
      'Insecta' || 'Arachnida' => Icons.bug_report_rounded,
      'Plantae' => Icons.local_florist_rounded,
      'Fungi' => Icons.umbrella_rounded,
      'Actinopterygii' => Icons.set_meal_rounded,
      'Mammalia' => Icons.cruelty_free_rounded,
      'Reptilia' || 'Amphibia' => Icons.pest_control_rodent_rounded,
      'Mollusca' => Icons.blur_circular_rounded,
      _ => Icons.pets_rounded,
    };

/// Poussière d'étoile : petite étoile violette + nombre.
class Poussiere extends StatelessWidget {
  final String texte;
  final double taille;
  const Poussiere(this.texte, {super.key, this.taille = 14});

  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.auto_awesome_rounded, size: taille * 1.05, color: const Color(0xFF8A4CF0)),
        SizedBox(width: taille * 0.25),
        Text(texte, style: police(policeTexte, taille: taille, graisse: FontWeight.w800, couleur: const Color(0xFF8A4CF0))),
      ]);
}

/// Des pastilles rondes, toutes visibles d'un coup, sans rien faire glisser (Maxime, 22/12). Le nom du choix s'écrit à côté.
class PastillesChoix extends StatelessWidget {
  final List<(String?, IconData, Color, String)> choix; // valeur, icône, couleur, nom
  final String? valeur;
  final ValueChanged<String?> onChange;
  const PastillesChoix({super.key, required this.choix, required this.valeur, required this.onChange});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return LayoutBuilder(builder: (context, c) {
      final cote = math.min(46.0, c.maxWidth / choix.length - 4);
      return Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        for (final (v, icone, coul, nom) in choix)
          Semantics(
            button: true,
            selected: v == valeur,
            label: nom,
            child: Tooltip(
              message: nom,
              excludeFromSemantics: true,
              child: GestureDetector(
                behavior: HitTestBehavior.opaque,
                onTap: () => onChange(v),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 5),
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 180),
                    width: cote,
                    height: cote,
                    decoration: BoxDecoration(
                        color: v == valeur ? coul : p.carte,
                        shape: BoxShape.circle,
                        boxShadow: [if (v == valeur) BoxShadow(color: coul.withValues(alpha: .45), blurRadius: 10, offset: const Offset(0, 3))]),
                    child: Icon(icone, size: cote * .52, color: v == valeur ? Colors.white : coul),
                  ),
                ),
              ),
            ),
          ),
      ]);
    });
  }
}

/// Une pastille de couleur par rareté, de la plus commune à la plus rare ; toucher celle qui est choisie l'enlève.
class PastillesRarete extends StatelessWidget {
  final int? valeur;
  final int max;
  final ValueChanged<int?> onChange;
  const PastillesRarete({super.key, required this.valeur, required this.onChange, this.max = rareteMega});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Row(children: [
      for (var r = 0; r <= max; r++)
        Expanded(
          child: Semantics(
            button: true,
            selected: r == valeur,
            label: nomRarete(r),
            child: Tooltip(
              message: nomRarete(r),
              excludeFromSemantics: true,
              child: GestureDetector(
                behavior: HitTestBehavior.opaque,
                onTap: () => onChange(r == valeur ? null : r),
                child: SizedBox(
                  height: 42,
                  child: Center(
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 180),
                      width: r == valeur ? 30 : 20,
                      height: r == valeur ? 30 : 20,
                      decoration: BoxDecoration(
                          color: r == rareteMega ? null : couleurRarete(r),
                          gradient: r == rareteMega ? const LinearGradient(colors: irise) : null,
                          shape: BoxShape.circle,
                          border: r == valeur ? Border.all(color: p.texte, width: 3) : null),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
    ]);
  }
}

/// Dégradé irisé du cadre des cartes Supernova.
const List<Color> irise = [Color(0xFF00B8D9), Color(0xFF8A4CF0), Color(0xFFFF5A8A), Color(0xFFE0A800), Color(0xFF12A37F)];

Future<void> ouvrirCollection(BuildContext context, {bool musee = false}) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranCollection(musee: musee)));

// ------------------------------------------------------------------ la carte dessinée

/// Ce que montre une image liée, écrit dans la fiche et sous la photo en grand, jamais sur la carte (Maxime, 23/12) : « Espèce proche : Renard roux », « A étudié ici : Sorbonne »…
String texteLien((String, String) lien) => lien.$1 == 'decouvreur' ? '${tr('Découvert par')} : ${lien.$2}' : trv(
    switch (lien.$1) {
      'genre' || 'famille' => 'Espèce proche : {n}',
      'nom' => 'Son nom vient de : {n}',
      'auteur' => 'Son auteur : {n}',
      'travail' => 'A travaillé ici : {n}',
      'etudes' => 'A étudié ici : {n}',
      'naissance' => 'Lieu de naissance : {n}',
      'partie' => 'Fait partie de : {n}',
      'trouve' => 'Trouvé ici : {n}',
      _ => 'Catégorie : {n}',
    },
    {'n': lien.$2});

/// Le dos d'une carte (bleu nuit, « N » doré).
class DosCarte extends StatelessWidget {
  final double largeur;
  const DosCarte({super.key, required this.largeur});

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.all(5),
        child: Container(
          width: largeur,
          height: largeur * 1.36,
          decoration: BoxDecoration(
            gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFF1B1F4A), Color(0xFF2E2470)]),
            borderRadius: BorderRadius.circular(largeur * .11),
            border: Border.all(color: const Color(0x66E0A800), width: 2),
          ),
          child: Center(child: Text('N', style: police(policeTitres, taille: largeur * .3, graisse: FontWeight.w800, couleur: const Color(0xFFE0A800)))),
        ),
      );
}

/// Pastille de rareté (« Légendaire »).
class PastilleRareteCarte extends StatelessWidget {
  final int rarete;
  const PastilleRareteCarte(this.rarete, {super.key});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
        decoration: BoxDecoration(color: couleurRarete(rarete), borderRadius: BorderRadius.circular(99)),
        child: Text(nomRarete(rarete), style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: Colors.white)),
      );
}

/// « 3 h 05 », « 12 min ».
String dureeCourte(Duration d) {
  final h = d.inHours, m = d.inMinutes % 60;
  return h > 0 ? '$h h ${m.toString().padLeft(2, '0')}' : '$m min';
}

// ------------------------------------------------------------------ dans l'onglet Jouer

/// Carte « Ta collection » de l'onglet Jouer (à la place de l'ancienne carte du tableau périodique). Elle remplit la
/// place qu'on lui donne (23/12 : l'onglet tient sur une page).
class CarteCollectionJouer extends StatefulWidget {
  const CarteCollectionJouer({super.key});

  @override
  State<CarteCollectionJouer> createState() => _CarteCollectionJouerState();
}

class _CarteCollectionJouerState extends State<CarteCollectionJouer> {
  static const _nuit = Color(0xFF14173A);
  Widget? _mur;
  int _murPour = -1;

  @override
  void initState() {
    super.initState();
    cartes.charger();
  }

  /// Le fond : ses plus belles cartes en rangées penchées (des dos de cartes tant qu'elle en a peu). Refait
  /// seulement quand une carte arrive, pas à chaque minute du compte à rebours.
  Widget _fond(Collection c) {
    if (_mur != null && _murPour == c.total) return _mur!;
    _murPour = c.total;
    const l = 92.0, colonnes = 6, lignes = 4;
    // parmi les 40 plus rares, d'abord celles qui ont une image (ou les éléments, dessinés en grand)
    final rares = [for (final x in c.plusRares(40)) x.carte];
    bool imagee(CarteCollection k) => k.image != null || k.z != null || k.molecule != null;
    final belles = [...rares.where(imagee), ...rares.where((k) => !imagee(k))].take(18).toList();
    final cases = belles.length >= 18 ? 18 : math.max(12, belles.length);
    return _mur = ExcludeSemantics(
      child: RepaintBoundary(
        child: OverflowBox(
          maxWidth: double.infinity,
          maxHeight: double.infinity,
          child: Transform.rotate(
            angle: -.16,
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              for (var x = 0; x < colonnes; x++)
                Transform.translate(
                  offset: Offset(0, x.isOdd ? -l * .6 : 0),
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                    for (var y = 0; y < lignes; y++)
                      if ((x * 7 + y * 5) % cases case final k when k < belles.length)
                        VisuelCarte(carte: belles[k], largeur: l, vignette: true)
                      else
                        const DosCarte(largeur: l),
                  ]),
                ),
            ]),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: cartes,
      builder: (context, _) {
        final c = cartes.col;
        final n = c.pochettesAOuvrir;
        final leg = c.combien(9);
        final compte = c.total == 0
            ? tr('1 000 000 de cartes à trouver')
            : c.total == 1
                ? tr('1 carte')
                : leg == 0
                    ? trv('{n} cartes', {'n': nombre(c.total)})
                    : leg == 1
                        ? trv('{n} cartes · 1 légendaire', {'n': nombre(c.total)})
                        : trv('{n} cartes · {l} légendaires', {'n': nombre(c.total), 'l': nombre(leg)});
        return Material(
          color: _nuit,
          borderRadius: BorderRadius.circular(28),
          clipBehavior: Clip.antiAlias,
          child: SizedBox.expand(
            child: Stack(fit: StackFit.expand, children: [
              if (cartes.charge)
                // tablette : le mur de cartes est agrandi pour couvrir toute la carte
                LayoutBuilder(
                    builder: (context, t) =>
                        Transform.scale(scale: math.max(1.0, math.max(t.maxWidth / 430, t.maxHeight / 330)), child: _fond(c))),
              const DecoratedBox(
                decoration: BoxDecoration(
                    gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: [Color(0x0014173A), Color(0x5514173A), Color(0xF214173A)],
                        stops: [0, .4, .82])),
              ),
              Material(
                  color: Colors.transparent,
                  child: Semantics(button: true, label: tr('Voir ma collection'), child: InkWell(onTap: () => ouvrirCollection(context)))),
              if (notificationsPossibles)
                LayoutBuilder(
                    builder: (context, t) => Align(
                        alignment: AlignmentDirectional.topEnd,
                        child: Padding(padding: const EdgeInsets.all(10), child: BoutonAlertePochettes(court: t.maxHeight < 170)))),
              PositionedDirectional(
                start: 20,
                end: 16,
                bottom: 16,
                child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
                  Expanded(
                    child: IgnorePointer(
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        FittedBox(
                            fit: BoxFit.scaleDown,
                            alignment: AlignmentDirectional.centerStart,
                            child: Text(tr('Ta collection'),
                                style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.15))),
                        const SizedBox(height: 2),
                        Text(compte, style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white70, hauteur: 1.3)),
                        if (cartes.charge && n == 0)
                          Text(trv('Prochaine pochette dans {temps}', {'temps': dureeCourte(cartes.avantProchaine ?? Duration.zero)}),
                              style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white70, hauteur: 1.3)),
                      ]),
                    ),
                  ),
                  if (n > 0) ...[
                    const SizedBox(width: 10),
                    Material(
                      color: const Color(0xFFFF5A8A),
                      borderRadius: BorderRadius.circular(99),
                      clipBehavior: Clip.antiAlias,
                      child: InkWell(
                        onTap: () => ouvrirPochettesCartes(context),
                        child: Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),
                          child: Row(mainAxisSize: MainAxisSize.min, children: [
                            const Icon(Icons.redeem_rounded, size: 18, color: Colors.white),
                            const SizedBox(width: 6),
                            Text(n == 1 ? tr('1 pochette') : tr('{n} pochettes', n: n),
                                style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: Colors.white)),
                          ]),
                        ),
                      ),
                    ),
                  ],
                ]),
              ),
            ]),
          ),
        );
      },
    );
  }
}

// ------------------------------------------------------------------ l'écran Collection

class EcranCollection extends StatefulWidget {
  /// Ouvre directement « Mon musée ».
  final bool musee;
  const EcranCollection({super.key, this.musee = false});

  @override
  State<EcranCollection> createState() => _EcranCollectionState();
}

class _EcranCollectionState extends State<EcranCollection> {
  late bool _musee = widget.musee;

  @override
  void initState() {
    super.initState();
    cartes.charger();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        toolbarHeight: MediaQuery.sizeOf(context).height < 700 ? 44 : 52,
        title: Text(tr('Collection'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
        actions: _musee
            ? [
                const SoldePoussiere(),
                IconButton(
                    tooltip: tr('Combien rapporte une carte ?'),
                    icon: const Icon(Icons.info_outline_rounded),
                    onPressed: () => ouvrirGainsMusee(context)),
              ]
            : [
                IconButton(
                    tooltip: tr('Chercher dans ma collection'),
                    icon: const Icon(Icons.search_rounded),
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranRechercheCartes()))),
                IconButton(
                    tooltip: tr('Les probabilités'),
                    icon: const Icon(Icons.percent_rounded),
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranProbabilites()))),
              ],
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: Column(children: [
        Padding(
          padding: EdgeInsets.fromLTRB(16, 0, 16, MediaQuery.sizeOf(context).height < 700 ? 6 : 8),
          child: BasculeCollection(musee: _musee, onChange: (m) => setState(() => _musee = m)),
        ),
        Expanded(child: _musee ? const VueMusee() : _mesCartes(context)),
      ]),
    );
  }

  /// Tout tient sur un écran, sans glisser (Maxime, 23/12) : les tuiles prennent la hauteur qui reste.
  Widget _mesCartes(BuildContext context) => LayoutBuilder(builder: (context, c) {
        final serre = c.maxHeight < 470, ecart = serre ? 7.0 : 10.0;
        final colonnes = c.maxWidth >= 600 ? 3 : 2, rangs = 6 ~/ colonnes;
        final contenu = MediaQuery.withClampedTextScaling(
          maxScaleFactor: serre ? 1 : 1.3,
          child: ListenableBuilder(
            listenable: cartes,
            builder: (context, _) {
              final p = palette(context), total = cartes.col.total;
              return Padding(
                padding: EdgeInsets.fromLTRB(16, serre ? 0 : 4, 16, ecart),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  Text(total <= 1 ? trv('{n} carte', {'n': '$total'}) : trv('{n} cartes', {'n': nombre(total)}),
                      textAlign: TextAlign.center, style: police(policeTitres, taille: serre ? 23 : 29, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.2)),
                  SizedBox(height: ecart),
                  _BandeauPochettes(n: cartes.col.pochettesAOuvrir),
                  SizedBox(height: ecart),
                  SizedBox(
                    height: serre ? 50 : 62,
                    child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                      Expanded(
                        child: _TuileAction(
                            icone: Icons.shopping_bag_rounded,
                            couleur: const Color(0xFF8A4CF0),
                            titre: tr('Acheter des cartes'),
                            sous: Poussiere(nombre(cartes.poussiere), taille: 12.5),
                            onTap: () => ouvrirLots(context)),
                      ),
                      SizedBox(width: ecart),
                      Expanded(
                        child: _TuileAction(
                            icone: Icons.auto_awesome_mosaic_rounded,
                            couleur: couleurRarete(rareteMega),
                            titre: tr('Toutes les cartes'),
                            sous: Text(nombre(totalAlbum.values.fold(118, (s, n) => s + n)), style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                            onTap: () => ouvrirCatalogue(context)),
                      ),
                    ]),
                  ),
                  SizedBox(height: ecart),
                  Expanded(
                    child: LayoutBuilder(
                      builder: (context, g) => GridView(
                        padding: EdgeInsets.zero,
                        physics: const NeverScrollableScrollPhysics(),
                        gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                            crossAxisCount: colonnes,
                            mainAxisSpacing: ecart,
                            crossAxisSpacing: ecart,
                            mainAxisExtent: math.min(170, (g.maxHeight - ecart * (rangs - 1)) / rangs)),
                        children: [for (final a in albums) _TuileAlbum(album: a), _TuileElements()],
                      ),
                    ),
                  ),
                ]),
              );
            },
          ),
        );
        // téléphone couché : trop peu de hauteur, on laisse glisser plutôt que d'écraser les tuiles
        return c.maxHeight >= 330 ? contenu : SingleChildScrollView(child: SizedBox(height: 400, child: contenu));
      });
}

/// « Acheter des cartes » et « Toutes les cartes », côte à côte.
class _TuileAction extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String titre;
  final Widget sous;
  final VoidCallback onTap;
  const _TuileAction({required this.icone, required this.couleur, required this.titre, required this.sous, required this.onTap});

  @override
  Widget build(BuildContext context) => Material(
        color: palette(context).carte,
        borderRadius: BorderRadius.circular(16),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 11),
            child: Row(children: [
              Icon(icone, color: couleur, size: 25),
              const SizedBox(width: 9),
              Expanded(
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  alignment: AlignmentDirectional.centerStart,
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
                    Text(titre, style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: palette(context).texte)),
                    const SizedBox(height: 2),
                    sous,
                  ]),
                ),
              ),
            ]),
          ),
        ),
      );
}

class _BandeauPochettes extends StatelessWidget {
  final int n;
  const _BandeauPochettes({required this.n});

  @override
  Widget build(BuildContext context) {
    final avant = cartes.avantProchaine;
    final sous = avant == null
        ? tr('3 pochettes au maximum en attente : ouvre-les !')
        : trv('La suivante dans {temps}', {'temps': dureeCourte(avant)});
    return Material(
      borderRadius: BorderRadius.circular(18),
      clipBehavior: Clip.antiAlias,
      child: Ink(
        decoration: const BoxDecoration(gradient: LinearGradient(colors: [Color(0xFF3D5AFE), Color(0xFF8A4CF0)])),
        child: InkWell(
          onTap: n > 0 ? () => ouvrirPochettesCartes(context, depuisCollection: true) : null,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
            child: Row(children: [
              Badge(
                isLabelVisible: n > 0,
                label: Text('$n'),
                backgroundColor: const Color(0xFFFF5A8A),
                child: const Icon(Icons.redeem_rounded, color: Colors.white, size: 32),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(n == 0 ? tr('Pas de pochette pour l’instant') : (n == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: n)),
                      style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: Colors.white)),
                  const SizedBox(height: 2),
                  Text(insecables(sous), style: police(policeTexte, taille: 12, couleur: Colors.white.withValues(alpha: .9))),
                ]),
              ),
              if (n > 0)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
                  decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(99)),
                  child: Text(tr('Ouvrir'), style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: const Color(0xFF17161F))),
                ),
            ]),
          ),
        ),
      ),
    );
  }
}

class _TuileAlbum extends StatelessWidget {
  final String album;
  const _TuileAlbum({required this.album});

  @override
  Widget build(BuildContext context) {
    final (icone, coul, nom) = infoAlbum(album);
    final m = cartes.col.dansAlbum(album), tot = totalAlbum[album]!;
    return _TuileCategorie(
      nom: nom,
      compte: '${nombre(m)} / ${nombre(tot)}',
      part: m / tot,
      couleur: coul,
      fond: BoxDecoration(color: coul),
      dessin: (t) => Icon(icone, color: Colors.white, size: t * .6),
      onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranAlbumCartes(album: album))),
    );
  }
}

class _TuileElements extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final n = cartes.col.elementsGagnes.length;
    return _TuileCategorie(
      nom: tr('Les 118 éléments'),
      compte: '$n / 118 · ${nomRarete(rareteMega)}',
      part: n / 118,
      couleur: couleurRarete(rareteMega),
      fond: const BoxDecoration(gradient: LinearGradient(colors: irise)),
      dessin: (t) => Text('Fe', textScaler: TextScaler.noScaling, style: police(policeTexte, taille: t * .43, graisse: FontWeight.w800, couleur: Colors.white)),
      onTap: () => ouvrirTableau(context),
    );
  }
}

/// Une catégorie de « Mes cartes » : tout au centre quand la tuile est haute, icône à côté du nom sur un petit téléphone.
class _TuileCategorie extends StatelessWidget {
  final String nom, compte;
  final double part;
  final Color couleur;
  final BoxDecoration fond;
  final Widget Function(double taille) dessin;
  final VoidCallback onTap;
  const _TuileCategorie(
      {required this.nom, required this.compte, required this.part, required this.couleur, required this.fond, required this.dessin, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget pastille(double t) => Container(
        width: t, height: t, alignment: Alignment.center, decoration: fond.copyWith(borderRadius: BorderRadius.circular(t * .3)), child: dessin(t));
    Widget titre(double taille, TextAlign cote) => Text(nom,
        maxLines: 2, overflow: TextOverflow.ellipsis, textAlign: cote, style: police(policeTexte, taille: taille, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1));
    Widget nombres(double taille) =>
        Flexible(child: FittedBox(fit: BoxFit.scaleDown, child: Text(compte, style: police(policeTexte, taille: taille, couleur: p.texteDiscret))));
    Widget barre(double h) => ClipRRect(
        borderRadius: BorderRadius.circular(h),
        child: LinearProgressIndicator(value: part == 0 ? 0 : math.max(.03, part), minHeight: h, color: couleur, backgroundColor: p.pastille));
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(16),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: LayoutBuilder(
          builder: (context, c) => c.maxHeight >= 112
              ? Padding(
                  padding: const EdgeInsets.fromLTRB(12, 10, 12, 11),
                  child: Column(mainAxisAlignment: MainAxisAlignment.spaceEvenly, children: [
                    pastille(math.min(50, c.maxHeight * .32)),
                    titre(14.5, TextAlign.center),
                    nombres(12.5),
                    barre(5),
                  ]),
                )
              : Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                    Row(children: [pastille(30), const SizedBox(width: 8), Expanded(child: titre(13, TextAlign.start))]),
                    nombres(12),
                    barre(4),
                  ]),
                ),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ un album

class EcranAlbumCartes extends StatefulWidget {
  final String album;
  const EcranAlbumCartes({super.key, required this.album});

  @override
  State<EcranAlbumCartes> createState() => _EcranAlbumCartesState();
}

class _EcranAlbumCartesState extends State<EcranAlbumCartes> {
  String? _groupe;
  bool _recentes = false;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final (_, coul, nom) = infoAlbum(widget.album);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        title: Text(nom, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
        actions: [
          IconButton(
            tooltip: tr('Toutes les cartes'),
            icon: const Icon(Icons.auto_awesome_mosaic_rounded),
            onPressed: () => ouvrirCatalogue(context, album: widget.album),
          ),
          IconButton(
            tooltip: _recentes ? tr('Trier : les plus rares') : tr('Trier : les plus récentes'),
            icon: Icon(_recentes ? Icons.schedule_rounded : Icons.auto_awesome_rounded),
            onPressed: () => setState(() => _recentes = !_recentes),
          ),
        ],
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          var liste = cartes.col.album(widget.album);
          final groupes = widget.album == 'vivant' ? groupesVivant.keys.where((g) => liste.any((c) => c.carte.groupe == g)).toList() : <String>[];
          if (_groupe != null) liste = liste.where((c) => c.carte.groupe == _groupe).toList();
          if (_recentes) liste.sort((a, b) => b.depuis.compareTo(a.depuis));
          final parRarete = List.filled(10, 0);
          for (final c in cartes.col.album(widget.album)) {
            parRarete[c.carte.rarete]++;
          }
          return LayoutBuilder(builder: (context, cont) {
            final colonnes = math.max(2, (cont.maxWidth / 200).floor());
            final largeur = (cont.maxWidth - 32) / colonnes - 12;
            return CustomScrollView(slivers: [
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
                sliver: SliverList.list(children: [
                  Text(
                      trv('{n} cartes sur {t} · {tri}', {
                        'n': nombre(cartes.col.dansAlbum(widget.album)),
                        't': nombre(totalAlbum[widget.album]!),
                        'tri': _recentes ? tr('les plus récentes') : tr('les plus rares'),
                      }),
                      style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                  const SizedBox(height: 8),
                  Row(children: [
                    for (var r = 0; r < 10; r++)
                      Expanded(
                        child: Tooltip(
                          message: nomRarete(r),
                          child: Column(children: [
                            Container(height: 5, margin: const EdgeInsets.symmetric(horizontal: 1.5), decoration: BoxDecoration(color: couleurRarete(r), borderRadius: BorderRadius.circular(3))),
                            const SizedBox(height: 2),
                            Text(nombre(parRarete[r]), style: police(policeTexte, taille: 9.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                          ]),
                        ),
                      ),
                  ]),
                  const SizedBox(height: 8),
                  Material(
                    color: coul.withValues(alpha: .14),
                    borderRadius: BorderRadius.circular(99),
                    clipBehavior: Clip.antiAlias,
                    child: InkWell(
                      onTap: () => ouvrirLots(context, album: widget.album),
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                          Icon(Icons.shopping_bag_rounded, size: 19, color: coul),
                          const SizedBox(width: 8),
                          Flexible(child: Text(tr('Acheter des cartes'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: p.texte))),
                        ]),
                      ),
                    ),
                  ),
                  if (groupes.length > 1) ...[
                    const SizedBox(height: 8),
                    PastillesChoix(
                      valeur: _groupe,
                      onChange: (g) => setState(() => _groupe = g),
                      choix: [
                        (null, Icons.apps_rounded, coul, tr('Toutes')),
                        for (final g in groupes) (g, iconeGroupe(g), coul, tr(groupesVivant[g]!)),
                      ],
                    ),
                    if (_groupe != null) ...[
                      const SizedBox(height: 6),
                      Text(tr(groupesVivant[_groupe]!), textAlign: TextAlign.center, style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
                    ],
                  ],
                  const SizedBox(height: 8),
                ]),
              ),
              if (liste.isEmpty)
                SliverToBoxAdapter(
                  child: Padding(
                    padding: const EdgeInsets.all(32),
                    child: Column(children: [
                      Icon(Icons.style_rounded, size: 48, color: coul),
                      const SizedBox(height: 10),
                      Text(tr('Pas encore de carte ici. Ouvre des pochettes !'),
                          textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
                    ]),
                  ),
                )
              else
                SliverPadding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
                  sliver: SliverGrid.builder(
                    gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                        crossAxisCount: colonnes, childAspectRatio: (largeur + 10) / (largeur * 1.36 + 10), mainAxisSpacing: 4, crossAxisSpacing: 4),
                    itemCount: liste.length,
                    itemBuilder: (context, i) => GestureDetector(
                      onTap: () => ouvrirFicheCarte(context, liste[i].carte),
                      child: FittedBox(child: VisuelCarte(carte: liste[i].carte, largeur: largeur)),
                    ),
                  ),
                ),
            ]);
          });
        },
      ),
    );
  }

}

// ------------------------------------------------------------------ la fiche d'une carte

Future<void> ouvrirFicheCarte(BuildContext context, CarteCollection c) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranFicheCarte(carte: c)));

class EcranFicheCarte extends StatefulWidget {
  final CarteCollection carte;
  const EcranFicheCarte({super.key, required this.carte});

  @override
  State<EcranFicheCarte> createState() => _EcranFicheCarteState();
}

class _EcranFicheCarteState extends State<EcranFicheCarte> with SingleTickerProviderStateMixin {
  late final AnimationController _achat = AnimationController(vsync: this, duration: const Duration(milliseconds: 1500));

  @override
  void initState() {
    super.initState();
    _mettreAJour();
  }

  @override
  void dispose() {
    _achat.dispose();
    super.dispose();
  }

  void _acheter() {
    if (!cartes.acheterCarte(widget.carte)) return;
    HapticFeedback.heavyImpact();
    if (!MediaQuery.disableAnimationsOf(context)) _achat.forward(from: 0);
    setState(() {});
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(tr('Elle est dans ta collection !'))));
  }

  /// Dernières infos du robot (famille, pays, taille…), puis nom et description dans la langue choisie (lus une
  /// fois en ligne, puis gardés avec la carte).
  Future<void> _mettreAJour() async {
    final c = widget.carte;
    final change = await rafraichirCarte(c);
    if (change) c.d['lq'] = <Object?>[]; // de nouvelles choses à traduire (pays, famille…)
    if (!c.connaitLangue(_langue)) await traduireCartes([c], _langue);
    if (cartes.col.cartes.containsKey(c.id)) cartes.retenir();
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = widget.carte;
    final (icone, coul, nomAlbum) = infoAlbum(c.album);
    final z = c.z;
    final el = z != null && z >= 1 && z <= 118 ? elements[z - 1] : null;
    final lignes = infosCarte(c);
    final aSavoirListe = aSavoir(c);
    final lien = lienWikipedia(c, _langue);
    final description = el != null ? null : c.description(_langue);
    final aMoi = cartes.col.cartes.containsKey(c.id); // sinon : ouverte depuis « Toutes les cartes »
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        actions: [
          if (aMoi) IconButton(
            tooltip: tr('Partager'),
            icon: const Icon(Icons.share_rounded),
            onPressed: () => SharePlus.instance.share(ShareParams(
                text: '${c.nom(_langue)} · ${nomRarete(c.rarete)}\n${tr('Une carte sur 1 000 000 de ma collection NovaSTEM')}'
                    '${lien == null ? '' : '\n$lien'}\nhttps://play.google.com/store/apps/details?id=fr.novum.novum')),
          ),
        ],
      ),
      // Petit bandeau publicitaire collé en bas, comme sous une avancée ouverte (21/12).
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 28), children: [
        const SizedBox(height: 18),
        Center(
          child: Stack(clipBehavior: Clip.none, alignment: Alignment.center, children: [
            GrandeCarte(carte: c, largeur: math.min(290, MediaQuery.sizeOf(context).width * .70)),
            Positioned.fill(child: IgnorePointer(child: CustomPaint(painter: PoussiereVersCarte(_achat)))),
          ]),
        ),
        const SizedBox(height: 26),
        Wrap(alignment: WrapAlignment.center, spacing: 8, runSpacing: 6, children: [
          PastilleRareteCarte(c.rarete),
          if (el == null)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(color: coul, borderRadius: BorderRadius.circular(99)),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(icone, size: 13, color: Colors.white),
                const SizedBox(width: 4),
                Text('$nomAlbum · ${trv('n° {n}', {'n': nombre(c.numero)})}', style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: Colors.white)),
              ]),
            ),
        ]),
        const SizedBox(height: 8),
        Text(c.nom(_langue), textAlign: TextAlign.center, style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte)),
        if (description != null && description.isNotEmpty) ...[
          const SizedBox(height: 4),
          Text(description, textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.3)),
        ],
        if (!aMoi) ...[
          const SizedBox(height: 14),
          AcheterCarte(rarete: c.rarete, onAcheter: _acheter),
        ],
        const SizedBox(height: 14),
        if (lignes.isNotEmpty)
          TableInfos(lignes),
        if (el != null) ...[
          const SizedBox(height: 12),
          BlocProduction(element: el),
        ],
        if (aSavoirListe.isNotEmpty) ...[
          const SizedBox(height: 12),
          _ASavoir(lignes: aSavoirListe),
        ],
        const SizedBox(height: 12),
        _EnBref(carte: c),
        if (lien != null)
          BoutonJeu(
              texte: tr('Lire sur Wikipédia'),
              icone: Icons.menu_book_rounded,
              contour: true,
              onPressed: () => launchUrl(Uri.parse(lien), mode: LaunchMode.externalApplication)),
        if (c.image == null && el == null) ...[
          const SizedBox(height: 12),
          Text(tr('Dessin de l’appli : aucune photo libre trouvée pour cette carte.'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 11, couleur: p.texteDiscret, hauteur: 1.3)),
        ],
        if (c.credit != null) ...[
          const SizedBox(height: 12),
          Text([if (c.lienImage(_langue) case final l?) texteLien(l), trv('Photo : {c}', {'c': c.credit!})].join('\n'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 11, couleur: p.texteDiscret, hauteur: 1.3)),
        ],
      ]),
    );
  }
}

/// Une carte qu'on n'a pas : on peut l'acheter, ou l'attendre dans une pochette.
class AcheterCarte extends StatelessWidget {
  final int rarete;
  final VoidCallback onAcheter;
  final bool explication;
  const AcheterCarte({super.key, required this.rarete, required this.onAcheter, this.explication = true});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final p = palette(context), prix = prixCarte[rarete], manque = prix - cartes.poussiere;
          return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            BoutonJeu(
              texte: manque > 0 ? trv('Il te manque {p} ✦', {'p': nombre(manque)}) : trv('Acheter pour {p} ✦', {'p': nombre(prix)}),
              icone: manque > 0 ? Icons.lock_outline_rounded : Icons.shopping_bag_rounded,
              couleur: const Color(0xFF8A4CF0),
              onPressed: manque > 0 ? null : onAcheter,
            ),
            if (explication) ...[
              const SizedBox(height: 6),
              Text(tr('Pas encore dans ta collection : elle peut sortir d’une pochette.'),
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
            ],
          ]);
        },
      );
}

/// Une carte achetée : la poussière tourbillonne vers elle, puis un éclat.
class PoussiereVersCarte extends CustomPainter {
  final Animation<double> t;
  PoussiereVersCarte(this.t) : super(repaint: t);

  @override
  void paint(Canvas canvas, Size s) {
    final v = t.value;
    if (v <= 0 || v >= 1) return;
    final h = math.Random(8), c = s.center(Offset.zero);
    for (var i = 0; i < 90; i++) {
      final dep = .35 * h.nextDouble(), a = ((v - dep) / .5).clamp(0.0, 1.0), ang = h.nextDouble() * 2 * math.pi + 2.4 * a;
      final loin = s.longestSide * (.62 + .3 * h.nextDouble()) * (1 - Curves.easeInCubic.transform(a));
      final r = 1.5 + 2.5 * h.nextDouble(), k = i.isEven ? const Color(0xFF8A4CF0) : const Color(0xFFE9B949);
      if (a > 0 && a < 1) {
        final o = c + Offset(math.cos(ang), math.sin(ang)) * loin;
        canvas.drawCircle(o, r * 2.4, Paint()..color = k.withValues(alpha: .22 * math.min(1, a * 5)));
        canvas.drawCircle(o, r, Paint()..color = k.withValues(alpha: math.min(1, a * 5)));
      }
    }
    final e = ((v - .72) / .28).clamp(0.0, 1.0);
    if (e > 0) {
      final cadre = RRect.fromRectAndRadius((Offset.zero & s).inflate(26 * e), Radius.circular(s.width * .1 + 20 * e));
      canvas.drawRRect(cadre, Paint()..style = PaintingStyle.stroke..strokeWidth = 7 * (1 - e)..color = const Color(0xFFE9B949).withValues(alpha: 1 - e));
    }
  }

  @override
  bool shouldRepaint(PoussiereVersCarte o) => false;
}

/// Les infos d'une fiche (21/12) : titres à gauche, valeurs alignées sur une même colonne, un trait fin entre les lignes.
class TableInfos extends StatelessWidget {
  final List<InfoCarte> lignes;
  const TableInfos(this.lignes, {super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 4),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
      child: Column(children: [
        for (final (i, l) in lignes.indexed) ...[
          if (i > 0) Divider(height: 1, thickness: 1, color: p.bordure.withValues(alpha: .6)),
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 11),
            child: Row(
                crossAxisAlignment: l.elements.isEmpty ? CrossAxisAlignment.baseline : CrossAxisAlignment.center,
                textBaseline: TextBaseline.alphabetic,
                children: [
                  Expanded(
                      flex: 9,
                      child: Text(l.titre, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.25))),
                  const SizedBox(width: 14),
                  Expanded(
                    flex: 11,
                    child: l.elements.isEmpty
                        ? Text(l.valeur,
                            style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.25))
                        : Wrap(spacing: 5, runSpacing: 5, children: [for (final z in l.elements) _PuceElement(z: z)]),
                  ),
                ]),
          ),
        ],
      ]),
    );
  }
}

/// Un élément de la ligne « Fait de » : on le touche pour voir sa carte (ou comment l'avoir).
class _PuceElement extends StatelessWidget {
  final int z;
  const _PuceElement({required this.z});

  @override
  Widget build(BuildContext context) {
    final e = elements[z - 1];
    final a = cartes.col.elementsGagnes.contains(z);
    return Material(
      color: a ? e.couleur : e.couleur.withValues(alpha: 0.18),
      borderRadius: BorderRadius.circular(99),
      child: InkWell(
        borderRadius: BorderRadius.circular(99),
        onTap: () => toucherElement(context, e),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
          child: Text('${e.symbole} · ${e.nom.toLowerCase()}',
              style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: a ? Colors.white : palette(context).texte)),
        ),
      ),
    );
  }
}

/// Titre d'un cadre de la fiche : pastille ronde et nom, au centre.
class _TitreCadre extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String texte;
  const _TitreCadre(this.icone, this.couleur, this.texte);

  @override
  Widget build(BuildContext context) => Column(children: [
        Container(
          width: 38,
          height: 38,
          decoration: BoxDecoration(color: couleur.withValues(alpha: .16), shape: BoxShape.circle),
          child: Icon(icone, size: 21, color: couleur),
        ),
        const SizedBox(height: 7),
        Text(texte, textAlign: TextAlign.center, style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: palette(context).texte)),
      ]);
}

/// « À savoir » : les infos vraiment importantes de cette carte (prix Nobel, espèce menacée, visible à l'œil nu…).
class _ASavoir extends StatelessWidget {
  final List<String> lignes;
  const _ASavoir({required this.lignes});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 18),
      decoration: BoxDecoration(color: const Color(0xFFFFB020).withValues(alpha: 0.14), borderRadius: BorderRadius.circular(20)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _TitreCadre(Icons.star_rounded, const Color(0xFFE09000), tr('À savoir')),
        for (final l in lignes)
          Padding(
            padding: const EdgeInsets.only(top: 9),
            child: Text(l, textAlign: TextAlign.center, style: police(policeTexte, taille: 14.5, couleur: p.texte, hauteur: 1.4)),
          ),
      ]),
    );
  }
}

/// Coupe un résumé en petits paragraphes : la première phrase seule, puis des groupes de phrases courts.
List<String> paragraphes(String texte) {
  final phrases = texte.trim().split(RegExp(r'(?<=[\p{L}\p{N}\)»]{3}[.!?])\s+(?=[\p{Lu}«])', unicode: true));
  final l = <String>[phrases.first];
  for (final (i, x) in phrases.skip(1).indexed) {
    i > 0 && l.last.length + x.length < 240 ? l.last = '${l.last} $x' : l.add(x);
  }
  return l;
}

class _EnBref extends StatefulWidget {
  final CarteCollection carte;
  const _EnBref({required this.carte});

  @override
  State<_EnBref> createState() => _EnBrefState();
}

class _EnBrefState extends State<_EnBref> {
  late final Future<Resume?> _resume = resumeWikipedia(widget.carte, _langue);

  @override
  Widget build(BuildContext context) => FutureBuilder<Resume?>(
        future: _resume,
        builder: (context, s) {
          final charge = s.connectionState != ConnectionState.done, r = s.data;
          // la description est déjà affichée en haut de la fiche : sans article, le cadre disparaît
          if (!charge && r == null) return const SizedBox.shrink();
          return CadreEnBref(texte: charge ? null : apostrophes(r!.texte), traduit: r?.traduit == true, couleur: infoAlbum(widget.carte.album).$2);
        },
      );
}

/// Le cadre « En bref » (refait le 23/12, Maxime : « collé vers la gauche, c'est pas beau ») : titre au centre, la première
/// phrase en plus grand, puis des paragraphes courts aux bords bien droits.
class CadreEnBref extends StatelessWidget {
  final String? texte; // null : en train d'arriver
  final bool traduit;
  final Color couleur;
  const CadreEnBref({super.key, required this.texte, this.traduit = false, required this.couleur});

  @override
  Widget build(BuildContext context) {
    final p = palette(context), l = texte == null ? const <String>[] : paragraphes(texte!);
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 16),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _TitreCadre(Icons.menu_book_rounded, couleur, tr('En bref')),
        const SizedBox(height: 12),
        if (texte == null)
          const Padding(padding: EdgeInsets.all(8), child: Center(child: SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2.5)))),
        for (final (i, x) in l.indexed) ...[
          if (i > 0) const SizedBox(height: 10),
          Text(x,
              textAlign: i == 0 ? TextAlign.center : TextAlign.justify,
              style: police(policeTexte, taille: i == 0 ? 16 : 14.5, graisse: i == 0 ? FontWeight.w700 : FontWeight.w400, couleur: p.texte, hauteur: i == 0 ? 1.35 : 1.5)),
        ],
        if (texte != null) ...[
          const SizedBox(height: 12),
          Text(tr(traduit ? 'Wikipédia, traduit par ton téléphone' : 'Wikipédia'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret)),
        ],
      ]),
    );
  }
}

// ------------------------------------------------------------------ ouvrir les pochettes

/// [depuisCollection] : l'écran Collection est juste dessous (« Voir ma collection » n'a qu'à y revenir) ; depuis
/// l'onglet Jouer, ce bouton doit l'ouvrir (21/12 : il ramenait à Jouer, il semblait ne rien faire).
Future<void> ouvrirPochettesCartes(BuildContext context, {bool depuisCollection = false}) async {
  await cartes.charger();
  if (cartes.col.pochettesAOuvrir <= 0 || !context.mounted) return;
  await Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranOuvertureCartes(depuisCollection: depuisCollection), fullscreenDialog: true));
}

/// Boutons sur fond de nuit, dans les deux thèmes.
Widget boutonNuit(String texte, IconData icone, VoidCallback action, {bool contour = false}) => SizedBox(
      height: 48,
      child: OutlinedButton(
        style: OutlinedButton.styleFrom(
          backgroundColor: contour ? Colors.transparent : Colors.white,
          foregroundColor: contour ? Colors.white : const Color(0xFF0B0D1E),
          side: BorderSide(color: contour ? Colors.white54 : Colors.white, width: 1.4),
          shape: const StadiumBorder(),
          padding: const EdgeInsets.symmetric(horizontal: 12),
          textStyle: police(policeTexte, taille: 14.5, graisse: FontWeight.w700),
        ),
        onPressed: action,
        child: FittedBox(fit: BoxFit.scaleDown, child: Row(mainAxisSize: MainAxisSize.min, children: [Icon(icone, size: 19), const SizedBox(width: 7), Text(texte, maxLines: 1)])),
      ),
    );

class EcranOuvertureCartes extends StatefulWidget {
  final bool depuisCollection;
  const EcranOuvertureCartes({super.key, this.depuisCollection = false});

  @override
  State<EcranOuvertureCartes> createState() => _EcranOuvertureCartesState();
}

class _EcranOuvertureCartesState extends State<EcranOuvertureCartes> {
  Ouverture? _o;
  bool _enCours = false, _erreur = false;
  GlobalKey _chargement = GlobalKey();

  @override
  void initState() {
    super.initState();
    _ouvrir();
  }

  Future<void> _ouvrir() async {
    if (_enCours) return;
    setState(() {
      _enCours = true;
      _erreur = false;
      _o = null;
      _chargement = GlobalKey();
    });
    try {
      final o = await cartes.ouvrirPochette();
      if (mounted) setState(() => _o = o);
    } catch (_) {
      if (mounted) setState(() => _erreur = true);
    } finally {
      if (mounted) setState(() => _enCours = false);
    }
  }

  void _voirCollection() {
    final nav = Navigator.of(context);
    if (widget.depuisCollection) {
      nav.pop();
    } else {
      nav.pushReplacement(MaterialPageRoute(builder: (_) => const EcranCollection()));
    }
  }

  @override
  Widget build(BuildContext context) {
    final o = _o, reste = cartes.col.pochettesAOuvrir;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light.copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: const Color(0xFF070816)),
      child: Scaffold(
        backgroundColor: const Color(0xFF070816),
        body: SafeArea(
          child: o != null
              ? OuverturePaquet(
                  key: ObjectKey(o),
                  chargement: _chargement,
                  cartes: o.cartes,
                  nouvelles: o.nouvelles,
                  onFermer: () => Navigator.of(context).maybePop(),
                  onFiche: (c) => ouvrirFicheCarte(context, c),
                  boutons: [
                    if (reste > 0) boutonNuit(tr('Pochette suivante ({n})', n: reste), Icons.redeem_rounded, _ouvrir),
                    boutonNuit(tr('Voir ma collection'), Icons.grid_view_rounded, _voirCollection, contour: reste > 0),
                  ],
                )
              : Stack(children: [
                  Positioned.fill(
                    child: _erreur
                        ? Center(child: Padding(
                            padding: const EdgeInsets.all(28),
                            child: Column(mainAxisSize: MainAxisSize.min, children: [
                              const Icon(Icons.wifi_off_rounded, size: 40, color: Colors.white70),
                              const SizedBox(height: 14),
                              Text(tr('Pas de connexion : la pochette t’attend, réessaie dans un moment.'),
                                  textAlign: TextAlign.center, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: Colors.white, hauteur: 1.35)),
                              const SizedBox(height: 20),
                              boutonNuit(tr('Réessayer'), Icons.refresh_rounded, _ouvrir),
                            ]),
                          ))
                        : ChargementCartes(key: _chargement),
                  ),
                  Positioned(
                      left: 4, top: 0, child: IconButton(tooltip: tr('Fermer'), icon: const Icon(Icons.close_rounded, color: Colors.white), onPressed: () => Navigator.of(context).maybePop())),
                ]),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ chercher, raretés

class EcranRechercheCartes extends StatefulWidget {
  const EcranRechercheCartes({super.key});

  @override
  State<EcranRechercheCartes> createState() => _EcranRechercheCartesState();
}

class _EcranRechercheCartesState extends State<EcranRechercheCartes> {
  String _texte = '';

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final res = cartes.col.chercher(_texte, _langue);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        title: TextField(
          autofocus: true,
          onChanged: (t) => setState(() => _texte = t),
          style: police(policeTexte, taille: 16, couleur: p.texte),
          decoration: InputDecoration(border: InputBorder.none, hintText: tr('Chercher dans ma collection')),
        ),
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 24), children: [
        if (_texte.trim().isEmpty)
          Padding(
            padding: const EdgeInsets.all(20),
            child: Text(tr('On cherche seulement parmi tes propres cartes : tout reste sur ton téléphone.'),
                textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.35)),
          )
        else if (res.isEmpty)
          Padding(
            padding: const EdgeInsets.all(20),
            child: Text(tr('Aucune carte trouvée.'), textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
          ),
        for (final r in res.take(200)) ...[
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: VisuelCarte(carte: r.carte, largeur: 36),
            title: Text(r.carte.nom(_langue), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: p.texte)),
            subtitle: Text('${infoAlbum(r.carte.album).$3} · ${nomRarete(r.carte.rarete)}',
                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
            trailing: Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            onTap: () => ouvrirFicheCarte(context, r.carte),
          ),
        ],
      ]),
    );
  }
}

/// La chance de chaque rareté, pour une carte tirée d'une pochette (Maxime, 22/12 : le pourcentage, sans explication).
class EcranProbabilites extends StatelessWidget {
  const EcranProbabilites({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final format = NumberFormat.percentPattern(_langue)
      ..minimumFractionDigits = 0
      ..maximumSignificantDigits = 2;
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        title: Text(tr('Les probabilités'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 24), children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(4, 0, 4, 12),
          child: Text(tr('Pour chaque carte d’une pochette'), style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
        ),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
          child: Column(children: [
            for (var r = rareteMega; r >= 0; r--)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 9),
                child: Row(children: [
                  Container(
                    width: 16,
                    height: 16,
                    decoration: BoxDecoration(
                        color: r == rareteMega ? null : couleurRarete(r),
                        gradient: r == rareteMega ? const LinearGradient(colors: irise) : null,
                        shape: BoxShape.circle),
                  ),
                  const SizedBox(width: 12),
                  Expanded(child: Text(nomRarete(r), style: police(policeTexte, taille: 16, graisse: FontWeight.w700, couleur: p.texte))),
                  Text(format.format(chanceRarete(r)), style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: p.texte)),
                ]),
              ),
          ]),
        ),
        const SizedBox(height: 14),
        Text(tr('Plus une chose est lue sur Wikipédia, plus sa carte est rare. Photos et textes : Wikipédia, Wikimedia Commons, iNaturalist.'),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret, hauteur: 1.35)),
      ]),
    );
  }
}
