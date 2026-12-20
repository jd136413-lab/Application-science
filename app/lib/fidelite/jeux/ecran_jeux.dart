// « Le jeu du jour » (maquettes 124 et 132, 18/12/2026) : l'écran des jeux (Juste Chiffre · Ce jour-là,
// avec les scores), ouvert depuis l'onglet « Jouer » (20/12) ou un widget de l'écran d'accueil.
// Une seule question par jour et par jeu (20/12 : plus d'entraînement ni de question bonus).

import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:share_plus/share_plus.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../habitude.dart';
import 'ce_jour_la.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'juste_chiffre.dart';
import 'mots_en_vrac.dart';

/// Ouvre l'écran des jeux (0 = Juste Chiffre, 1 = Ce jour-là).
void ouvrirJeux(BuildContext context, [int onglet = 0]) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranJeux(onglet: onglet)));

/// Rose du point « à jouer » (onglet Jouer, tuiles des jeux ; le même que les pastilles de l'appli).
const Color roseJeux = Color(0xFFFF5A8A);

// ------------------------------------------------------------------ l'écran des jeux

class EcranJeux extends StatefulWidget {
  /// 0 = Le Juste Chiffre, 1 = Ce jour-là.
  final int onglet;
  const EcranJeux({super.key, this.onglet = 0});

  @override
  State<EcranJeux> createState() => _EcranJeuxState();
}

class _EcranJeuxState extends State<EcranJeux> {
  late int _onglet = widget.onglet;

  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: Listenable.merge([jeux, etat]),
          builder: (context, _) => Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(4, 8, 12, 4),
              child: Row(children: [
                IconButton(
                    tooltip: tr('Retour'),
                    icon: Icon(Icons.arrow_back_rounded, color: p.texte),
                    onPressed: () => Navigator.of(context).pop()),
                Expanded(
                  child: Text(tr('Le jeu du jour'),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
                ),
              ]),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
              child: _Onglets(
                valeur: _onglet,
                onChange: (i) => setState(() => _onglet = i),
                options: [
                  (tr('Le Juste Chiffre'), jeux.chiffreDuJour != null && jeux.partieDuJour == null),
                  (tr('Ce jour-là'), jeux.quizDuJour != null && jeux.reponseDuJour == null),
                ],
              ),
            ),
            Expanded(
              child: !jeux.charge
                  ? const Center(child: CircularProgressIndicator())
                  // Chaque onglet écoute lui-même les résultats (enfants const : pas redessinés par le parent).
                  : IndexedStack(index: _onglet, children: const [_OngletChiffre(), _OngletQuiz()]),
            ),
          ]),
        ),
      ),
    );
  }
}

/// Sélecteur des deux jeux (même style que les segments de l'accueil), avec un point bleu
/// tant qu'un jeu reste à jouer aujourd'hui.
class _Onglets extends StatelessWidget {
  final List<(String, bool)> options;
  final int valeur;
  final ValueChanged<int> onChange;
  const _Onglets({required this.options, required this.valeur, required this.onChange});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(14)),
      child: Row(children: [
        for (var i = 0; i < options.length; i++)
          Expanded(
            child: GestureDetector(
              onTap: () => onChange(i),
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                height: 38,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                    color: i == valeur ? p.carte : Colors.transparent, borderRadius: BorderRadius.circular(11)),
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Flexible(
                    child: Text(options[i].$1,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: police(policeTexte,
                            taille: 13.5, graisse: FontWeight.w800, couleur: i == valeur ? p.texte : p.texteDiscret)),
                  ),
                  if (options[i].$2) ...[
                    const SizedBox(width: 6),
                    Container(
                      width: 7,
                      height: 7,
                      decoration: BoxDecoration(color: i == 0 ? bleuJeu : ocreJeu(context), shape: BoxShape.circle),
                    ),
                  ],
                ]),
              ),
            ),
          ),
      ]),
    );
  }
}

const _bordsOnglet = EdgeInsets.fromLTRB(16, 8, 16, 32);

class _OngletChiffre extends StatelessWidget {
  const _OngletChiffre();

  @override
  Widget build(BuildContext context) =>
      ListenableBuilder(listenable: Listenable.merge([jeux, etat]), builder: (context, _) => _construire(context));

