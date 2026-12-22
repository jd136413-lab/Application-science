// Écran du jeu de vocabulaire « Mots en vrac » (20/12/2026) : une partie de 5 questions avec les mots
// appris dans les fiches. Barre des 5 questions en haut (vert / rouge), série de bonnes réponses, puis
// l'écran de fin (score, mots maîtrisés). Interface « Grandes tuiles » depuis le 22/12 (tuiles.dart) : rien ne défile.
// Règles et mémoire : mots_logique.dart.

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../etat.dart';
import '../../fils.dart' show filsAvancees;
import '../../langues.dart';
import '../../texte_article.dart';
import '../../vocabulaire.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import '../ecran_tableau.dart' show BarreProgres;
import '../habitude.dart';
import 'ce_jour_la.dart' show dureeReponse;
import 'ecran_jeux.dart' show boutonJeuSuivant;
import 'jeux_commun.dart';
import 'mots_logique.dart';
import 'tuiles.dart';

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
  int? _choix; // réponse touchée pour la question en cours (-1 : mot écrit faux)
  String? _texteEcrit;
  int _suite = 0;
  ResultatPartie? _fin;
  Timer? _montre; // la réponse vient d'être donnée : on montre les tuiles colorées un instant
  final Set<String> _demandes = {}; // textes dont la traduction est demandée

  @override
  void initState() {
    super.initState();
    motsEnVrac.assurerCharge().then((_) {
      // Une seule partie par jour (20/12) : déjà jouée → écran « À demain ».
      if (mounted && !motsEnVrac.joueAujourdhui) _nouvellePartie();
      if (mounted) setState(() {});
    });
  }

  @override
  void dispose() {
    _montre?.cancel();
    super.dispose();
  }

  /// Un mot ou une définition (écrits en français) dans la langue de l'app ; traduits par le téléphone s'il le faut.
  String _lu(String texte) {
    final pret = traductionImmediate(texte);
    if (pret == null && _demandes.add(texte)) {
      traduireMot(texte).then((_) {
        if (mounted) setState(() {});
      }, onError: (_) {}); // pas de traduction : le texte reste en français
    }
    return pret ?? texte;
  }

  void _suiteReponse() {
    _montre?.cancel();
    if (mounted) setState(() => _montre = null);
  }

  void _nouvellePartie() => setState(() {
        _questions = motsEnVrac.nouvellePartie(etat.vocabulaire, reserve: _motsDesFiches(), langue: etat.langue);
        _reponses.clear();
        _choix = null;
        _texteEcrit = null;
        _suite = 0;
        _fin = null;
      });

  /// Mots expliqués dans toutes les fiches du fil gardé sur le téléphone : de meilleures mauvaises réponses.
  List<MotAppris> _motsDesFiches() => [
        for (final fil in filsAvancees.fils.values)
          for (final a in fil)
            for (final m in a.mots)
              MotAppris(
                  mot: m.mot,
                  definition: m.definition,
                  idAvancee: a.id,
                  titreAvancee: a.titre,
                  famille: a.famille,
                  appris: a.publieLe,
                  statut: 'nouveau'),
      ];

  int get _i => _reponses.length;

  void _repondre(int k) {
    if (_choix != null) return;
    final juste = k == _questions[_i].bonne;
    juste ? HapticFeedback.lightImpact() : HapticFeedback.mediumImpact();
    setState(() {
      _choix = k;
      _suite = juste ? _suite + 1 : 0;
      if (_questions[_i].aEcrire == null) _montre = Timer(dureeReponse, _suiteReponse);
    });
  }

  /// Mot écrit au clavier ([texte] null : « Je ne sais pas »).
  void _ecrire(String? texte) {
    final q = _questions[_i];
    _texteEcrit = texte?.trim();
    FocusScope.of(context).unfocus();
    _repondre(texte != null && motEcritJuste(texte, q.aEcrire!) ? q.bonne : -1);
  }

  void _suivante() {
    final juste = _choix == _questions[_i].bonne;
    setState(() {
      _reponses.add(juste);
      _choix = null;
      _texteEcrit = null;
      if (_reponses.length == _questions.length) _fin = motsEnVrac.terminer(_questions, _reponses);
    });
  }

  @override
  Widget build(BuildContext context) {
    final enJeu = motsEnVrac.charge && _fin == null && _questions.isNotEmpty;
    return CadreJeu(
      couleurs: couleursMots,
      titre: tr('Mots en vrac'),
      droite: enJeu ? _PastilleSuite(suite: _suite) : null,
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        if (enJeu || _fin != null) ...[
          _BarreQuestions(
              reponses: _fin != null
                  ? [for (final d in _fin!.detail) d.$2]
                  : [..._reponses, if (_choix != null) _choix == _questions[_i].bonne],
              total: _fin?.total ?? _questions.length,
              enCours: _fin != null ? -1 : _i),
          const SizedBox(height: 12),
        ],
        Expanded(
          child: AnimatedSwitcher(
            duration: const Duration(milliseconds: 320),
            switchInCurve: Curves.easeOutCubic,
            child: !motsEnVrac.charge
                ? const Center(child: CircularProgressIndicator(color: Colors.white))
                : _fin == null && motsEnVrac.joueAujourdhui
                    ? const _DejaJoue(key: ValueKey('deja'))
                    : _questions.isEmpty
                        ? const PeuDeMots(key: ValueKey('peu'))
                        : _fin != null
                            ? _EcranFin(key: const ValueKey('fin'), resultat: _fin!, lu: _lu)
                            : _choix == null || _montre != null
                                ? _question(context)
                                : _reponse(context),
          ),
        ),
      ]),
    );
  }

  String _definition(MotAppris m) => _lu(definitionSansMot(m, famille: etat.langue == 'fr'));

  Widget _question(BuildContext context) {
    final q = _questions[_i];
    final consigne = PastilleJeu(q.aEcrire != null
        ? tr('Écris le mot')
        : (q.depuisDefinition ? tr('Quel mot correspond ?') : tr('Que veut dire ce mot ?')));
    final enonce = q.depuisDefinition ? _definition(q.mot) : _lu(q.mot.mot);
    final cle = ValueKey('q$_i-${q.mot.mot}');
    if (q.aEcrire != null) {
      return _MotAEcrire(key: cle, mot: q.aEcrire!, consigne: consigne, definition: enonce, onReponse: _ecrire);
    }
    return GestureDetector(
      key: cle,
      behavior: HitTestBehavior.opaque,
      onTap: _choix == null ? null : _suiteReponse,
      child: QuestionEtTuiles(
        haut: consigne,
        question: enonce,
        questionMax: q.depuisDefinition ? 28 : 40,
        reponses: [for (final m in q.choix) q.depuisDefinition ? _lu(m.mot) : _definition(m)],
        reponseMax: q.depuisDefinition ? 20 : 16,
        graisse: q.depuisDefinition ? FontWeight.w700 : FontWeight.w600,
        etat: (k) => _choix == null
            ? EtatTuile.libre
            : k == q.bonne
                ? EtatTuile.juste
                : (k == _choix ? EtatTuile.faux : EtatTuile.eteint),
        onTap: _choix != null ? null : _repondre,
      ),
    );
  }

  /// Après la réponse : le mot, sa définition, et le bouton pour continuer.
  Widget _reponse(BuildContext context) {
    final p = palette(context);
    final q = _questions[_i];
    final juste = _choix == q.bonne;
    final mot = q.aEcrire ?? _lu(q.mot.mot);
    final ecrit = _texteEcrit;
    final String? fausse = juste
        ? null
        : q.aEcrire != null
            ? (ecrit == null || ecrit.isEmpty ? null : ecrit)
            : (_choix! >= 0 ? (q.depuisDefinition ? _lu(q.choix[_choix!].mot) : _definition(q.choix[_choix!])) : null);
    final derniere = _i + 1 >= _questions.length;
    return Column(key: ValueKey('r$_i'), crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Expanded(
        child: AjusteHauteur(
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
            Verdict(
                juste: juste,
                texte: juste ? (_suite >= 3 ? tr('{n} d’affilée !', n: _suite) : tr('Bien vu !')) : tr('Ce mot reviendra bientôt.')),
            const SizedBox(height: 18),
            ReponsesDonnees(bonne: q.depuisDefinition ? mot : _definition(q.mot), fausse: fausse),
            const SizedBox(height: 14),
            CarteJeu(
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                LigneFamille(q.mot.famille),
                const SizedBox(height: 10),
                Text(mot, style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
                if (q.depuisDefinition) ...[
                  const SizedBox(height: 6),
                  Text(_lu(q.mot.definition), style: police(policeTexte, taille: 15.5, couleur: p.texte, hauteur: 1.4)),
                ],
              ]),
            ),
          ]),
        ),
      ),
      const SizedBox(height: 14),
      BoutonTuile(
        texte: derniere ? tr('Voir mon score') : tr('Suivante'),
        icone: derniere ? Icons.flag_rounded : Icons.arrow_forward_rounded,
        couleur: couleursMots.pour(context).bouton,
        onPressed: _suivante,
      ),
    ]);
  }
}

