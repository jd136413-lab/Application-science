// Onglet « Jouer » (maquette 9 « Un seul bouton », choisie par Maxime le 21/12/2026) :
//  • la collection en premier : une grande carte avec les cartes de la personne en fond, puis la ligne du musée ;
//  • « Ta partie du jour » : les deux jeux (Le Juste Chiffre, Ce jour-là), une question chacun par jour ;
//  • un seul gros bouton, qui lance le prochain jeu à faire (puis les pochettes à ouvrir) ;
//  • le bandeau de pub, fixe, tout en bas.
// Depuis le 23/12 (Maxime) : tout tient sur une page, sans glisser ; la carte de la collection prend la hauteur qui reste. Le
// jeu de vocabulaire « Mots en vrac » a été supprimé ; la liste « Mes mots » s'ouvre en haut à droite.
// Les deux jeux finis donnent une pochette de cartes en plus.
// Le point rose sur l'icône de l'onglet (coquille.dart) dit qu'un jeu du jour reste à jouer.

import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../pubs.dart';
import '../../reglages.dart';
import '../../vocabulaire.dart' show ouvrirTousLesMots;
import '../../widgets.dart';
import '../cartes/ecran_musee.dart' show LigneMusee;
import '../cartes/ecrans_cartes.dart';
import '../cartes/etat_cartes.dart';
import '../habitude.dart';
import 'ecran_jeux.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';

/// Un jeu du jour tel qu'on le montre dans la liste.
class _Jeu {
  final String nom, sousTitre;
  final IconData icone;
  final Color couleur;

  /// Résultat du jour (null : pas encore joué) et sa couleur.
  final String? resultat;
  final Color couleurResultat;

  /// Peut-on y jouer aujourd'hui ? (faux : questions illisibles)
  final bool possible;
  final VoidCallback ouvrir;
  const _Jeu({
    required this.nom,
    required this.sousTitre,
    required this.icone,
    required this.couleur,
    required this.resultat,
    this.couleurResultat = vertJuste,
    this.possible = true,
    required this.ouvrir,
  });

  bool get fait => resultat != null;
}

class EcranJouer extends StatefulWidget {
  const EcranJouer({super.key});

  @override
  State<EcranJouer> createState() => _EcranJouerState();
}

