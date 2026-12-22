// Écrans des cartes à collectionner (21/12/2026), d'après les planches 153-154 validées par Maxime (« OK, mets-le à la
// place du tableau périodique, dans les jeux ») :
//  • la carte « Ta collection » de l'onglet Jouer ;
//  • l'écran Collection : compteur, pochettes, 6 catégories (les 118 éléments = 6e, cartes
//    « Supernova », 21/12) ;
//  • un album, la fiche d'une carte (résumé Wikipédia), la recherche, les probabilités, doubles et fabrication ;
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
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show ouvrirTableau, nombre, BlocProduction, toucherElement;
import '../elements.dart';
import '../jeux/jeux_commun.dart' show BoutonJeu;
import 'cartes_reseau.dart';
import 'collection.dart';
import 'ecran_catalogue.dart' show ouvrirCatalogue;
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
const Map<String, int> totalAlbum = {'decouvertes': 10002, 'savants': 127245, 'vivant': 677496, 'ciel': 146255, 'matiere': 39002};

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

Future<void> ouvrirCollection(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranCollection()));

// ------------------------------------------------------------------ la carte dessinée

/// Ce que montre une image liée : « Espèce proche : Renard roux », « A étudié ici : Sorbonne »…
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

String _duree(Duration d) {
  final h = d.inHours, m = d.inMinutes % 60;
  return h > 0 ? '$h h ${m.toString().padLeft(2, '0')}' : '$m min';
}

// ------------------------------------------------------------------ dans l'onglet Jouer

/// Carte « Ta collection » de l'onglet Jouer (à la place de l'ancienne carte du tableau périodique).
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
        final n = c.pochettesEnAttente;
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
          child: SizedBox(
            height: 236,
            child: Stack(fit: StackFit.expand, children: [
              if (cartes.charge) _fond(c),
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
              PositionedDirectional(
                start: 20,
                end: 16,
                bottom: 16,
                child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
                  Expanded(
                    child: IgnorePointer(
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text(tr('Ta collection'), style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.15)),
                        const SizedBox(height: 2),
                        Text(compte, style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white70, hauteur: 1.3)),
                        if (cartes.charge && n == 0)
                          Text(trv('Prochaine pochette dans {temps}', {'temps': _duree(cartes.avantProchaine ?? Duration.zero)}),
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
  const EcranCollection({super.key});

  @override
  State<EcranCollection> createState() => _EcranCollectionState();
}

class _EcranCollectionState extends State<EcranCollection> {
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
        title: Text(tr('Collection'), style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
        actions: [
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
      body: ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final c = cartes.col;
          final n = c.pochettesEnAttente;
          final (nbDoubles, _) = c.doubles();
          return ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 28), children: [
            Text(c.total <= 1 ? trv('{n} carte', {'n': '${c.total}'}) : trv('{n} cartes', {'n': nombre(c.total)}),
                style: police(policeTitres, taille: 30, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 12),
            _BandeauPochettes(n: n),
            const SizedBox(height: 18),
            _sousTitre(context, tr('Catégories')),
            const SizedBox(height: 8),
            GridView(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              // téléphone : 2 colonnes ; page du site sur ordinateur : 3, sans tuiles géantes
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: MediaQuery.sizeOf(context).width >= 600 ? 3 : 2,
                  mainAxisSpacing: 10,
                  crossAxisSpacing: 10,
                  mainAxisExtent: math.max(104, math.min(130, (MediaQuery.sizeOf(context).width - 42) / 3.5))),
              children: [
                for (final a in albums) _TuileAlbum(album: a),
                _TuileElements(),
              ],
            ),
            const SizedBox(height: 10),
            Material(
              color: p.carte,
              borderRadius: BorderRadius.circular(16),
              child: ListTile(
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                leading: Icon(Icons.auto_awesome_mosaic_rounded, color: couleurRarete(rareteMega), size: 26),
                title: Text(tr('Toutes les cartes'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: p.texte)),
                subtitle: Text(tr('Le million de cartes, trié par rareté : celles que tu as et celles qui te manquent'),
                    style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                trailing: Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
                onTap: () => ouvrirCatalogue(context),
              ),
            ),
            const SizedBox(height: 10),
            Material(
              color: p.carte,
              borderRadius: BorderRadius.circular(16),
              child: ListTile(
                leading: const Text('✦', style: TextStyle(fontSize: 22, color: Color(0xFF8A4CF0))),
                title: Text(tr('Doubles et fabrication'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: p.texte)),
                subtitle: Text(
                    nbDoubles > 0 ? tr('{n} doubles à recycler', n: nbDoubles) : tr('Fabrique une carte nouvelle avec ta poussière d’étoile'),
                    style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                trailing: Poussiere(nombre(cartes.poussiere), taille: 14),
                onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranDoublesCartes())),
              ),
            ),
            const BlocPubJeux(),
            const SizedBox(height: 14),
            Text(tr('Plus une chose est lue sur Wikipédia, plus sa carte est rare. Photos et textes : Wikipédia, Wikimedia Commons, iNaturalist.'),
                textAlign: TextAlign.center, style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret, hauteur: 1.35)),
          ]);
        },
      ),
    );
  }

}

