// Onglet « Jouer » (20/12/2026, à la place de l'onglet Vocabulaire, choix de Maxime) :
//  • les deux jeux du jour (Le Juste Chiffre, Ce jour-là), une question chacun par jour ;
//  • le jeu de vocabulaire « Mots en vrac » avec les mots appris dans les fiches (rejouable) ;
//  • l'entrée vers le tableau périodique, que les trois jeux font avancer.
// Le point rose sur l'icône de l'onglet (coquille.dart) dit qu'un jeu du jour reste à jouer.

import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_defis.dart';
import '../ecran_tableau.dart';
import '../habitude.dart';
import '../pochettes_ui.dart';
import 'ecran_jeux.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'mots_en_vrac.dart';
import 'mots_logique.dart';

class EcranJouer extends StatefulWidget {
  const EcranJouer({super.key});

  @override
  State<EcranJouer> createState() => _EcranJouerState();
}

class _EcranJouerState extends State<EcranJouer> {
  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
    motsEnVrac.assurerCharge();
    habitude.charger();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: Listenable.merge([jeux, motsEnVrac, habitude, etat]),
      builder: (context, _) => ListView(
        padding: const EdgeInsets.fromLTRB(16, 0, 16, 28),
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(4, 28, 4, 4),
            child: Text(tr('Jouer'), style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(4, 0, 4, 18),
            child: Text(tr('Chaque partie fait avancer ton tableau périodique.'),
                style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.35)),
          ),
          _titre(context, tr('Les jeux du jour'),
              droite: !jeux.charge || jeux.resteAJouer ? null : trv('Nouveaux dans {temps}', {'temps': avantDemain(jeux.maintenant())})),
          const SizedBox(height: 10),
          IntrinsicHeight(
            child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Expanded(child: _TuileChiffre()),
              const SizedBox(width: 10),
              Expanded(child: _TuileQuiz()),
            ]),
          ),
          const SizedBox(height: 24),
          _titre(context, tr('Vocabulaire')),
          const SizedBox(height: 10),
          _CarteMots(), // pas « const » : doit se redessiner quand la partie du jour est jouée
          const SizedBox(height: 24),
          _titre(context, tr('Ta collection')),
          const SizedBox(height: 10),
          _CarteTableau(),
        ],
      ),
    );
  }

  Widget _titre(BuildContext context, String texte, {String? droite}) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 4),
      child: Row(crossAxisAlignment: CrossAxisAlignment.baseline, textBaseline: TextBaseline.alphabetic, children: [
        Expanded(child: Text(texte, style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte))),
        if (droite != null) Text(droite, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
      ]),
    );
  }
}

/// Tuile d'un jeu du jour : icône dans un rond de couleur, nom, état (« À jouer » / résultat).
class _TuileJeu extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String titre, sousTitre;
  final String? resultat; // null = pas encore joué aujourd'hui
  final Color? couleurResultat;
  final String? stats;
  final VoidCallback onTap;
  const _TuileJeu({
    required this.icone,
    required this.couleur,
    required this.titre,
    required this.sousTitre,
    required this.resultat,
    this.couleurResultat,
    this.stats,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final sombre = estSombre(context);
    final aJouer = resultat == null;
    return Material(
      color: Color.alphaBlend(couleur.withValues(alpha: sombre ? 0.16 : 0.08), p.carte),
      borderRadius: BorderRadius.circular(22),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Stack(children: [
          // Grand motif pâle dans le coin : donne du relief sans charger.
          PositionedDirectional(
            end: -22,
            bottom: -22,
            child: Icon(icone, size: 84, color: couleur.withValues(alpha: sombre ? 0.1 : 0.06)),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(14, 14, 14, 14),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(color: couleur, borderRadius: BorderRadius.circular(13)),
                  child: Icon(icone, color: Colors.white, size: 22),
                ),
                const Spacer(),
                if (aJouer)
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    decoration: BoxDecoration(color: roseJeux, borderRadius: BorderRadius.circular(10)),
                    child: Text(tr('À jouer'),
                        style: police(policeTexte, taille: 11, graisse: FontWeight.w800, couleur: Colors.white)),
                  )
                else
                  Icon(Icons.check_circle_rounded, color: couleurResultat ?? vertJuste, size: 22),
              ]),
              const SizedBox(height: 12),
              Text(titre,
                  maxLines: 2,
                  style: police(policeTitres, taille: 16.5, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
              const SizedBox(height: 4),
              Text(aJouer ? sousTitre : resultat!,
                  maxLines: 3,
                  overflow: TextOverflow.ellipsis,
                  style: police(policeTexte,
                      taille: 13,
                      graisse: aJouer ? FontWeight.w500 : FontWeight.w800,
                      couleur: aJouer ? p.texteDiscret : (couleurResultat ?? p.texte),
                      hauteur: 1.3)),
              const Spacer(),
              if (stats != null) ...[
                const SizedBox(height: 10),
                Text(stats!,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 11.5, graisse: FontWeight.w600, couleur: p.texteDiscret)),
              ],
            ]),
          ),
        ]),
      ),
    );
  }
}