class _EcranJouerState extends State<EcranJouer> {
  late final Listenable _ecoute = Listenable.merge([jeux, etat, cartes]);

  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
    habitude.charger();
    cartes.charger();
    _ecoute.addListener(_bonus);
  }

  @override
  void dispose() {
    _ecoute.removeListener(_bonus);
    super.dispose();
  }

  /// Tous les jeux du jour finis : une pochette de cartes en plus (une fois par jour).
  void _bonus() {
    if (jeux.charge && cartes.charge && !jeux.resteAJouer) cartes.bonusJeuDuJour();
  }

  List<_Jeu> _jeuxDuJour(BuildContext context) {
    final partie = jeux.partieDuJour;
    final reponse = jeux.reponseDuJour;
    return [
      _Jeu(
        nom: tr('Le Juste Chiffre'),
        sousTitre: tr('Estime un nombre de la science'),
        icone: Icons.straighten_rounded,
        couleur: bleuJeu,
        resultat: partie == null ? null : tr('{n} points', n: partie.points),
        couleurResultat: partie == null ? vertJuste : couleurPoints(partie.points),
        possible: jeux.chiffreDuJour != null,
        ouvrir: () => ouvrirJeux(context, 0),
      ),
      _Jeu(
        nom: tr('Ce jour-là'),
        sousTitre: tr('Une question d’histoire des sciences'),
        icone: Icons.history_edu_rounded,
        couleur: ocreJeu(context),
        resultat: reponse == null ? null : (reponse.juste ? tr('Bonne réponse !') : tr('Raté cette fois')),
        couleurResultat: reponse == null || reponse.juste ? vertJuste : rougeDoux,
        possible: jeux.quizDuJour != null,
        ouvrir: () => ouvrirJeux(context, 1),
      ),
    ];
  }

  @override
  Widget build(BuildContext context) => Column(children: [
        Expanded(
          child: LayoutBuilder(builder: (context, c) {
            final serre = c.maxHeight < 620;
            final page = MediaQuery.withClampedTextScaling(
              maxScaleFactor: serre ? 1 : 1.25,
              child: ListenableBuilder(listenable: _ecoute, builder: (context, _) => _page(context, serre)),
            );
            // téléphone couché : trop peu de hauteur, on laisse glisser plutôt que d'écraser
            return c.maxHeight >= 430 ? page : SingleChildScrollView(child: SizedBox(height: 460, child: page));
          }),
        ),
        const BandeauPub(jeux: true, place: true),
      ]);

  Widget _page(BuildContext context, bool serre) {
    final p = palette(context);
    final liste = _jeuxDuJour(context);
    final jouables = liste.where((j) => j.possible || j.fait).length;
    final faits = liste.where((j) => j.fait).length;
    final nbMots = etat.vocabulaire.length;
    return Padding(
      padding: EdgeInsets.fromLTRB(16, serre ? 4 : 14, 16, serre ? 8 : 12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        SizedBox(
          height: serre ? 38 : 48,
          child: Row(children: [
            const SizedBox(width: 4),
            Expanded(
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: AlignmentDirectional.centerStart,
                child: Text(tr('Jouer'), style: police(policeTitres, taille: serre ? 26 : 32, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
              ),
            ),
            if (nbMots > 0)
              TextButton.icon(
                style: TextButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 10)),
                onPressed: () => ouvrirTousLesMots(context),
                icon: Icon(Icons.menu_book_rounded, size: 17, color: p.texteDiscret),
                label: Text(trv('Mes mots ({n})', {'n': '$nbMots'}),
                    style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texteDiscret)),
              ),
          ]),
        ),
        SizedBox(height: serre ? 4 : 8),
        const Expanded(child: CarteCollectionJouer()),
        LigneMusee(serre: serre),
        Padding(
          padding: EdgeInsets.fromLTRB(4, serre ? 8 : 14, 4, serre ? 5 : 8),
          child: Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
            Expanded(
                child: Text(tr('Ta partie du jour'),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTitres, taille: serre ? 16 : 19, graisse: FontWeight.w800, couleur: p.texte))),
            if (jeux.charge)
              Text(
                  faits >= jouables
                      ? trv('Nouveaux dans {temps}', {'temps': avantDemain(jeux.maintenant())})
                      : trv('{a} sur {b}', {'a': '$faits', 'b': '$jouables'}),
                  style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
          ]),
        ),
        Container(
          decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(serre ? 18 : 24)),
          clipBehavior: Clip.antiAlias,
          child: Column(children: [
            for (final (i, j) in liste.indexed) ...[
              if (i > 0) Divider(height: 1, indent: 18, endIndent: 18, color: p.bordure.withValues(alpha: .6)),
              _LigneJeu(j, serre: serre),
            ],
          ]),
        ),
        SizedBox(height: serre ? 6 : 10),
        _LigneBonus(gagne: jeux.charge && faits >= jouables),
        if (jeux.charge) _BoutonSuite(liste: liste, faits: faits, serre: serre),
      ]),
    );
  }
}

