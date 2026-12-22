// Page d'essai de la grande ouverture (22/12/2026), sur le site seulement : jouer/index.html?demo=paquet.

import 'package:flutter/material.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'demo_reflets.dart' show cartesDemo;
import 'ecrans_cartes.dart' show couleurRarete, nomRarete;
import 'ouverture_paquet.dart';

class DemoPaquet extends StatefulWidget {
  const DemoPaquet({super.key});

  @override
  State<DemoPaquet> createState() => _DemoPaquetState();
}

class _DemoPaquetState extends State<DemoPaquet> {
  int _tour = int.tryParse(Uri.base.queryParameters['n'] ?? '') ?? 0;

  int? _voulue = int.tryParse(Uri.base.queryParameters['r'] ?? ''); // rareté demandée pour la dernière carte
  static const _parRarete = {10: 0, 9: 1, 8: 4, 7: 5, 6: 6, 5: 7, 4: 8, 3: 9};

  /// Quatre cartes qui montent en rareté, puis une très belle, différente à chaque pochette.
  List<CarteCollection> _cartes(int tour) => [
        cartesDemo[tour.isEven ? 12 : 11],
        cartesDemo[10],
        cartesDemo[tour.isEven ? 8 : 9],
        cartesDemo[7],
        cartesDemo[_parRarete[_voulue] ?? const [1, 4, 0, 2, 3, 5, 6][tour % 7]],
      ];

  Widget _bouton(String texte, IconData icone) => SizedBox(
        height: 48,
        child: FilledButton.icon(
          style: FilledButton.styleFrom(
            backgroundColor: Colors.white,
            foregroundColor: const Color(0xFF0B0D1E),
            shape: const StadiumBorder(),
            padding: const EdgeInsets.symmetric(horizontal: 10),
            textStyle: police(policeTexte, taille: 14.5, graisse: FontWeight.w700),
          ),
          onPressed: () => setState(() {
            _voulue = null;
            _tour++;
          }),
          icon: Icon(icone, size: 19),
          label: Text(texte, maxLines: 1, overflow: TextOverflow.ellipsis),
        ),
      );

  /// Pour l'essai : choisir la rareté de la dernière carte.
  Widget _choix() => PopupMenuButton<int>(
        onSelected: (r) => setState(() {
          _voulue = r;
          _tour++;
        }),
        itemBuilder: (_) => [
          for (final r in _parRarete.keys)
            PopupMenuItem(value: r, child: Row(children: [Icon(Icons.circle, size: 14, color: couleurRarete(r)), const SizedBox(width: 10), Text(nomRarete(r))])),
        ],
        child: Container(
          height: 48,
          alignment: Alignment.center,
          decoration: const ShapeDecoration(shape: StadiumBorder(side: BorderSide(color: Colors.white54))),
          child: Text('Choisir la rareté', style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: Colors.white)),
        ),
      );

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: const Color(0xFF070816),
        body: SafeArea(
          child: OuverturePaquet(
            key: ValueKey(_tour),
            cartes: _cartes(_tour),
            suivantes: _cartes(_tour + 1),
            nouvelles: const [false, true, false, true, true],
            onFermer: () => setState(() => _tour++),
            boutons: [_bouton('Autre pochette', Icons.redeem_rounded), _choix()],
          ),
        ),
      );
}
