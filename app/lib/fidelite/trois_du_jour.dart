// « Les 3 du jour » et « Tu es à jour ✓ » (maquette 121, 19/12/2026).
//
// Chaque jour, 3 fiches choisies pour la personne : les plus importantes du jour dans ses domaines,
// de familles variées, pas encore lues au moment du choix. Une seule sélection pour Sciences et
// Technologies. Jour pauvre : on complète avec les 7 derniers jours. Le choix est figé pour la
// journée (gardé sur le téléphone). Une dose finie : quand les 3 sont lues, la rubrique se replie
// en une ligne discrète « Tu es à jour ✓ » avec Nova.
//
// Point d'accroche : troisDuJour() (aussi pour le widget Android de l'écran d'accueil).

import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../detail.dart';
import '../etat.dart';
import '../fils.dart';
import '../langues.dart';
import '../modele.dart';
import '../reglages.dart';
import '../stats.dart';
import '../texte_article.dart';
import '../widgets.dart';
import 'habitude.dart';
import 'journal.dart';
import 'nova.dart';
import 'parcours.dart';
import 'serie.dart';
import 'tableau_periodique.dart';

const Color _vert = Color(0xFF12A37F);

/// Les 3 du jour : le jour (2026-12-19) et les fiches, dans l'ordre.
class TroisDuJour {
  final String jour;
  final List<Avancee> fiches;
  const TroisDuJour(this.jour, this.fiches);

  int get lues => fiches.where((a) => etat.estLue(a.id)).length;
  bool get fini => fiches.isNotEmpty && lues == fiches.length;
}

/// Choisit les 3 fiches parmi [pool] (règles en tête de fichier). Fonction pure (testée).
List<Avancee> choisirTrois(List<Avancee> pool, DateTime maintenant, bool Function(String id) estLue) {
  final candidats = parImportance(pool.where((a) => !estLue(a.id)).toList());
  bool duJour(Avancee a) => maintenant.difference(a.ajouteLe ?? a.publieLe).inHours < 24;
  bool deLaSemaine(Avancee a) => maintenant.difference(a.ajouteLe ?? a.publieLe).inDays < 7;
  final choix = <Avancee>[];
  final familles = <String>{};
  void passe(bool Function(Avancee) garder, {required bool varie}) {
    for (final a in candidats) {
      if (choix.length >= 3) return;
      if (!garder(a) || choix.any((x) => x.id == a.id)) continue;
      if (varie && familles.contains(a.famille)) continue;
      choix.add(a);
      familles.add(a.famille);
    }
  }

  passe(duJour, varie: true); // les plus importantes du jour, une par famille
  passe(deLaSemaine, varie: true); // jour pauvre : la semaine, d'autres familles
  passe(duJour, varie: false); // puis sans se soucier des familles
  passe(deLaSemaine, varie: false);
  return choix;
}

bool get _filsPrets =>
    filsAvancees.fils.isNotEmpty &&
    ['science', 'tech'].every((f) => filsAvancees.fils.containsKey(f) || filsAvancees.erreurs.containsKey(f));

/// Les 3 du jour (choisies une fois par jour, puis figées). null tant que les fiches ne sont pas chargées.
TroisDuJour? troisDuJour() {
  final jour = cleJour(journal.maintenant());
  final tout = [...?filsAvancees.fils['science'], ...?filsAvancees.fils['tech']];
  if (habitude.troisJour == jour && habitude.troisIds.isNotEmpty) {
    final parId = {for (final a in tout) a.id: a};
    final l = [for (final id in habitude.troisIds) if (parId[id] != null) parId[id]!];
    return l.isEmpty && !_filsPrets ? null : TroisDuJour(jour, l);
  }
  if (!_filsPrets || !habitude.charge) return null;
  final pool = tout
      .where((a) => !etat.estMasquee(a) && (etat.domaines.isEmpty || etat.domaines.contains(a.famille)))
      .toList();
  final choix = choisirTrois(pool, journal.maintenant(), etat.estLue);
  if (choix.isNotEmpty) habitude.fixerTrois(jour, [for (final a in choix) a.id]);
  return TroisDuJour(jour, choix);
}

/// Après une lecture : les 3 du jour sont-elles toutes lues ? → journal 'trois_fini' (une fois par jour).
void verifierTroisFini(Avancee? derniere) {
  if (habitude.troisJour != cleJour(journal.maintenant()) || habitude.troisIds.isEmpty) return;
  if (journal.aujourdhui('trois_fini') > 0) return;
  final lues = habitude.troisIds.every((id) => etat.estLue(id) || id == derniere?.id);
  if (lues) journal.noter('trois_fini');
}

