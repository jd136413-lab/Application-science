// « Le jeu du jour » (maquettes 124 et 132, 18/12/2026) : la rubrique de l'accueil (une carte avec
// les deux jeux et leur état) et l'écran des jeux (Juste Chiffre · Ce jour-là, avec les scores).

import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:share_plus/share_plus.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'ce_jour_la.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'juste_chiffre.dart';

/// Ouvre l'écran des jeux (0 = Juste Chiffre, 1 = Ce jour-là) ; aussi utilisé après les 3 du jour.
void ouvrirJeux(BuildContext context, [int onglet = 0]) => _ouvrirJeux(context, onglet);

void _ouvrirJeux(BuildContext context, int onglet) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranJeux(onglet: onglet)));

// ------------------------------------------------------------------ rubrique de l'accueil

/// Rubrique « Le jeu du jour » de l'accueil magazine : une seule carte, compacte, avec les deux
/// jeux et leur état (« À jouer », « ✓ 82 pts », « ✓ Bonne réponse »).
/// [titre] : le titre de rubrique de l'accueil (même signature que la rubrique « À venir »).
class RubriqueJeux extends StatefulWidget {
  final Widget Function(String titre, String? action, VoidCallback? onAction) titre;
  const RubriqueJeux({super.key, required this.titre});

  @override
  State<RubriqueJeux> createState() => _RubriqueJeuxState();
}

class _RubriqueJeuxState extends State<RubriqueJeux> {
  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([jeux, etat]),
        builder: (context, _) {
          final p = palette(context);
          final langue = langueJeux;
          final qc = jeux.chiffreDuJour;
          final pc = jeux.partieDuJour;
          final quiz = jeux.quizDuJour;
          final rq = jeux.reponseDuJour;
          final ocre = ocreJeu(context);
          final carte = Material(
            color: p.carte,
            borderRadius: BorderRadius.circular(22),
            clipBehavior: Clip.antiAlias,
            child: !jeux.charge
                ? const SizedBox(height: 168)
                : Column(children: [
                    _LigneJeu(
                      icone: Icons.straighten_rounded,
                      couleur: bleuJeu,
                      titre: tr('Le Juste Chiffre'),
                      sousTitre: qc != null ? insecables(qc.texte(langue).question) : tr('Revenez demain pour un nouveau défi.'),
                      etat: qc == null
                          ? null
                          : pc == null
                              ? _Pastille.aJouer(bleuJeu)
                              : _Pastille(
                                  texte: tr('{n} pts', n: pc.points),
                                  icone: Icons.check_rounded,
                                  couleur: couleurPoints(pc.points)),
                      onTap: () => _ouvrirJeux(context, 0),
                    ),
                    Padding(
                      padding: const EdgeInsets.only(left: 74, right: 16),
                      child: Divider(height: 1, thickness: 1, color: p.bordure.withValues(alpha: 0.7)),
                    ),
                    _LigneJeu(
                      icone: Icons.history_edu_rounded,
                      couleur: ocre,
                      titre: tr('Ce jour-là'), // la date est déjà au début de la question
                      sousTitre: quiz.isEmpty ? tr('Revenez demain pour un nouveau défi.') : insecables(quiz.first.texte(langue).question),
                      etat: quiz.isEmpty
                          ? null
                          : rq == null
                              ? _Pastille.aJouer(ocre)
                              : rq.juste
                                  ? _Pastille(texte: tr('Bonne réponse'), icone: Icons.check_rounded, couleur: vertJuste)
                                  : _Pastille(texte: tr('Fait'), icone: Icons.check_rounded, couleur: p.texteDiscret),
                      onTap: () => _ouvrirJeux(context, 1),
                    ),
                  ]),
          );
          return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            widget.titre(tr('Le jeu du jour'), null, null),
            carte,
          ]);
        },
      );
}

