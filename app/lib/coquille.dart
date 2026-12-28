// Structure principale : les 4 onglets et la barre du bas
// (Actualités · Événements · Jouer · Réglages). Depuis le 29/12/2026, « Événements » remplace « Favoris »,
// qui s'ouvre par le marque-page en haut des Actualités. L'onglet « Jouer » remplace « Vocabulaire » depuis le
// 20/12/2026 (choix de Maxime) : jeux du jour, collection de cartes, musée.

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'accueil_magazine.dart';
import 'chargement_pubs.dart';
import 'ecran_reglages.dart';
import 'etat.dart';
import 'evenements.dart';
import 'fidelite/jeux/ecran_jeux.dart';
import 'fidelite/jeux/ecran_jouer.dart';
import 'fidelite/jeux/jeux_logique.dart';
import 'langues.dart';
import 'navigation.dart';
import 'pubs.dart';
import 'reglages.dart';
import 'soumettre.dart';
import 'widgets.dart';

class Coquille extends StatefulWidget {
  const Coquille({super.key});

  @override
  State<Coquille> createState() => _CoquilleState();
}

class _CoquilleState extends State<Coquille> {
  // Gardé en mémoire (static) pour rester sur le même onglet quand on change de langue.
  // Retenu par son nom : l'onglet « Soumettre » (mode administrateur) peut apparaître ou
  // disparaître sans faire changer d'onglet.
  static String _ongletNom = 'actualites';

  // Onglet « Soumettre » : désactivé pour l'instant (reglages.dart, ongletSoumettre).
  bool get _avecSoumettre => ongletSoumettre && (soumettrePublic || etat.admin);

  List<String> get _noms => [
        'actualites',
        'evenements',
        if (_avecSoumettre) 'soumettre',
        'jouer',
        'reglages',
      ];
  int get _onglet {
    // Ancien nom de l'onglet (avant le 20/12/2026) : on arrive sur « Jouer », qui le remplace.
    if (_ongletNom == 'vocabulaire') _ongletNom = 'jouer';
    final i = _noms.indexOf(_ongletNom);
    return i < 0 ? 0 : i;
  }

  set _onglet(int i) => _ongletNom = _noms[i.clamp(0, _noms.length - 1)];

  @override
  void initState() {
    super.initState();
    demandeFilAujourdhui.addListener(_versActualites);
    demandeOngletJouer.addListener(_versJouer);
    demandeOngletEvenements.addListener(_versEvenements);
    jeux.assurerCharge(); // point rose de l'onglet Jouer
    // Pubs : consentement RGPD puis AdMob, une fois l'accueil affiché (pas pendant la présentation).
    unawaited(demarrerPubs());
  }

  @override
  void dispose() {
    demandeFilAujourdhui.removeListener(_versActualites);
    demandeOngletJouer.removeListener(_versJouer);
    demandeOngletEvenements.removeListener(_versEvenements);
    super.dispose();
  }

  void _versActualites() => setState(() => _onglet = 0);
  void _versEvenements() => setState(() => _ongletNom = 'evenements');
  void _versJouer() {
    preparerPubsJeux();
    setState(() => _ongletNom = 'jouer');
  }

