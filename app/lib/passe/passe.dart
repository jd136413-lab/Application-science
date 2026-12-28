// Onglet « Passé » (28/12/2026, demande de Maxime ; présentation B « Grandes cartes »).
//
// Un rendez-vous d'« À venir » arrive ici dès qu'il est passé, avec ce qui s'est vraiment produit (bilan.dart). Tant que
// le résumé n'est pas écrit (il l'est à la publication suivante), la carte le dit simplement.

import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:share_plus/share_plus.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../a_venir.dart';
import '../admin_suppression.dart';
import '../dates.dart';
import '../detail.dart';
import '../etat.dart';
import '../langues.dart';
import '../modele.dart' show SourceAvancee, enTeteMois;
import '../propositions.dart' show adminSupprimerEvenement;
import '../pubs.dart';
import '../reglages.dart';
import '../retours.dart';
import '../texte_article.dart';
import '../widgets.dart';
import 'bilan.dart';
import 'dessins.dart';
import 'morceaux.dart';

// ------------------------------------------------------------------ chargement

class EvenementsPasses extends ChangeNotifier {
  List<Evenement>? liste;
  bool enCours = false, horsLigne = false, fin = false;
  bool _demarre = false;
  static const _cle = 'passe_garde', _parPage = 50;

  void demarrer() {
    if (_demarre) return;
    _demarre = true;
    () async {
      try {
        final t = (await SharedPreferences.getInstance()).getString(_cle);
        if (t != null && liste == null) {
          liste = [for (final j in jsonDecode(t) as List) Evenement.depuisJson(Map<String, dynamic>.from(j as Map))];
          notifyListeners();
        }
      } catch (_) {}
      await charger();
    }();
  }

  Future<void> charger() => _charger(0);

  /// La suite, quand on arrive en bas de la liste.
  Future<void> plus() => fin || horsLigne || liste == null ? Future.value() : _charger(liste!.length);

  /// Pour la recherche : tout ce qui est passé (au plus 500 événements), page après page.
  Future<void> toutCharger() async {
    demarrer();
    for (var i = 0; i < 100 && (enCours || liste == null); i++) {
      await Future<void>.delayed(const Duration(milliseconds: 200));
    }
    for (var i = 0; i < 10 && !fin && !horsLigne; i++) {
      await plus();
    }
  }

  Future<void> _charger(int depuis) async {
    if (enCours) return;
    enCours = true;
    if (depuis == 0) notifyListeners();
    try {
      final demain = aujourdhuiParis().add(const Duration(days: 1)).toIso8601String().substring(0, 10);
      final lignes = await Supabase.instance.client
          .from('upcoming_events')
          .select()
          .lt('event_date', demain)
          .order('event_date', ascending: false)
          .order('id')
          .range(depuis, depuis + _parPage - 1);
      final lus = [for (final j in lignes) Evenement.depuisJson(Map<String, dynamic>.from(j))];
      final deja = {if (depuis > 0) for (final e in liste!) e.id};
      liste = [if (depuis > 0) ...liste!, for (final e in lus) if (!deja.contains(e.id)) e];
      fin = lignes.length < _parPage;
      horsLigne = false;
      etat.mettreAJourEvenementsFavoris(lignes);
      if (depuis == 0) {
        try {
          await (await SharedPreferences.getInstance()).setString(_cle, jsonEncode(lignes));
        } catch (_) {}
      }
    } catch (_) {
      horsLigne = true;
      liste ??= [];
    } finally {
      enCours = false;
      notifyListeners();
    }
  }

  /// Ce que montre l'onglet, du plus récent au plus ancien. Un rendez-vous sans résumé, sans fiche et sans résultat connu
  /// n'est montré que quelques jours : au-delà, une carte vide n'apprend rien.
  List<Evenement> visibles({String? fil}) => trier([...?liste, ...?evenementsAVenir.liste], fil: fil);

  static List<Evenement> trier(List<Evenement> tous, {String? fil}) {
    final vus = <String>{};
    return tous
        .where((e) =>
            e.passe &&
            !e.masque &&
            vus.add(e.id) &&
            (fil == null || e.fil == fil) &&
            (etat.domaines.isEmpty || etat.domaines.contains(e.famille)) &&
            (e.bilan != null || e.arrive || e.parti || e.annule || e.joursFin >= -10))
        .toList()
      ..sort((a, b) => jourBilan(b).compareTo(jourBilan(a)));
  }
}

