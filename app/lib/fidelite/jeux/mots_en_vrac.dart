// Écran du jeu de vocabulaire « Mots en vrac » (20/12/2026) : une partie de 5 questions avec les mots
// appris dans les fiches. Barre des 5 questions en haut (vert / rouge), série de bonnes réponses, puis
// l'écran de fin (score, mots maîtrisés, atomes gagnés pour le tableau périodique, « Rejouer »).
// Règles et mémoire : mots_logique.dart.

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../texte_article.dart';
import '../../vocabulaire.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart';
import '../ecran_defis.dart';
import '../habitude.dart';
import '../nova.dart';
import '../parcours.dart';
import '../pochettes_ui.dart';
import '../tableau_periodique.dart';
import 'jeux_commun.dart';
import 'mots_logique.dart';

/// Violet du jeu de vocabulaire (à côté du bleu du Juste Chiffre et de l'ocre du quiz).
const Color violetMots = Color(0xFF7B5CF0);

void ouvrirMotsEnVrac(BuildContext context) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranMotsEnVrac()));

/// La liste complète des mots (l'ancien onglet Vocabulaire), en sous-écran.
void ouvrirTousLesMots(BuildContext context) => Navigator.of(context).push(MaterialPageRoute(
    builder: (context) => Scaffold(
          backgroundColor: palette(context).fond,
          body: const SafeArea(child: EcranVocabulaire(sousEcran: true)),
        )));

class EcranMotsEnVrac extends StatefulWidget {
  const EcranMotsEnVrac({super.key});

  @override
  State<EcranMotsEnVrac> createState() => _EcranMotsEnVracState();
}

class _EcranMotsEnVracState extends State<EcranMotsEnVrac> {
  List<QuestionMot> _questions = const [];
  final List<bool> _reponses = [];
  int? _choix; // réponse touchée pour la question en cours
  int _suite = 0;
  ResultatPartie? _fin;

  @override
  void initState() {
    super.initState();
    motsEnVrac.assurerCharge().then((_) {
      // Une seule partie par jour (20/12) : déjà jouée → écran « À demain ».
      if (mounted && !motsEnVrac.joueAujourdhui) _nouvellePartie();
      if (mounted) setState(() {});
    });
  }

  void _nouvellePartie() => setState(() {
        _questions = motsEnVrac.nouvellePartie(etat.vocabulaire);
        _reponses.clear();
        _choix = null;
        _suite = 0;
        _fin = null;
      });

  int get _i => _reponses.length;

  void _repondre(int k) {
    if (_choix != null) return;
    final juste = k == _questions[_i].bonne;
    juste ? HapticFeedback.lightImpact() : HapticFeedback.mediumImpact();
    setState(() {
      _choix = k;
      _suite = juste ? _suite + 1 : 0;
    });
  }