/// Bouton « Jouer au jeu du jour » de l'écran de fin : à brancher par la partie jeux (null = caché).
void Function(BuildContext context)? ouvrirJeuDuJour;

/// Ouvre la fiche [i] des 3 du jour ; on glisse ensuite vers les suivantes, puis l'écran de fin.
void ouvrirTroisDuJour(BuildContext context, TroisDuJour t, int i) {
  final a = t.fiches[i];
  stat('lecture', a: a, valeur: 'trois');
  etat.marquerLue(a.id);
  Navigator.of(context).push(MaterialPageRoute(builder: (_) => EcranTroisDuJour(fiches: t.fiches, depart: i)));
}

// ------------------------------------------------------------------ rubrique de l'accueil

/// Rubrique « Les 3 du jour » de l'accueil (code 'trois').
class RubriqueTroisDuJour extends StatefulWidget {
  const RubriqueTroisDuJour({super.key});

  @override
  State<RubriqueTroisDuJour> createState() => _RubriqueTroisDuJourState();
}

class _RubriqueTroisDuJourState extends State<RubriqueTroisDuJour> {
  bool _deplie = false;

  @override
  void initState() {
    super.initState();
    habitude.charger();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: Listenable.merge([habitude, etat, filsAvancees]),
      builder: (context, _) {
        final t = troisDuJour();
        if (t == null || t.fiches.isEmpty) return const SizedBox.shrink();
        final p = palette(context);
        final replie = t.fini && !_deplie;
        return AnimatedSize(
          duration: const Duration(milliseconds: 320),
          curve: Curves.easeOutCubic,
          alignment: Alignment.topCenter,
          child: replie ? _ligneAJour(context, t) : _carte(context, p, t),
        );
      },
    );
  }

  Widget _ligneAJour(BuildContext context, TroisDuJour t) {
    final p = palette(context);
    final s = habitude.serie;
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(18),
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: () => setState(() => _deplie = true),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 10, 8),
          child: Row(children: [
            const Nova(taille: 30),
            const SizedBox(width: 10),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('${tr('Tu es à jour')} ✓',
                    style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
                Text(
                    s.serie > 1
                        ? trv('Les 3 du jour sont lues · série de {n} jours', {'n': '${s.serie}'})
                        : tr('Les 3 du jour sont lues · à demain'),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
              ]),
            ),
            Icon(Icons.expand_more_rounded, color: p.texteDiscret),
          ]),
        ),
      ),
    );
  }

  Widget _carte(BuildContext context, Palette p, TroisDuJour t) {
    final date = DateFormat('EEEE d MMMM', etat.langue).format(journal.maintenant());
    final n = t.fiches.length;
    final lues = t.lues;
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 12, 14, 8),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
          Text(tr('Les 3 du jour'), style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(date,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
          ),
          if (t.fini)
            InkWell(
              onTap: () => setState(() => _deplie = false),
              borderRadius: BorderRadius.circular(12),
              child: Padding(padding: const EdgeInsets.all(2), child: Icon(Icons.expand_less_rounded, color: p.texteDiscret)),
            )
          else
            Text('$lues/$n', style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: lues > 0 ? _vert : p.texteDiscret)),
        ]),
        const SizedBox(height: 8),
        Row(children: [
          for (var i = 0; i < n; i++) ...[
            if (i > 0) const SizedBox(width: 5),
            Expanded(
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 400),
                height: 5,
                decoration: BoxDecoration(
                  color: i < lues ? _vert : p.pastille,
                  borderRadius: BorderRadius.circular(3),
                ),
              ),
            ),
          ],
        ]),
        const SizedBox(height: 6),
        for (var i = 0; i < n; i++)
          _LigneTrois(rang: i + 1, avancee: t.fiches[i], onTap: () => ouvrirTroisDuJour(context, t, i)),
      ]),
    );
  }
}

