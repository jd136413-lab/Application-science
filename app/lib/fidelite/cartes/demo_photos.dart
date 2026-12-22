// Page d'essai « quelle photo pour cet élément ? » (22/12/2026), sur le site seulement : jouer/index.html?demo=mercure.
// Les photos viennent de Wikimedia Commons ; l'adresse, l'auteur et la licence sont lus en direct, et une photo sans
// licence libre n'est jamais montrée.

import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'visuel_carte.dart';

const _choix = <(String, String)>[
  ('Pouring liquid mercury bionerd.jpg', 'Mercure liquide que l’on verse'),
  ('Mercury pour.jpg', 'Coulée de mercure'),
  ('Hydrargyrum (80 Hg).jpg', 'Mercure pur'),
  ('Hg Mercury.jpg', 'Échantillon de mercure pur'),
  ('Mercury-element.jpg', 'Mercure liquide'),
  ('Pound-coin-floating-in-mercury.jpg', 'Une pièce de monnaie flotte sur le mercure'),
  ('Mercury-27128.jpg', 'Gouttes naturelles dans la roche'),
  ('Cinabre et billes de mercure natif (Espagne).JPG', 'Billes de mercure sur du cinabre'),
  ('Mercury-thermometer.jpg', 'Thermomètre à mercure'),
  ('Mercury vapor glow lamp.JPG', 'Lampe à vapeur de mercure'),
  // en réserve, si l'une des dix manque ou n'est pas libre
  ('Cinnabar-Mercury-238896.jpg', 'Mercure et cinabre'),
  ('Hydrargyrum.jpg', 'Mercure'),
  ('Mercury escaped.jpg', 'Mercure échappé'),
];
const _categories = ['Category:Mercury (element)', 'Category:Native mercury'];

class _PhotoLibre {
  final String fichier, adresse, auteur, licence;
  final int largeur;
  const _PhotoLibre(this.fichier, this.adresse, this.auteur, this.licence, this.largeur);
}

String _nu(Object? s) => '${s ?? ''}'.replaceAll(RegExp('<[^>]*>'), ' ').replaceAll('&amp;', '&').replaceAll(RegExp(r'\s+'), ' ').trim();

Future<List<_PhotoLibre>> _lire(Map<String, String> demande) async {
  final u = Uri.https('commons.wikimedia.org', '/w/api.php', {
    'action': 'query', 'format': 'json', 'formatversion': '2', 'origin': '*', 'prop': 'imageinfo', //
    'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': '960', 'iiextmetadatafilter': 'LicenseShortName|Artist', ...demande,
  });
  final pages = (((jsonDecode(utf8.decode((await http.get(u)).bodyBytes)) as Map)['query'] as Map?)?['pages'] as List?) ?? const [];
  final sortie = <_PhotoLibre>[];
  for (final p in pages.cast<Map>()) {
    final ii = ((p['imageinfo'] as List?) ?? const []).firstOrNull as Map?;
    if (ii == null || !const ['image/jpeg', 'image/png'].contains(ii['mime'])) continue;
    final meta = (ii['extmetadata'] as Map?) ?? const {};
    final licence = _nu((meta['LicenseShortName'] as Map?)?['value']);
    final l = licence.toLowerCase();
    final libre = (l.startsWith('cc') || l.contains('public domain') || l.contains('gfdl') || l.contains('fal')) && !l.contains('nc') && !l.contains('nd');
    if (!libre) continue;
    final auteur = _nu((meta['Artist'] as Map?)?['value']);
    sortie.add(_PhotoLibre('${p['title']}'.replaceFirst('File:', ''), '${ii['thumburl'] ?? ii['url']}', auteur.length > 60 ? '${auteur.substring(0, 58)}…' : auteur, licence, (ii['width'] as num?)?.toInt() ?? 0));
  }
  return sortie;
}

class DemoPhotos extends StatefulWidget {
  const DemoPhotos({super.key});

  @override
  State<DemoPhotos> createState() => _DemoPhotosState();
}

class _DemoPhotosState extends State<DemoPhotos> {
  List<(String, _PhotoLibre)>? _dix;
  List<_PhotoLibre> _autres = const [];
  bool _panne = false;

