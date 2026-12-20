// Défis du tableau périodique (20/12/2026) : les 3 défis de la semaine (renouvelés chaque lundi) et les 14
// grands défis à paliers. Chaque défi rapporte des pochettes. Règles : tableau_periodique.dart.

import 'package:flutter/material.dart';

import '../langues.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'ecran_tableau.dart' show BarreProgres, nombre, vertSucces;
import 'habitude.dart';
import 'nova.dart' show bleuNova;
import 'parcours.dart' show EnTeteEcran;
import 'pochettes_ui.dart';
import 'tableau_periodique.dart';

IconData iconeDefi(String id) => switch (id) {
      'lecteur' => Icons.menu_book_rounded,
      'decouvertes' => Icons.star_rounded,
      'fidele' => Icons.calendar_month_rounded,
      'serie' => Icons.local_fire_department_rounded,
      'semaines' => Icons.event_available_rounded,
      'chiffre' => Icons.straighten_rounded,
      'viser' => Icons.speed_rounded,
      'pile' => Icons.gps_fixed_rounded,
      'historien' => Icons.history_edu_rounded,
      'mots' => Icons.extension_rounded,
      'maitrises' => Icons.school_rounded,
      'partageur' => Icons.ios_share_rounded,
      'collection' => Icons.grid_view_rounded,
      'familles' => Icons.workspace_premium_rounded,
      'hebdo' => Icons.task_alt_rounded,
      'ouvreur' => Icons.redeem_rounded,
      'artisan' => Icons.auto_fix_high_rounded,
      _ => Icons.flag_rounded,
    };

Color couleurDefi(String id) => switch (id) {
      'lecteur' || 'decouvertes' => const Color(0xFF3D7BFF),
      'fidele' || 'serie' || 'semaines' || 'hebdo' => const Color(0xFFFF7A1A),
      'ouvreur' => const Color(0xFFFF5A8A),
      'artisan' => const Color(0xFF8A4CF0),
      'chiffre' || 'viser' || 'pile' => const Color(0xFF1E8FE0),
      'historien' => const Color(0xFFB5653A),
      'mots' || 'maitrises' => const Color(0xFF8A4CF0),
      'partageur' => const Color(0xFFFF5A8A),
      _ => const Color(0xFFC98A00),
    };

IconData iconeDefiSemaine(ModeleDefiSemaine m) => switch (m.famille) {
      'lecture' => Icons.menu_book_rounded,
      'jeux' => m.compteur == CompteurSemaine.quizJustes ? Icons.history_edu_rounded : Icons.speed_rounded,
      'mots' => Icons.extension_rounded,
      'visite' => Icons.calendar_month_rounded,
      _ => Icons.ios_share_rounded,
    };

String texteDefiSemaine(ModeleDefiSemaine m) => tr(m.texte, n: m.objectif);

String nomRecompense(TypePochette t) => switch (t) {
      TypePochette.normale => tr('Pochette'),
      TypePochette.rare => tr('Pochette rare'),
      TypePochette.labo => tr('Pochette Laboratoire'),
    };

void ouvrirDefis(BuildContext context, {bool grands = false}) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranDefis(grands: grands)));

/// Résumé des défis (écran du tableau, onglet Jouer) : les 3 de la semaine, puis « Tous les défis ».
class CarteDefisResume extends StatelessWidget {
  final Tableau tableau;
  const CarteDefisResume({super.key, required this.tableau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = tableau;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 6),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          Expanded(child: Text(tr('Les 3 défis de la semaine'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte))),
          Text('${t.defisSemaineFaits.length}/${t.defisDeLaSemaine.length}',
              style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 10),
        for (final id in t.defisDeLaSemaine) LigneDefiSemaine(tableau: t, id: id),
        _Bonus(tableau: t),
        TextButton(
          onPressed: () => ouvrirDefis(context, grands: true),
          child: Text(trv('Les {n} grands défis', {'n': '${grandsDefis.length}'}),
              style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
        ),
      ]),
    );
  }
}