  void _suivante() {
    final juste = _choix == _questions[_i].bonne;
    setState(() {
      _reponses.add(juste);
      _choix = null;
      if (_reponses.length == _questions.length) _fin = motsEnVrac.terminer(_questions, _reponses);
    });
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
            child: EnTeteEcran(
              titre: tr('Mots en vrac'),
              action: _fin == null && _questions.isNotEmpty ? _PastilleSuite(suite: _suite) : null,
            ),
          ),
          Expanded(
            child: AnimatedSwitcher(
              duration: const Duration(milliseconds: 320),
              switchInCurve: Curves.easeOutCubic,
              transitionBuilder: (enfant, a) => FadeTransition(
                opacity: a,
                child: SlideTransition(position: Tween(begin: const Offset(0.06, 0), end: Offset.zero).animate(a), child: enfant),
              ),
              child: !motsEnVrac.charge
                  ? const Center(child: CircularProgressIndicator())
                  : _fin == null && motsEnVrac.joueAujourdhui
                      ? const _DejaJoue(key: ValueKey('deja'))
                  : _questions.isEmpty
                      ? const PeuDeMots(key: ValueKey('peu'))
                      : _fin != null
                          ? _EcranFin(key: const ValueKey('fin'), resultat: _fin!)
                          : _question(context),
            ),
          ),
        ]),
      ),
    );
  }

  Widget _question(BuildContext context) {
    final p = palette(context);
    final q = _questions[_i];
    final repondu = _choix != null;
    final juste = repondu && _choix == q.bonne;
    return ListView(
      key: ValueKey('q$_i-${q.mot.mot}'),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
      children: [
        _BarreQuestions(reponses: [..._reponses, if (repondu) juste], total: _questions.length, enCours: _i),
        const SizedBox(height: 16),
        CarteJeu(
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Expanded(
                child: SurTitre(q.depuisDefinition ? tr('Quel mot correspond ?') : tr('Que veut dire ce mot ?'),
                    couleur: violetMots),
              ),
              Text('${_i + 1}/${_questions.length}',
                  style: police(policeTexte, taille: 12.5, graisse: FontWeight.w800, couleur: p.texteDiscret)),
            ]),
            const SizedBox(height: 12),
            if (q.depuisDefinition)
              TexteArticle(definitionSansMot(q.mot),
                  style: police(policeTexte, taille: 18, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.45))
            else
              TexteArticle(q.mot.mot,
                  textAlign: TextAlign.center,
                  style: police(policeTitres, taille: 30, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
            const SizedBox(height: 12),
            LigneFamille(q.mot.famille),
          ]),
        ),
        const SizedBox(height: 14),
        for (var k = 0; k < q.choix.length; k++) ...[
          _ChoixMot(
            lettre: 'ABCD'[k],
            texte: q.depuisDefinition ? q.choix[k].mot : definitionSansMot(q.choix[k]),
            grand: q.depuisDefinition,
            etat: !repondu
                ? _EtatChoix.libre
                : k == q.bonne
                    ? _EtatChoix.juste
                    : (k == _choix ? _EtatChoix.faux : _EtatChoix.eteint),
            onTap: repondu ? null : () => _repondre(k),
          ),
          const SizedBox(height: 10),
        ],
        AnimatedSize(
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOutCubic,
          child: !repondu
              ? const SizedBox(width: double.infinity)
              : Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  const SizedBox(height: 4),
                  Row(children: [
                    Icon(juste ? Icons.check_circle_rounded : Icons.lightbulb_rounded,
                        color: juste ? vertJuste : couleurEtoiles, size: 22),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                          juste
                              ? (_suite >= 3 ? tr('{n} d’affilée !', n: _suite) : tr('Bien vu !'))
                              : tr('Ce mot reviendra bientôt.'),
                          style: police(policeTitres, taille: 17, graisse: FontWeight.w800, couleur: p.texte)),
                    ),
                  ]),
                  const SizedBox(height: 14),
                  BoutonJeu(
                    texte: _i + 1 < _questions.length ? tr('Suivante') : tr('Voir mon score'),
                    icone: _i + 1 < _questions.length ? Icons.arrow_forward_rounded : Icons.flag_rounded,
                    couleur: violetMots,
                    onPressed: _suivante,
                  ),
                ]),
        ),
      ],
    );
  }
}

/// Pastille de série (flamme + nombre de bonnes réponses d'affilée), en haut à droite.
class _PastilleSuite extends StatelessWidget {
  final int suite;
  const _PastilleSuite({required this.suite});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final active = suite >= 2;
    return AnimatedContainer(
      duration: const Duration(milliseconds: 250),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: active ? const Color(0xFFFF7A1A).withValues(alpha: estSombre(context) ? 0.22 : 0.14) : p.carte,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.local_fire_department_rounded, size: 18, color: active ? const Color(0xFFFF7A1A) : p.texteDiscret),
        const SizedBox(width: 4),
        AnimatedSwitcher(
          duration: const Duration(milliseconds: 250),
          transitionBuilder: (e, a) => ScaleTransition(scale: a, child: e),
          child: Text('$suite',
              key: ValueKey(suite),
              style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: active ? p.texte : p.texteDiscret)),
        ),
      ]),
    );
  }
}

/// Les 5 questions en petits segments : vert (juste), rouge (raté), violet (en cours), gris (à venir).
class _BarreQuestions extends StatelessWidget {
  final List<bool> reponses;
  final int total, enCours;
  const _BarreQuestions({required this.reponses, required this.total, required this.enCours});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Row(children: [
      for (var k = 0; k < total; k++) ...[
        if (k > 0) const SizedBox(width: 6),
        Expanded(
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 300),
            height: 7,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(4),
              color: k < reponses.length
                  ? (reponses[k] ? vertJuste : rougeDoux)
                  : (k == enCours ? violetMots.withValues(alpha: 0.45) : p.pastille),
            ),
          ),
        ),
      ],
    ]);
  }
}

