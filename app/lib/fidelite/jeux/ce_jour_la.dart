// « Ce jour-là » en quiz (maquette 132, demande de Maxime du 18/12/2026 : « sous forme de quiz,
// au même endroit que le Juste Chiffre »). Un anniversaire de la science, 4 choix, puis l'explication et la source.
// Une seule question par jour (20/12). Interface « Grandes tuiles », sans défilement, depuis le 22/12 (tuiles.dart) :
// la tuile touchée passe au vert ou au rouge, puis l'histoire prend la place des tuiles.

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:intl/intl.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'tuiles.dart';

/// Temps pendant lequel la bonne tuile reste affichée avant l'explication (un appui passe à la suite).
const Duration dureeReponse = Duration(milliseconds: 1300);

/// « il y a 49 ans » (vide si l'année est inconnue ou en cours). Avant notre ère, pas d'an 0 dans le calcul.
String ilYA(QuestionQuiz q, DateTime jour) {
  final annee = q.annee;
  final n = annee == null ? 0 : jour.year - annee - (annee < 0 ? 1 : 0);
  return n > 0 ? tr('il y a {n} ans', n: n) : '';
}

/// Une question du quiz, avec ses 4 choix.
class JeuQuiz extends StatefulWidget {
  final QuestionQuiz question;
  final ReponseQuiz? reponse;
  final void Function(int choix) repondre;
  final DateTime jour;

  /// Sous l'explication : les scores, le bouton du jeu suivant et « Nouvelle question dans… ».
  final List<(String, String)> Function() stats;
  final Widget? boutons;
  final String compteur;
  const JeuQuiz(
      {super.key,
      required this.question,
      this.reponse,
      required this.repondre,
      required this.jour,
      required this.stats,
      this.boutons,
      required this.compteur});

  @override
  State<JeuQuiz> createState() => _JeuQuizState();
}

class _JeuQuizState extends State<JeuQuiz> {
  /// La réponse vient d'être donnée : on montre les tuiles colorées un instant.
  Timer? _montre;

  @override
  void dispose() {
    _montre?.cancel();
    super.dispose();
  }

  void _suite() {
    _montre?.cancel();
    if (mounted) setState(() => _montre = null);
  }

  @override
  Widget build(BuildContext context) {
    final r = widget.reponse;
    return AnimatedSwitcher(
      duration: const Duration(milliseconds: 380),
      child: r == null || _montre != null ? _question(context, r) : _resultat(context, r),
    );
  }

  /// « 5 sept. 1977 » ; années avant notre ère (ex. -585) : « 585 av. J.-C. ».
  String get _date {
    final annee = widget.question.annee;
    final a = annee == null ? '' : (annee < 0 ? ' ${tr('{n} av. J.-C.', n: -annee)}' : ' $annee');
    return '${DateFormat('d MMM', etat.langue).format(widget.jour)}$a';
  }

  Widget _question(BuildContext context, ReponseQuiz? r) {
    final t = widget.question.texte(langueJeux);
    return GestureDetector(
      key: const ValueKey('question'),
      behavior: HitTestBehavior.opaque,
      onTap: r == null ? null : _suite,
      child: QuestionEtTuiles(
        haut: Text(_date, style: police(policeTitres, taille: 36, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.1)),
        hauteurHaut: 42,
        question: insecables(t.question),
        questionMax: 28,
        reponses: [for (final c in t.choix) insecables(c)],
        lettres: true,
        etat: (k) => r == null
            ? EtatTuile.libre
            : k == t.bonne
                ? EtatTuile.juste
                : (k == r.choix ? EtatTuile.faux : EtatTuile.eteint),
        onTap: r != null
            ? null
            : (k) {
                k == t.bonne ? HapticFeedback.lightImpact() : HapticFeedback.mediumImpact();
                setState(() => _montre = Timer(dureeReponse, _suite));
                widget.repondre(k);
              },
      ),
    );
  }

  Widget _resultat(BuildContext context, ReponseQuiz r) {
    final t = widget.question.texte(langueJeux);
    return LayoutBuilder(
      key: const ValueKey('resultat'),
      builder: (context, c) => AjusteHauteur(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
          Verdict(juste: r.juste, texte: r.juste ? tr('Bonne réponse !') : tr('Pas cette fois… voici l’histoire.')),
          const SizedBox(height: 14),
          Text(insecables(t.question),
              textAlign: TextAlign.center,
              style: police(policeTexte, taille: 15.5, graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.3)),
          const SizedBox(height: 14),
          ReponsesDonnees(
              bonne: insecables(t.choix[t.bonne]),
              fausse: r.juste || r.choix < 0 || r.choix >= t.choix.length ? null : insecables(t.choix[r.choix])),
          const SizedBox(height: 12),
          CarteExplication(texte: t.explication, source: widget.question.source),
          if (c.maxHeight >= 480) ...[const SizedBox(height: 12), BandeStats(widget.stats())],
          if (widget.boutons != null) ...[const SizedBox(height: 14), widget.boutons!],
          const SizedBox(height: 10),
          Text(widget.compteur,
              textAlign: TextAlign.center,
              style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: Colors.white.withValues(alpha: .92))),
        ]),
      ),
    );
  }
}