class _TuileChiffre extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final partie = jeux.partieDuJour;
    final s = jeux.statsChiffre;
    return _TuileJeu(
      icone: Icons.straighten_rounded,
      couleur: bleuJeu,
      titre: tr('Le Juste Chiffre'),
      sousTitre: tr('Estime un nombre de la science'),
      resultat: partie == null ? null : tr('{n} points', n: partie.points),
      couleurResultat: partie == null ? null : couleurPoints(partie.points),
      stats: s.joues == 0 ? null : '${tr('Moyenne')} ${ecrireNombre(s.moyenne, langueJeux)} · ${tr('Meilleur')} ${s.meilleur}',
      onTap: () => ouvrirJeux(context, 0),
    );
  }
}

class _TuileQuiz extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final r = jeux.reponseDuJour;
    final s = jeux.statsQuiz;
    return _TuileJeu(
      icone: Icons.history_edu_rounded,
      couleur: ocreJeu(context),
      titre: tr('Ce jour-là'),
      sousTitre: tr('Une question d’histoire des sciences'),
      resultat: r == null ? null : (r.juste ? tr('Bonne réponse !') : tr('Raté cette fois')),
      couleurResultat: r == null ? null : (r.juste ? vertJuste : rougeDoux),
      stats: s.joues == 0 ? null : '${tr('Bonnes réponses')} ${s.justes}/${s.joues}',
      onTap: () => ouvrirJeux(context, 1),
    );
  }
}

/// Carte du jeu de vocabulaire : mots appris, mots maîtrisés, bouton « Jouer ».
class _CarteMots extends StatelessWidget {
  const _CarteMots();

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final mots = etat.vocabulaire;
    final sombre = estSombre(context);
    if (mots.length < motsMinimum) {
      return Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
        child: const PeuDeMots(compact: true),
      );
    }
    final maitrises = motsEnVrac.maitrisesParmi(mots);
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(22),
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: sombre
              ? [Color.alphaBlend(violetMots.withValues(alpha: 0.3), p.carte), Color.alphaBlend(violetMots.withValues(alpha: 0.12), p.carte)]
              : [const Color(0xFFEEE9FF), const Color(0xFFF8F5FF)],
        ),
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(children: [
        // Quelques mots de la personne, en filigrane, « en vrac ».
        Positioned.fill(child: IgnorePointer(child: _MotsEnFiligrane(mots: [for (final m in mots.reversed.take(6)) m.mot]))),
        Padding(
          padding: const EdgeInsets.fromLTRB(18, 18, 18, 14),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(color: violetMots, borderRadius: BorderRadius.circular(13)),
                child: const Icon(Icons.extension_rounded, color: Colors.white, size: 22),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(tr('Mots en vrac'), style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
                  Text(tr('Retrouve les mots appris dans tes fiches'),
                      style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.3)),
                ]),
              ),
            ]),
            const SizedBox(height: 16),
            Row(children: [
              Expanded(child: BarreProgres(valeur: maitrises / mots.length, couleur: violetMots, hauteur: 7)),
              const SizedBox(width: 10),
              Text(trv('{m} maîtrisés sur {n}', {'m': '$maitrises', 'n': '${mots.length}'}),
                  style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: p.texte)),
            ]),
            const SizedBox(height: 14),
            // Une partie par jour (20/12) : déjà jouée → score du jour, sinon nombre de mots du jour.
            if (motsEnVrac.joueAujourdhui)
              BoutonJeu(
                texte: trv('Fait · {b} sur {t} · à demain', {'b': '${motsEnVrac.dernieresBonnes}', 't': '${motsEnVrac.dernierTotal}'}),
                icone: Icons.check_rounded,
                contour: true,
                onPressed: () => ouvrirMotsEnVrac(context),
              )
            else
              BoutonJeu(
                texte: questionsPourMots(mots.length) == 1
                    ? tr('Partie du jour · 1 mot')
                    : tr('Partie du jour · {n} mots', n: questionsPourMots(mots.length)),
                icone: Icons.play_arrow_rounded,
                couleur: violetMots,
                onPressed: () => ouvrirMotsEnVrac(context),
              ),
            const SizedBox(height: 4),
            Row(children: [
              if (motsEnVrac.parties > 1)
                Expanded(
                  child: Text(tr('{n} parties', n: motsEnVrac.parties),
                      style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
                )
              else
                const Spacer(),
              TextButton.icon(
                onPressed: () => ouvrirTousLesMots(context),
                icon: Icon(Icons.list_rounded, size: 18, color: p.texte),
                label: Text(trv('Mes mots ({n})', {'n': '${mots.length}'}),
                    style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
              ),
            ]),
          ]),
        ),
      ]),
    );
  }
}

