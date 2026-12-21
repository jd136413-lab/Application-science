// Écrans des cartes à collectionner (21/12/2026), d'après les planches 153-154 validées par Maxime (« OK, mets-le à la
// place du tableau périodique, dans les jeux ») :
//  • la carte « Ta collection » de l'onglet Jouer ;
//  • l'écran Collection : compteur, pochettes, mes plus rares, 6 catégories (les 118 éléments = 6e, cartes
//    « Supernova », 21/12) ;
//  • un album, la fiche d'une carte (résumé Wikipédia), la recherche, mes raretés, doubles et fabrication ;
//  • l'ouverture d'une pochette : 5 cartes qu'on retourne, la plus rare en dernier, animation selon la rareté
//    (durée 0,45 s × 1,35^rareté, étincelles doublées à chaque rareté, comme la démo validée).

import 'dart:math' as math;

import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../memoire.dart';
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show ouvrirTableau, nombre, BlocProduction, toucherElement;
import '../elements.dart';
import '../jeux/jeux_commun.dart' show BoutonJeu;
import 'cartes_reseau.dart';
import 'collection.dart';
import 'dessins.dart';
import 'ecran_catalogue.dart' show ouvrirCatalogue;
import 'etat_cartes.dart';
import 'infos_cartes.dart';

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

/// Nombre total de cartes de chaque album (Release « cartes » du 21/12/2026 ; l'index exact est lu en ligne).
const Map<String, int> totalAlbum = {'decouvertes': 11713, 'savants': 130642, 'vivant': 671178, 'ciel': 146369, 'matiere': 40098};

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

/// Dégradé irisé du cadre des cartes Supernova.
const List<Color> irise = [Color(0xFF00B8D9), Color(0xFF8A4CF0), Color(0xFFFF5A8A), Color(0xFFE0A800), Color(0xFF12A37F)];

Future<void> ouvrirCollection(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranCollection()));

// ------------------------------------------------------------------ la carte dessinée