final evenementsPasses = EvenementsPasses();

// ------------------------------------------------------------------ dates et étiquettes

/// Dernier jour réel de l'événement, pour ranger les cartes.
DateTime jourBilan(Evenement e) {
  final b = e.bilan;
  if (b?.date != null) return b!.fin ?? b.date!;
  return e.fin ?? (e.precision == 'mois' ? e.date : DateTime.utc(jourLocal(e).year, jourLocal(e).month, jourLocal(e).day));
}

/// La vraie date, celle du résumé si elle est connue, avec l'année si ce n'est pas celle en cours.
String dateBilan(Evenement e, {bool longue = false}) {
  final b = e.bilan;
  final d = b?.date ?? DateTime.utc(jourLocal(e).year, jourLocal(e).month, jourLocal(e).day);
  final fin = b?.date != null ? b!.fin : e.fin;
  if (b?.date != null ? b!.moisSeul : e.precision == 'mois') return moisAnnee(d);
  final annee = d.year != DateTime.now().year;
  if (fin != null && fin.isAfter(d)) return '${dateIntervalle(d, fin, court: !longue)}${annee ? ' ${fin.year}' : ''}';
  if (annee) return dateComplete(d);
  return dateAvecJour(d, court: !longue);
}

/// Ce que dit l'étiquette : celle du résumé (à traduire), sinon ce qu'on sait déjà (fixe).
({String texte, bool fixe, Ton ton}) etiquetteBilan(Evenement e) {
  final b = e.bilan;
  if (b != null) {
    return b.etiquette.isEmpty ? (texte: 'C’est arrivé', fixe: true, ton: b.ton) : (texte: b.etiquette, fixe: false, ton: b.ton);
  }
  if (e.annule) return (texte: 'Annulé', fixe: true, ton: Ton.neutre);
  if (e.echec) return (texte: 'Échec du lancement', fixe: true, ton: Ton.mauvais);
  if (e.lance) return (texte: 'Lancé', fixe: true, ton: Ton.bon);
  if (e.arrive) return (texte: 'C’est arrivé', fixe: true, ton: Ton.bon);
  return (texte: 'Résumé en préparation', fixe: true, ton: Ton.neutre);
}

class EtiquetteBilan extends StatelessWidget {
  final Evenement e;
  final double taille;
  const EtiquetteBilan(this.e, {super.key, this.taille = 13});

  @override
  Widget build(BuildContext context) {
    final x = etiquetteBilan(e);
    // Sur la couleur du domaine : toujours les teintes claires, dans les deux thèmes.
    final (fond, texte) = switch (x.ton) {
      Ton.bon => (const Color(0xFFDDF5EA), const Color(0xFF0A5A42)),
      Ton.moyen => (const Color(0xFFFFEBCB), const Color(0xFF6E4300)),
      Ton.mauvais => (const Color(0xFFFBE0E3), const Color(0xFF8F1F2E)),
      Ton.neutre => (const Color(0xFFFFFFFF), const Color(0xFF33313F)),
    };
    final style = police(policeTexte, taille: taille, graisse: FontWeight.w800, couleur: texte, hauteur: 1.2);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
      decoration: BoxDecoration(color: fond, borderRadius: BorderRadius.circular(9)),
      child: x.fixe ? Text(tr(x.texte), style: style) : TexteArticle(x.texte, style: style),
    );
  }
}

String _dessin(Evenement e) {
  final d = e.bilan?.dessin ?? '';
  return dessins.containsKey(d) ? d : dessinDeSecours(e.type, e.famille);
}

String _titre(Evenement e) => e.bilan?.titre ?? e.titre;

/// Ouvre la page du résumé ; sans résumé, la fiche publiée ou l'ancienne page du rendez-vous.
void ouvrirPasse(BuildContext context, Evenement e) {
  if (e.bilan == null && e.arrive) {
    unawaited(ouvrirAvanceeArrivee(context, e));
    return;
  }
  Navigator.of(context).push(MaterialPageRoute(builder: (_) => ecranEvenement(e)));
}

