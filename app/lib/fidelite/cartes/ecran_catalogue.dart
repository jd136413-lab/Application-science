// Toutes les cartes (21/12/2026, demande de Maxime : « avoir accès à toute la collection complète avec des tris de
// rareté »). On parcourt le million de cartes, celles qu'on a (en couleur, avec une coche) et celles qui manquent
// (pâles) : par catégorie, par rareté, des plus rares aux plus communes ou l'inverse.
// Rien n'est téléchargé d'avance : chaque morceau (2 000 cartes, environ 70 Ko) est lu quand on arrive dessus.

import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../pubs.dart' show BandeauPub;
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show nombre;
import '../jeux/jeux_commun.dart' show BoutonJeu, vertJuste;
import 'cartes_reseau.dart';
import 'catalogue.dart';
import 'collection.dart';
import 'ecrans_cartes.dart';
import 'etat_cartes.dart';

Future<void> ouvrirCatalogue(BuildContext context, {String? album}) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranCatalogue(album: album)));

class EcranCatalogue extends StatefulWidget {
  final String? album;
  const EcranCatalogue({super.key, this.album});

  @override
  State<EcranCatalogue> createState() => _EcranCatalogueState();
}

class _EcranCatalogueState extends State<EcranCatalogue> {
  late String? _album = widget.album;
  int? _rarete;
  bool _raresDabord = true;
  bool _aMoi = false;
  IndexCartes? _index;
  bool _erreur = false;
  final ScrollController _defilement = ScrollController();

  @override
  void initState() {
    super.initState();
    cartes.charger();
    _lire();
  }

  @override
  void dispose() {
    _defilement.dispose();
    super.dispose();
  }

  Future<void> _lire() async {
    setState(() => _erreur = false);
    try {
      final i = await indexCartes();
      if (mounted) setState(() => _index = i);
    } catch (_) {
      if (mounted) setState(() => _erreur = true);
    }
  }

  /// Un filtre ou un tri a changé : on repart du haut de la liste.
  void _changer(VoidCallback f) {
    setState(f);
    if (_defilement.hasClients) _defilement.jumpTo(0);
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
        title: Text(tr('Toutes les cartes'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      bottomNavigationBar: const SafeArea(top: false, child: BandeauPub(jeux: true)),
      body: SafeArea(
        top: false,
        child: _erreur
            ? _message(context, tr('Pas de connexion : réessaie dans un moment.'), bouton: true)
            : _index == null
                ? const Center(child: CircularProgressIndicator())
                : ListenableBuilder(listenable: Listenable.merge([cartes, etat]), builder: (context, _) => _contenu(context, _index!)),
      ),
    );
  }

  Widget _message(BuildContext context, String t, {bool bouton = false}) => Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            Text(t, textAlign: TextAlign.center, style: police(policeTexte, taille: 14.5, couleur: palette(context).texteDiscret, hauteur: 1.35)),
            if (bouton) ...[
              const SizedBox(height: 16),
              BoutonJeu(texte: tr('Réessayer'), icone: Icons.refresh_rounded, contour: true, onPressed: _lire),
            ],
          ]),
        ),
      );

  Widget _contenu(BuildContext context, IndexCartes idx) {
    final p = palette(context);
    final cat = Catalogue(idx, album: _album, rarete: _rarete, raresDabord: _raresDabord);
    final miennes = [
      for (final x in cartes.col.cartes.values)
        if ((_album == null || x.carte.album == _album) && (_rarete == null || x.carte.rarete == _rarete)) x
    ]..sort((a, b) => a.carte.rarete != b.carte.rarete
        ? (_raresDabord ? b.carte.rarete.compareTo(a.carte.rarete) : a.carte.rarete.compareTo(b.carte.rarete))
        : a.carte.numero.compareTo(b.carte.numero));
    final n = _aMoi ? miennes.length : cat.total;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _rangee([
        _Puce(texte: tr('Toutes'), actif: _album == null, onTap: () => _changer(() => _album = null)),
        for (final a in albums)
          _Puce(texte: infoAlbum(a).$3, icone: infoAlbum(a).$1, couleur: infoAlbum(a).$2, actif: _album == a, onTap: () => _changer(() {
                _album = a;
                if (_rarete == rareteMega) _rarete = null;
              })),
        _Puce(
            texte: tr('Les 118 éléments'),
            icone: Icons.grid_on_rounded,
            couleur: couleurRarete(rareteMega),
            actif: _album == albumElements,
            onTap: () => _changer(() {
                  _album = albumElements;
                  _rarete = null;
                })),
      ]),
      if (_album != albumElements)
        _rangee([
          _Puce(texte: tr('Toutes les raretés'), actif: _rarete == null, onTap: () => _changer(() => _rarete = null)),
          for (var r = _album == null ? rareteMega : 9; r >= 0; r--)
            _Puce(texte: nomRarete(r), couleur: couleurRarete(r), actif: _rarete == r, onTap: () => _changer(() => _rarete = r)),
        ]),
      Padding(
        padding: const EdgeInsets.fromLTRB(16, 4, 8, 4),
        child: Row(children: [
          Expanded(
            child: Text(trv('{n} cartes · tu en as {m}', {'n': nombre(cat.total), 'm': nombre(miennes.length)}),
                style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
          ),
          IconButton(
            tooltip: _aMoi ? tr('Voir toutes les cartes') : tr('Voir seulement mes cartes'),
            visualDensity: VisualDensity.compact,
            icon: Icon(_aMoi ? Icons.check_circle_rounded : Icons.check_circle_outline_rounded, color: _aMoi ? vertJuste : p.texteDiscret),
            onPressed: () => _changer(() => _aMoi = !_aMoi),
          ),
          if (_rarete == null && _album != albumElements)
            TextButton.icon(
              onPressed: () => _changer(() => _raresDabord = !_raresDabord),
              style: TextButton.styleFrom(foregroundColor: p.texte, visualDensity: VisualDensity.compact),
              icon: const Icon(Icons.swap_vert_rounded, size: 18),
              label: Text(_raresDabord ? tr('Rares d’abord') : tr('Communes d’abord'),
                  style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: p.texte)),
            ),
        ]),
      ),
      Expanded(
        child: n == 0
            ? _message(context, tr('Pas encore de carte ici. Ouvre des pochettes !'))
            : LayoutBuilder(builder: (context, c) {
                final colonnes = math.max(3, (c.maxWidth / 130).floor());
                final largeur = (c.maxWidth - 32) / colonnes - 12;
                return Scrollbar(
                  controller: _defilement,
                  interactive: true, // un million de cartes : on peut attraper la barre pour sauter loin
                  thickness: 7,
                  radius: const Radius.circular(8),
                  child: GridView.builder(
                    controller: _defilement,
                    padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                    gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                        crossAxisCount: colonnes, childAspectRatio: (largeur + 10) / (largeur * 1.36 + 10), mainAxisSpacing: 4, crossAxisSpacing: 4),
                    itemCount: n,
                    itemBuilder: (context, i) {
                      if (_aMoi) return _tuile(context, miennes[i].carte, largeur, miennes[i]);
                      final (s, k) = cat.localiser(i);
                      return _Case(
                        key: ValueKey('${s.album}-${s.rarete}-${s.morceau}-$k'),
                        segment: s,
                        rang: k,
                        largeur: largeur,
                        dessiner: (carte) => _tuile(context, carte, largeur, cartes.col.cartes[carte.id]),
                      );
                    },
                  ),
                );
              }),
      ),
    ]);
  }

  Widget _tuile(BuildContext context, CarteCollection carte, double largeur, Possedee? possedee) {
    final visuel = VisuelCarte(carte: possedee?.carte ?? carte, largeur: largeur, exemplaires: possedee?.exemplaires, vignette: true, reflets: possedee != null);
    return GestureDetector(
      onTap: () => ouvrirFicheCarte(context, possedee?.carte ?? carte),
      child: FittedBox(
        child: possedee == null
            ? Opacity(opacity: .5, child: visuel)
            : Stack(children: [
                visuel,
                const Positioned(
                  right: 2,
                  top: 2,
                  child: DecoratedBox(
                    decoration: BoxDecoration(color: Colors.white, shape: BoxShape.circle),
                    child: Icon(Icons.check_circle_rounded, size: 20, color: vertJuste),
                  ),
                ),
              ]),
      ),
    );
  }

  Widget _rangee(List<Widget> puces) => SizedBox(
        height: 44,
        child: ListView.separated(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
          itemCount: puces.length,
          separatorBuilder: (c, i) => const SizedBox(width: 6),
          itemBuilder: (_, i) => puces[i],
        ),
      );
}