/// Ce que montre une image liée : « Espèce proche : Renard roux », « A étudié ici : Sorbonne »…
String texteLien((String, String) lien) => trv(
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

/// Une carte : cadre de la couleur de la rareté, photo (ou dégradé de l'album), nom.
class VisuelCarte extends StatelessWidget {
  final CarteCollection carte;
  final double largeur;
  final String? badge;
  final Color? couleurBadge;
  final int? exemplaires;
  final bool vignette; // petite image (grandes grilles)
  const VisuelCarte({super.key, required this.carte, required this.largeur, this.badge, this.couleurBadge, this.exemplaires, this.vignette = false});

  @override
  Widget build(BuildContext context) {
    final (icone, coul, _) = infoAlbum(carte.album);
    final r = carte.rarete;
    final cr = couleurRarete(r);
    final h = largeur * 1.36;
    final img = vignette ? carte.vignette : carte.image;
    final lien = carte.lienImage(_langue);
    final mega = r >= rareteMega;
    final z = carte.z;
    final el = z != null && z >= 1 && z <= 118 ? elements[z - 1] : null;
    final Widget fond = el != null
        // élément sans photo : sa case du tableau, en grand, aux couleurs de sa famille
        ? Container(
            decoration: BoxDecoration(
                gradient: LinearGradient(
                    begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color.lerp(el.couleur, Colors.white, .2)!, Color.lerp(el.couleur, Colors.black, .35)!])),
            child: Stack(children: [
              Positioned(left: largeur * .07, top: largeur * .05, child: Text('${el.z}', style: police(policeTexte, taille: largeur * .11, graisse: FontWeight.w800, couleur: Colors.white))),
              Align(
                alignment: const Alignment(0, -.25),
                child: Text(el.symbole, style: police(policeTitres, taille: largeur * .42, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)),
              ),
            ]),
          )
        // sans photo : un dessin fait à partir de la carte (molécule, astéroïde, étoile…), sinon l'icône de l'album
        : (img == null || carte.album == 'ciel' ? dessinCarte(carte, largeur, coul) : null) ?? Container(
            decoration: BoxDecoration(
                gradient: LinearGradient(
                    begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color.lerp(coul, Colors.white, .15)!, Color.lerp(coul, Colors.black, .45)!])),
            child: Center(
                child: Icon(carte.album == 'vivant' ? iconeGroupe(carte.groupe) : icone, size: largeur * .34, color: Colors.white.withValues(alpha: .9))),
          );
    return SizedBox(
      width: largeur + 10,
      height: h + 10,
      child: Stack(clipBehavior: Clip.none, children: [
        Positioned(
          left: 5,
          top: 5,
          child: Container(
            width: largeur,
            height: h,
            padding: EdgeInsets.all(largeur * .035),
            decoration: BoxDecoration(
              color: mega ? null : cr,
              gradient: mega ? const SweepGradient(colors: [...irise, Color(0xFF00B8D9)]) : null,
              borderRadius: BorderRadius.circular(largeur * .11),
              boxShadow: [
                if (r >= 3) BoxShadow(color: cr.withValues(alpha: math.min(.8, .25 + .05 * r)), blurRadius: 4.0 + 2 * math.min(r, 9)),
                if (mega) BoxShadow(color: const Color(0xFFFF5A8A).withValues(alpha: .45), blurRadius: 16),
              ],
            ),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(largeur * .085),
              child: Stack(fit: StackFit.expand, children: [
                if (img == null)
                  fond
                else
                  _ImageCarte(img, secours: carte.imageSecours, fond: fond, schema: _estSchema(img)),
                // image liée : on écrit toujours ce que c'est (jamais présentée comme la carte elle-même)
                if (lien != null && largeur >= 84)
                  Positioned(
                    left: 0,
                    right: 0,
                    top: 0,
                    child: Container(
                      color: Colors.black.withValues(alpha: .58),
                      padding: EdgeInsets.symmetric(horizontal: 5, vertical: largeur * .02),
                      child: Text(texteLien(lien),
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          textAlign: TextAlign.center,
                          style: police(policeTexte, taille: math.max(7.5, largeur * .062), graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.15)),
                    ),
                  ),
                Positioned(
                  left: 0,
                  right: 0,
                  bottom: 0,
                  child: Container(
                    color: Colors.black.withValues(alpha: .58),
                    padding: EdgeInsets.symmetric(horizontal: 4, vertical: largeur * .035),
                    child: Text(carte.nom(_langue),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        textAlign: TextAlign.center,
                        style: police(policeTexte, taille: math.max(9, largeur * .095), graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.1)),
                  ),
                ),
                if ((exemplaires ?? 0) > 1)
                  Positioned(
                    left: 4,
                    top: 4,
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 1),
                      decoration: BoxDecoration(color: Colors.black.withValues(alpha: .6), borderRadius: BorderRadius.circular(6)),
                      child: Text('×$exemplaires', style: police(policeTexte, taille: 10, graisse: FontWeight.w800, couleur: Colors.white)),
                    ),
                  ),
              ]),
            ),
          ),
        ),
        if (badge != null)
          Positioned(
            right: 0,
            top: 0,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
              decoration: BoxDecoration(color: couleurBadge ?? const Color(0xFFFF5A8A), borderRadius: BorderRadius.circular(99)),
              child: Text(badge!, style: police(policeTexte, taille: 9, graisse: FontWeight.w800, couleur: Colors.white)),
            ),
          ),
      ]),
    );
  }
}

/// L'image d'une carte ; si elle ne vient pas : l'adresse de secours, sinon le dessin [fond].
class _ImageCarte extends StatelessWidget {
  final String adresse;
  final String? secours;
  final Widget fond;

  /// Schéma ou logo (souvent transparent, aux bords utiles) : montré en entier, sur fond clair.
  final bool schema;
  const _ImageCarte(this.adresse, {this.secours, required this.fond, this.schema = false});

  @override
  Widget build(BuildContext context) {
    // Dans un navigateur, certains sites (GBIF, page de redirection de Commons) laissent afficher leurs images mais pas
    // les lire : on passe alors par une balise d'image ordinaire.
    if (kIsWeb && (adresse.contains('api.gbif.org') || adresse.contains('Special:FilePath'))) {
      return Stack(fit: StackFit.expand, children: [
        fond,
        Image.network(adresse,
            fit: schema ? BoxFit.contain : BoxFit.cover, webHtmlElementStrategy: WebHtmlElementStrategy.prefer, errorBuilder: (c, e, s) => fond),
      ]);
    }
    return CachedNetworkImage(
      imageUrl: adresse,
      cacheManager: cacheImages,
      httpHeaders: kIsWeb ? null : enteteImages,
      imageBuilder: !schema
          ? null
          : (c, image) => ColoredBox(
                color: const Color(0xFFF4F6FB),
                child: Padding(
                    padding: const EdgeInsets.fromLTRB(4, 4, 4, 30), child: Image(image: image, fit: BoxFit.contain)),
              ),
      fit: BoxFit.cover,
      fadeInDuration: const Duration(milliseconds: 200),
      placeholder: (c, u) => fond,
      errorWidget: (c, u, e) => secours == null ? fond : _ImageCarte(secours!, fond: fond, schema: schema),
    );
  }
}

