// Écran Favoris : les avancées gardées sur le téléphone (lisibles hors ligne). S'ouvre par le marque-page en haut des
// Actualités depuis le 29/12/2026 (c'était un onglet du bas).

import 'package:flutter/material.dart';

import 'carte.dart';
import 'detail.dart';
import 'etat.dart';
import 'langues.dart';
import 'reglages.dart';
import 'widgets.dart';

class EcranFavoris extends StatelessWidget {
  const EcranFavoris({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: etat,
      builder: (context, _) {
        final liste = etat.favoris;
        return Scaffold(
          backgroundColor: p.fond,
          appBar: AppBar(backgroundColor: p.fond, foregroundColor: p.texte, surfaceTintColor: Colors.transparent, elevation: 0),
          body: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 14),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr(texteOngletFavoris),
                  style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(height: 4),
              Text(
                  liste.isEmpty
                      ? tr('Aucune avancée gardée pour l’instant')
                      : liste.length == 1
                          ? tr('1 avancée gardée sur ce téléphone')
                          : tr('{n} avancées gardées sur ce téléphone', n: liste.length),
                  style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
            ]),
          ),
          Expanded(
            child: liste.isEmpty
                ? MessageCentre(
                    icone: Icons.bookmark_border_rounded,
                    titre: tr('Pas encore de favori'),
                    detail: tr('Touche le marque-page sur une avancée pour la retrouver ici, même sans réseau.'),
                  )
                : ListView.separated(
                    padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
                    itemCount: liste.length,
                    separatorBuilder: (_, __) => const SizedBox(height: 10),
                    itemBuilder: (context, i) => CarteAvancee(
                      avancee: liste[i],
                      onTap: () => Navigator.of(context).push(
                        MaterialPageRoute(builder: (_) => EcranDetailFil(liste: List.of(liste), depart: i)),
                      ),
                    ),
                  ),
          ),
        ]));
      },
    );
  }
}