/// Quelques mots écrits en grand et de biais, très pâles, en fond de la carte du vocabulaire.
class _MotsEnFiligrane extends StatelessWidget {
  final List<String> mots;
  const _MotsEnFiligrane({required this.mots});

  @override
  Widget build(BuildContext context) {
    final couleur = violetMots.withValues(alpha: estSombre(context) ? 0.1 : 0.07);
    const places = [(0.55, 0.02, -0.12), (0.62, 0.30, 0.08), (0.40, 0.55, -0.05), (0.70, 0.75, 0.1), (0.05, 0.85, -0.08)];
    return LayoutBuilder(builder: (context, c) {
      return Stack(children: [
        for (var i = 0; i < mots.length && i < places.length; i++)
          Positioned(
            left: c.maxWidth * places[i].$1,
            top: c.maxHeight * places[i].$2,
            child: Transform.rotate(
              angle: places[i].$3,
              child: Text(mots[i],
                  maxLines: 1, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: couleur)),
            ),
          ),
      ]);
    });
  }
}

/// Carte du tableau périodique : aperçu, pochettes à ouvrir, défis de la semaine, grand défi le plus proche.
class _CarteTableau extends StatelessWidget {
  const _CarteTableau();

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final t = habitude.tableau;
    final n = t.aOuvrir.length;
    final defi = t.defiLePlusProche;
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(22),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => ouvrirTableau(context),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Expanded(
                child: Text(tr('Tableau périodique'), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
              ),
              Text('${t.nombreGagnes}/118', style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
              Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            ]),
            const SizedBox(height: 12),
            ApercuTableau(tableau: t),
            const SizedBox(height: 12),
            if (n > 0)
              BoutonJeu(
                texte: n == 1 ? tr('1 pochette à ouvrir') : tr('{n} pochettes à ouvrir', n: n),
                icone: Icons.redeem_rounded,
                couleur: roseJeux,
                onPressed: () => ouvrirPochettes(context),
              )
            else
              Row(children: [
                const IconePochette(taille: 30),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(tr('Prochaine pochette lundi'),
                      style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte)),
                ),
                Poussiere(nombre(t.poussiere), taille: 13.5),
              ]),
            const SizedBox(height: 12),
            InkWell(
              borderRadius: BorderRadius.circular(12),
              onTap: () => ouvrirDefis(context),
              child: Row(children: [
                const Icon(Icons.flag_rounded, size: 22, color: bleuNovaJeux),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(trv('Défis de la semaine · {f}/{n}', {'f': '${t.defisSemaineFaits.length}', 'n': '${t.defisDeLaSemaine.length}'}),
                        style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte)),
                    const SizedBox(height: 5),
                    BarreProgres(
                        valeur: t.defisDeLaSemaine.isEmpty ? 0 : t.defisSemaineFaits.length / t.defisDeLaSemaine.length,
                        hauteur: 5,
                        couleur: bleuNovaJeux),
                  ]),
                ),
              ]),
            ),
            if (defi != null) ...[
              const SizedBox(height: 12),
              InkWell(
                borderRadius: BorderRadius.circular(12),
                onTap: () => ouvrirDefis(context, grands: true),
                child: Row(children: [
                  Icon(iconeDefi(defi.id), size: 22, color: couleurDefi(defi.id)),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Builder(builder: (context) {
                      final (pal, v, o) = t.etatDefi(defi);
                      final avant = pal == 0 ? 0 : defi.paliers[pal - 1];
                      return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text('${tr(defi.titre)} · ${nombre(v)}/${nombre(o!)}',
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte)),
                        const SizedBox(height: 5),
                        BarreProgres(valeur: (v - avant) / (o - avant), hauteur: 5, couleur: couleurDefi(defi.id)),
                      ]);
                    }),
                  ),
                ]),
              ),
            ],
          ]),
        ),
      ),
    );
  }
}

const Color bleuNovaJeux = Color(0xFF3D7BFF);
