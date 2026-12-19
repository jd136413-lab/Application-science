// Écran « Mon parcours » (maquette 122, 19/12/2026) : ouvert depuis la pastille de série de l'accueil.
// Série et record, jokers, calendrier du mois, paliers, entrée vers le tableau périodique, jeux joués.
// Rien n'est envoyé : tout vient du journal du téléphone.

import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../etat.dart';
import '../langues.dart';
import '../navigation.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'ecran_tableau.dart';
import 'elements.dart';
import 'habitude.dart';
import 'journal.dart';
import 'nova.dart';
import 'serie.dart';
import 'tableau_periodique.dart';

void ouvrirParcours(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranParcours()));

void ouvrirTableau(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranTableau()));

/// Humeur de Nova selon la série : endormie tant qu'aujourd'hui ne compte pas, fière les jours de palier.
HumeurNova humeurPour(EtatSerie s) {
  if (!s.aujourdhuiActif) return HumeurNova.endormie;
  if (s.palierDuJour != null || s.serie >= 7) return HumeurNova.fiere;
  return HumeurNova.contente;
}

class EcranParcours extends StatefulWidget {
  const EcranParcours({super.key});

  @override
  State<EcranParcours> createState() => _EcranParcoursState();
}

class _EcranParcoursState extends State<EcranParcours> {
  late DateTime _mois = DateTime(journal.maintenant().year, journal.maintenant().month);

