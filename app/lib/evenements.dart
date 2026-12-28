// Écran « Événements » de la barre du bas (29/12/2026) : « À venir » et « Passé », qui étaient deux onglets de l'accueil.

import 'package:flutter/material.dart';

import 'a_venir.dart';
import 'favoris.dart';
import 'langues.dart';
import 'navigation.dart';
import 'onglets.dart';
import 'passe/passe.dart' show VuePasse;
import 'recherche.dart';
import 'reglages.dart';
import 'widgets.dart';

class EcranEvenements extends StatefulWidget {
  const EcranEvenements({super.key});

  @override
  State<EcranEvenements> createState() => _EcranEvenementsState();
}

class _EcranEvenementsState extends State<EcranEvenements> {
  String _moment = 'avenir';
  String? _fil; // null = tout ; le même filtre pour les deux onglets

  @override
  void initState() {
    super.initState();
    demandeOngletEvenements.addListener(_versAVenir);
  }

  @override
  void dispose() {
    demandeOngletEvenements.removeListener(_versAVenir);
    super.dispose();
  }

  void _versAVenir() => setState(() {
        _moment = 'avenir';
        _fil = filDemande;
        filDemande = null;
      });

  @override
  Widget build(BuildContext context) => Column(children: [
        const EnTeteNova(actions: [BoutonFavoris(evenements: true), BoutonRecherche(evenements: true)]),
        OngletsHaut(
          onglets: const [('avenir', 'À venir', Icons.upcoming_rounded), ('passe', 'Passé', Icons.history_rounded)],
          actif: _moment,
          choisir: (m) => setState(() => _moment = m),
          fin: BoutonFiltre(fil: _fil, choisir: (f) => setState(() => _fil = f)),
        ),
        Expanded(child: _moment == 'avenir' ? VueAVenir(fil: _fil) : VuePasse(fil: _fil)),
      ]);
}

/// Tout / Sciences / Technologies. Filtre actif : le bouton devient sombre et montre l'icône choisie.
class BoutonFiltre extends StatelessWidget {
  final String? fil;
  final ValueChanged<String?> choisir;
  const BoutonFiltre({super.key, required this.fil, required this.choisir});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    PopupMenuItem<String> ligne(String code, String texte, IconData icone) {
      final oui = code == (fil ?? '');
      return PopupMenuItem(
        value: code,
        child: Row(children: [
          Icon(icone, size: 21, color: p.texte),
          const SizedBox(width: 12),
          Expanded(child: Text(tr(texte), style: police(policeTexte, taille: 16, graisse: oui ? FontWeight.w800 : FontWeight.w600, couleur: p.texte))),
          if (oui) ...[const SizedBox(width: 12), Icon(Icons.check_rounded, size: 20, color: p.texte)],
        ]),
      );
    }

    return Material(
      color: fil == null ? p.pastille : p.encre,
      borderRadius: BorderRadius.circular(16),
      clipBehavior: Clip.antiAlias,
      child: PopupMenuButton<String>(
        tooltip: tr('Filtres'),
        color: p.carte,
        surfaceTintColor: Colors.transparent,
        position: PopupMenuPosition.under,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
        onSelected: (c) => choisir(c.isEmpty ? null : c),
        itemBuilder: (_) => [
          ligne('', 'Tout', Icons.select_all_rounded),
          ligne('science', texteSciences, Icons.science_rounded),
          ligne('tech', texteTechnologies, Icons.memory_rounded),
        ],
        child: SizedBox(
          width: 52,
          height: 52,
          child: Icon(fil == null ? Icons.filter_list_rounded : fil == 'science' ? Icons.science_rounded : Icons.memory_rounded,
              size: 23, color: fil == null ? p.texte : p.surEncre),
        ),
      ),
    );
  }
}
