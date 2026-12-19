// « Ce jour-là » en quiz (maquette 132, demande de Maxime du 18/12/2026 : « sous forme de quiz,
// au même endroit que le Juste Chiffre »). Un anniversaire de la science, 4 choix, la réponse
// en couleur douce (vert / rose), l'explication et la source ; une question bonus s'il y en a une.

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:intl/intl.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';

/// Une question du quiz, avec ses 4 choix.
class JeuQuiz extends StatefulWidget {
  final QuestionQuiz question;
  final ReponseQuiz? reponse;
  final void Function(int choix) repondre;
  final DateTime jour;
  final bool bonus;
  const JeuQuiz({super.key, required this.question, this.reponse, required this.repondre, required this.jour, this.bonus = false});

  @override
  State<JeuQuiz> createState() => _JeuQuizState();
}

class _JeuQuizState extends State<JeuQuiz> {
  /// Réponse donnée pendant cette visite : l'explication apparaît avec une animation.
  bool _anime = false;

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final q = widget.question;
    final t = q.texte(langueJeux);
    final r = widget.reponse;
    final ocre = ocreJeu(context);
    final annee = q.annee;
    // Années avant notre ère (ex. -585) : « 585 av. J.-C. », et pas d'an 0 dans le calcul de l'écart.
    final anneeTexte = annee == null ? '' : (annee < 0 ? ' ${tr('{n} av. J.-C.', n: -annee)}' : ' $annee');
    final ecartAns = annee == null ? 0 : widget.jour.year - annee - (annee < 0 ? 1 : 0);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (!widget.bonus)
        Padding(
          padding: const EdgeInsets.only(left: 4, bottom: 2),
          child: Wrap(crossAxisAlignment: WrapCrossAlignment.end, spacing: 10, children: [
            Text(
              '${DateFormat('d MMM', etat.langue).format(widget.jour)}$anneeTexte',
              style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: ocre, hauteur: 1.1),
            ),
            if (annee != null && ecartAns > 0)
              Padding(
                padding: const EdgeInsets.only(bottom: 6),
                child: Text(tr('il y a {n} ans', n: ecartAns),
                    style: police(policeTexte, taille: 14, couleur: p.texteDiscret)),
              ),
          ]),
        )
      else
        Padding(
          padding: const EdgeInsets.only(left: 4, bottom: 8),
          child: Row(children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
              decoration: BoxDecoration(color: ocre.withValues(alpha: 0.15), borderRadius: BorderRadius.circular(8)),
              child: Text(tr('Bonus').toUpperCase(),
                  style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: ocre).copyWith(letterSpacing: 1.1)),
            ),
            if (annee != null) ...[
              const SizedBox(width: 8),
              Text('$annee', style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: ocre)),
            ],
          ]),
        ),
      const SizedBox(height: 10),
      CarteJeu(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          LigneFamille(q.famille),
          const SizedBox(height: 12),
          Text(insecables(t.question),
              style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.25)),
        ]),
      ),
      const SizedBox(height: 12),
      for (var i = 0; i < t.choix.length; i++)
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: _Choix(
            lettre: String.fromCharCode(65 + i),
            texte: insecables(t.choix[i]),
            etat: r == null
                ? _EtatChoix.libre
                : i == t.bonne
                    ? _EtatChoix.juste
                    : i == r.choix
                        ? _EtatChoix.faux
                        : _EtatChoix.eteint,
            onTap: r != null
                ? null
                : () {
                    HapticFeedback.selectionClick();
                    setState(() => _anime = true);
                    widget.repondre(i);
                  },
          ),
        ),
      if (r != null)
        TweenAnimationBuilder<double>(
          tween: Tween(begin: _anime ? 0 : 1, end: 1),
          duration: const Duration(milliseconds: 500),
          curve: Curves.easeOutCubic,
          builder: (context, a, enfant) =>
              Opacity(opacity: a, child: Transform.translate(offset: Offset(0, 14 * (1 - a)), child: enfant)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            const SizedBox(height: 4),
            Row(children: [
              Icon(r.juste ? Icons.check_circle_rounded : Icons.info_rounded,
                  color: r.juste ? vertJuste : p.texteDiscret, size: 22),
              const SizedBox(width: 8),
              Expanded(
                child: Text(r.juste ? tr('Bonne réponse !') : tr('Pas cette fois… voici l’histoire.'),
                    style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
              ),
            ]),
            const SizedBox(height: 10),
            CarteExplication(texte: t.explication, source: q.source),
          ]),
        ),
    ]);
  }
}

enum _EtatChoix { libre, juste, faux, eteint }

class _Choix extends StatelessWidget {
  final String lettre, texte;
  final _EtatChoix etat;
  final VoidCallback? onTap;
  const _Choix({required this.lettre, required this.texte, required this.etat, this.onTap});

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
                child: Text(texte,
                    style: police(policeTexte, taille: 15, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.3)),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}