Widget _sousTitre(BuildContext context, String t) {
  final p = palette(context);
  return Text(t.toUpperCase(), style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret).copyWith(letterSpacing: .6));
}

class _BandeauPochettes extends StatelessWidget {
  final int n;
  const _BandeauPochettes({required this.n});

  @override
  Widget build(BuildContext context) {
    final avant = cartes.avantProchaine;
    final sous = avant == null
        ? tr('3 pochettes au maximum en attente : ouvre-les !')
        : trv('La suivante dans {temps}', {'temps': _duree(avant)});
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
                  Text(sous, style: police(policeTexte, taille: 12, couleur: Colors.white.withValues(alpha: .9))),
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
    final p = palette(context);
    final (icone, coul, nom) = infoAlbum(album);
    final m = cartes.col.dansAlbum(album);
    final tot = totalAlbum[album]!;
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranAlbumCartes(album: album))),
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            Row(children: [
              Container(
                width: 30,
                height: 30,
                decoration: BoxDecoration(color: coul, borderRadius: BorderRadius.circular(9)),
                child: Icon(icone, color: Colors.white, size: 18),
              ),
              const SizedBox(width: 8),
              Expanded(
                  child: Text(nom,
                      maxLines: 2, overflow: TextOverflow.ellipsis, style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1))),
            ]),
            Text('${nombre(m)} / ${nombre(tot)}', style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(value: m == 0 ? 0 : math.max(.03, m / tot), minHeight: 4, color: coul, backgroundColor: p.pastille),
            ),
          ]),
        ),
      ),
    );
  }
}

class _TuileElements extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = cartes.col.elementsGagnes.length;
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => ouvrirTableau(context),
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            Row(children: [
              Container(
                width: 30,
                height: 30,
                alignment: Alignment.center,
                decoration: BoxDecoration(gradient: const LinearGradient(colors: irise), borderRadius: BorderRadius.circular(9)),
                child: Text('Fe', style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: Colors.white)),
              ),
              const SizedBox(width: 8),
              Expanded(
                  child: Text(tr('Les 118 éléments'),
                      maxLines: 2, overflow: TextOverflow.ellipsis, style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1))),
            ]),
            Text('$n / 118 · ${nomRarete(rareteMega)}', style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(value: n == 0 ? 0 : math.max(.03, n / 118), minHeight: 4, color: couleurRarete(rareteMega), backgroundColor: p.pastille),
            ),
          ]),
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
                      child: FittedBox(child: VisuelCarte(carte: liste[i].carte, largeur: largeur, exemplaires: liste[i].exemplaires)),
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

class _EcranFicheCarteState extends State<EcranFicheCarte> {
  @override
  void initState() {
    super.initState();
    _mettreAJour();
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
        Center(child: GrandeCarte(carte: c, largeur: math.min(290, MediaQuery.sizeOf(context).width * .70))),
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
          const SizedBox(height: 10),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
            decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(12)),
            child: Row(children: [
              Icon(Icons.lock_outline_rounded, size: 18, color: p.texteDiscret),
              const SizedBox(width: 8),
              Expanded(
                child: Text(tr('Pas encore dans ta collection : elle peut sortir d’une pochette.'),
                    style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.3)),
              ),
            ]),
          ),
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
        const SizedBox(height: 12),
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

/// « À savoir » : les infos vraiment importantes de cette carte (prix Nobel, espèce menacée, visible à l'œil nu…).
class _ASavoir extends StatelessWidget {
  final List<String> lignes;
  const _ASavoir({required this.lignes});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: const Color(0xFFFFB020).withValues(alpha: 0.14), borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Icon(Icons.star_rounded, size: 18, color: Color(0xFFE09000)),
          const SizedBox(width: 6),
          Text(tr('À savoir'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
        ]),
        for (final l in lignes)
          Padding(
            padding: const EdgeInsets.only(top: 6),
            child: Text(l, style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.35)),
          ),
      ]),
    );
  }
}