/// L'écran qui convient à un événement : son résumé s'il est passé et écrit, sinon la page du rendez-vous.
Widget ecranEvenement(Evenement e) => e.passe && e.bilan != null ? EcranBilan(evenement: e) : EcranEvenement(evenement: e);

// ------------------------------------------------------------------ la carte (présentation B)

class CartePassee extends StatelessWidget {
  final Evenement e;
  const CartePassee(this.e, {super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final fond = fondLisible(e.fam.couleur);
    final b = e.bilan;
    // Une très grande écriture (réglage du téléphone) prend toute la largeur : le dessin se fait plus petit.
    final grand = MediaQuery.textScalerOf(context).scale(16) > 21;
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(20),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => ouvrirPasse(context, e),
        onLongPress: () => basculerFavoriEvenement(context, e),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Ink(
            color: fond,
            padding: const EdgeInsetsDirectional.fromSTEB(16, 14, 14, 16),
            child: Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Wrap(spacing: 9, runSpacing: 6, crossAxisAlignment: WrapCrossAlignment.center, children: [
                    EtiquetteBilan(e, taille: 12.5),
                    Text(dateBilan(e), style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.2)),
                    if (etat.estEvenementFavori(e.id)) const Icon(Icons.bookmark_rounded, size: 18, color: Colors.white),
                  ]),
                  const SizedBox(height: 9),
                  TexteArticle(_titre(e),
                      nettoyer: b == null ? (t) => titreCourt(t, e.titre) : null,
                      style: police(policeTitres, taille: 19, graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.18)),
                ]),
              ),
              const SizedBox(width: 12),
              Dessin(_dessin(e), fond: fond, taille: grand ? 48 : 78),
            ]),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 13, 16, 15),
            child: b != null
                ? TexteArticle(b.resume, style: police(policeTexte, taille: 15, couleur: p.texte, hauteur: 1.42))
                : e.arrive
                    ? Text('${tr('Lire l’avancée')} →',
                        style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: estSombre(context) ? e.fam.encreSombre : fond))
                    : Text(tr(e.annule ? 'L’organisateur a annulé l’événement.' : 'On vérifie ce qui s’est passé. Le résumé arrive à la prochaine publication.'),
                        style: police(policeTexte, taille: 14.5, couleur: p.texteDiscret, hauteur: 1.4)),
          ),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ l'onglet

class VuePasse extends StatefulWidget {
  final String? fil; // null = tout
  const VuePasse({super.key, this.fil});

  @override
  State<VuePasse> createState() => _VuePasseState();
}

class _VuePasseState extends State<VuePasse> {
  @override
  void initState() {
    super.initState();
    evenementsAVenir.demarrer();
    evenementsPasses.demarrer();
  }