/// Une des 3 fiches : numéro (ou coche verte), vignette, domaine, titre, étoiles.
class _LigneTrois extends StatelessWidget {
  final int rang;
  final Avancee avancee;
  final VoidCallback onTap;
  const _LigneTrois({required this.rang, required this.avancee, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final a = avancee;
    final f = familleDe(a.famille);
    final lue = etat.estLue(a.id);
    final encre = estSombre(context) ? f.encreSombre : f.encreClaire;
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(14),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 7),
        child: Row(children: [
          AnimatedSwitcher(
            duration: const Duration(milliseconds: 300),
            child: lue
                ? Container(
                    key: const ValueKey('lu'),
                    width: 24,
                    height: 24,
                    decoration: const BoxDecoration(color: _vert, shape: BoxShape.circle),
                    child: const Icon(Icons.check_rounded, size: 16, color: Colors.white),
                  )
                : Container(
                    key: const ValueKey('rang'),
                    width: 24,
                    height: 24,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(color: p.pastille, shape: BoxShape.circle),
                    child: Text('$rang', style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texte)),
                  ),
          ),
          const SizedBox(width: 10),
          Opacity(
            opacity: lue ? 0.55 : 1,
            child: ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: SizedBox(
                width: 52,
                height: 52,
                child: a.image != null
                    ? ImageAvancee(image: a.image!, video: a.video, tailleBouton: 22)
                    : DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topLeft,
                            end: Alignment.bottomRight,
                            colors: [Color.lerp(f.couleur, Colors.white, 0.25)!, f.couleur],
                          ),
                        ),
                        child: Icon(f.symbole, color: f.icone, size: 24),
                      ),
              ),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr(f.nom),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: lue ? p.texteDiscret : encre)),
              const SizedBox(height: 1),
              TexteArticle(a.titre,
                  maxLines: 2,
                  style: police(policeTitres,
                      taille: 15, graisse: FontWeight.w700, couleur: lue ? p.texteDiscret : p.texte, hauteur: 1.2)),
              const SizedBox(height: 3),
              Etoiles(note: a.importance, taille: 11, couleurMot: lue ? p.texteDiscret : null),
            ]),
          ),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ lecture enchaînée + écran de fin

/// Les 3 fiches à la suite (on glisse de l'une à l'autre), avec « 2 sur 3 · Suivante → » en bas,
/// puis l'écran de fin « Tu es à jour ✓ ».
class EcranTroisDuJour extends StatefulWidget {
  final List<Avancee> fiches;
  final int depart;
  const EcranTroisDuJour({super.key, required this.fiches, required this.depart});

  @override
  State<EcranTroisDuJour> createState() => _EcranTroisDuJourState();
}

class _EcranTroisDuJourState extends State<EcranTroisDuJour> {
  late final PageController _pages = PageController(initialPage: widget.depart);
  late int _page = widget.depart;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => etat.apprendre(widget.fiches[widget.depart]));
  }

  @override
  void dispose() {
    _pages.dispose();
    super.dispose();
  }

  void _changement(int i) {
    setState(() => _page = i);
    if (i >= widget.fiches.length) return; // écran de fin
    final a = widget.fiches[i];
    if (!etat.estLue(a.id)) stat('lecture', a: a, valeur: 'trois');
    etat.marquerLue(a.id);
    etat.apprendre(a);
  }

  void _suivante() =>
      _pages.nextPage(duration: const Duration(milliseconds: 380), curve: Curves.easeOutCubic);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final n = widget.fiches.length;
    final fin = _page >= n;
    return Scaffold(
      backgroundColor: p.carte,
      body: Column(children: [
        Expanded(
          child: PageView.builder(
            controller: _pages,
            itemCount: n + 1,
            onPageChanged: _changement,
            itemBuilder: (context, i) => i < n
                ? EcranDetail(avancee: widget.fiches[i], apprendreAuto: false)
                : FinTroisDuJour(fiches: widget.fiches),
          ),
        ),
        if (!fin)
          Container(
            decoration: BoxDecoration(color: p.carte, border: Border(top: BorderSide(color: p.bordure))),
            child: SafeArea(
              top: false,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(20, 10, 14, 10),
                child: Row(children: [
                  Text(trv('{i} sur {n}', {'i': '${_page + 1}', 'n': '$n'}),
                      style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Row(children: [
                      for (var i = 0; i < n; i++) ...[
                        if (i > 0) const SizedBox(width: 4),
                        Expanded(
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 300),
                            height: 4,
                            decoration: BoxDecoration(
                              color: i <= _page ? _vert : p.pastille,
                              borderRadius: BorderRadius.circular(2),
                            ),
                          ),
                        ),
                      ],
                    ]),
                  ),
                  const SizedBox(width: 12),
                  FilledButton(
                    onPressed: _suivante,
                    style: FilledButton.styleFrom(
                      backgroundColor: p.encre,
                      foregroundColor: p.surEncre,
                      shape: const StadiumBorder(),
                      padding: const EdgeInsets.symmetric(horizontal: 18),
                      textStyle: police(policeTexte, taille: 14.5, graisse: FontWeight.w700),
                    ),
                    child: Text(_page == n - 1 ? tr('Terminer') : '${tr('Suivante')} →'),
                  ),
                ]),
              ),
            ),
          ),
      ]),
    );
  }
}

