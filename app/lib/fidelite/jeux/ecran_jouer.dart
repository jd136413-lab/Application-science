// Onglet « Jouer » (maquette 9 « Un seul bouton », choisie par Maxime le 21/12/2026) :
//  • la collection en premier : une grande carte avec les cartes de la personne en fond ;
//  • « Ta partie du jour » : les trois jeux (Le Juste Chiffre, Ce jour-là, Mots en vrac), une partie chacun par jour ;
//  • un seul gros bouton, toujours en bas, qui lance le prochain jeu à faire (puis les pochettes à ouvrir).
// Les trois jeux finis donnent une pochette de cartes en plus (deux jeux si la personne a encore trop peu de mots
// appris pour « Mots en vrac »).
// Le point rose sur l'icône de l'onglet (coquille.dart) dit qu'un jeu du jour reste à jouer.

import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../pubs.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../cartes/ecrans_cartes.dart';
import '../cartes/etat_cartes.dart';
import '../habitude.dart';
import 'ecran_jeux.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'mots_en_vrac.dart';
import 'mots_logique.dart';

/// Un jeu du jour tel qu'on le montre dans la liste.
class _Jeu {
  final String nom, sousTitre;
  final IconData icone;
  final Color couleur;

  /// Résultat du jour (null : pas encore joué) et sa couleur.
  final String? resultat;
  final Color couleurResultat;

  /// Peut-on y jouer aujourd'hui ? (faux : trop peu de mots appris)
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
  late final Listenable _ecoute = Listenable.merge([jeux, motsEnVrac, etat, cartes]);

  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
    motsEnVrac.assurerCharge();
    habitude.charger();
    cartes.charger();
    _ecoute.addListener(_bonus);
  }

  @override
  void dispose() {
    _ecoute.removeListener(_bonus);
    super.dispose();
  }

  bool get _charge => jeux.charge && motsEnVrac.charge;

  /// Tous les jeux du jour finis : une pochette de cartes en plus (une fois par jour).
  void _bonus() {
    if (_charge && cartes.charge && !jeux.resteAJouer && !motsEnVrac.resteAJouer) cartes.bonusJeuDuJour();
  }

  List<_Jeu> _jeuxDuJour(BuildContext context) {
    final partie = jeux.partieDuJour;
    final reponse = jeux.reponseDuJour;
    final nbMots = etat.vocabulaire.length;
    final n = questionsPourMots(nbMots);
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
      _Jeu(
        nom: tr('Mots en vrac'),
        sousTitre: nbMots < motsMinimum
            ? tr('Encore quelques mots à découvrir')
            : (n == 1 ? tr('Partie du jour · 1 mot') : tr('Partie du jour · {n} mots', n: n)),
        icone: Icons.extension_rounded,
        couleur: violetMots,
        resultat: motsEnVrac.joueAujourdhui
            ? trv('{b} sur {t} aujourd’hui', {'b': '${motsEnVrac.dernieresBonnes}', 't': '${motsEnVrac.dernierTotal}'})
            : null,
        couleurResultat: motsEnVrac.dernieresBonnes * 2 >= motsEnVrac.dernierTotal ? vertJuste : rougeDoux,
        possible: nbMots >= motsMinimum,
        ouvrir: () => ouvrirMotsEnVrac(context),
      ),
    ];
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: _ecoute,
      builder: (context, _) {
        final liste = _jeuxDuJour(context);
        final jouables = liste.where((j) => j.possible || j.fait).length;
        final faits = liste.where((j) => j.fait).length;
        return Column(children: [
          Expanded(
            child: ListView(padding: const EdgeInsets.fromLTRB(16, 0, 16, 24), children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(4, 26, 4, 14),
                child: Text(tr('Jouer'), style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte)),
              ),
              const CarteCollectionJouer(),
              Padding(
                padding: const EdgeInsets.fromLTRB(4, 22, 4, 10),
                child: Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
                  Expanded(
                      child: Text(tr('Ta partie du jour'),
                          style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte))),
                  if (_charge)
                    Text(
                        faits >= jouables
                            ? trv('Nouveaux dans {temps}', {'temps': avantDemain(jeux.maintenant())})
                            : trv('{a} sur {b}', {'a': '$faits', 'b': '$jouables'}),
                        style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                ]),
              ),
              Container(
                decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(28)),
                clipBehavior: Clip.antiAlias,
                child: Column(children: [
                  for (final (i, j) in liste.indexed) ...[
                    if (i > 0) Divider(height: 1, indent: 18, endIndent: 18, color: p.bordure.withValues(alpha: .6)),
                    _LigneJeu(j),
                  ],
                ]),
              ),
              const SizedBox(height: 14),
              _LigneBonus(gagne: _charge && faits >= jouables),
              if (etat.vocabulaire.isNotEmpty)
                Center(
                  child: TextButton.icon(
                    onPressed: () => ouvrirTousLesMots(context),
                    icon: Icon(Icons.list_rounded, size: 18, color: p.texte),
                    label: Text(trv('Mes mots ({n})', {'n': '${etat.vocabulaire.length}'}),
                        style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
                  ),
                ),
              const BlocPubJeux(marge: EdgeInsets.only(top: 16, bottom: 16)), // même bloc que sur l'accueil, à distance du gros bouton
            ]),
          ),
          if (_charge) _BoutonSuite(liste: liste, faits: faits),
        ]);
      },
    );
  }
}