/// Une ligne de la partie du jour : icône, nom, résultat ou sous-titre, rond à cocher.
class _LigneJeu extends StatelessWidget {
  final _Jeu jeu;
  final bool serre;
  const _LigneJeu(this.jeu, {required this.serre});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final j = jeu;
    final pale = j.fait || !j.possible;
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: j.ouvrir,
        child: Padding(
          padding: EdgeInsets.symmetric(horizontal: serre ? 12 : 16, vertical: serre ? 6 : 11),
          child: Row(children: [
            Container(
              width: serre ? 36 : 46,
              height: serre ? 36 : 46,
              alignment: Alignment.center,
              decoration: BoxDecoration(color: pale ? j.couleur.withValues(alpha: .14) : j.couleur, shape: BoxShape.circle),
              child: Icon(j.icone, size: serre ? 19 : 23, color: pale ? j.couleur : Colors.white),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                surUneLigne(Text(j.nom,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTitres, taille: serre ? 15.5 : 17.5, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.2))),
                const SizedBox(height: 2),
                surUneLigne(Text(j.resultat ?? j.sousTitre,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte,
                        taille: serre ? 12 : 13,
                        graisse: j.fait ? FontWeight.w800 : FontWeight.w500,
                        couleur: j.fait ? j.couleurResultat : p.texteDiscret,
                        hauteur: 1.3))),
              ]),
            ),
            const SizedBox(width: 10),
            if (j.fait)
              const Icon(Icons.check_circle_rounded, size: 28, color: vertJuste)
            else if (!j.possible)
              Icon(Icons.lock_outline_rounded, size: 22, color: p.texteDiscret)
            else
              Container(
                width: 24,
                height: 24,
                margin: const EdgeInsets.all(2),
                decoration: BoxDecoration(shape: BoxShape.circle, border: Border.all(color: p.texteDiscret.withValues(alpha: .4), width: 2.5)),
              ),
          ]),
        ),
      ),
    );
  }
}

/// « Tous les jeux finis : une pochette en plus », puis « Pochette bonus gagnée ! ».
class _LigneBonus extends StatelessWidget {
  final bool gagne;
  const _LigneBonus({required this.gagne});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8),
      child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
        Icon(gagne ? Icons.check_circle_rounded : Icons.redeem_rounded, size: 18, color: gagne ? vertJuste : roseJeux),
        const SizedBox(width: 6),
        Flexible(
          child: FittedBox(fit: BoxFit.scaleDown, child: Text(gagne ? tr('Pochette bonus gagnée !') : tr('Tous les jeux finis : une pochette en plus !'),
              style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: gagne ? vertJuste : p.texteDiscret))),
        ),
      ]),
    );
  }
}

/// Le gros bouton du bas : le prochain jeu à faire, puis les pochettes à ouvrir ; ensuite, plus de bouton
/// (« Voir ma collection » retiré à la demande de Maxime le 22/12 : la carte du haut l'ouvre déjà).
class _BoutonSuite extends StatelessWidget {
  final List<_Jeu> liste;
  final int faits;
  final bool serre;
  const _BoutonSuite({required this.liste, required this.faits, required this.serre});

  @override
  Widget build(BuildContext context) {
    final suivant = liste.where((j) => !j.fait && j.possible).firstOrNull;
    final n = cartes.col.pochettesAOuvrir;
    if (suivant == null && n == 0) return const SizedBox.shrink();
    final (String texte, IconData icone, Color fond, Color encre, VoidCallback action) = suivant != null
        ? (
            trv(faits == 0 ? 'Commencer : {jeu}' : 'Continuer : {jeu}', {'jeu': suivant.nom}),
            Icons.play_arrow_rounded,
            suivant.couleur,
            suivant.couleur.computeLuminance() > .45 ? Colors.black : Colors.white,
            suivant.ouvrir
          )
        : (
            n == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: n),
            Icons.redeem_rounded,
            roseJeux,
            Colors.white,
            () {
              ouvrirPochettesCartes(context);
            }
          );
    return Padding(
      padding: EdgeInsets.only(top: serre ? 6 : 10),
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(99),
          boxShadow: [BoxShadow(color: fond.withValues(alpha: .32), blurRadius: 18, offset: const Offset(0, 6))],
        ),
        child: Material(
          color: fond,
          borderRadius: BorderRadius.circular(99),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: action,
            child: Container(
              height: serre ? 46 : 58,
              padding: const EdgeInsets.symmetric(horizontal: 20),
              alignment: Alignment.center,
              child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                Icon(icone, size: 24, color: encre),
                const SizedBox(width: 8),
                Flexible(
                  child: FittedBox(
                    fit: BoxFit.scaleDown,
                    child: Text(texte, style: police(policeTexte, taille: 16.5, graisse: FontWeight.w800, couleur: encre, hauteur: 1.2)),
                  ),
                ),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}