enum _EtatChoix { libre, juste, faux, eteint }

class _ChoixMot extends StatelessWidget {
  final String lettre, texte;
  final bool grand;
  final _EtatChoix etat;
  final VoidCallback? onTap;
  const _ChoixMot({required this.lettre, required this.texte, required this.grand, required this.etat, this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final sombre = estSombre(context);
    final (fond, bord, pastille) = switch (etat) {
      _EtatChoix.juste => (Color.alphaBlend(vertJuste.withValues(alpha: sombre ? 0.22 : 0.13), p.carte), vertJuste, vertJuste),
      _EtatChoix.faux => (Color.alphaBlend(rougeDoux.withValues(alpha: sombre ? 0.2 : 0.11), p.carte), rougeDoux, rougeDoux),
      _ => (p.carte, p.bordure, p.pastille),
    };
    return AnimatedOpacity(
      duration: const Duration(milliseconds: 350),
      opacity: etat == _EtatChoix.eteint ? 0.5 : 1,
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: onTap,
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 350),
            curve: Curves.easeOutCubic,
            padding: const EdgeInsets.fromLTRB(12, 12, 14, 12),
            decoration: BoxDecoration(
              color: fond,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: bord, width: etat == _EtatChoix.libre || etat == _EtatChoix.eteint ? 1.2 : 2),
            ),
            child: Row(children: [
              AnimatedContainer(
                duration: const Duration(milliseconds: 350),
                width: 30,
                height: 30,
                alignment: Alignment.center,
                decoration: BoxDecoration(color: pastille, shape: BoxShape.circle),
                child: switch (etat) {
                  _EtatChoix.juste => const Icon(Icons.check_rounded, size: 18, color: Colors.white),
                  _EtatChoix.faux => const Icon(Icons.close_rounded, size: 18, color: Colors.white),
                  _ => Text(lettre, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: p.texte)),
                },
              ),
              const SizedBox(width: 12),
              Expanded(
                child: TexteArticle(texte,
                    maxLines: grand ? 2 : 4,
                    style: police(policeTexte,
                        taille: grand ? 16 : 14, graisse: grand ? FontWeight.w700 : FontWeight.w500, couleur: p.texte, hauteur: 1.35)),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Fin de partie : score, phrase, atomes gagnés, mots maîtrisés, détail des 5 mots, « Rejouer ».
class _EcranFin extends StatelessWidget {
  final ResultatPartie resultat;
  const _EcranFin({super.key, required this.resultat});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final r = resultat;
    // Les parties durent de 1 à 5 questions (1 par tranche de 10 mots appris) : la phrase dépend de la part de justes.
    final phrase = r.bonnes == r.total
        ? tr('Sans-faute !')
        : r.bonnes * 2 >= r.total
            ? tr('Bien joué !')
            : tr('Les mots ratés reviendront dans quelques jours.');
    return ListenableBuilder(
      listenable: Listenable.merge([habitude, motsEnVrac, etat]),
      builder: (context, _) {
        final gain = habitude.actionDernierGain == 'vocabulaire' ? habitude.dernierGain : null;
        final mots = etat.vocabulaire;
        final maitrises = motsEnVrac.maitrisesParmi(mots);
        return ListView(padding: const EdgeInsets.fromLTRB(16, 8, 16, 32), children: [
          _BarreQuestions(reponses: [for (final d in r.detail) d.$2], total: r.total, enCours: -1),
          const SizedBox(height: 18),
          CarteJeu(
            padding: const EdgeInsets.fromLTRB(18, 22, 18, 20),
            child: Column(children: [
              TweenAnimationBuilder<double>(
                tween: Tween(begin: 0, end: r.bonnes.toDouble()),
                duration: const Duration(milliseconds: 700),
                curve: Curves.easeOutCubic,
                builder: (context, v, _) => Text.rich(
                  TextSpan(children: [
                    TextSpan(text: '${v.round()}', style: police(policeTitres, taille: 56, graisse: FontWeight.w800, couleur: violetMots, hauteur: 1)),
                    TextSpan(text: ' / ${r.total}', style: police(policeTitres, taille: 26, graisse: FontWeight.w800, couleur: p.texteDiscret)),
                  ]),
                ),
              ),
              const SizedBox(height: 8),
              Text(phrase,
                  textAlign: TextAlign.center,
                  style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.25)),
              if (r.meilleureSuite >= 3) ...[
                const SizedBox(height: 4),
                Text(tr('{n} bonnes réponses d’affilée', n: r.meilleureSuite),
                    style: police(policeTexte, taille: 13.5, couleur: p.texteDiscret)),
              ],
              if (gain != null && !gain.vide) ...[
                const SizedBox(height: 14),
                LigneGain(gain: gain),
              ],
            ]),
          ),
          const SizedBox(height: 12),
          CarteJeu(
            padding: const EdgeInsets.fromLTRB(16, 14, 16, 16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Row(children: [
                Expanded(child: SurTitre(tr('Mots maîtrisés'))),
                Text('$maitrises/${mots.length}', style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
              ]),
              const SizedBox(height: 8),
              BarreProgres(valeur: mots.isEmpty ? 0 : maitrises / mots.length, couleur: violetMots),
              const SizedBox(height: 6),
              Text(tr('Un mot trouvé 3 fois de suite est maîtrisé.'),
                  style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
              if (r.nouveauxMaitrises.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text('${tr('Nouveaux mots maîtrisés :')} ${r.nouveauxMaitrises.join(', ')}',
                    style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: violetMots)),
              ],
            ]),
          ),
          const SizedBox(height: 12),
          CarteJeu(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              for (var k = 0; k < r.detail.length; k++) ...[
                if (k > 0) Divider(height: 1, color: p.bordure),
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 10),
                  child: Row(children: [
                    Icon(r.detail[k].$2 ? Icons.check_circle_rounded : Icons.cancel_rounded,
                        size: 20, color: r.detail[k].$2 ? vertJuste : rougeDoux),
                    const SizedBox(width: 10),
                    Expanded(
                      child: TexteArticle(r.detail[k].$1.mot,
                          maxLines: 1, style: police(policeTexte, taille: 15, graisse: FontWeight.w700, couleur: p.texte)),
                    ),
                    _PointsMaitrise(n: motsEnVrac.suiviDe(r.detail[k].$1).suite),
                  ]),
                ),
              ],
            ]),
          ),
          const SizedBox(height: 16),
          Text(tr('Prochaine partie demain, avec d’autres mots.'),
              textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
          const SizedBox(height: 10),
          BoutonJeu(texte: tr('Terminer'), contour: true, onPressed: () => Navigator.of(context).maybePop()),
        ]);
      },
    );
  }
}