class LigneDefiSemaine extends StatelessWidget {
  final Tableau tableau;
  final String id;
  const LigneDefiSemaine({super.key, required this.tableau, required this.id});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final m = modeleSemaineDe[id]!;
    final fait = tableau.defisSemaineFaits.contains(id);
    final (f, o) = tableau.etatDefiSemaine(id);
    final c = fait ? vertSucces : bleuNova;
    final progres = m.compteur == CompteurSemaine.jcMeilleur ? (tableau.cs(m.compteur) == 0 ? '–' : trv('{n} au mieux', {'n': '${tableau.cs(m.compteur)}'})) : '$f/$o';
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(children: [
        Icon(fait ? Icons.check_circle_rounded : iconeDefiSemaine(m), color: c, size: 24),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(texteDefiSemaine(m),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: fait ? p.texteDiscret : p.texte)
                    .copyWith(decoration: fait ? TextDecoration.lineThrough : null)),
            const SizedBox(height: 5),
            Row(children: [
              Expanded(child: BarreProgres(valeur: f / o, hauteur: 5, couleur: c)),
              const SizedBox(width: 8),
              Text(progres, style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: p.texteDiscret)),
            ]),
          ]),
        ),
        const SizedBox(width: 10),
        Poussiere('+$poussiereDefiSemaine', taille: 12.5),
      ]),
    );
  }
}

class _Bonus extends StatelessWidget {
  final Tableau tableau;
  const _Bonus({required this.tableau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = tableau;
    final ok = t.bonusSemaineDonne;
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 9, 12, 9),
      decoration: BoxDecoration(color: (ok ? vertSucces : bleuNova).withValues(alpha: estSombre(context) ? 0.2 : 0.1), borderRadius: BorderRadius.circular(14)),
      child: Row(children: [
        const IconePochette(taille: 26),
        const SizedBox(width: 10),
        Expanded(
          child: Text(ok ? tr('Les 3 réussis : pochette gagnée !') : tr('Les 3 réussis : une pochette en plus'),
              style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
        ),
        if (ok) const Icon(Icons.check_rounded, color: vertSucces, size: 20),
      ]),
    );
  }
}

// ------------------------------------------------------------------ l'écran

class EcranDefis extends StatefulWidget {
  final bool grands;
  const EcranDefis({super.key, this.grands = false});

  @override
  State<EcranDefis> createState() => _EcranDefisState();
}

class _EcranDefisState extends State<EcranDefis> {
  late bool _grands = widget.grands;

  @override
  void initState() {
    super.initState();
    habitude.charger().then((_) => habitude.verifierSemaine());
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: habitude,
          builder: (context, _) {
            final t = habitude.tableau;
            return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 32), children: [
              EnTeteEcran(titre: tr('Défis')),
              const SizedBox(height: 12),
              SegmentedButton<bool>(
                segments: [
                  ButtonSegment(value: false, label: Text(tr('Cette semaine'))),
                  ButtonSegment(value: true, label: Text(tr('Grands défis'))),
                ],
                selected: {_grands},
                showSelectedIcon: false,
                onSelectionChanged: (s) => setState(() => _grands = s.first),
              ),
              const SizedBox(height: 14),
              if (!_grands) ...[
                CarteDefisSemaine(tableau: t),
                const SizedBox(height: 12),
                Text(tr('Chaque lundi : une pochette pour tout le monde et 3 nouveaux défis, choisis selon ce que tu fais.'),
                    textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.35)),
              ] else ...[
                Text(tr('Chaque palier atteint donne une pochette. Les derniers donnent des pochettes rares ou Laboratoire.'),
                    style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
                const SizedBox(height: 10),
                Container(
                  padding: const EdgeInsets.fromLTRB(14, 4, 14, 4),
                  decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
                  child: Column(children: [
                    for (var i = 0; i < grandsDefis.length; i++) LigneGrandDefi(tableau: t, defi: _ordre(t)[i], derniere: i == grandsDefis.length - 1),
                  ]),
                ),
              ],
            ]);
          },
        ),
      ),
    );
  }

  /// Les défis pas finis d'abord (le plus proche de son palier en tête), les finis à la fin.
  List<GrandDefi> _ordre(Tableau t) {
    double v(GrandDefi d) {
      final (p, val, o) = t.etatDefi(d);
      if (o == null) return -1;
      final avant = p == 0 ? 0 : d.paliers[p - 1];
      return (val - avant) / (o - avant);
    }

    return [...grandsDefis]..sort((a, b) => v(b).compareTo(v(a)));
  }
}