class _LigneJeu extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String titre, sousTitre;
  final Widget? etat;
  final VoidCallback onTap;
  const _LigneJeu({
    required this.icone,
    required this.couleur,
    required this.titre,
    required this.sousTitre,
    required this.etat,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 14, 14, 14),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Container(
            width: 44,
            height: 44,
            decoration: BoxDecoration(color: couleur.withValues(alpha: 0.14), borderRadius: BorderRadius.circular(14)),
            child: Icon(icone, color: couleur, size: 24),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Expanded(
                  child: Text(titre,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 15.5, graisse: FontWeight.w800, couleur: p.texte)),
                ),
                if (etat != null) ...[const SizedBox(width: 8), etat!],
              ]),
              const SizedBox(height: 3),
              Text(sousTitre,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret, hauteur: 1.3)),
            ]),
          ),
        ]),
      ),
    );
  }
}

/// Petite étiquette d'état à droite d'un jeu.
class _Pastille extends StatelessWidget {
  final String texte;
  final IconData? icone;
  final Color couleur;
  final bool plein;
  const _Pastille({required this.texte, this.icone, required this.couleur}) : plein = false;
  _Pastille.aJouer(this.couleur)
      : texte = tr('À jouer'),
        icone = Icons.play_arrow_rounded,
        plein = true;

  @override
  Widget build(BuildContext context) {
    final sombre = estSombre(context);
    final encre = plein ? Colors.white : couleur;
    return Container(
      padding: const EdgeInsets.fromLTRB(7, 3, 9, 3),
      decoration: BoxDecoration(
        color: plein ? couleur : couleur.withValues(alpha: sombre ? 0.2 : 0.12),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        if (icone != null) ...[Icon(icone, size: 14, color: encre), const SizedBox(width: 3)],
        Text(texte, style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: encre)),
      ]),
    );
  }
}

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
                  (tr('Ce jour-là'), jeux.quizDuJour.isNotEmpty && jeux.reponseDuJour == null),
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
          final faites = jeux.entrainementDuJour.length;
          final total = jeux.questionsEntrainement.length;
          return [
            const SizedBox(height: 14),
            BoutonJeu(
              texte: tr('Partager mon résultat'),
              icone: Icons.ios_share_rounded,
              couleur: bleuJeu,
              onPressed: () => partagerResultat(jeux.numeroDefi, partie.points),
            ),
            if (total > 0) ...[
              const SizedBox(height: 10),
              BoutonJeu(
                contour: true,
                icone: Icons.playlist_add_rounded,
                texte: faites >= total
                    ? tr('Entraînement terminé · à demain')
                    : '${tr('Entraînement')} · ${tr('{n} questions de plus', n: total - faites)}',
                onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranEntrainement())),
              ),
            ],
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

class _OngletQuiz extends StatefulWidget {
  const _OngletQuiz();

  @override
  State<_OngletQuiz> createState() => _OngletQuizState();
}

class _OngletQuizState extends State<_OngletQuiz> {
  bool _bonusOuvert = false;

  @override
  Widget build(BuildContext context) =>
      ListenableBuilder(listenable: Listenable.merge([jeux, etat]), builder: (context, _) => _construire(context));