/// Une ligne de la partie du jour : icône, nom, résultat ou sous-titre, rond à cocher.
class _LigneJeu extends StatelessWidget {
  final _Jeu jeu;
  const _LigneJeu(this.jeu);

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
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 15),
          child: Row(children: [
            Container(
              width: 50,
              height: 50,
              alignment: Alignment.center,
              decoration: BoxDecoration(color: pale ? j.couleur.withValues(alpha: .14) : j.couleur, shape: BoxShape.circle),
              child: Icon(j.icone, size: 25, color: pale ? j.couleur : Colors.white),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(j.nom, style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.2)),
                const SizedBox(height: 2),
                Text(j.resultat ?? j.sousTitre,
                    style: police(policeTexte,
                        taille: 13,
                        graisse: j.fait ? FontWeight.w800 : FontWeight.w500,
                        couleur: j.fait ? j.couleurResultat : p.texteDiscret,
                        hauteur: 1.3)),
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
          child: Text(gagne ? tr('Pochette bonus gagnée !') : tr('Tous les jeux finis : une pochette en plus !'),
              style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: gagne ? vertJuste : p.texteDiscret)),
        ),
      ]),
    );
  }
}

/// Le gros bouton du bas : le prochain jeu à faire, puis les pochettes à ouvrir, puis la collection.
class _BoutonSuite extends StatelessWidget {
  final List<_Jeu> liste;
  final int faits;
  const _BoutonSuite({required this.liste, required this.faits});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final suivant = liste.where((j) => !j.fait && j.possible).firstOrNull;
    final n = cartes.col.pochettesEnAttente;
    final (String texte, IconData icone, Color fond, Color encre, VoidCallback action) = suivant != null
        ? (
            trv(faits == 0 ? 'Commencer : {jeu}' : 'Continuer : {jeu}', {'jeu': suivant.nom}),
            Icons.play_arrow_rounded,
            suivant.couleur,
            suivant.couleur.computeLuminance() > .45 ? Colors.black : Colors.white,
            suivant.ouvrir
          )
        : n > 0
            ? (
                n == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: n),
                Icons.redeem_rounded,
                roseJeux,
                Colors.white,
                () {
                  ouvrirPochettesCartes(context);
                }
              )
            : (
                tr('Voir ma collection'),
                Icons.style_rounded,
                p.encre,
                p.surEncre,
                () {
                  ouvrirCollection(context);
                }
              );
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 14),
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
              constraints: const BoxConstraints(minHeight: 60),
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
              alignment: Alignment.center,
              child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                Icon(icone, size: 24, color: encre),
                const SizedBox(width: 8),
                Flexible(
                  child: Text(texte,
                      maxLines: 2,
                      textAlign: TextAlign.center,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 16.5, graisse: FontWeight.w800, couleur: encre, hauteur: 1.2)),
                ),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}