/// Trois petits points : combien de fois de suite le mot a été trouvé (3 = maîtrisé).
class _PointsMaitrise extends StatelessWidget {
  final int n;
  const _PointsMaitrise({required this.n});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Row(mainAxisSize: MainAxisSize.min, children: [
      for (var i = 0; i < foisMaitrise; i++)
        Container(
          width: 8,
          height: 8,
          margin: const EdgeInsets.only(left: 4),
          decoration: BoxDecoration(shape: BoxShape.circle, color: i < n ? violetMots : p.pastille),
        ),
    ]);
  }
}

/// Ce qu'un jeu vient de rapporter à la collection (« +1 pochette · Défi réussi · +10 ✦ »).
/// Touché : ouvre les pochettes s'il y en a, sinon les défis. Utilisé sous les trois jeux.
class LigneGain extends StatelessWidget {
  final Gain gain;
  const LigneGain({super.key, required this.gain});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = gain.pochettes.length;
    final morceaux = [
      if (n == 1) tr('+1 pochette'),
      if (n > 1) tr('+{n} pochettes', n: n),
      if (gain.defisSemaine.length == 1) tr('Défi de la semaine réussi'),
      if (gain.defisSemaine.length > 1) tr('{n} défis de la semaine réussis', n: gain.defisSemaine.length),
      if (gain.paliers.isNotEmpty) tr('Nouveau palier'),
    ];
    final type = n == 0
        ? TypePochette.normale
        : gain.pochettes.map((e) => e.type).reduce((a, b) => a.index >= b.index ? a : b);
    return Material(
      color: Color.alphaBlend(bleuNova.withValues(alpha: estSombre(context) ? 0.18 : 0.09), p.carte),
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => habitude.tableau.aOuvrir.isNotEmpty ? ouvrirPochettes(context) : ouvrirDefis(context),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 10, 10, 10),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            if (n > 0) ...[
              IconePochette(taille: 30, type: type),
              const SizedBox(width: 10),
            ] else ...[
              Icon(Icons.flag_rounded, size: 22, color: bleuNova),
              const SizedBox(width: 8),
            ],
            if (morceaux.isNotEmpty)
              Flexible(
                child: Text(morceaux.join(' · '),
                    style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
              ),
            if (gain.poussiere > 0) ...[
              if (morceaux.isNotEmpty) const SizedBox(width: 8),
              Poussiere('+${gain.poussiere}'),
            ],
            const SizedBox(width: 4),
            Icon(Icons.chevron_right_rounded, size: 20, color: p.texteDiscret),
          ]),
        ),
      ),
    );
  }
}