bool _estSchema(String adresse) {
  final a = adresse.toLowerCase().split('?').first;
  return a.contains('.svg') || a.contains('.gif');
}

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
              tooltip: tr('Mes raretés'),
              icon: const Icon(Icons.leaderboard_rounded),
              onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranMesRaretes()))),
        ],
      ),
      body: ListenableBuilder(
        listenable: cartes,
        builder: (context, _) {
          final c = cartes.col;
          final n = c.pochettesEnAttente;
          final legendaires = c.combien(9);
          final (nbDoubles, _) = c.doubles();
          return ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 28), children: [
            Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
              Text(nombre(c.total), style: police(policeTitres, taille: 30, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                    legendaires > 0
                        ? trv('cartes sur 1 000 000 · {n} légendaires', {'n': nombre(legendaires)})
                        : tr('cartes sur 1 000 000'),
                    style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
              ),
            ]),
            const SizedBox(height: 12),
            _BandeauPochettes(n: n),
            if (c.total > 0) ...[
              const SizedBox(height: 18),
              _sousTitre(context, tr('Mes plus rares')),
              const SizedBox(height: 8),
              Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                for (final x in c.plusRares())
                  GestureDetector(onTap: () => ouvrirFicheCarte(context, x.carte), child: VisuelCarte(carte: x.carte, largeur: 68)),
              ]),
              const SizedBox(height: 4),
              Center(
                child: TextButton.icon(
                  onPressed: () => _partagerPlusRares(c),
                  icon: const Icon(Icons.share_rounded, size: 18),
                  label: Text(tr('Partager mes plus rares')),
                ),
              ),
            ],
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

  Future<void> _partagerPlusRares(Collection c) async {
    final noms = [for (final x in c.plusRares()) '• ${x.carte.nom(_langue)} (${nomRarete(x.carte.rarete)})'];
    final texte = '${trv('Ma collection NovaSTEM : {n} cartes sur 1 000 000', {'n': nombre(c.total)})}\n${noms.join('\n')}\n\n'
        '${tr('Télécharge NovaSTEM sur Google Play')} : https://play.google.com/store/apps/details?id=fr.novum.novum';
    await SharePlus.instance.share(ShareParams(text: texte));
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
            final colonnes = math.max(3, (cont.maxWidth / 130).floor());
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
                    SingleChildScrollView(
                      scrollDirection: Axis.horizontal,
                      child: Row(children: [
                        _filtre(context, tr('Toutes'), _groupe == null, () => setState(() => _groupe = null)),
                        for (final g in groupes) _filtre(context, tr(groupesVivant[g]!), _groupe == g, () => setState(() => _groupe = g)),
                      ]),
                    ),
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

  Widget _filtre(BuildContext context, String t, bool actif, VoidCallback f) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.only(right: 6),
      child: ChoiceChip(
        label: Text(t, style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: actif ? p.surEncre : p.texte)),
        selected: actif,
        showCheckmark: false,
        selectedColor: p.encre,
        backgroundColor: p.pastille,
        side: BorderSide.none,
        onSelected: (_) => f(),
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
        Center(child: VisuelCarte(carte: c, largeur: 220)),
        const SizedBox(height: 10),
        Wrap(alignment: WrapAlignment.center, spacing: 8, runSpacing: 6, children: [
          PastilleRareteCarte(c.rarete),
          if (el == null)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
              decoration: BoxDecoration(color: coul, borderRadius: BorderRadius.circular(99)),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(icone, size: 13, color: Colors.white),
                const SizedBox(width: 4),
                Text('$nomAlbum · n° ${nombre(c.numero)}', style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: Colors.white)),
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
          Text('Wikipédia', style: police(policeTexte, taille: 11, couleur: p.texteDiscret)),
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
              Text(t, style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.4)),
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
  int _retournees = 0;
  bool _enCours = false;
  String? _erreur;
  int? _celebre; // rareté de la carte qu'on fête en grand (Épique et plus)

  Future<void> _ouvrir() async {
    if (_enCours) return;
    setState(() {
      _enCours = true;
      _erreur = null;
    });
    try {
      final o = await cartes.ouvrirPochette();
      if (!mounted) return;
      setState(() {
        _o = o;
        _retournees = 0;
      });
    } catch (_) {
      if (mounted) setState(() => _erreur = tr('Pas de connexion : la pochette t’attend, réessaie dans un moment.'));
    } finally {
      if (mounted) setState(() => _enCours = false);
    }
  }

  void _retourner(int i) {
    final o = _o!;
    if (i != _retournees) {
      if (i < _retournees) ouvrirFicheCarte(context, o.cartes[i]);
      return;
    }
    final r = o.cartes[i].rarete;
    setState(() {
      _retournees = i + 1;
      if (r >= 6) _celebre = r;
    });
    if (r >= 6) {
      Future.delayed(dureeAnimation(r) + const Duration(milliseconds: 600), () {
        if (mounted && _celebre == r) setState(() => _celebre = null);
      });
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

  void _suivante() => setState(() {
        _o = null;
        _retournees = 0;
        _celebre = null;
      });

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final o = _o;
    final reste = cartes.col.pochettesEnAttente;
    final fini = o != null && _retournees >= o.cartes.length;
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        leading: IconButton(icon: Icon(Icons.close_rounded, color: p.texte), tooltip: tr('Fermer'), onPressed: () => Navigator.of(context).maybePop()),
        title: Text(tr('Pochette de cartes'), style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      body: Stack(children: [
        SafeArea(
          child: LayoutBuilder(builder: (context, c) {
            final largeur = math.min(112.0, (c.maxWidth - 32 - 3 * 10) / 3);
            return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 24), children: [
              if (o == null) ..._fermee(context, reste) else ...[
                const SizedBox(height: 12),
                Wrap(alignment: WrapAlignment.center, spacing: 6, runSpacing: 10, children: [
                  for (var i = 0; i < o.cartes.length; i++)
                    GestureDetector(
                      onTap: () => _retourner(i),
                      child: _Retournement(
                        visible: i < _retournees,
                        rarete: o.cartes[i].rarete,
                        dos: DosCarte(largeur: largeur),
                        face: VisuelCarte(
                          carte: o.cartes[i],
                          largeur: largeur,
                          badge: o.nouvelles[i] ? tr('NOUVEAU') : tr('DOUBLE'),
                          couleurBadge: o.nouvelles[i] ? const Color(0xFFFF5A8A) : p.texte,
                        ),
                      ),
                    ),
                ]),
                const SizedBox(height: 18),
                if (!fini)
                  Text(_retournees == 0 ? tr('Touche une carte pour la retourner') : tr('La plus rare est toujours la dernière…'),
                      textAlign: TextAlign.center, style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte))
                else ...[
                  Text(_titre(o), textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 6),
                  Text(tr('Touche une carte pour lire sa fiche.'),
                      textAlign: TextAlign.center, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                  const SizedBox(height: 18),
                  if (reste > 0) ...[
                    BoutonJeu(texte: tr('Pochette suivante ({n})', n: reste), icone: Icons.redeem_rounded, onPressed: _suivante),
                    const SizedBox(height: 10),
                  ],
                  BoutonJeu(
                      texte: tr('Voir ma collection'), icone: Icons.grid_view_rounded, contour: reste > 0, onPressed: _voirCollection),
                ],
              ],
            ]);
          }),
        ),
        if (_celebre != null) Positioned.fill(child: IgnorePointer(child: _Fete(rarete: _celebre!))),
      ]),
    );
  }

  List<Widget> _fermee(BuildContext context, int reste) {
    final p = palette(context);
    return [
      const SizedBox(height: 30),
      Center(
        child: GestureDetector(
          onTap: _ouvrir,
          child: TweenAnimationBuilder<double>(
            tween: Tween(begin: .9, end: 1),
            duration: const Duration(milliseconds: 900),
            curve: Curves.elasticOut,
            builder: (context, v, e) => Transform.scale(scale: v, child: e),
            child: Transform.rotate(
              angle: -.06,
              child: Container(
                width: 160,
                height: 214,
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                      begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFF3D5AFE), Color(0xFF8A4CF0), Color(0xFFC03BD6)]),
                  borderRadius: BorderRadius.circular(20),
                  boxShadow: const [BoxShadow(color: Color(0x553D2A8A), blurRadius: 24, offset: Offset(0, 10))],
                ),
                child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                  Text('N', style: police(policeTitres, taille: 46, graisse: FontWeight.w800, couleur: Colors.white)),
                  Text(tr('5 CARTES'), style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: Colors.white).copyWith(letterSpacing: 1.2)),
                ]),
              ),
            ),
          ),
        ),
      ),
      const SizedBox(height: 26),
      Text(reste == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: reste),
          textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
      const SizedBox(height: 6),
      Text(tr('Une nouvelle pochette toutes les 6 heures (3 au maximum en attente), et une en bonus quand tu as joué aux jeux du jour.'),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.35)),
      const SizedBox(height: 22),
      if (_erreur != null) ...[
        Text(_erreur!, textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: const Color(0xFFF0466B))),
        const SizedBox(height: 12),
      ],
      if (_enCours)
        const Center(child: CircularProgressIndicator())
      else
        BoutonJeu(texte: tr('Ouvrir'), icone: Icons.auto_awesome_rounded, onPressed: _ouvrir),
    ];
  }

  String _titre(Ouverture o) {
    final meilleure = o.cartes.last;
    final nouvelles = o.nouvelles.where((n) => n).length;
    if (meilleure.rarete >= 3) return '${nomRarete(meilleure.rarete)} !'; // Supernova comprise
    if (nouvelles == 0) return tr('Que des doubles cette fois');
    return nouvelles == 1 ? tr('Une nouvelle carte !') : tr('{n} nouvelles cartes !', n: nouvelles);
  }
}