  Future<void> _rafraichir() async {
    await evenementsPasses.charger();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: Listenable.merge([etat, evenementsAVenir, evenementsPasses]),
      builder: (context, _) {
        final p = palette(context);
        if (evenementsPasses.liste == null) return const Center(child: CircularProgressIndicator());
        final l = evenementsPasses.visibles(fil: widget.fil);
        final auj = aujourdhuiParis();
        final groupes = <String, List<Evenement>>{};
        for (final e in l) {
          final d = jourBilan(e);
          final t = auj.difference(d).inDays < 7
              ? tr('Cette semaine')
              : d.year == auj.year && d.month == auj.month
                  ? tr('Ce mois-ci')
                  : enTeteMois(DateTime(d.year, d.month));
          groupes.putIfAbsent(t, () => []).add(e);
        }
        var compteur = 0; // événements affichés, pour placer les annonces
        final lignes = <Widget>[
          if (evenementsPasses.horsLigne && l.isNotEmpty)
            Padding(
                padding: const EdgeInsets.only(top: 10),
                child: Text(tr(texteErreur), style: police(policeTexte, taille: 13, couleur: p.texteDiscret))),
          if (l.isEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 50),
              child: evenementsPasses.horsLigne
                  ? MessageCentre(
                      icone: Icons.wifi_off_rounded,
                      titre: tr(texteErreur),
                      detail: tr(texteErreurDetail),
                      bouton: tr(texteReessayer),
                      action: _rafraichir)
                  : MessageCentre(
                      icone: Icons.history_rounded,
                      titre: tr('Rien de passé pour l’instant'),
                      detail: tr('Chaque rendez-vous d’« À venir » arrive ici une fois passé, avec ce qui s’est vraiment produit.')),
            ),
          for (final g in groupes.entries) ...[
            Padding(
              padding: const EdgeInsets.only(top: 12, bottom: 8),
              child: Text(g.key.enMajuscules,
                  style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret)
                      .copyWith(letterSpacing: espaceLettres(0.8))),
            ),
            for (final e in g.value) ...[
              Padding(padding: const EdgeInsets.only(bottom: 12), child: CartePassee(e)),
              // 29/12 : les mêmes annonces que dans « À venir » (une toutes les 8 cartes, taille d'une ligne d'« À venir »).
              if (pubApresEvenement(++compteur)) PubEvenement(carte: LigneEvenement(e)),
              if (approchePubEvenement(compteur, l.length)) const ApprochePubEvenement(),
            ],
          ],
          if (!evenementsPasses.fin && !evenementsPasses.horsLigne && evenementsPasses.enCours && l.isNotEmpty)
            const Padding(padding: EdgeInsets.all(16), child: Center(child: CircularProgressIndicator())),
        ];
        return RefreshIndicator(
          onRefresh: _rafraichir,
          child: NotificationListener<ScrollNotification>(
            onNotification: (n) {
              if (n.metrics.axis == Axis.vertical && n.metrics.extentAfter < 900) unawaited(evenementsPasses.plus());
              return false;
            },
            child: ListView.builder(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 28),
              itemCount: lignes.length,
              itemBuilder: (_, i) => lignes[i],
            ),
          ),
        );
      },
    );
  }
}

// ------------------------------------------------------------------ la page du résumé

class EcranBilan extends StatelessWidget {
  final Evenement evenement;
  const EcranBilan({super.key, required this.evenement});

  Future<void> _partager() => SharePlus.instance.share(ShareParams(
      text: '${texteDansLaLangue(_titre(evenement))}\n${texteDansLaLangue(evenement.bilan!.resume)}\n\n'
          '${tr('Découvert sur NovaSTEM')}\n${evenement.arrive ? lienPartage(evenement.avanceeId!) : lienGooglePlay}'));

