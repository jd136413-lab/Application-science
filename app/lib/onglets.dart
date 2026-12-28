// Haut des écrans « Actualités » et « Événements » (29/12/2026, disposition A choisie par Maxime) : le logo, la flamme
// de « Mon parcours », très peu d'icônes, puis deux gros onglets.

import 'package:flutter/material.dart';

import 'fidelite/habitude.dart';
import 'fidelite/journal.dart';
import 'fidelite/parcours.dart';
import 'fidelite/serie.dart';
import 'langues.dart';
import 'reglages.dart';
import 'widgets.dart';

/// Logo, petit rond de mise à jour, flamme (cachée si la série est à 0), puis [actions].
class EnTeteNova extends StatelessWidget {
  final bool miseAJour;
  final List<Widget> actions;
  const EnTeteNova({super.key, this.miseAJour = false, this.actions = const []});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsetsDirectional.fromSTEB(20, 12, 8, 10),
      child: SizedBox(
        height: 48,
        child: Row(children: [
          // Petit téléphone, longue série : le logo rétrécit un peu plutôt que de déborder.
          const Expanded(
            child: Align(
              alignment: AlignmentDirectional.centerStart,
              child: FittedBox(fit: BoxFit.scaleDown, child: LogoNovaStem(taille: 30, anime: true)),
            ),
          ),
          const SizedBox(width: 8),
          if (miseAJour)
            Padding(
              padding: const EdgeInsetsDirectional.only(end: 8),
              child: SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: p.texteDiscret)),
            ),
          ListenableBuilder(
            listenable: Listenable.merge([habitude, journal]),
            builder: (context, _) {
              final s = habitude.serie;
              if (s.serie == 0) return const SizedBox.shrink();
              return Padding(
                // Sans icône après elle, la flamme s'aligne sur le bord des cartes.
                padding: EdgeInsetsDirectional.only(end: actions.isEmpty ? 8 : 4),
                child: PastilleSerie(serie: s, onTap: () => ouvrirParcours(context)),
              );
            },
          ),
          ...actions,
        ]),
      ),
    );
  }
}

/// Deux gros onglets avec leur icône ; [fin] se place à côté (le filtre des événements).
class OngletsHaut extends StatelessWidget {
  final List<(String code, String texte, IconData icone)> onglets;
  final String actif;
  final ValueChanged<String> choisir;
  final Widget? fin;
  const OngletsHaut({super.key, required this.onglets, required this.actif, required this.choisir, this.fin});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget onglet(String code, String texte, IconData icone) {
      final oui = code == actif, couleur = oui ? p.texte : p.texteDiscret;
      return Expanded(
        child: Semantics(
          button: true,
          selected: oui,
          child: Material(
            color: oui ? p.carte : Colors.transparent,
            borderRadius: BorderRadius.circular(12),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => choisir(code),
              child: Container(
                height: 44,
                padding: const EdgeInsets.symmetric(horizontal: 8),
                alignment: Alignment.center,
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Row(mainAxisSize: MainAxisSize.min, children: [
                    Icon(icone, size: 20, color: couleur),
                    const SizedBox(width: 7),
                    Text(tr(texte), style: police(policeTexte, taille: 16, graisse: FontWeight.w700, couleur: couleur)),
                  ]),
                ),
              ),
            ),
          ),
        ),
      );
    }

    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
      child: Row(children: [
        Expanded(
          child: Container(
            padding: const EdgeInsets.all(4),
            decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(16)),
            child: Row(children: [for (final (c, t, i) in onglets) onglet(c, t, i)]),
          ),
        ),
        if (fin != null) ...[const SizedBox(width: 8), fin!],
      ]),
    );
  }
}