class CarteDefisSemaine extends StatelessWidget {
  final Tableau tableau;
  const CarteDefisSemaine({super.key, required this.tableau});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = tableau;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          Expanded(child: Text(tr('Les 3 défis de la semaine'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte))),
          Text(tr('jusqu’à dimanche'), style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 12),
        for (final id in t.defisDeLaSemaine) LigneDefiSemaine(tableau: t, id: id),
        _Bonus(tableau: t),
        const SizedBox(height: 12),
        Row(children: [
          const IconePochette(taille: 34),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr('Pochette de la semaine'), style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
              Text(t.pochetteSemaineEnAttente ? tr('Elle t’attend : ouvre-la avant lundi.') : tr('Ouverte. La prochaine arrive lundi.'),
                  style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
            ]),
          ),
          if (!t.pochetteSemaineEnAttente) const Icon(Icons.check_rounded, color: vertSucces),
        ]),
      ]),
    );
  }
}

class LigneGrandDefi extends StatelessWidget {
  final Tableau tableau;
  final GrandDefi defi;
  final bool derniere;
  const LigneGrandDefi({super.key, required this.tableau, required this.defi, this.derniere = false});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final d = defi;
    final (fait, v, o) = tableau.etatDefi(d);
    final c = couleurDefi(d.id);
    final fini = o == null;
    final recompense = fini ? null : d.recompenses[fait];
    final rc = switch (recompense) {
      TypePochette.rare => violetPoussiere,
      TypePochette.labo => const Color(0xFFC98A00),
      _ => bleuNova,
    };
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 11),
      decoration: BoxDecoration(border: derniere ? null : Border(bottom: BorderSide(color: p.bordure))),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Container(
          width: 36,
          height: 36,
          decoration: BoxDecoration(color: c.withValues(alpha: estSombre(context) ? 0.22 : 0.12), borderRadius: BorderRadius.circular(11)),
          child: Icon(iconeDefi(d.id), color: c, size: 20),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Expanded(
                child: Text.rich(TextSpan(children: [
                  TextSpan(text: tr(d.titre), style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
                  TextSpan(
                      text: '  ${fini ? d.paliers.length : fait + 1}/${d.paliers.length}',
                      style: police(policeTexte, taille: 12.5, graisse: FontWeight.w600, couleur: p.texteDiscret)),
                ])),
              ),
              if (fini)
                const Icon(Icons.check_circle_rounded, color: vertSucces, size: 18)
              else
                Text('${nombre(v)}/${nombre(o)}', style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: p.texte)),
            ]),
            const SizedBox(height: 6),
            Row(children: [
              for (var i = 0; i < d.paliers.length; i++) ...[
                if (i > 0) const SizedBox(width: 2),
                Expanded(
                  child: Container(
                    height: 5,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(3),
                      color: i < fait
                          ? c
                          : i == fait && o != null
                              ? Color.lerp(p.pastille, c, ((v - (fait == 0 ? 0 : d.paliers[fait - 1])) / (o - (fait == 0 ? 0 : d.paliers[fait - 1]))).clamp(0.0, 1.0) * 0.6)
                              : p.pastille,
                    ),
                  ),
                ),
              ],
            ]),
            const SizedBox(height: 5),
            Row(children: [
              Expanded(child: Text(tr(d.quoi), style: police(policeTexte, taille: 12, couleur: p.texteDiscret))),
              if (recompense != null) ...[
                Icon(recompense == TypePochette.labo ? Icons.science_rounded : Icons.redeem_rounded, size: 13, color: rc),
                const SizedBox(width: 3),
                Text(nomRecompense(recompense), style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: rc)),
              ] else
                Text(tr('Terminé'), style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: vertSucces)),
            ]),
          ]),
        ),
      ]),
    );
  }
}
