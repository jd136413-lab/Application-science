// « Ce jour-là » en quiz (maquette 132, demande de Maxime du 18/12/2026 : « sous forme de quiz,
// au même endroit que le Juste Chiffre »). Une date de l'histoire des sciences, 4 choix, puis l'explication et la source.
// La date n'est écrite que dans la question, en jaune (Maxime, 23/12 : elle était répétée au-dessus).
// Une seule question par jour (20/12). Interface « Grandes tuiles », sans défilement, depuis le 22/12 (tuiles.dart) :
// la tuile touchée passe au vert ou au rouge, puis l'histoire prend la place des tuiles.

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'chrono.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';
import 'tuiles.dart';

/// Temps pendant lequel la bonne tuile reste affichée avant l'explication (un appui passe à la suite).
const Duration dureeReponse = Duration(milliseconds: 1300);

/// « il y a 49 ans » (vide si l'année est inconnue ou en cours). Avant notre ère, pas d'an 0 dans le calcul.
String ilYA(QuestionQuiz q, DateTime jour) {
  final annee = q.annee, mois = q.mois ?? 1;
  final pasEncore = mois > jour.month || (mois == jour.month && (q.jour ?? 1) > jour.day); // l'anniversaire est à venir
  final n = annee == null ? 0 : jour.year - annee - (annee < 0 ? 1 : 0) - (pasEncore ? 1 : 0);
  return n > 0 ? tr('il y a {n} ans', n: n) : '';
}

/// La date écrite dans une question, dans toutes les langues : « 5 de septiembre de 1977 », « 1977年9月5日 »…
RegExp get dateDansQuestion => switch (etat.langue) {
      'fr' || 'en' => _dateFrEn,
      'zh' || 'ja' => _dateChiffres,
      'ko' => _dateCoreen,
      'vi' => _dateVietnamien,
      _ => _dateMots,
    };
final RegExp _dateChiffres = RegExp(r'(?:公元前|紀元前|前)?\d+年\d+月\d+日'),
    _dateCoreen = RegExp(r'(?:기\u2060?원\u2060?전 )?\d+\u2060?년 \d+\u2060?월 \d+\u2060?일'),
    _dateVietnamien = RegExp(r'\d+ tháng \d+ năm \d+(?: TCN)?'),
    _dateMots = RegExp(
        r'\d{1,2}\.?[ \u00A0](?:de[ \u00A0])?\p{L}[\p{L}\p{M}]+,?[ \u00A0](?:de[ \u00A0]|سنة[ \u00A0]|عام[ \u00A0])?\d{2,4}',
        unicode: true);

/// « 5 septembre 1977 », « 25 mai de l’an 240 av. J.-C. », « 5 September 1977 ».
final RegExp _dateFrEn = RegExp(
    r'\d+(?:er)?[ \u00A0](?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre'
    r'|January|February|March|April|May|June|July|August|September|October|November|December)'
    r'(?:[ \u00A0]de l’an)?[ \u00A0]\d+(?:[ \u00A0](?:av\.[ \u00A0]J\.-C\.|BC))?');

/// Une question du quiz, avec ses 4 choix.
class JeuQuiz extends StatefulWidget {
  final QuestionQuiz question;
  final ReponseQuiz? reponse;
  final void Function(int choix) repondre;

  /// Sous l'explication : les scores, le bouton du jeu suivant et « Nouvelle question dans… ».
  final List<(String, String)> Function() stats;
  final Widget? boutons;
  final String compteur;
  const JeuQuiz(
      {super.key,
      required this.question,
      this.reponse,
      required this.repondre,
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
  void didUpdateWidget(JeuQuiz ancien) {
    super.didUpdateWidget(ancien);
    // temps écoulé : la bonne réponse se montre un instant, comme après un choix
    if (ancien.reponse == null && widget.reponse != null && _montre == null) {
      HapticFeedback.mediumImpact();
      _montre = Timer(dureeReponse, _suite);
    }
  }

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

  Widget _question(BuildContext context, ReponseQuiz? r) {
    final t = widget.question.texte(langueJeux);
    return GestureDetector(
      key: const ValueKey('question'),
      behavior: HitTestBehavior.opaque,
      onTap: r == null ? null : _suite,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        SizedBox(height: Chrono.hauteur, child: r == null ? Chrono(jeu: MemoireJeux.jeuQuiz, question: widget.question.id) : null),
        const SizedBox(height: 8),
        Expanded(
          child: QuestionEtTuiles(
            question: insecables(t.question),
            questionMax: 32,
            accent: dateDansQuestion,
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
        ),
      ]),
    );
  }

  Widget _resultat(BuildContext context, ReponseQuiz r) {
    final t = widget.question.texte(langueJeux);
    return LayoutBuilder(
      key: const ValueKey('resultat'),
      builder: (context, c) => AjusteHauteur(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
          Verdict(juste: r.juste, texte: r.juste ? tr('Bonne réponse !') : (r.choix < 0 ? tr('Temps écoulé ! Voici l’histoire.') : tr('Pas cette fois… voici l’histoire.'))),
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
