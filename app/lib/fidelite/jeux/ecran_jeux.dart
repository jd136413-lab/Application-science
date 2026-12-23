// « Le jeu du jour » (maquettes 124 et 132, 18/12/2026) : Le Juste Chiffre et Ce jour-là, ouverts depuis l'onglet
// « Jouer » (20/12) ou un widget de l'écran d'accueil. Une seule question par jour et par jeu.
// Depuis le 22/12 : interface « Grandes tuiles » (tuiles.dart), un écran par jeu, rien ne défile, pub fixe en bas ;
// à la fin, un bouton mène au jeu qui reste à faire.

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
import 'mots_en_vrac.dart';
import 'mots_logique.dart';
import 'tuiles.dart';

/// Ouvre un des deux jeux (0 = Juste Chiffre, 1 = Ce jour-là).
void ouvrirJeux(BuildContext context, [int onglet = 0]) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranJeux(onglet: onglet)));

/// Rose du point « à jouer » (onglet Jouer, tuiles des jeux ; le même que les pastilles de l'appli).
const Color roseJeux = Color(0xFFFF5A8A);

/// Le jeu du jour qui reste à faire (nom, écran), ou null.
(String, Widget)? jeuQuiReste() => jeux.chiffreDuJour != null && jeux.partieDuJour == null
    ? (tr('Le Juste Chiffre'), const EcranJeux())
    : jeux.quizDuJour != null && jeux.reponseDuJour == null
        ? (tr('Ce jour-là'), const EcranJeux(onglet: 1))
        : motsEnVrac.charge && motsEnVrac.resteAJouer
            ? (tr('Mots en vrac'), const EcranMotsEnVrac())
            : null;

/// Bouton vers le jeu qui reste à faire, à la place de l'écran ouvert ; null si tout est joué.
Widget? boutonJeuSuivant(BuildContext context, CouleursJeu couleurs) {
  final reste = jeuQuiReste();
  if (reste == null) return null;
  final (nom, ecran) = reste;
  return BoutonTuile(
    texte: nom,
    icone: Icons.play_arrow_rounded,
    couleur: couleurs.pour(context).bouton,
    onPressed: () => Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => ecran)),
  );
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
  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
    motsEnVrac.assurerCharge();
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([jeux, motsEnVrac, etat]),
        builder: (context, _) => widget.onglet == 0 ? _chiffre(context) : _quiz(context),
      );

  Widget _attente(String sinon) => jeux.charge
      ? Center(child: PasDeQuestion(sinon))
      : const Center(child: CircularProgressIndicator(color: Colors.white));

  Widget _chiffre(BuildContext context) {
    final q = jeux.chiffreDuJour;
    final maintenant = jeux.maintenant();
    final partie = jeux.partieDuJour;
    final suivant = boutonJeuSuivant(context, couleursChiffre);
    return CadreJeu(
      couleurs: couleursChiffre,
      titre: tr('Le Juste Chiffre'),
      droite: q == null ? null : DifficulteChiffre(q.difficulte),
      child: q == null
          ? _attente(tr('Pas de défi aujourd’hui. Reviens demain !'))
          : JeuChiffre(
              key: ValueKey('jour-${q.id}'),
              question: q,
              dejaJoue: partie?.id == q.id ? partie : null,
              jouer: (v) => jeux.jouerChiffre(q, v),
              surTitre: DateFormat('d MMMM', etat.langue).format(maintenant),
              stats: () {
                final s = jeux.statsChiffre;
                return [
                  (ecrireNombre(s.moyenne, langueJeux), tr('Moyenne')),
                  ('${s.meilleur}', tr('Meilleur')),
                  ('${s.joues}', tr('Jours joués')),
                  ('${s.serie}', tr('Jours d’affilée')),
                ];
              },
              boutons: Row(children: [
                Expanded(
                  child: Builder(
                    builder: (context) => BoutonTuile(
                      texte: suivant == null ? tr('Partager mon résultat') : tr('Partager'),
                      icone: Icons.ios_share_rounded,
                      couleur: couleursChiffre.pour(context).bouton,
                      discret: suivant != null,
                      onPressed: () => partagerResultat(jeux.numeroDefi, jeux.partieDuJour?.points ?? 0, q.texte(langueJeux).question),
                    ),
                  ),
                ),
                if (suivant != null) ...[const SizedBox(width: 10), Expanded(child: suivant)],
              ]),
              compteur: trv('Nouveau défi dans {temps}', {'temps': avantDemain(maintenant)}),
            ),
    );
  }

  Widget _quiz(BuildContext context) {
    final q = jeux.quizDuJour;
    final maintenant = jeux.maintenant();
    final r = jeux.reponseDuJour;
    final depuis = q == null ? '' : ilYA(q, maintenant);
    return CadreJeu(
      couleurs: couleursJour,
      titre: tr('Ce jour-là'),
      droite: depuis.isEmpty
          ? null
          : Text(depuis, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: Colors.white)),
      child: q == null
          ? _attente(tr('Pas de défi aujourd’hui. Reviens demain !'))
          : JeuQuiz(
              key: ValueKey(q.id),
              question: q,
              reponse: r?.id == q.id ? r : null,
              repondre: (i) => jeux.repondreQuiz(q, i, langueJeux),
              stats: () {
                final s = jeux.statsQuiz;
                return [
                  ('${s.justes}/${s.joues}', tr('Bonnes réponses')),
                  ('${s.joues}', tr('Jours joués')),
                  ('${s.serie}', tr('Jours d’affilée')),
                ];
              },
              boutons: boutonJeuSuivant(context, couleursJour),
              compteur: trv('Nouvelle question dans {temps}', {'temps': avantDemain(maintenant)}),
            ),
    );
  }
}

/// Partage du résultat façon Wordle : la question (chacun a la sienne), le score et des carrés de couleur, jamais la réponse.
Future<void> partagerResultat(int numero, int points, String question) async {
  await SharePlus.instance.share(ShareParams(text: texteResultat(numero, points, question)));
}

String texteResultat(int numero, int points, String question) {
  final pleins = (points / 20).round().clamp(0, 5);
  final carre = points >= 80 ? '🟩' : (points >= 50 ? '🟨' : '🟧');
  return '${tr('NovaSTEM · Le Juste Chiffre n° {n}', n: numero)}\n'
      '$question\n'
      '🎯 $points/100  ${carre * pleins}${'⬜' * (5 - pleins)}\n'
      '${tr('Et toi, tu dirais combien ?')}\n$lienWeb';
}
