// Page d'essai de la grande ouverture (22/12/2026), sur le site seulement : jouer/index.html?demo=paquet.

import 'package:flutter/material.dart';

import '../../reglages.dart';
import '../../widgets.dart';
import 'collection.dart';
import 'demo_reflets.dart' show cartesDemo;
import 'ouverture_paquet.dart';

class DemoPaquet extends StatefulWidget {
  const DemoPaquet({super.key});

  @override
  State<DemoPaquet> createState() => _DemoPaquetState();
}

class _DemoPaquetState extends State<DemoPaquet> {
  int _tour = int.tryParse(Uri.base.queryParameters['n'] ?? '') ?? 0;

  /// Quatre cartes qui montent en rareté, puis une très belle, différente à chaque pochette.
  List<CarteCollection> _cartes(int tour) => [
        cartesDemo[tour.isEven ? 12 : 11],
        cartesDemo[10],
        cartesDemo[tour.isEven ? 8 : 9],
        cartesDemo[7],
        cartesDemo[const [1, 4, 0, 2, 3, 5, 6][tour % 7]],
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
          onPressed: () => setState(() => _tour++),
          icon: Icon(icone, size: 19),
          label: Text(texte, maxLines: 1, overflow: TextOverflow.ellipsis),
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
            boutons: [_bouton('Autre pochette', Icons.redeem_rounded)],
          ),
        ),
      );
}