  @override
  void initState() {
    super.initState();
    habitude.charger();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: Listenable.merge([habitude, journal]),
          builder: (context, _) {
            final s = habitude.serie;
            return ListView(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
              children: [
                EnTeteEcran(titre: tr('Mon parcours')),
                const SizedBox(height: 8),
                _carteSerie(context, s),
                const SizedBox(height: 14),
                _carteCalendrier(context, s),
                const SizedBox(height: 14),
                _cartePaliers(context, s),
                const SizedBox(height: 14),
                _carteTableau(context),
                const SizedBox(height: 14),
                _carteChiffres(context, s),
                const SizedBox(height: 18),
                Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                  Icon(Icons.lock_outline_rounded, size: 14, color: p.texteDiscret),
                  const SizedBox(width: 6),
                  Flexible(
                    child: Text(tr('Tout reste sur ton téléphone. Rien n’est envoyé.'),
                        textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                  ),
                ]),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _carte(BuildContext context, {required Widget child, EdgeInsets? padding}) => Container(
        padding: padding ?? const EdgeInsets.all(16),
        decoration: BoxDecoration(color: palette(context).carte, borderRadius: BorderRadius.circular(22)),
        child: child,
      );

  Widget _carteSerie(BuildContext context, EtatSerie s) {
    final p = palette(context);
    final sombre = estSombre(context);
    final encreOrange = sombre ? const Color(0xFFFFB27A) : const Color(0xFFB85000);
    final message = s.aujourdhuiActif
        ? tr('Aujourd’hui compte déjà. À demain !')
        : s.serie > 0
            ? tr('Une fiche lue ou un jeu joué suffit pour compter aujourd’hui.')
            : tr('Une fiche lue ou un jeu joué suffit pour commencer une série.');
    final prochain = s.prochainPalier;
    final precedent = paliersSerie.lastWhere((x) => x <= s.serie, orElse: () => 0);
    return _carte(
      context,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
          Nova(taille: 76, humeur: humeurPour(s)),
          const SizedBox(width: 16),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
                Text('${s.serie}',
                    style: police(policeTitres, taille: 46, graisse: FontWeight.w800, couleur: s.serie > 0 ? encreOrange : p.texte, hauteur: 1)),
                const SizedBox(width: 8),
                Flexible(
                  child: Text(s.serie == 1 ? tr('jour d’affilée') : tr('jours d’affilée'),
                      style: police(policeTexte, taille: 15, graisse: FontWeight.w700, couleur: p.texte)),
                ),
              ]),
              const SizedBox(height: 4),
              Text(tr('Record : {n} jours', n: s.record),
                  style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret)),
            ]),
          ),
        ]),
        const SizedBox(height: 12),
        Text(message, style: police(policeTexte, taille: 14, couleur: p.texte, hauteur: 1.4)),
        if (prochain != null) ...[
          const SizedBox(height: 12),
          Row(children: [
            Text(tr('Prochain palier : {n} jours', n: prochain),
                style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
            const Spacer(),
            Text('${s.serie}/$prochain', style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
          ]),
          const SizedBox(height: 6),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: ((s.serie - precedent) / (prochain - precedent)).clamp(0.0, 1.0),
              minHeight: 6,
              color: orangeSerie,
              backgroundColor: p.pastille,
            ),
          ),
        ],
        const SizedBox(height: 14),
        Container(
          padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
          decoration: BoxDecoration(
            color: bleuJoker.withValues(alpha: sombre ? 0.16 : 0.08),
            borderRadius: BorderRadius.circular(14),
          ),
          child: Row(children: [
            for (var i = 0; i < jokersMax; i++)
              Padding(
                padding: const EdgeInsets.only(right: 2),
                child: Icon(i < s.jokers ? Icons.shield_rounded : Icons.shield_outlined,
                    size: 22, color: i < s.jokers ? bleuJoker : bleuJoker.withValues(alpha: 0.4)),
              ),
            const SizedBox(width: 8),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(trv('Jokers : {n} sur {max}', {'n': '${s.jokers}', 'max': '$jokersMax'}),
                    style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
                Text(tr('Un joker par semaine complète. Il protège ta série tout seul si tu manques un jour.'),
                    style: police(policeTexte, taille: 12, couleur: p.texteDiscret, hauteur: 1.35)),
              ]),
            ),
          ]),
        ),
      ]),
    );
  }

  Widget _carteCalendrier(BuildContext context, EtatSerie s) {
    final p = palette(context);
    final sombre = estSombre(context);
    final auj = journal.maintenant();
    final cleAuj = cleJour(auj);
    final premierMois = s.joursActifs.isEmpty
        ? DateTime(auj.year, auj.month)
        : (() {
            final k = (s.joursActifs.toList()..sort()).first.split('-');
            return DateTime(int.parse(k[0]), int.parse(k[1]));
          })();
    final peutReculer = _mois.isAfter(premierMois);
    final peutAvancer = _mois.isBefore(DateTime(auj.year, auj.month));
    final titre = DateFormat('LLLL y', etat.langue).format(_mois);
    final joursDuMois = DateTime(_mois.year, _mois.month + 1, 0).day;
    final decalage = (DateTime(_mois.year, _mois.month, 1).weekday - 1) % 7; // lundi en premier
    // Initiales des jours de la semaine dans la langue de l'appli (lundi 7/12/2026 → dimanche).
    final initiales = [for (var i = 0; i < 7; i++) DateFormat.E(etat.langue).format(DateTime(2026, 12, 7 + i))];
    final actifsMois = s.joursActifs.where((k) => k.startsWith('${_mois.year}-${_mois.month.toString().padLeft(2, '0')}')).length;
    final encreOrange = sombre ? const Color(0xFFFFB27A) : const Color(0xFFB85000);

    Widget fleche(IconData i, bool actif, int delta) => IconButton(
          visualDensity: VisualDensity.compact,
          onPressed: actif ? () => setState(() => _mois = DateTime(_mois.year, _mois.month + delta)) : null,
          icon: Icon(i, color: actif ? p.texte : p.bordure),
        );

    return _carte(
      context,
      padding: const EdgeInsets.fromLTRB(14, 8, 14, 14),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          Expanded(
            child: Text(titre[0].toUpperCase() + titre.substring(1),
                style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          fleche(Icons.chevron_left_rounded, peutReculer, -1),
          fleche(Icons.chevron_right_rounded, peutAvancer, 1),
        ]),
        Text(tr('{n} jours actifs ce mois-ci', n: actifsMois),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
        const SizedBox(height: 10),
        Row(children: [
          for (final j in initiales)
            Expanded(
              child: Text(j.isEmpty ? '' : j.substring(0, 1).toUpperCase(),
                  textAlign: TextAlign.center,
                  style: police(policeTexte, taille: 11.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
            ),
        ]),
        const SizedBox(height: 6),
        LayoutBuilder(builder: (context, c) {
          final taille = (c.maxWidth / 7).clamp(30.0, 52.0);
          final cases = <Widget>[];
          for (var i = 0; i < decalage; i++) {
            cases.add(SizedBox(width: c.maxWidth / 7, height: taille));
          }
          for (var j = 1; j <= joursDuMois; j++) {
            final d = DateTime(_mois.year, _mois.month, j);
            final k = cleJour(d);
            final actif = s.joursActifs.contains(k);
            final joker = s.joursJoker.contains(k);
            final futur = k.compareTo(cleAuj) > 0;
            final estAuj = k == cleAuj;
            final rond = taille * 0.78;
            Widget contenu;
            if (actif) {
              contenu = Container(
                width: rond,
                height: rond,
                decoration: BoxDecoration(color: orangeSerie.withValues(alpha: sombre ? 0.25 : 0.16), shape: BoxShape.circle),
                child: Icon(Icons.local_fire_department_rounded, size: rond * 0.55, color: orangeSerie),
              );
            } else if (joker) {
              contenu = Container(
                width: rond,
                height: rond,
                decoration: BoxDecoration(color: bleuJoker.withValues(alpha: sombre ? 0.25 : 0.14), shape: BoxShape.circle),
                child: Icon(Icons.shield_rounded, size: rond * 0.5, color: bleuJoker),
              );
            } else {
              contenu = Container(
                width: rond,
                height: rond,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: futur ? Colors.transparent : p.pastille.withValues(alpha: 0.7),
                  shape: BoxShape.circle,
                  border: estAuj ? Border.all(color: orangeSerie, width: 1.6) : null,
                ),
                child: Text('$j',
                    style: police(policeTexte,
                        taille: 12.5,
                        graisse: estAuj ? FontWeight.w800 : FontWeight.w600,
                        couleur: estAuj ? encreOrange : (futur ? p.texteDiscret.withValues(alpha: 0.6) : p.texteDiscret))),
              );
            }
            cases.add(Semantics(
              label: '$j : ${actif ? tr('jour actif') : joker ? tr('joker utilisé') : ''}',
              child: SizedBox(width: c.maxWidth / 7, height: taille, child: Center(child: contenu)),
            ));
          }
          return Wrap(children: cases);
        }),
        const SizedBox(height: 8),
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          const Icon(Icons.local_fire_department_rounded, size: 14, color: orangeSerie),
          const SizedBox(width: 4),
          Text(tr('jour actif'), style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
          const SizedBox(width: 16),
          const Icon(Icons.shield_rounded, size: 14, color: bleuJoker),
          const SizedBox(width: 4),
          Text(tr('joker utilisé'), style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
        ]),
      ]),
    );
  }

  Widget _cartePaliers(BuildContext context, EtatSerie s) {
    final p = palette(context);
    return _carte(
      context,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(tr('Paliers'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
        const SizedBox(height: 2),
        Text(tr('Atteints au moins une fois (meilleure série).'),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
        const SizedBox(height: 12),
        Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
          for (final x in paliersSerie)
            Expanded(
              child: Column(children: [
                AnimatedContainer(
                  duration: const Duration(milliseconds: 300),
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: s.record >= x ? orangeSerie : Colors.transparent,
                    border: s.record >= x ? null : Border.all(color: p.bordure, width: 1.6),
                  ),
                  child: Icon(s.record >= x ? Icons.local_fire_department_rounded : Icons.lock_outline_rounded,
                      size: 20, color: s.record >= x ? Colors.white : p.texteDiscret.withValues(alpha: 0.6)),
                ),
                const SizedBox(height: 6),
                Text(tr('{n} j', n: x),
                    style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: s.record >= x ? p.texte : p.texteDiscret)),
              ]),
            ),
        ]),
      ]),
    );
  }

  Widget _carteTableau(BuildContext context) {
    final p = palette(context);
    final t = habitude.tableau;
    final pourcent = t.avancement * 100;
    final proche = t.prochainProche(cleJour(journal.maintenant()));
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(22),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => ouvrirTableau(context),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Expanded(
                child: Text(tr('Tableau périodique des découvertes'),
                    style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
              ),
              if (t.fusionsPossibles().isNotEmpty && t.joursAvantFusion(cleJour(journal.maintenant())) == 0)
                Container(
                  margin: const EdgeInsets.only(left: 6),
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                  decoration: BoxDecoration(color: bleuNova, borderRadius: BorderRadius.circular(10)),
                  child: Text(tr('Fusion prête'),
                      style: police(policeTexte, taille: 11, graisse: FontWeight.w800, couleur: Colors.white)),
                ),
              Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            ]),
            const SizedBox(height: 12),
            ApercuTableau(tableau: t),
            const SizedBox(height: 12),
            Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
              Text('${pourcent.toStringAsFixed(pourcent < 10 ? 1 : 0)} %',
                  style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                    trv('{d} éléments découverts sur 118 · {m} maîtrisés',
                        {'d': '${t.nombreDecouverts}', 'm': '${t.nombreMaitrises}'}),
                    style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
              ),
            ]),
            if (proche != null) ...[
              const SizedBox(height: 6),
              Text(texteProchain(proche), style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: p.texte)),
            ],
          ]),
        ),
      ),
    );
  }

  Widget _carteChiffres(BuildContext context, EtatSerie s) {
    final p = palette(context);
    Widget chiffre(IconData i, Color c, int n, String libelle) => Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(color: p.fond, borderRadius: BorderRadius.circular(16)),
          child: Row(children: [
            Icon(i, color: c, size: 22),
            const SizedBox(width: 10),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('$n', style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.1)),
                Text(libelle,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 12, couleur: p.texteDiscret, hauteur: 1.25)),
              ]),
            ),
          ]),
        );
    final cases = [
      chiffre(Icons.menu_book_rounded, const Color(0xFF12A37F), journal.total('lecture'), tr('fiches lues')),
      chiffre(Icons.check_circle_rounded, const Color(0xFF12A37F), journal.total('trois_fini'), tr('« 3 du jour » terminées')),
      chiffre(Icons.straighten_rounded, bleuNova, journal.total('jeu_chiffre'), tr('Juste Chiffre joués')),
      chiffre(Icons.quiz_rounded, roseNova, journal.total('quiz_jour'), tr('quiz « Ce jour-là »')),
    ];
    return _carte(
      context,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Text(tr('En chiffres'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
        const SizedBox(height: 2),
        Text(tr('{n} jours actifs au total', n: s.joursActifs.length),
            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
        const SizedBox(height: 12),
        Row(children: [Expanded(child: cases[0]), const SizedBox(width: 8), Expanded(child: cases[1])]),
        const SizedBox(height: 8),
        Row(children: [Expanded(child: cases[2]), const SizedBox(width: 8), Expanded(child: cases[3])]),
      ]),
    );
  }
}