/// Écran de fin : « Tu es à jour ✓ », avec Nova et la série.
class FinTroisDuJour extends StatelessWidget {
  final List<Avancee> fiches;
  const FinTroisDuJour({super.key, required this.fiches});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: Listenable.merge([habitude, etat]),
      builder: (context, _) {
        final s = habitude.serie;
        final t = habitude.tableau;
        final reste = fiches.where((a) => !etat.estLue(a.id)).length;
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(24, 12, 24, 20),
            child: Column(children: [
              Align(
                alignment: Alignment.centerLeft,
                child: Material(
                  color: p.fond,
                  shape: const CircleBorder(),
                  child: IconButton(
                    icon: Icon(Icons.close_rounded, color: p.texte),
                    tooltip: tr('Fermer'),
                    onPressed: () => Navigator.of(context).pop(),
                  ),
                ),
              ),
              const Spacer(flex: 2),
              Nova(taille: 120, humeur: reste == 0 ? HumeurNova.fiere : HumeurNova.contente),
              const SizedBox(height: 18),
              Text(reste == 0 ? '${tr('Tu es à jour')} ✓' : tr('Presque à jour'),
                  textAlign: TextAlign.center,
                  style: police(policeTitres, taille: 30, graisse: FontWeight.w800, couleur: p.texte)),
              const SizedBox(height: 8),
              Text(
                  reste == 0
                      ? tr('Les 3 découvertes du jour sont lues. Les prochaines arrivent demain.')
                      : (reste == 1
                          ? tr('Il te reste une découverte du jour à lire, sur l’accueil.')
                          : tr('Il te reste {n} découvertes du jour à lire, sur l’accueil.', n: reste)),
                  textAlign: TextAlign.center,
                  style: police(policeTexte, taille: 15, couleur: p.texteDiscret, hauteur: 1.45)),
              const SizedBox(height: 16),
              Wrap(alignment: WrapAlignment.center, spacing: 8, runSpacing: 8, children: [
                if (s.serie > 0)
                  _Pastille(
                    icone: Icons.local_fire_department_rounded,
                    couleur: orangeSerie,
                    texte: tr('{n} jours de curiosité', n: s.serie),
                  ),
                _Pastille(
                  icone: Icons.grid_view_rounded,
                  couleur: bleuNova,
                  texte: trv('Tableau : {n}', {'n': texteAvancement(t.avancement)}),
                  onTap: () => ouvrirTableau(context),
                ),
              ]),
              const Spacer(flex: 3),
              if (ouvrirJeuDuJour != null) ...[
                SizedBox(
                  width: double.infinity,
                  height: 52,
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                      backgroundColor: bleuNova,
                      foregroundColor: Colors.white,
                      shape: const StadiumBorder(),
                      textStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700),
                    ),
                    onPressed: () => ouvrirJeuDuJour!(context),
                    child: Text(tr('Jouer au jeu du jour')),
                  ),
                ),
                const SizedBox(height: 10),
              ],
              SizedBox(
                width: double.infinity,
                height: 52,
                child: OutlinedButton(
                  style: OutlinedButton.styleFrom(
                    foregroundColor: p.texte,
                    side: BorderSide(color: p.bordure),
                    shape: const StadiumBorder(),
                    textStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700),
                  ),
                  onPressed: () => Navigator.of(context).pop(),
                  child: Text(tr('Continuer à explorer')),
                ),
              ),
            ]),
          ),
        );
      },
    );
  }
}

class _Pastille extends StatelessWidget {
  final IconData icone;
  final Color couleur;
  final String texte;
  final VoidCallback? onTap;
  const _Pastille({required this.icone, required this.couleur, required this.texte, this.onTap});

  @override
  Widget build(BuildContext context) {
    final sombre = estSombre(context);
    final encre = sombre ? Color.lerp(couleur, Colors.white, 0.45)! : Color.lerp(couleur, Colors.black, 0.25)!;
    return Material(
      color: couleur.withValues(alpha: sombre ? 0.2 : 0.12),
      shape: const StadiumBorder(),
      child: InkWell(
        customBorder: const StadiumBorder(),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Icon(icone, size: 16, color: couleur),
            const SizedBox(width: 6),
            Text(texte, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: encre)),
            if (onTap != null) ...[const SizedBox(width: 2), Icon(Icons.chevron_right_rounded, size: 16, color: encre)],
          ]),
        ),
      ),
    );
  }
}
