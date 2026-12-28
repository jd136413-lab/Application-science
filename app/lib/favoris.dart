// Écran Favoris : les avancées et les événements gardés sur le téléphone (lisibles hors ligne). S'ouvre par le
// marque-page en haut des Actualités et des Événements depuis le 29/12/2026 (c'était un onglet du bas).

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import 'a_venir.dart';
import 'carte.dart';
import 'detail.dart';
import 'etat.dart';
import 'langues.dart';
import 'modele.dart';
import 'onglets.dart';
import 'passe/passe.dart';
import 'reglages.dart';
import 'widgets.dart';

/// Le marque-page du haut des écrans ; [evenements] : ouvre directement les événements gardés.
class BoutonFavoris extends StatelessWidget {
  final bool evenements;
  const BoutonFavoris({super.key, this.evenements = false});

  @override
  Widget build(BuildContext context) => IconButton(
        tooltip: tr(texteOngletFavoris),
        icon: Icon(Icons.bookmark_border_rounded, color: palette(context).texte),
        onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranFavoris(evenements: evenements))),
      );
}

/// Les événements gardés : à venir du plus proche au plus lointain, puis passés du plus récent au plus ancien.
({List<Evenement> aVenir, List<Evenement> passes}) evenementsGardes() {
  final tous = [for (final j in etat.evenementsFavoris) Evenement.depuisJson(j)];
  return (
    aVenir: tous.where((e) => !e.passe).toList()..sort((a, b) => a.date.compareTo(b.date)),
    passes: tous.where((e) => e.passe).toList()..sort((a, b) => jourBilan(b).compareTo(jourBilan(a))),
  );
}

class EcranFavoris extends StatefulWidget {
  final bool evenements;
  const EcranFavoris({super.key, this.evenements = false});

  @override
  State<EcranFavoris> createState() => _EcranFavorisState();
}

class _EcranFavorisState extends State<EcranFavoris> {
  late String _onglet = widget.evenements ? 'evenements' : 'actualites';

  @override
  void initState() {
    super.initState();
    unawaited(_actualiser());
  }

  /// Un événement gardé il y a longtemps n'est plus dans les listes chargées : on relit sa date et son résumé.
  Future<void> _actualiser() async {
    final ids = [for (final j in etat.evenementsFavoris) '${j['id']}'];
    if (ids.isEmpty) return;
    try {
      for (var i = 0; i < ids.length; i += 50) {
        etat.mettreAJourEvenementsFavoris(
            await Supabase.instance.client.from('upcoming_events').select().inFilter('id', ids.skip(i).take(50).toList()));
      }
    } catch (_) {} // sans réseau : ce qui est gardé sur le téléphone
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(backgroundColor: p.fond, foregroundColor: p.texte, surfaceTintColor: Colors.transparent, elevation: 0),
      body: ListenableBuilder(
        listenable: etat,
        builder: (context, _) {
          final evenements = _onglet == 'evenements';
          final avancees = etat.favoris;
          final n = evenements ? etat.evenementsFavoris.length : avancees.length;
          return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 14),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(tr(texteOngletFavoris), style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte)),
                if (n > 0) ...[
                  const SizedBox(height: 4),
                  Text(
                      evenements
                          ? (n == 1 ? tr('1 événement gardé sur ce téléphone') : tr('{n} événements gardés sur ce téléphone', n: n))
                          : (n == 1 ? tr('1 avancée gardée sur ce téléphone') : tr('{n} avancées gardées sur ce téléphone', n: n)),
                      style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
                ],
              ]),
            ),
            OngletsHaut(
              onglets: const [
                ('actualites', texteOngletActualites, Icons.view_agenda_rounded),
                ('evenements', texteOngletEvenements, Icons.calendar_month_rounded),
              ],
              actif: _onglet,
              choisir: (o) => setState(() => _onglet = o),
            ),
            Expanded(
              child: n == 0
                  ? MessageCentre(
                      icone: Icons.bookmark_border_rounded,
                      titre: tr('Pas encore de favori'),
                      detail: tr(evenements
                          ? 'Touche le marque-page sur un événement pour le retrouver ici, même sans réseau.'
                          : 'Touche le marque-page sur une avancée pour la retrouver ici, même sans réseau.'),
                    )
                  : evenements
                      ? _listeEvenements(p)
                      : _listeAvancees(avancees),
            ),
          ]);
        },
      ),
    );
  }

  Widget _listeAvancees(List<Avancee> liste) => ListView.separated(
        key: const PageStorageKey('favoris_actualites'),
        padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
        itemCount: liste.length,
        separatorBuilder: (_, __) => const SizedBox(height: 10),
        itemBuilder: (context, i) => CarteAvancee(
          avancee: liste[i],
          onTap: () => Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => EcranDetailFil(liste: List.of(liste), depart: i)),
          ),
        ),
      );

  Widget _listeEvenements(Palette p) {
    final g = evenementsGardes();
    Widget titre(String t) => Padding(
          padding: const EdgeInsets.only(top: 8, bottom: 8),
          child: Text(tr(t).enMajuscules,
              style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret).copyWith(letterSpacing: espaceLettres(0.8))),
        );
    return ListView(
      key: const PageStorageKey('favoris_evenements'),
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
      children: [
        if (g.aVenir.isNotEmpty) titre('À venir'),
        for (final e in g.aVenir) Padding(padding: const EdgeInsets.only(bottom: 10), child: LigneEvenement(e)),
        if (g.passes.isNotEmpty) titre('Passé'),
        for (final e in g.passes) Padding(padding: const EdgeInsets.only(bottom: 12), child: CartePassee(e)),
      ],
    );
  }
}