class _Puce extends StatelessWidget {
  final String texte;
  final IconData? icone;
  final Color? couleur;
  final bool actif;
  final VoidCallback onTap;
  const _Puce({required this.texte, this.icone, this.couleur, required this.actif, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = actif ? p.surEncre : p.texte;
    return Semantics(
      button: true,
      selected: actif,
      child: Material(
        color: actif ? p.encre : p.carte,
        borderRadius: BorderRadius.circular(99),
        child: InkWell(
          borderRadius: BorderRadius.circular(99),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              if (icone != null) ...[Icon(icone, size: 16, color: actif ? t : couleur), const SizedBox(width: 6)]
              else if (couleur != null) ...[
                Container(width: 10, height: 10, decoration: BoxDecoration(color: couleur, shape: BoxShape.circle)),
                const SizedBox(width: 6),
              ],
              Text(texte, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: t)),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Une place de la grille : lit son morceau si besoin. On attend un court instant avant de télécharger : en faisant
/// défiler très vite, les morceaux qu'on ne fait que traverser ne sont pas lus.
class _Case extends StatefulWidget {
  final Segment segment;
  final int rang;
  final double largeur;
  final Widget Function(CarteCollection) dessiner;
  const _Case({super.key, required this.segment, required this.rang, required this.largeur, required this.dessiner});

  @override
  State<_Case> createState() => _CaseState();
}

class _CaseState extends State<_Case> {
  CarteCollection? _carte;
  Timer? _attente;
  bool _erreur = false;

  @override
  void initState() {
    super.initState();
    final s = widget.segment;
    _poser(cartesEnMemoire(s.album, s.rarete, s.morceau));
    if (_carte == null) _attente = Timer(const Duration(milliseconds: 220), _lire);
  }

  @override
  void dispose() {
    _attente?.cancel();
    super.dispose();
  }

  void _poser(List<CarteCollection>? l) {
    if (l != null && widget.rang < l.length) _carte = l[widget.rang];
  }

  Future<void> _lire() async {
    if (_erreur) setState(() => _erreur = false);
    final s = widget.segment;
    try {
      final l = await cartesDuMorceau(s.album, s.rarete, s.morceau);
      if (mounted) setState(() => _poser(l));
    } catch (_) {
      if (mounted) setState(() => _erreur = true);
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = _carte;
    if (c != null) return widget.dessiner(c);
    final dos = Opacity(opacity: .25, child: DosCarte(largeur: widget.largeur));
    if (!_erreur) return FittedBox(child: dos);
    return GestureDetector(
      onTap: _lire,
      child: FittedBox(
        child: Stack(alignment: Alignment.center, children: [dos, Icon(Icons.refresh_rounded, size: 30, color: palette(context).texteDiscret)]),
      ),
    );
  }
}