class _EnBref extends StatefulWidget {
  final CarteCollection carte;
  const _EnBref({required this.carte});

  @override
  State<_EnBref> createState() => _EnBrefState();
}

class _EnBrefState extends State<_EnBref> {
  late final Future<(String, String)?> _resume = resumeWikipedia(widget.carte, _langue);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Icon(Icons.menu_book_rounded, size: 17, color: p.texteDiscret),
          const SizedBox(width: 6),
          Text(tr('En bref'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
          const Spacer(),
          Text(tr('Wikipédia'), style: police(policeTexte, taille: 11, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 8),
        FutureBuilder<(String, String)?>(
          future: _resume,
          builder: (context, s) {
            if (s.connectionState != ConnectionState.done) {
              return const Padding(padding: EdgeInsets.all(8), child: Center(child: SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2.5))));
            }
            final r = s.data;
            final t = r?.$1 ?? widget.carte.description(_langue) ?? tr('Pas de résumé pour cette carte pour l’instant.');
            return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              if (r != null && r.$2 != _langue)
                Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: Text(tr('Pas encore d’article dans ta langue : voici le résumé en anglais.'),
                      style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret, hauteur: 1.3)),
                ),
              Text(apostrophes(t), style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.4)),
            ]);
          },
        ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ ouvrir les pochettes

/// [depuisCollection] : l'écran Collection est juste dessous (« Voir ma collection » n'a qu'à y revenir) ; depuis
/// l'onglet Jouer, ce bouton doit l'ouvrir (21/12 : il ramenait à Jouer, il semblait ne rien faire).
Future<void> ouvrirPochettesCartes(BuildContext context, {bool depuisCollection = false}) async {
  await cartes.charger();
  if (cartes.col.pochettesEnAttente <= 0 || !context.mounted) return;
  await Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranOuvertureCartes(depuisCollection: depuisCollection), fullscreenDialog: true));
}

class EcranOuvertureCartes extends StatefulWidget {
  final bool depuisCollection;
  const EcranOuvertureCartes({super.key, this.depuisCollection = false});

  @override
  State<EcranOuvertureCartes> createState() => _EcranOuvertureCartesState();
}

class _EcranOuvertureCartesState extends State<EcranOuvertureCartes> {
  Ouverture? _o;
  bool _enCours = false, _erreur = false;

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

  /// Boutons sur fond de nuit, dans les deux thèmes.
  Widget _bouton(String texte, IconData icone, VoidCallback action, {bool contour = false}) => SizedBox(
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

  @override
  Widget build(BuildContext context) {
    final o = _o, reste = cartes.col.pochettesEnAttente;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light.copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: const Color(0xFF070816)),
      child: Scaffold(
        backgroundColor: const Color(0xFF070816),
        body: SafeArea(
          child: o != null
              ? OuverturePaquet(
                  key: ObjectKey(o),
                  cartes: o.cartes,
                  nouvelles: o.nouvelles,
                  onFermer: () => Navigator.of(context).maybePop(),
                  onFiche: (c) => ouvrirFicheCarte(context, c),
                  boutons: [
                    if (reste > 0) _bouton(tr('Pochette suivante ({n})', n: reste), Icons.redeem_rounded, _ouvrir),
                    _bouton(tr('Voir ma collection'), Icons.grid_view_rounded, _voirCollection, contour: reste > 0),
                  ],
                )
              : Stack(children: [
                  Center(
                    child: _erreur
                        ? Padding(
                            padding: const EdgeInsets.all(28),
                            child: Column(mainAxisSize: MainAxisSize.min, children: [
                              const Icon(Icons.wifi_off_rounded, size: 40, color: Colors.white70),
                              const SizedBox(height: 14),
                              Text(tr('Pas de connexion : la pochette t’attend, réessaie dans un moment.'),
                                  textAlign: TextAlign.center, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: Colors.white, hauteur: 1.35)),
                              const SizedBox(height: 20),
                              _bouton(tr('Réessayer'), Icons.refresh_rounded, _ouvrir),
                            ]),
                          )
                        : const SizedBox(width: 32, height: 32, child: CircularProgressIndicator(strokeWidth: 3, color: Colors.white54)),
                  ),
                  Positioned(
                      left: 4, top: 0, child: IconButton(tooltip: tr('Fermer'), icon: const Icon(Icons.close_rounded, color: Colors.white), onPressed: () => Navigator.of(context).maybePop())),
                ]),
        ),
      ),
    );
  }
}