  /// Bouton retour du téléphone : depuis un autre onglet, on revient au fil ;
  /// depuis le fil, on demande confirmation avant de quitter.
  Future<void> _retour() async {
    if (_onglet != 0) {
      setState(() => _onglet = 0);
      return;
    }
    final p = palette(context);
    final quitter = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: p.carte,
        title: Text(tr(texteQuitterTitre),
            style: police(policeTitres, taille: 20, graisse: FontWeight.w700, couleur: p.texte)),
        content: Text(tr(texteQuitterMessage),
            style: police(policeTexte, taille: 15, couleur: p.texteDiscret)),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(tr(texteAnnuler),
                style: police(policeTexte, taille: 15, graisse: FontWeight.w600, couleur: p.texteDiscret)),
          ),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: p.texte, foregroundColor: p.fond),
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(tr(texteQuitter), style: police(policeTexte, taille: 15, graisse: FontWeight.w700)),
          ),
        ],
      ),
    );
    if (quitter == true) SystemNavigator.pop();
  }

  @override
  Widget build(BuildContext context) =>
      ListenableBuilder(listenable: Listenable.merge([etat, jeux]), builder: (context, _) => _construire(context));

  Widget _construire(BuildContext context) {
    final p = palette(context);
    final resteAJouer = jeux.resteAJouer;
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (aQuitte, _) {
        if (!aQuitte) _retour();
      },
      child: Stack(children: [
      Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        bottom: false,
        // IndexedStack garde chaque onglet en mémoire (position, filtres…).
        // Accueil magazine pour tout le monde (01/11). L'ancien fil (accueil.dart) reste
        // dans le code et dans la branche sauvegarde/accueil-classique-v41.
        child: IndexedStack(index: _onglet, children: [
          const KeyedSubtree(key: ValueKey('actualites'), child: EcranMagazine()),
          const KeyedSubtree(key: ValueKey('evenements'), child: EcranEvenements()),
          if (_avecSoumettre) const KeyedSubtree(key: ValueKey('soumettre'), child: EcranSoumettre()),
          const KeyedSubtree(key: ValueKey('jouer'), child: EcranJouer()),
          const KeyedSubtree(key: ValueKey('reglages'), child: EcranReglages()),
        ]),
      ),
      bottomNavigationBar: NavigationBarTheme(
        data: NavigationBarThemeData(
          backgroundColor: p.carte,
          indicatorColor: p.pastille,
          labelTextStyle: WidgetStateProperty.resolveWith((etats) => police(policeTexte,
              taille: 12,
              graisse: etats.contains(WidgetState.selected) ? FontWeight.w700 : FontWeight.w500,
              couleur: etats.contains(WidgetState.selected) ? p.texte : p.texteDiscret)),
          iconTheme: WidgetStateProperty.resolveWith((etats) =>
              IconThemeData(color: etats.contains(WidgetState.selected) ? p.texte : p.texteDiscret)),
        ),
        // Grande écriture du téléphone : les noms des boutons grossissent seulement s'ils ont la place (« Einstellungen »).
        child: MediaQuery.withClampedTextScaling(
          maxScaleFactor: (MediaQuery.sizeOf(context).width / 330).clamp(1.0, 1.3),
          child: NavigationBar(
          height: 68,
          selectedIndex: _onglet,
          onDestinationSelected: (i) {
            if (i == 0 && _onglet == 0) demandeHautDuFil.value++; // déjà sur le fil : retour en haut
            if (_noms[i] == 'jouer') preparerPubsJeux();
            setState(() => _onglet = i);
          },
          destinations: [
            NavigationDestination(
                icon: const Icon(Icons.view_agenda_outlined),
                selectedIcon: const Icon(Icons.view_agenda_rounded),
                label: tr(texteOngletActualites)),
            NavigationDestination(
                icon: const Icon(Icons.calendar_month_outlined),
                selectedIcon: const Icon(Icons.calendar_month_rounded),
                label: tr(texteOngletEvenements)),
            if (_avecSoumettre)
              const NavigationDestination(
                  icon: Icon(Icons.add_circle_outline_rounded),
                  selectedIcon: Icon(Icons.add_circle_rounded),
                  label: 'Soumettre'),
            // Point rose tant qu'un jeu du jour reste à jouer (Juste Chiffre ou Ce jour-là).
            NavigationDestination(
                icon: Badge(
                    isLabelVisible: resteAJouer,
                    smallSize: 9,
                    backgroundColor: roseJeux,
                    child: const Icon(Icons.sports_esports_outlined)),
                selectedIcon: Badge(
                    isLabelVisible: resteAJouer,
                    smallSize: 9,
                    backgroundColor: roseJeux,
                    child: const Icon(Icons.sports_esports_rounded)),
                label: tr(texteOngletJouer),
                tooltip: resteAJouer ? '${tr(texteOngletJouer)} · ${tr('À jouer')}' : null),
            NavigationDestination(
                icon: const Icon(Icons.settings_outlined),
                selectedIcon: const Icon(Icons.settings_rounded),
                label: tr(texteOngletReglages)),
          ],
        )),
      ),
    ),
      // Écran de chargement le temps de précharger la pub de l’accueil (planche 84).
      ValueListenableBuilder<bool>(
        valueListenable: ecranChargementPubs,
        builder: (context, charge, _) => IgnorePointer(
          ignoring: !charge,
          child: AnimatedOpacity(
            opacity: charge ? 1 : 0,
            duration: const Duration(milliseconds: 300),
            child: charge ? const EcranChargementPubs() : const SizedBox.shrink(),
          ),
        ),
      ),
    ]),
    );
  }
}