/// Pastille de série (flamme + nombre de bonnes réponses d'affilée), en haut à droite.
class _PastilleSuite extends StatelessWidget {
  final int suite;
  const _PastilleSuite({required this.suite});

  @override
  Widget build(BuildContext context) {
    final active = suite >= 2;
    return AnimatedContainer(
      duration: const Duration(milliseconds: 250),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: active ? .95 : .18),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.local_fire_department_rounded, size: 18, color: active ? const Color(0xFFF26A0A) : Colors.white),
        const SizedBox(width: 4),
        AnimatedSwitcher(
          duration: const Duration(milliseconds: 250),
          transitionBuilder: (e, a) => ScaleTransition(scale: a, child: e),
          child: Text('$suite',
              key: ValueKey(suite),
              style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: active ? const Color(0xFF17161F) : Colors.white)),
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
                  ? (reponses[k] ? const Color(0xFF4FE3AF) : const Color(0xFFFF8EA2))
                  : Colors.white.withValues(alpha: k == enCours ? 1 : .28),
            ),
          ),
        ),
      ],
    ]);
  }
}

/// Mot à écrire soi-même : première lettre et nombre de lettres pour aider, sans les propositions du clavier.
/// Tout tient au-dessus du clavier (la pub reste dessous).
class _MotAEcrire extends StatefulWidget {
  final String mot, definition;
  final Widget consigne;
  final ValueChanged<String?> onReponse;
  const _MotAEcrire({super.key, required this.mot, required this.consigne, required this.definition, required this.onReponse});