// ------------------------------------------------------------------ chercher, raretés, doubles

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
        for (final (i, r) in res.take(200).indexed) ...[
          if (i == 8) const BlocPubJeux(petit: true, marge: EdgeInsets.symmetric(vertical: 10)), // comme dans les listes d’avancées : jamais en tête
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
        const BlocPubJeux(petit: true, marge: EdgeInsets.only(top: 16)),
      ]),
    );
  }
}

class EcranDoublesCartes extends StatefulWidget {
  const EcranDoublesCartes({super.key});

  @override
  State<EcranDoublesCartes> createState() => _EcranDoublesCartesState();
}

class _EcranDoublesCartesState extends State<EcranDoublesCartes> {
  late int _rarete = _plusRarePossible();
  bool _enCours = false;

  /// La plus belle rareté qu'on peut fabriquer tout de suite.
  int _plusRarePossible() {
    for (var r = 9; r > 0; r--) {
      if (cartes.poussiere >= prixFabrication[r]) return r;
    }
    return 0;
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
        title: Text(tr('Doubles et fabrication'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      body: ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final (n, pous) = cartes.col.doubles();
          final prix = prixFabrication[_rarete], cr = couleurRarete(_rarete), manque = prix - cartes.poussiere;
          return ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 24), children: [
            // la poussière qu'on a, et les doubles à y ajouter
            Container(
              padding: const EdgeInsets.fromLTRB(18, 14, 14, 14),
              decoration: BoxDecoration(
                  gradient: const LinearGradient(colors: [Color(0xFF1B1F4A), Color(0xFF3D2A8A)]), borderRadius: BorderRadius.circular(20)),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Row(children: [
                      const Icon(Icons.auto_awesome_rounded, size: 22, color: Colors.white),
                      const SizedBox(width: 8),
                      Text(nombre(cartes.poussiere), style: police(policeTitres, taille: 26, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.1)),
                    ]),
                    const SizedBox(height: 2),
                    Text(tr('poussière d’étoile'), style: police(policeTexte, taille: 13, couleur: Colors.white.withValues(alpha: .85))),
                  ]),
                ),
                if (n > 0)
                  Material(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(99),
                    child: InkWell(
                      borderRadius: BorderRadius.circular(99),
                      onTap: () => cartes.recyclerDoubles(),
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                        child: Column(children: [
                          Text(n == 1 ? tr('Recycler 1 double') : trv('Recycler {n} doubles', {'n': nombre(n)}),
                              style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: const Color(0xFF17161F))),
                          Poussiere('+${nombre(pous)}', taille: 13),
                        ]),
                      ),
                    ),
                  ),
              ]),
            ),
            const SizedBox(height: 26),
            Text(tr('Fabriquer une carte nouvelle'),
                textAlign: TextAlign.center, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 16),
            Center(
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 250),
                decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(24), boxShadow: [BoxShadow(color: cr.withValues(alpha: .55), blurRadius: 30)]),
                foregroundDecoration: BoxDecoration(borderRadius: BorderRadius.circular(20), border: Border.all(color: cr, width: 5)),
                child: const DosCarte(largeur: 150),
              ),
            ),
            const SizedBox(height: 14),
            Text(nomRarete(_rarete), textAlign: TextAlign.center, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 10),
            PastillesRarete(valeur: _rarete, max: 9, onChange: (r) => setState(() => _rarete = r ?? _rarete)),
            const SizedBox(height: 18),
            if (_enCours)
              const Center(child: CircularProgressIndicator())
            else
              BoutonJeu(
                texte: trv('Fabriquer pour {p} ✦', {'p': nombre(prix)}),
                icone: Icons.auto_fix_high_rounded,
                couleur: cr,
                onPressed: manque > 0 ? null : _fabriquer,
              ),
            if (manque > 0) ...[
              const SizedBox(height: 6),
              Text(trv('Il te manque {p} ✦', {'p': nombre(manque)}),
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            ],
            const BlocPubJeux(petit: true, marge: EdgeInsets.only(top: 32)), // loin du bouton « Fabriquer »
          ]);
        },
      ),
    );
  }

  Future<void> _fabriquer() async {
    setState(() => _enCours = true);
    CarteCollection? c;
    try {
      c = await cartes.fabriquer(_rarete, null);
    } catch (_) {
      c = null;
    }
    if (!mounted) return;
    setState(() => _enCours = false);
    if (c == null) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(tr('Pas de connexion : réessaie dans un moment.'))));
    } else {
      ouvrirFicheCarte(context, c);
    }
  }
}