/// Trop peu de mots pour jouer (moins de 4) : explication gentille et accès aux mots déjà appris.
/// Partie du jour déjà jouée : score du jour et rendez-vous demain.
class _DejaJoue extends StatelessWidget {
  const _DejaJoue({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = questionsPourMots(etat.vocabulaire.length);
    return ListView(padding: const EdgeInsets.fromLTRB(20, 40, 20, 24), children: [
      Center(
        child: Container(
          width: 72,
          height: 72,
          alignment: Alignment.center,
          decoration: BoxDecoration(color: violetMots.withValues(alpha: 0.14), shape: BoxShape.circle),
          child: const Icon(Icons.check_rounded, color: violetMots, size: 38),
        ),
      ),
      const SizedBox(height: 16),
      Text(tr('Partie du jour terminée'),
          textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
      const SizedBox(height: 8),
      Text(trv('{b} sur {t} aujourd’hui', {'b': '${motsEnVrac.dernieresBonnes}', 't': '${motsEnVrac.dernierTotal}'}),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 16, graisse: FontWeight.w700, couleur: violetMots)),
      const SizedBox(height: 14),
      Text(tr('Reviens demain pour une nouvelle partie. Plus tu découvres de mots dans les fiches, plus elle est longue : 1 mot par tranche de 10 mots appris, jusqu’à 5.'),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.45)),
      const SizedBox(height: 8),
      Text(n == 1 ? tr('Demain : 1 mot') : tr('Demain : {n} mots', n: n),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
      const SizedBox(height: 22),
      BoutonJeu(texte: tr('Voir mes mots'), icone: Icons.list_rounded, contour: true, onPressed: () => ouvrirTousLesMots(context)),
    ]);
  }
}

class PeuDeMots extends StatelessWidget {
  final bool compact;
  const PeuDeMots({super.key, this.compact = false});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = etat.vocabulaire.length;
    final contenu = Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Container(
        width: 52,
        height: 52,
        alignment: Alignment.center,
        decoration: BoxDecoration(color: violetMots.withValues(alpha: 0.14), shape: BoxShape.circle),
        child: const Icon(Icons.menu_book_rounded, color: violetMots, size: 26),
      ),
      const SizedBox(height: 12),
      Text(tr('Encore quelques mots à découvrir'),
          style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
      const SizedBox(height: 6),
      Text(tr('Dans les fiches, certains mots sont soulignés : touche-les pour lire leur définition. Ils viennent remplir ce jeu. Il en faut 4 pour jouer.'),
          style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.45)),
      const SizedBox(height: 12),
      SizedBox(width: double.infinity, child: BarreProgres(valeur: n / motsMinimum, couleur: violetMots)),
      const SizedBox(height: 6),
      Text(tr('{n} mots sur 4', n: n), style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
      if (n > 0) ...[
        const SizedBox(height: 12),
        BoutonJeu(texte: tr('Voir mes mots'), icone: Icons.list_rounded, contour: true, onPressed: () => ouvrirTousLesMots(context)),
      ],
    ]);
    if (compact) return contenu;
    return ListView(padding: const EdgeInsets.fromLTRB(16, 16, 16, 32), children: [CarteJeu(child: contenu)]);
  }
}