  @override
  State<_MotAEcrire> createState() => _MotAEcrireState();
}

class _MotAEcrireState extends State<_MotAEcrire> {
  final TextEditingController _saisie = TextEditingController();

  @override
  void initState() {
    super.initState();
    _saisie.addListener(() => setState(() {}));
  }

  @override
  void dispose() {
    _saisie.dispose();
    super.dispose();
  }

  void _valider() {
    if (motSimple(_saisie.text).isNotEmpty) widget.onReponse(_saisie.text);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = motSimple(widget.mot).length;
    final couleur = couleursMots.pour(context).bouton;
    final bord = OutlineInputBorder(borderRadius: BorderRadius.circular(20), borderSide: BorderSide.none);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Expanded(child: HautCentre(haut: widget.consigne, hauteurHaut: 30, question: widget.definition, max: 26)),
      const SizedBox(height: 10),
      Text(trv('Commence par « {a} » · {n} lettres', {'a': widget.mot.characters.first.toUpperCase(), 'n': '$n'}),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 14.5, graisse: FontWeight.w700, couleur: Colors.white)),
      const SizedBox(height: 8),
      TextField(
        controller: _saisie,
        autofocus: true,
        autocorrect: false,
        enableSuggestions: false,
        maxLength: 40,
        textAlign: TextAlign.center,
        textInputAction: TextInputAction.done,
        onSubmitted: (_) => _valider(),
        style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte),
        decoration: InputDecoration(
          counterText: '',
          filled: true,
          fillColor: p.carte,
          hintText: tr('Ta réponse'),
          hintStyle: police(policeTexte, taille: 18, couleur: p.texteDiscret),
          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 13),
          enabledBorder: bord,
          focusedBorder: bord,
        ),
      ),
      const SizedBox(height: 10),
      Row(children: [
        Expanded(
            child: BoutonTuile(texte: tr('Je ne sais pas'), couleur: couleur, discret: true, onPressed: () => widget.onReponse(null))),
        const SizedBox(width: 10),
        Expanded(
          child: BoutonTuile(
              texte: tr('Valider'),
              icone: Icons.check_rounded,
              couleur: couleur,
              onPressed: motSimple(_saisie.text).isEmpty ? null : _valider),
        ),
      ]),
    ]);
  }
}