/// Durée de l'animation d'une rareté : 0,45 s × 1,35^rareté (de 0,45 s à 6,7 s), comme la démo validée.
/// Supernova (10) dure comme Légendaire : la fête est différente (couleurs irisées), pas plus longue.
Duration dureeAnimation(int r) => Duration(milliseconds: (450 * math.pow(1.35, math.min(r, 9))).round());

/// Une carte qui se retourne ; plus elle est rare, plus le retournement est long et brillant.
class _Retournement extends StatelessWidget {
  final bool visible;
  final int rarete;
  final Widget dos, face;
  const _Retournement({required this.visible, required this.rarete, required this.dos, required this.face});

  @override
  Widget build(BuildContext context) {
    final d = visible ? Duration(milliseconds: math.min(2400, dureeAnimation(rarete).inMilliseconds)) : const Duration(milliseconds: 300);
    return TweenAnimationBuilder<double>(
      tween: Tween(end: visible ? 1 : 0),
      duration: d,
      curve: rarete >= 5 ? Curves.easeInOutBack : Curves.easeInOutCubic,
      builder: (context, v, _) {
        final faceVisible = v >= .5;
        final angle = faceVisible ? (1 - v) * math.pi : v * math.pi;
        final carte = Transform(
          alignment: Alignment.center,
          transform: Matrix4.identity()
            ..setEntry(3, 2, .0012)
            ..rotateY(angle),
          child: faceVisible ? face : dos,
        );
        if (!faceVisible || rarete < 2) return carte;
        // halo et étincelles : de plus en plus nombreuses (×2 par rareté, plafonnées pour le téléphone)
        return CustomPaint(
          painter: _Etincelles(rarete: rarete, t: (v - .5) * 2, couleur: couleurRarete(rarete)),
          child: carte,
        );
      },
    );
  }
}