  @override
  void initState() {
    super.initState();
    _charger();
  }

  Future<void> _charger() async {
    try {
      final lues = {for (final p in await _lire({'titles': [for (final (f, _) in _choix) 'File:$f'].join('|')})) p.fichier: p};
      final dix = [
        for (final (f, quoi) in _choix)
          if (lues[f] != null) (quoi, lues[f]!)
      ].take(10).toList();
      if (mounted) setState(() => _dix = dix);
      final vues = {for (final (_, p) in dix) p.fichier}, autres = <_PhotoLibre>[];
      for (final c in _categories) {
        for (final p in await _lire({'generator': 'categorymembers', 'gcmtitle': c, 'gcmtype': 'file', 'gcmlimit': '50'})) {
          if (p.largeur >= 500 && vues.add(p.fichier)) autres.add(p);
        }
      }
      if (mounted) setState(() => _autres = autres);
    } catch (_) {
      if (mounted && _dix == null) setState(() => _panne = true);
    }
  }

  CarteCollection _carte(_PhotoLibre p) =>
      CarteCollection({'q': 'demo80${p.fichier}', 'fr': 'Mercure', 'z': 80, 'n': 80, 'img': p.adresse, 'cr': '${p.auteur}, ${p.licence}'}, albumElements, rareteMega);

  @override
  Widget build(BuildContext context) {
    final p = palette(context), dix = _dix;
    Text discret(String t, [double taille = 12.5]) => Text(t, textAlign: TextAlign.center, maxLines: 3, overflow: TextOverflow.ellipsis, style: police(policeTexte, taille: taille, couleur: p.texteDiscret, hauteur: 1.3));
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: LayoutBuilder(builder: (context, c) {
          final colonnes = (c.maxWidth / 340).floor().clamp(1, 5);
          return CustomScrollView(slivers: [
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 22, 16, 6),
                child: Column(children: [
                  Text('Quelle photo pour le mercure ?', textAlign: TextAlign.center, style: police(policeTitres, taille: 25, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(height: 6),
                  discret('Touche une carte pour voir la photo entière. Dis à Claude le numéro que tu préfères.', 14),
                  if (dix == null)
                    Padding(
                      padding: const EdgeInsets.all(60),
                      child: _panne ? discret('Les photos n’ont pas pu être lues. Recharge la page.', 14) : const CircularProgressIndicator(),
                    ),
                ]),
              ),
            ),
            if (dix != null)
              SliverGrid.builder(
                gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: colonnes, mainAxisExtent: 510),
                itemCount: dix.length,
                itemBuilder: (context, i) {
                  final (quoi, photo) = dix[i];
                  return Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                    GrandeCarte(carte: _carte(photo), largeur: 270),
                    const SizedBox(height: 24),
                    Text('${i + 1} · $quoi', textAlign: TextAlign.center, style: police(policeTitres, taille: 16, graisse: FontWeight.w800, couleur: p.texte)),
                    const SizedBox(height: 3),
                    Padding(padding: const EdgeInsets.symmetric(horizontal: 24), child: discret('${photo.auteur} · ${photo.licence}')),
                  ]);
                },
              ),
            if (_autres.isNotEmpty)
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 30, 16, 50),
                  child: Column(children: [
                    Text('Autres photos libres trouvées', style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
                    const SizedBox(height: 16),
                    Wrap(alignment: WrapAlignment.center, spacing: 14, runSpacing: 18, children: [
                      for (final (i, a) in _autres.indexed)
                        SizedBox(
                          width: 190,
                          child: Column(children: [
                            GestureDetector(
                              onTap: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => EcranPhoto(carte: _carte(a)))),
                              child: ClipRRect(
                                borderRadius: BorderRadius.circular(14),
                                child: Image.network(a.adresse, width: 190, height: 150, fit: BoxFit.cover, errorBuilder: (x, y, z) => const SizedBox(width: 190, height: 150)),
                              ),
                            ),
                            const SizedBox(height: 6),
                            Text('${i + 11}', style: police(policeTitres, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
                            discret('${a.auteur} · ${a.licence}', 11),
                          ]),
                        ),
                    ]),
                  ]),
                ),
              ),
          ]);
        }),
      ),
    );
  }
}