/// Fin de partie : score, phrase, atomes gagnés, mots maîtrisés, détail des 5 mots, « Rejouer ».
class _EcranFin extends StatelessWidget {
  final ResultatPartie resultat;
  final String Function(String) lu;
  const _EcranFin({super.key, required this.resultat, required this.lu});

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
        final mots = etat.vocabulaire;
        final maitrises = motsEnVrac.maitrisesParmi(mots);
        final suivant = boutonJeuSuivant(context, couleursMots);
        final blanc = Colors.white.withValues(alpha: .92);
        return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Expanded(
            child: AjusteHauteur(
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
                TweenAnimationBuilder<double>(
                  tween: Tween(begin: 0, end: r.bonnes.toDouble()),
                  duration: const Duration(milliseconds: 700),
                  curve: Curves.easeOutCubic,
                  builder: (context, v, _) => Text.rich(
                    textAlign: TextAlign.center,
                    TextSpan(children: [
                      TextSpan(text: '${v.round()}', style: police(policeTitres, taille: 76, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)),
                      TextSpan(text: ' / ${r.total}', style: police(policeTitres, taille: 32, graisse: FontWeight.w800, couleur: blanc)),
                    ]),
                  ),
                ),
                const SizedBox(height: 6),
                Text(phrase,
                    textAlign: TextAlign.center,
                    style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.2)),
                if (r.meilleureSuite >= 3) ...[
                  const SizedBox(height: 4),
                  Text(tr('{n} bonnes réponses d’affilée', n: r.meilleureSuite),
                      textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: blanc)),
                ],
                const SizedBox(height: 18),
                CarteJeu(
                  padding: const EdgeInsets.fromLTRB(16, 6, 16, 6),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    for (var k = 0; k < r.detail.length; k++) ...[
                      if (k > 0) Divider(height: 1, color: p.bordure),
                      Padding(
                        padding: const EdgeInsets.symmetric(vertical: 10),
                        child: Row(children: [
                          Icon(r.detail[k].$2 ? Icons.check_circle_rounded : Icons.cancel_rounded,
                              size: 21, color: r.detail[k].$2 ? vertJuste : rougeDoux),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(lu(r.detail[k].$1.mot),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: police(policeTexte, taille: 15.5, graisse: FontWeight.w700, couleur: p.texte)),
                          ),
                          _PointsMaitrise(n: motsEnVrac.suiviDe(r.detail[k].$1).suite),
                        ]),
                      ),
                    ],
                  ]),
                ),
                const SizedBox(height: 12),
                CarteJeu(
                  padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    Row(children: [
                      Expanded(child: SurTitre(tr('Mots maîtrisés'))),
                      Text('$maitrises/${mots.length}', style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte)),
                    ]),
                    const SizedBox(height: 8),
                    BarreProgres(valeur: mots.isEmpty ? 0 : maitrises / mots.length, couleur: violetMots),
                    const SizedBox(height: 6),
                    Text(
                        r.nouveauxMaitrises.isNotEmpty
                            ? '${tr('Nouveaux mots maîtrisés :')} ${r.nouveauxMaitrises.map(lu).join(', ')}'
                            : tr('Un mot trouvé 3 fois de suite est maîtrisé.'),
                        style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                  ]),
                ),
                const SizedBox(height: 12),
                Text(tr('Prochaine partie demain, avec d’autres mots.'),
                    textAlign: TextAlign.center, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w600, couleur: blanc)),
              ]),
            ),
          ),
          const SizedBox(height: 14),
          suivant ??
              BoutonTuile(
                  texte: tr('Terminer'), couleur: couleursMots.pour(context).bouton, onPressed: () => Navigator.of(context).maybePop()),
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

/// Trop peu de mots pour jouer (moins de 4) : explication gentille et accès aux mots déjà appris.
/// Partie du jour déjà jouée : score du jour et rendez-vous demain.
class _DejaJoue extends StatelessWidget {
  const _DejaJoue({super.key});

  @override
  Widget build(BuildContext context) {
    final suivant = boutonJeuSuivant(context, couleursMots);
    final blanc = Colors.white.withValues(alpha: .92);
    final n = questionsPourMots(etat.vocabulaire.length);
    return AjusteHauteur(
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
      Center(
        child: Container(
          width: 72,
          height: 72,
          alignment: Alignment.center,
          decoration: BoxDecoration(color: Colors.white.withValues(alpha: .18), shape: BoxShape.circle),
          child: const Icon(Icons.check_rounded, color: Colors.white, size: 38),
        ),
      ),
      const SizedBox(height: 16),
      Text(tr('Partie du jour terminée'),
          textAlign: TextAlign.center, style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: Colors.white)),
      const SizedBox(height: 8),
      Text(trv('{b} sur {t} aujourd’hui', {'b': '${motsEnVrac.dernieresBonnes}', 't': '${motsEnVrac.dernierTotal}'}),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 16, graisse: FontWeight.w700, couleur: Colors.white)),
      const SizedBox(height: 14),
      Text(tr('Reviens demain pour une nouvelle partie. Plus tu découvres de mots dans les fiches, plus elle est longue : 1 mot par tranche de 10 mots appris, jusqu’à 5.'),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 14, couleur: blanc, hauteur: 1.45)),
      const SizedBox(height: 8),
      Text(n == 1 ? tr('Demain : 1 mot') : tr('Demain : {n} mots', n: n),
          textAlign: TextAlign.center, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: Colors.white)),
      const SizedBox(height: 22),
      BoutonTuile(
          texte: tr('Voir mes mots'),
          icone: Icons.list_rounded,
          couleur: couleursMots.pour(context).bouton,
          discret: suivant != null,
          onPressed: () => ouvrirTousLesMots(context)),
      if (suivant != null) ...[const SizedBox(height: 10), suivant],
    ]),
    );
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
    return AjusteHauteur(child: CarteJeu(child: contenu));
  }
}