class _Etincelles extends CustomPainter {
  final int rarete;
  final double t;
  final Color couleur;
  _Etincelles({required this.rarete, required this.t, required this.couleur});

  @override
  void paint(Canvas canvas, Size s) {
    final centre = s.center(Offset.zero);
    final halo = Paint()
      ..shader = RadialGradient(colors: [couleur.withValues(alpha: .55 * (1 - t * .4)), couleur.withValues(alpha: 0)])
          .createShader(Rect.fromCircle(center: centre, radius: s.longestSide * (.55 + .1 * rarete)));
    canvas.drawCircle(centre, s.longestSide * (.55 + .1 * rarete), halo);
    final n = math.min(160, 6 * math.pow(2, rarete - 1).round());
    final h = math.Random(rarete * 97);
    final pt = Paint();
    for (var i = 0; i < n; i++) {
      final a = h.nextDouble() * 2 * math.pi;
      final v = .4 + h.nextDouble() * .9;
      final dist = s.longestSide * (.25 + t * v * (.5 + .08 * rarete));
      final o = centre + Offset(math.cos(a) * dist, math.sin(a) * dist);
      pt.color = (i.isEven ? Colors.white : couleur).withValues(alpha: (1 - t).clamp(0, 1));
      canvas.drawCircle(o, 1.2 + h.nextDouble() * 2.2, pt);
    }
  }