  Widget _construire(BuildContext context) {
    final p = palette(context);
    final q = jeux.chiffreDuJour;
    if (q == null) {
      return ListView(padding: _bordsOnglet, children: [PasDeQuestion(tr('Pas de défi aujourd’hui. Revenez demain !'))]);
    }
    final partie = jeux.partieDuJour;
    final maintenant = jeux.maintenant();
    return ListView(padding: _bordsOnglet, children: [
      JeuChiffre(
        key: ValueKey('jour-${q.id}'),
        question: q,
        dejaJoue: partie?.id == q.id ? partie : null,
        jouer: (v) => jeux.jouerChiffre(q, v),
        surTitre: '${tr('Défi n° {n}', n: jeux.numeroDefi)} · ${DateFormat('EEEE d MMMM', etat.langue).format(maintenant)}',
        apres: (context, partie) {
          final s = jeux.statsChiffre;
          return [
            const GainDuJeu(action: 'jeu_chiffre'),
            const SizedBox(height: 14),
            BoutonJeu(
              texte: tr('Partager mon résultat'),
              icone: Icons.ios_share_rounded,
              couleur: bleuJeu,
              onPressed: () => partagerResultat(jeux.numeroDefi, partie.points),
            ),
            const SizedBox(height: 14),
            RangeeStats(titre: tr('Mes scores'), chiffres: [
              (ecrireNombre(s.moyenne, langueJeux), tr('Moyenne')),
              ('${s.meilleur}', tr('Meilleur')),
              ('${s.joues}', tr('Jours joués')),
              ('${s.serie}', tr('Jours d’affilée')),
            ]),
            const SizedBox(height: 14),
            Text(trv('Nouveau défi dans {temps}', {'temps': avantDemain(maintenant)}),
                textAlign: TextAlign.center, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
          ];
        },
      ),
      // Avant de jouer : le grand défi « Pile dans le mille » (une pochette rare la première fois).
      if (partie == null && (habitude.tableau.paliers['pile'] ?? 0) == 0) ...[
        const SizedBox(height: 14),
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          const Icon(Icons.star_rounded, color: couleurEtoiles, size: 18),
          const SizedBox(width: 6),
          Flexible(
            child: Text(tr('Pile dans le mille (99 points) : une pochette rare à gagner.'),
                textAlign: TextAlign.center,
                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
          ),
        ]),
      ],
    ]);
  }
}

/// Partage du résultat façon Wordle : le score et des carrés de couleur, jamais la réponse.
Future<void> partagerResultat(int numero, int points) async {
  await SharePlus.instance.share(ShareParams(text: texteResultat(numero, points)));
}

String texteResultat(int numero, int points) {
  final pleins = (points / 20).round().clamp(0, 5);
  final carre = points >= 80 ? '🟩' : (points >= 50 ? '🟨' : '🟧');
  return '${tr('NovaSTEM · Le Juste Chiffre n° {n}', n: numero)}\n'
      '🎯 $points/100  ${carre * pleins}${'⬜' * (5 - pleins)}\n'
      '${tr('Et vous, vous diriez combien ?')}\n$lienWeb';
}

class _OngletQuiz extends StatelessWidget {
  const _OngletQuiz();

  @override
  Widget build(BuildContext context) =>
      ListenableBuilder(listenable: Listenable.merge([jeux, etat]), builder: (context, _) => _construire(context));

  Widget _construire(BuildContext context) {
    final p = palette(context);
    final q = jeux.quizDuJour;
    final maintenant = jeux.maintenant();
    if (q == null) {
      return ListView(
          padding: _bordsOnglet, children: [PasDeQuestion(tr('Pas de question pour cette date. Revenez demain !'))]);
    }
    final r = jeux.reponseDuJour;
    final s = jeux.statsQuiz;
    return ListView(padding: _bordsOnglet, children: [
      Padding(padding: const EdgeInsets.only(left: 4, bottom: 4), child: SurTitre(tr('Ce jour-là en science'))),
      JeuQuiz(
        key: ValueKey(q.id),
        question: q,
        reponse: r?.id == q.id ? r : null,
        jour: maintenant,
        repondre: (i) => jeux.repondreQuiz(q, i, langueJeux),
      ),
      if (r != null) ...[
        const GainDuJeu(action: 'quiz_jour'),
        const SizedBox(height: 14),
        RangeeStats(titre: tr('Mes scores'), chiffres: [
          ('${s.justes}/${s.joues}', tr('Bonnes réponses')),
          ('${s.joues}', tr('Jours joués')),
          ('${s.serie}', tr('Jours d’affilée')),
        ]),
        const SizedBox(height: 14),
        Text(trv('Nouvelle question dans {temps}', {'temps': avantDemain(maintenant)}),
            textAlign: TextAlign.center, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
      ],
    ]);
  }
}

/// Ce que le jeu qu'on vient de jouer a rapporté à la collection (pochettes, défis), juste après
/// la partie. Rien tant que le gain n'est pas connu (ou après une réouverture de l'appli).
class GainDuJeu extends StatelessWidget {
  final String action;
  const GainDuJeu({super.key, required this.action});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: habitude,
        builder: (context, _) {
          final g = habitude.actionDernierGain == action ? habitude.dernierGain : null;
          if (g == null || g.vide) return const SizedBox.shrink();
          return Padding(padding: const EdgeInsets.only(top: 14), child: Center(child: LigneGain(gain: g)));
        },
      );
}