  @override
  Widget build(BuildContext context) {
    final e = evenement, b = evenement.bilan!;
    final p = palette(context), sombre = estSombre(context);
    final fond = fondLisible(e.fam.couleur);
    final couleur = sombre ? e.fam.encreSombre : fond;
    final sources = b.sources.isEmpty
        ? [SourceBilan(e.sourceNom, e.sourceUrl)]
        : b.sources;
    final grand = MediaQuery.textScalerOf(context).scale(16) > 21;
    final sousTitre = police(policeTexte, taille: 13.5, graisse: FontWeight.w600, couleur: Colors.white, hauteur: 1.4);
    return Scaffold(
      backgroundColor: p.fond,
      body: Column(children: [
        Expanded(
          child: SafeArea(
            bottom: false,
            child: ListView(padding: const EdgeInsets.fromLTRB(12, 4, 12, 28), children: [
              Row(children: [
                IconButton(tooltip: tr('Retour'), icon: Icon(Icons.arrow_back_rounded, color: p.texte), onPressed: () => Navigator.of(context).pop()),
                Expanded(
                  child: surUneLigne(
                      Text('${tr(nomsTypes[e.type] ?? 'Événement')} · ${tr(e.fam.nom)}'.enMajuscules,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          textAlign: TextAlign.center,
                          style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret)),
                      mini: .62,
                      alignement: Alignment.center),
                ),
                IconButton(tooltip: tr('Partager'), icon: Icon(Icons.share_outlined, color: p.texte), onPressed: _partager),
                BoutonFavoriEvenement(e, couleur: p.texte),
              ]),
              const SizedBox(height: 4),
              Container(
                padding: const EdgeInsets.fromLTRB(18, 16, 18, 20),
                decoration: BoxDecoration(color: fond, borderRadius: BorderRadius.circular(26)),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Expanded(child: Align(alignment: AlignmentDirectional.topStart, child: EtiquetteBilan(e, taille: 14))),
                    const SizedBox(width: 10),
                    Dessin(_dessin(e), fond: fond, taille: grand ? 74 : 112),
                  ]),
                  const SizedBox(height: 10),
                  // Déjà très gros : au-delà, les longs mots seraient coupés.
                  MediaQuery.withClampedTextScaling(
                    maxScaleFactor: 1.3,
                    child: TexteArticle(b.titre,
                        style: police(policeTitres, taille: 27, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.1)),
                  ),
                  const SizedBox(height: 10),
                  Text(_majuscule(dateBilan(e, longue: true)), style: sousTitre),
                  if (b.lieu.isNotEmpty) TexteArticle(b.lieu, style: sousTitre),
                ]),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(4, 16, 4, 16),
                child: TexteArticle(b.resume, style: police(policeTexte, taille: 17, graisse: FontWeight.w500, couleur: p.texte, hauteur: 1.42)),
              ),
              for (final m in b.morceaux) Padding(padding: const EdgeInsets.only(bottom: 14), child: VueMorceau(m, couleur: couleur)),
              if (b.suite.isNotEmpty)
                Container(
                  margin: const EdgeInsets.only(bottom: 14),
                  padding: const EdgeInsets.fromLTRB(16, 15, 16, 16),
                  decoration: BoxDecoration(color: Color.lerp(p.fond, couleur, sombre ? .2 : .13), borderRadius: BorderRadius.circular(20)),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                    Text(tr('Et maintenant ?'), style: police(policeTitres, taille: 18, graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.2)),
                    const SizedBox(height: 6),
                    TexteArticle(b.suite, style: police(policeTexte, taille: 15.5, couleur: p.texte, hauteur: 1.42)),
                  ]),
                ),
              if ((e.video ?? '').isNotEmpty)
                Padding(padding: const EdgeInsets.only(bottom: 14), child: BoutonVideo(lien: e.video!, titre: e.videoTitre)),
              if (e.arrive)
                Padding(
                  padding: const EdgeInsets.only(bottom: 14),
                  child: FilledButton.icon(
                    style: FilledButton.styleFrom(
                      backgroundColor: p.encre,
                      foregroundColor: p.surEncre,
                      minimumSize: const Size.fromHeight(50),
                      shape: const StadiumBorder(),
                      textStyle: police(policeTexte, taille: 15.5, graisse: FontWeight.w800),
                    ),
                    onPressed: () => ouvrirAvanceeArrivee(context, e),
                    icon: const Icon(Icons.article_outlined, size: 20),
                    label: Text(tr('Lire l’avancée')),
                  ),
                ),
              BlocSources(
                source: sources.first.nom,
                lien: sources.first.url,
                autres: [for (final s in sources.skip(1)) SourceAvancee(s.nom, s.url, '', null)],
              ),
              const SizedBox(height: 10),
              Text(tr(texteMentionResume), textAlign: TextAlign.center, style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
              Center(
                child: TextButton.icon(
                  onPressed: () => signalerErreurEvenement(context,
                      id: e.id, titre: b.titre, date: dateBilan(e, longue: true), source: sources.first.nom, lien: sources.first.url),
                  style: TextButton.styleFrom(
                      foregroundColor: p.texte, visualDensity: VisualDensity.compact, padding: const EdgeInsets.symmetric(horizontal: 10)),
                  icon: const Icon(Icons.flag_outlined, size: 16),
                  label: Text(tr('Signaler une erreur'), style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
                ),
              ),
              Center(
                child: BoutonSuppressionAdmin(
                  quoi: 'cette carte',
                  supprimer: () => adminSupprimerEvenement(e.id),
                  apres: () async {
                    await evenementsAVenir.charger();
                    await evenementsPasses.charger();
                    if (context.mounted) Navigator.of(context).pop();
                  },
                ),
              ),
            ]),
          ),
        ),
        const SafeArea(top: false, child: BandeauPub()),
      ]),
    );
  }
}

String _majuscule(String t) => t.isEmpty ? t : t[0].enMajuscules + t.substring(1);