  @override
  bool shouldRepaint(_Etincelles o) => o.t != t;
}

/// Grande fête plein écran pour Épique, Ultra rare, Mythique et Légendaire : rayons qui tournent et le nom de la rareté.
class _Fete extends StatelessWidget {
  final int rarete;
  const _Fete({required this.rarete});

  @override
  Widget build(BuildContext context) {
    final c = couleurRarete(rarete);
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: dureeAnimation(rarete),
      builder: (context, v, _) {
        final apparition = (v * 4).clamp(0.0, 1.0);
        final disparition = v > .8 ? (1 - (v - .8) * 5) : 1.0;
        final o = (apparition * disparition).clamp(0.0, 1.0);
        return Opacity(
          opacity: o,
          child: Stack(fit: StackFit.expand, children: [
            if (rarete >= 8) Container(color: Colors.white.withValues(alpha: (1 - v * 6).clamp(0.0, .8))), // éclair
            CustomPaint(painter: _Rayons(couleur: c, angle: v * math.pi * (rarete - 4), nombre: 8 + 4 * (rarete - 6))),
            Align(
              alignment: const Alignment(0, -.55),
              child: Transform.scale(
                scale: .6 + .4 * Curves.elasticOut.transform(apparition),
                child: Text('${nomRarete(rarete).toUpperCase()} !',
                    textAlign: TextAlign.center,
                    style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: c).copyWith(letterSpacing: 1.5).copyWith(
                        shadows: [Shadow(color: c.withValues(alpha: .7), blurRadius: 18), const Shadow(color: Colors.black54, blurRadius: 4)])),
              ),
            ),
          ]),
        );
      },
    );
  }
}

class _Rayons extends CustomPainter {
  final Color couleur;
  final double angle;
  final int nombre;
  _Rayons({required this.couleur, required this.angle, required this.nombre});

  @override
  void paint(Canvas canvas, Size s) {
    final centre = Offset(s.width / 2, s.height * .42);
    final r = s.longestSide;
    final pt = Paint()..color = couleur.withValues(alpha: .16);
    for (var i = 0; i < nombre; i++) {
      final a = angle + i * 2 * math.pi / nombre;
      final path = Path()
        ..moveTo(centre.dx, centre.dy)
        ..lineTo(centre.dx + math.cos(a - .07) * r, centre.dy + math.sin(a - .07) * r)
        ..lineTo(centre.dx + math.cos(a + .07) * r, centre.dy + math.sin(a + .07) * r)
        ..close();
      canvas.drawPath(path, pt);
    }
  }

  @override
  bool shouldRepaint(_Rayons o) => o.angle != angle;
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
        for (final r in res.take(200))
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: VisuelCarte(carte: r.carte, largeur: 36),
            title: Text(r.carte.nom(_langue), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: p.texte)),
            subtitle: Text('${infoAlbum(r.carte.album).$3} · ${nomRarete(r.carte.rarete)}',
                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
            trailing: Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            onTap: () => ouvrirFicheCarte(context, r.carte),
          ),
      ]),
    );
  }
}