/// Texte « le plus proche » : « Prochain : Bore, encore 1 lecture ».
String texteProchain((ElementChimique, Voie, int) proche) {
  final (e, voie, reste) = proche;
  final nom = e.nom;
  return switch (voie) {
    Voie.lecture => reste <= 1
        ? trv('Prochain : {nom}, à la prochaine fiche lue', {'nom': nom})
        : trv('Prochain : {nom}, encore {n} fiches', {'nom': nom, 'n': '$reste'}),
    Voie.noble => trv('Prochain : {nom}, encore {n} jours actifs', {'nom': nom, 'n': '$reste'}),
    Voie.rare => trv('Prochain : {nom}, encore {n} éclats', {'nom': nom, 'n': '$reste'}),
    Voie.fusion => reste <= 0
        ? trv('Fusion prête : {nom}', {'nom': nom})
        : trv('Prochaine fusion ({nom}) dans {n} jours', {'nom': nom, 'n': '$reste'}),
  };
}

/// En-tête commun des écrans de fidélité : bouton retour rond + titre.
class EnTeteEcran extends StatelessWidget {
  final String titre;
  final Widget? action;
  const EnTeteEcran({super.key, required this.titre, this.action});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Row(children: [
      Material(
        color: p.carte,
        shape: const CircleBorder(),
        child: IconButton(
          icon: Icon(Icons.arrow_back_rounded, color: p.texte),
          tooltip: tr('Retour'),
          onPressed: () => Navigator.of(context).maybePop(),
        ),
      ),
      const SizedBox(width: 12),
      Expanded(child: Text(titre, style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: p.texte))),
      if (action != null) action!,
    ]);
  }
}

/// Bandeau de célébration touché : ouvre « Mon parcours » ('parcours') ou le tableau ('tableau').
void ouvrirDepuisBandeau(String quoi) {
  final nav = navigateur.currentState;
  if (nav == null) return;
  nav.push(MaterialPageRoute(builder: (_) => quoi == 'tableau' ? const EcranTableau() : const EcranParcours()));
}