  Widget _construire(BuildContext context) {
    final p = palette(context);
    final l = jeux.quizDuJour;
    final maintenant = jeux.maintenant();
    if (l.isEmpty) {
      return ListView(
          padding: _bordsOnglet, children: [PasDeQuestion(tr('Pas de question pour cette date. Revenez demain !'))]);
    }
    final r = jeux.reponseDuJour;
    final rb = jeux.reponseBonus;
    final s = jeux.statsQuiz;
    final bonus = l.length > 1 ? l[1] : null;
    return ListView(padding: _bordsOnglet, children: [
      Padding(padding: const EdgeInsets.only(left: 4, bottom: 4), child: SurTitre(tr('Ce jour-là en science'))),
      JeuQuiz(
        key: ValueKey(l.first.id),
        question: l.first,
        reponse: r?.id == l.first.id ? r : null,
        jour: maintenant,
        repondre: (i) => jeux.repondreQuiz(l.first, i, langueJeux),
      ),
      if (r != null) ...[
        if (bonus != null) ...[
          const SizedBox(height: 18),
          if (rb == null && !_bonusOuvert)
            BoutonJeu(
              contour: true,
              icone: Icons.add_rounded,
              texte: tr('Une question bonus'),
              onPressed: () => setState(() => _bonusOuvert = true),
            )
          else
            JeuQuiz(
              key: ValueKey(bonus.id),
              question: bonus,
              bonus: true,
              reponse: rb?.id == bonus.id ? rb : null,
              jour: maintenant,
              repondre: (i) => jeux.repondreQuiz(bonus, i, langueJeux, estBonus: true),
            ),
        ],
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

// ------------------------------------------------------------------ entraînement

/// « Entraînement » : 3 questions de plus par jour (des jours passés), hors classement.
class EcranEntrainement extends StatefulWidget {
  const EcranEntrainement({super.key});

  @override
  State<EcranEntrainement> createState() => _EcranEntrainementState();
}

class _EcranEntrainementState extends State<EcranEntrainement> {
  late int _i = jeux.entrainementDuJour.length;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: Listenable.merge([jeux, etat]),
          builder: (context, _) {
            final questions = jeux.questionsEntrainement;
            final faites = jeux.entrainementDuJour;
            final fini = _i >= questions.length;
            return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(4, 8, 12, 4),
                child: Row(children: [
                  IconButton(
                      tooltip: tr('Retour'),
                      icon: Icon(Icons.arrow_back_rounded, color: p.texte),
                      onPressed: () => Navigator.of(context).pop()),
                  Expanded(
                    child: Text(tr('Entraînement'),
                        style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
                  ),
                  // Avancement : un trait par question.
                  for (var k = 0; k < questions.length; k++)
                    Container(
                      margin: const EdgeInsets.only(left: 4),
                      width: 18,
                      height: 5,
                      decoration: BoxDecoration(
                        color: k < faites.length ? couleurPoints(faites[k].points) : p.pastille,
                        borderRadius: BorderRadius.circular(3),
                      ),
                    ),
                ]),
              ),
              Expanded(
                child: ListView(padding: _bordsOnglet, children: [
                  if (fini)
                    _FinEntrainement(parties: faites)
                  else
                    JeuChiffre(
                      key: ValueKey('entr-${questions[_i].id}'),
                      question: questions[_i],
                      dejaJoue: faites.where((x) => x.id == questions[_i].id).firstOrNull,
                      jouer: (v) => jeux.jouerEntrainement(questions[_i], v),
                      surTitre: '${tr('Question {n}', n: _i + 1)} / ${questions.length} · ${tr('hors classement')}',
                      apres: (context, partie) => [
                        const SizedBox(height: 14),
                        BoutonJeu(
                          texte: _i + 1 < questions.length ? tr('Question suivante') : tr('Voir le bilan'),
                          icone: Icons.arrow_forward_rounded,
                          couleur: bleuJeu,
                          onPressed: () => setState(() => _i++),
                        ),
                      ],
                    ),
                ]),
              ),
            ]);
          },
        ),
      ),
    );
  }
}

class _FinEntrainement extends StatelessWidget {
  final List<PartieChiffre> parties;
  const _FinEntrainement({required this.parties});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final moyenne = parties.isEmpty ? 0 : parties.map((x) => x.points).reduce((a, b) => a + b) / parties.length;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      CarteJeu(
        padding: const EdgeInsets.fromLTRB(20, 26, 20, 22),
        child: Column(children: [
          const Icon(Icons.emoji_events_rounded, size: 44, color: Color(0xFFE0A800)),
          const SizedBox(height: 10),
          Text(tr('Entraînement terminé'),
              textAlign: TextAlign.center,
              style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
          const SizedBox(height: 6),
          Text(trv('Moyenne : {pts} points. Trois nouvelles questions demain !', {'pts': ecrireNombre(moyenne.toDouble(), langueJeux)}),
              textAlign: TextAlign.center,
              style: police(policeTexte, taille: 14.5, couleur: p.texteDiscret, hauteur: 1.4)),
          const SizedBox(height: 16),
          Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            for (final x in parties)
              Container(
                margin: const EdgeInsets.symmetric(horizontal: 5),
                width: 58,
                height: 58,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: couleurPoints(x.points).withValues(alpha: 0.16),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Text('${x.points}',
                    style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
              ),
          ]),
        ]),
      ),
      const SizedBox(height: 16),
      BoutonJeu(texte: tr('Retour au jeu du jour'), onPressed: () => Navigator.of(context).pop()),
    ]);
  }
}