class EcranMesRaretes extends StatelessWidget {
  const EcranMesRaretes({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = cartes.col;
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        iconTheme: IconThemeData(color: p.texte),
        title: Text(tr('Mes raretés'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 24), children: [
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(16)),
          child: Column(children: [
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 5),
              child: Row(children: [
                Container(width: 11, height: 11, decoration: BoxDecoration(gradient: const LinearGradient(colors: irise), borderRadius: BorderRadius.circular(3))),
                const SizedBox(width: 8),
                Expanded(child: Text(nomRarete(rareteMega), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte))),
                Text('${nombre(c.elementsGagnes.length)} / 118', style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
              ]),
            ),
            for (var r = 9; r >= 0; r--)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 5),
                child: Row(children: [
                  Container(width: 11, height: 11, decoration: BoxDecoration(color: couleurRarete(r), borderRadius: BorderRadius.circular(3))),
                  const SizedBox(width: 8),
                  Expanded(child: Text(nomRarete(r), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte))),
                  Text('${nombre(c.combien(r))} / ${nombre(cartesParRarete[r])}',
                      style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
                ]),
              ),
          ]),
        ),
        const SizedBox(height: 12),
        Container(
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(14)),
          child: Text(
              '${tr('Rareté = célébrité : le nombre de lectures de l’article Wikipédia en un an. Chaque carte d’une pochette a 75 % de chances d’être commune et 0,06 % d’être légendaire.')} '
              '${tr('Les 118 éléments sont des cartes Supernova : une pochette sur 25 environ en contient une.')}',
              style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.4)),
        ),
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
  int _rarete = 0;
  String? _album;
  bool _enCours = false;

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
          final prix = prixFabrication[_rarete];
          return ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 24), children: [
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                  gradient: const LinearGradient(colors: [Color(0xFF1B1F4A), Color(0xFF3D2A8A)]), borderRadius: BorderRadius.circular(18)),
              child: Row(children: [
                const Text('✦', style: TextStyle(fontSize: 30, color: Colors.white)),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(nombre(cartes.poussiere), style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: Colors.white)),
                    Text(tr('poussière d’étoile (la même que pour les 118 éléments)'),
                        style: police(policeTexte, taille: 12, couleur: Colors.white.withValues(alpha: .85))),
                  ]),
                ),
              ]),
            ),
            const SizedBox(height: 12),
            BoutonJeu(
              texte: n == 0 ? tr('Pas de double à recycler') : trv('Recycler {n} doubles (+{p} ✦)', {'n': nombre(n), 'p': nombre(pous)}),
              icone: Icons.recycling_rounded,
              onPressed: n == 0 ? null : () => cartes.recyclerDoubles(),
            ),
            const SizedBox(height: 18),
            Text(tr('Fabriquer une carte'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 4),
            Text(tr('Choisis une rareté et un album : tu reçois une carte NOUVELLE au hasard, jamais un double.'),
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
            const SizedBox(height: 10),
            Wrap(spacing: 6, runSpacing: 6, children: [
              for (var r = 0; r < 10; r++)
                ChoiceChip(
                  label: Text('${nomRarete(r)} · ${nombre(prixFabrication[r])} ✦',
                      style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: _rarete == r ? Colors.white : p.texte)),
                  selected: _rarete == r,
                  showCheckmark: false,
                  selectedColor: couleurRarete(r),
                  backgroundColor: p.pastille,
                  side: BorderSide.none,
                  onSelected: (_) => setState(() => _rarete = r),
                ),
            ]),
            const SizedBox(height: 8),
            Wrap(spacing: 6, runSpacing: 6, children: [
              ChoiceChip(
                label: Text(tr('Tous les albums'), style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: _album == null ? p.surEncre : p.texte)),
                selected: _album == null,
                showCheckmark: false,
                selectedColor: p.encre,
                backgroundColor: p.pastille,
                side: BorderSide.none,
                onSelected: (_) => setState(() => _album = null),
              ),
              for (final a in albums)
                ChoiceChip(
                  label: Text(infoAlbum(a).$3, style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: _album == a ? p.surEncre : p.texte)),
                  selected: _album == a,
                  showCheckmark: false,
                  selectedColor: p.encre,
                  backgroundColor: p.pastille,
                  side: BorderSide.none,
                  onSelected: (_) => setState(() => _album = a),
                ),
            ]),
            const SizedBox(height: 14),
            if (_enCours)
              const Center(child: CircularProgressIndicator())
            else
              BoutonJeu(
                texte: trv('Fabriquer pour {p} ✦', {'p': nombre(prix)}),
                icone: Icons.auto_fix_high_rounded,
                couleur: couleurRarete(_rarete),
                onPressed: cartes.poussiere < prix ? null : _fabriquer,
              ),
            if (cartes.poussiere < prix) ...[
              const SizedBox(height: 6),
              Text(trv('Il te manque {p} ✦', {'p': nombre(prix - cartes.poussiere)}),
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
            ],
          ]);
        },
      ),
    );
  }

  Future<void> _fabriquer() async {
    setState(() => _enCours = true);
    CarteCollection? c;
    try {
      c = await cartes.fabriquer(_rarete, _album);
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
