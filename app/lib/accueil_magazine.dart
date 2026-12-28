// Accueil « façon magazine » (maquette 64, choix de Maxime du 01/11/2026).
// Version 1.0.46 (01/11/2026) : rappels « À venir » v2, domaines.
//
// L'onglet Actualités devient une page d'accueil : À la une, Nouveau pour vous,
// Le top de la semaine, Ce mois-ci par domaine (et Mes domaines suivis). Chaque
// rubrique ouvre sa liste : nouveautés, le top (période, domaines, tri), la page
// d'un domaine, toute l'année. En haut à droite : rechercher et personnaliser.
// L'ancien fil (accueil.dart) reste disponible : Réglages → Présentation de l'accueil.

import 'dart:async';

import 'package:flutter/material.dart';

import 'passe/passe.dart' show VuePasse;
import 'a_venir.dart';
import 'carte.dart';
import 'detail.dart';
import 'etat.dart';
import 'fidelite/habitude.dart';
import 'fidelite/journal.dart';
import 'fidelite/ecran_rendez_vous.dart';
import 'fidelite/parcours.dart';
import 'fidelite/rendez_vous.dart';
import 'fidelite/serie.dart';
import 'fils.dart';
import 'langues.dart';
import 'modele.dart';
import 'navigation.dart';
import 'proposition_notifs.dart';
import 'pubs.dart';
import 'recherche.dart';
import 'reglages.dart';
import 'stats.dart';
import 'stories.dart';
import 'texte_article.dart';
import 'widgets.dart';

// ------------------------------------------------------------------ outils

/// Ouvre une avancée (on peut ensuite glisser vers les autres de [liste]).
void ouvrirAvancee(BuildContext context, List<Avancee> liste, Avancee a) {
  stat('lecture', a: a, valeur: 'accueil');
  etat.marquerLue(a.id);
  Navigator.of(context).push(MaterialPageRoute(
      builder: (_) => EcranDetailFil(liste: List.of(liste), depart: liste.indexOf(a).clamp(0, liste.length - 1))));
}

void _pousser(BuildContext context, Widget ecran) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => ecran));

Color _assombrir(Color c, double f) {
  final h = HSLColor.fromColor(c);
  return h.withLightness((h.lightness * (1 - f)).clamp(0.0, 1.0)).toColor();
}

Color _eclaircir(Color c, double f) {
  final h = HSLColor.fromColor(c);
  return h.withLightness((h.lightness + (1 - h.lightness) * f).clamp(0.0, 1.0)).toColor();
}

/// Étoiles jaunes + mot (« Important »), en blanc sur fond coloré.
Widget _etoilesClaires(int n, {double taille = 13}) => Text.rich(TextSpan(children: [
      TextSpan(text: '★' * n, style: TextStyle(color: couleurEtoiles, fontSize: taille + 1, letterSpacing: 1)),
      TextSpan(text: '★' * (5 - n), style: TextStyle(color: Colors.white.withValues(alpha: 0.35), fontSize: taille + 1)),
      TextSpan(
          text: '  ${tr(motsImportance[n])}',
          style: police(policeTexte, taille: taille, graisse: FontWeight.w700, couleur: Colors.white)),
    ]));

const List<(String, int)> _periodesTop = [('Nouveau', 0), ('Semaine', 7), ('Mois', 31), ('Année', 366)];

// ------------------------------------------------------------------ l'accueil

class EcranMagazine extends StatefulWidget {
  const EcranMagazine({super.key});

  @override
  State<EcranMagazine> createState() => _EcranMagazineState();
}

class _EcranMagazineState extends State<EcranMagazine> {
  String _fil = 'science';
  final _defilement = ScrollController();
  Timer? _minuteurNotif;
  bool _carteNotif = false;
  bool _feuilleNotifOuverte = false;

  @override
  void initState() {
    super.initState();
    filsAvancees.demarrer('science');
    filsAvancees.demarrer('tech');
    evenementsAVenir.demarrer(); // onglet « À venir » (pastille, rappels)
    demandeFilAujourdhui.addListener(_allerNouveautes);
    demandeHautDuFil.addListener(_remonter);
    _minuteurNotif = Timer.periodic(const Duration(seconds: 15), (_) => _verifierPropositionNotif());
  }

  @override
  void dispose() {
    _minuteurNotif?.cancel();
    demandeFilAujourdhui.removeListener(_allerNouveautes);
    demandeHautDuFil.removeListener(_remonter);
    _defilement.dispose();
    super.dispose();
  }

  void _remonter() {
    if (_defilement.hasClients) {
      _defilement.animateTo(0, duration: const Duration(milliseconds: 450), curve: Curves.easeOutCubic);
    }
  }

  /// Notification « Voir les N » touchée : le bon fil, puis la liste des nouveautés.
  void _allerNouveautes() {
    final f = filDemande;
    filDemande = null;
    // Notification touchée : les nouvelles avancées viennent d'arriver, on les télécharge
    // tout de suite (sinon l'écran « Nouveau pour vous » restait vide jusqu'au rafraîchissement).
    unawaited(filsAvancees.mettreAJour('science'));
    unawaited(filsAvancees.mettreAJour('tech'));
    setState(() {
      if (f == 'science' || f == 'tech') _fil = f!;
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _pousser(context, EcranNouveautesMag(fil: _fil));
    });
  }

  /// Proposition d'activer les notifications (maquette 50), comme dans l'accueil classique.
  void _verifierPropositionNotif() {
    if (!mounted || _carteNotif || _feuilleNotifOuverte) return;
    if (ModalRoute.of(context)?.isCurrent != true) return;
    switch (propositionNotifDue()) {
      case FormeProposition.carte:
        setState(() => _carteNotif = true);
      case FormeProposition.feuille:
        _feuilleNotifOuverte = true;
        final l = parImportance(surPeriode(filsAvancees.visibles(_fil), 7));
        montrerFeuilleNotifs(context, l.isEmpty ? null : l.first).whenComplete(() => _feuilleNotifOuverte = false);
      case FormeProposition.aucune:
        break;
    }
  }

  Future<void> _rafraichir() => filsAvancees.mettreAJour(_fil, complet: true);

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: Listenable.merge([etat, filsAvancees, rendezVous]),
      builder: (context, _) {
        final chargee = filsAvancees.fils.containsKey(_fil);
        Widget corps;
        if (_fil == 'avenir') {
          corps = const VueAVenir();
        } else if (_fil == 'passe') {
          corps = const VuePasse(); // 28/12
        } else if (!chargee && filsAvancees.erreurs.containsKey(_fil)) {
          corps = MessageCentre(
            icone: Icons.wifi_off_rounded,
            titre: tr(texteErreur),
            detail: tr(texteErreurDetail),
            bouton: tr(texteReessayer),
            action: _rafraichir,
          );
        } else if (!chargee) {
          corps = ListView(
            physics: const NeverScrollableScrollPhysics(),
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
            children: [
              for (var i = 0; i < 4; i++)
                Padding(padding: const EdgeInsets.only(bottom: 10), child: SqueletteCarte(decalage: i)),
            ],
          );
        } else {
          corps = RefreshIndicator(
            onRefresh: _rafraichir,
            child: ListView(
              controller: _defilement,
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 28),
              children: [
                if (filsAvancees.horsLigne.contains(_fil)) const _BandeauHorsLigneMag(),
                if (_carteNotif) CarteNotifs(onFermer: () => setState(() => _carteNotif = false)),
                ..._rubriques(context),
              ],
            ),
          );
        }
        return Column(children: [
          _EnTete(
            fil: _fil,
            onFil: (f) => setState(() => _fil = f),
            miseAJour: filsAvancees.enCours.contains(_fil) && chargee,
          ),
          Expanded(child: corps),
        ]);
      },
    );
  }

  List<Widget> _rubriques(BuildContext context) {
    final tout = filsAvancees.visibles(_fil);
    final res = <Widget>[];
    var pubPlacee = false;
    var rubriquesComptees = 0;
    // Rendez-vous quotidien : une seule fois, pour les personnes installées avant (19/12). Placée juste
    // après la première rubrique, pour que celle-ci reste la première chose vue.
    var carteRdvPlacee = _carteNotif || !rendezVous.carteDue;
    for (final (code, active) in etat.rubriques) {
      if (!active) continue;
      final w = switch (code) {
        'une' => _rubriqueUne(context, tout),
        'nouveau' => _rubriqueNouveau(context, tout),
        'top' => _rubriqueTop(context, tout),
        'domaines' => _rubriqueDomaines(context, tout),
        'suivis' => _rubriqueSuivis(context, tout),
        'avenir' => rubriqueAVenir(context, _fil, () => setState(() => _fil = 'avenir'),
            (t, action, onAction) => _TitreRubrique(titre: t, action: action, onAction: onAction)),
        _ => null,
      };
      if (w != null) res.add(Padding(padding: const EdgeInsets.only(bottom: 22), child: w));
      if (w != null && !carteRdvPlacee) {
        res.add(const CarteRendezVous());
        carteRdvPlacee = true;
      }
      // Bloc d'annonce de l'accueil : après la 2e rubrique affichée (22/11). Ordre par défaut :
      // À la une, Mes domaines suivis, annonce, Nouveau pour vous ; sans bulles : après Nouveau.
      if (w != null) rubriquesComptees++;
      if (w != null && !pubPlacee && rubriquesComptees == 2) {
        res.add(const BlocPub(accueil: true));
        pubPlacee = true;
      }
    }
    // Une seule rubrique affichée : l'annonce vient après elle (jamais en tête).
    if (!pubPlacee && rubriquesComptees > 0) res.add(const BlocPub(accueil: true));
    if (res.isEmpty) {
      res.add(Padding(
        padding: const EdgeInsets.only(top: 60),
        child: MessageCentre(
          icone: Icons.dashboard_customize_outlined,
          titre: tr('Personnaliser l’accueil'),
          detail: tr('Toutes les rubriques sont masquées.'),
          bouton: tr('Personnaliser l’accueil'),
          action: () => ouvrirPersonnalisation(context),
        ),
      ));
    }
    return res;
  }

  /// L'avancée « À la une » : la plus importante des dernières 24 h ; à défaut, des 3 derniers jours.
  /// 11/12 (études) : une avancée majeure (4 ou 5 étoiles) d'un domaine non choisi peut aussi être
  /// « À la une » : la plus grande avancée du jour ne doit pas échapper à la personne.
  (List<Avancee>, String)? _une(List<Avancee> choisies) {
    final ids = {for (final a in choisies) a.id};
    final tout = [
      ...choisies,
      ...filsAvancees.tousDomaines(_fil).where((a) => a.importance >= 4 && !ids.contains(a.id)),
    ];
    var l = parImportance(tout.where((a) => DateTime.now().difference(a.ajouteLe ?? a.publieLe).inHours < 24).toList());
    var libelle = 'À la une · aujourd’hui';
    if (l.isEmpty) {
      l = parImportance(surPeriode(tout, 3));
      libelle = 'À la une · ces derniers jours';
    }
    return l.isEmpty ? null : (l, libelle);
  }

  Widget? _rubriqueUne(BuildContext context, List<Avancee> tout) {
    final une = _une(tout);
    if (une == null) return null;
    final (l, libelle) = une;
    return _CarteUne(avancee: l.first, libelle: tr(libelle), onTap: () => ouvrirAvancee(context, l, l.first));
  }

  Widget _rubriqueNouveau(BuildContext context, List<Avancee> tout) {
    final p = palette(context);
    // Sans l'avancée déjà affichée en grand dans « À la une » (pas de doublon à l'écran).
    final idUne = etat.rubriqueActive('une') ? _une(tout)?.$1.first.id : null;
    // Maquette 107 A (22/11) : quand « Mes domaines suivis » est affiché, ses nouveautés sont dans les
    // bulles ; « Nouveau pour vous » ne garde que les autres domaines (pas de fiche en double).
    final suivisAffiches = etat.rubriqueActive('suivis') ? etat.domainesSuivis : const <String>{};
    final l = filsAvancees.tousDomaines(_fil)
        .where((a) => etat.estNouvelle(a) && a.id != idUne && !suivisAffiches.contains(a.famille)).toList()
      ..sort((a, b) => b.publieLe.compareTo(a.publieLe));
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _TitreRubrique(
        titre: l.isEmpty ? tr('À découvrir') : '${tr('À découvrir')} · ${l.length}',
        action: l.isEmpty ? null : tr('Tout voir'),
        onAction: () => _pousser(context, EcranNouveautesMag(fil: _fil)),
      ),
      if (l.isEmpty)
        Row(children: [
          Icon(Icons.check_circle_rounded, color: const Color(0xFF12A37F), size: 20),
          const SizedBox(width: 8),
          Expanded(
              child: Text(tr('Tu es à jour'),
                  style: police(policeTexte, taille: 15, graisse: FontWeight.w600, couleur: p.texteDiscret))),
        ])
      else
        _Carrousel(liste: l.take(12).toList(), toutes: l),
    ]);
  }

  Widget? _rubriqueTop(BuildContext context, List<Avancee> tout) {
    final l = parImportance(surPeriode(tout, 7));
    if (l.isEmpty) return null;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _TitreRubrique(
        titre: tr('Le top de la semaine'),
        action: tr('Tout voir'),
        onAction: () => _pousser(context, EcranTopMag(fil: _fil)),
      ),
      // Maquette 104 B (19/11) : la n° 1 en grande carte avec son image, les n° 2 et 3 en lignes avec vignette.
      if ((l[0].image ?? '').isNotEmpty)
        _CarteTopUne(avancee: l[0], onTap: () => ouvrirAvancee(context, l, l[0]))
      else
        _LigneTop(rang: 1, avancee: l[0], onTap: () => ouvrirAvancee(context, l, l[0])),
      for (var i = 1; i < l.length && i < 3; i++)
        _LigneTop(rang: i + 1, avancee: l[i], onTap: () => ouvrirAvancee(context, l, l[i])),
    ]);
  }

  Widget? _rubriqueDomaines(BuildContext context, List<Avancee> tout) {
    // Tous les domaines du fil, même ceux qui n'ont pas été choisis (choix de Maxime, 01/11).
    final mois = surPeriode(
        (filsAvancees.fils[_fil] ?? const <Avancee>[]).where((a) => !etat.estMasquee(a)).toList(), 31);
    final compte = <String, int>{for (final f in famillesDuFil(_fil)) f: 0};
    for (final a in mois) {
      if (compte.containsKey(a.famille)) compte[a.famille] = compte[a.famille]! + 1; // domaines du fil seulement
    }
    final ordre = compte.keys.toList()..sort((a, b) => compte[b]!.compareTo(compte[a]!));
    final p = palette(context);
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _TitreRubrique(
        titre: tr('Ce mois-ci par domaine'),
        action: tr('Toute l’année'),
        onAction: () => _pousser(context, EcranAnneeMag(fil: _fil)),
      ),
      if (ordre.isEmpty)
        Text(tr('Pas encore d’avancée ce mois-ci.'), style: police(policeTexte, taille: 14, couleur: p.texteDiscret))
      else
        GridView(
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            mainAxisSpacing: 8,
            crossAxisSpacing: 8,
            // assez haut pour un nom de domaine sur deux lignes (russe, allemand…) au-dessus du nombre
            mainAxisExtent: 24 + MediaQuery.textScalerOf(context).scale(46),
          ),
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          children: [
            for (final f in ordre)
              _TuileDomaine(
                famille: f,
                nombre: compte[f]!,
                onTap: () => _pousser(context, EcranDomaineMag(fil: _fil, famille: f)),
              ),
          ],
        ),
    ]);
  }

  Widget? _rubriqueSuivis(BuildContext context, List<Avancee> tout) {
    final p = palette(context);
    final suivis = famillesDuFil(_fil).where(etat.domainesSuivis.contains).toList();
    // Domaines suivis seulement dans l'autre fil : rien ici.
    if (suivis.isEmpty && etat.domainesSuivis.isNotEmpty) return null;
    if (suivis.isEmpty) {
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _TitreRubrique(titre: tr('Mes domaines suivis')),
        Text(tr('Touche « Suivre » sur la page d’un domaine pour le retrouver ici.'),
            style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.4)),
      ]);
    }
    // Maquette 105 bis (19/11) : une bulle par domaine suivi (nouveautés d'abord), puis les dernières fiches.
    final groupes = [
      for (final f in suivis)
        GroupeDomaine(f, tout.where((a) => a.famille == f).toList()..sort((a, b) => b.publieLe.compareTo(a.publieLe))),
    ]..sort((a, b) => b.nouvelles.length.compareTo(a.nouvelles.length));
    // Fiches de tes domaines de plus de 3 jours (donc plus « nouvelles »), jamais ouvertes, des 14 derniers
    // jours, et absentes du reste de l'accueil (À la une, top de la semaine) : les 3 plus importantes.
    final maintenant = DateTime.now();
    final ailleurs = <String>{
      if (etat.rubriqueActive('une')) ...?_une(tout)?.$1.take(1).map((a) => a.id),
      if (etat.rubriqueActive('top')) ...parImportance(surPeriode(tout, 7)).take(3).map((a) => a.id),
    };
    final manquees = [
      for (final g in groupes)
        ...g.fiches.where((a) {
          final age = maintenant.difference(a.ajouteLe ?? a.publieLe);
          return !etat.estLue(a.id) && age >= dureeNouveaute && age.inDays < 14 && !ailleurs.contains(a.id);
        }),
    ]..sort((a, b) {
        final i = b.importance.compareTo(a.importance);
        return i != 0 ? i : b.publieLe.compareTo(a.publieLe);
      });
    if (manquees.length > 3) manquees.removeRange(3, manquees.length);
    // 20/11 : une bulle seulement pour un domaine qui a des nouveautés pas encore vues.
    final avecNouveau = groupes.where((g) => g.nouvelles.isNotEmpty).toList();
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      _TitreRubrique(titre: tr('Mes domaines suivis')),
      if (avecNouveau.isNotEmpty)
        SizedBox(
          height: 98,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            clipBehavior: Clip.none,
            itemCount: avecNouveau.length,
            separatorBuilder: (_, __) => const SizedBox(width: 6),
            itemBuilder: (context, i) => BulleDomaine(
              groupe: avecNouveau[i],
              onTap: () => _pousser(context, EcranStories(groupes: avecNouveau, depart: i)),
              onLongPress: () => _menuDomaine(context, avecNouveau[i]),
            ),
          ),
        ),
      // Maquette 106 B (20/11) : « Tu les as manquées » remplace « Dernières dans tes domaines »,
      // qui répétait le top et « Nouveau pour vous ».
      if (manquees.isNotEmpty) ...[
        const SizedBox(height: 8),
        Text(tr('Tu les as manquées').enMajuscules,
            style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret)),
        const SizedBox(height: 4),
        for (final a in manquees)
          _LigneSuivi(
            avancee: a,
            detail: trv('il y a {n} jours', {'n': '${DateTime.now().difference(a.ajouteLe ?? a.publieLe).inDays}'}),
            onTap: () => ouvrirAvancee(context, manquees, a),
          ),
      ],
    ]);
  }

  /// Appui long sur une bulle : voir tout le domaine, tout marquer comme vu, ne plus le suivre.
  void _menuDomaine(BuildContext context, GroupeDomaine g) {
    final p = palette(context);
    final f = familleDe(g.famille);
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: p.carte,
      builder: (ctx) => SafeArea(
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 16, 20, 4),
            child: Text(tr(f.nom), style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          ListTile(
            leading: Icon(Icons.view_list_rounded, color: p.texte),
            title: Text(tr('Voir toutes les fiches de ce domaine')),
            onTap: () {
              Navigator.pop(ctx);
              _pousser(context, EcranDomaineMag(fil: _fil, famille: g.famille));
            },
          ),
          if (g.nouvelles.isNotEmpty)
            ListTile(
              leading: Icon(Icons.done_all_rounded, color: p.texte),
              title: Text(tr('Tout marquer comme vu')),
              onTap: () {
                Navigator.pop(ctx);
                for (final a in g.nouvelles) {
                  etat.marquerLue(a.id);
                }
              },
            ),
          ListTile(
            leading: Icon(Icons.remove_circle_outline_rounded, color: p.texte),
            title: Text(tr('Ne plus suivre ce domaine')),
            onTap: () {
              Navigator.pop(ctx);
              etat.basculerSuivi(g.famille);
            },
          ),
          const SizedBox(height: 8),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ en-tête

class _EnTete extends StatelessWidget {
  final String fil;
  final ValueChanged<String> onFil;
  final bool miseAJour;
  const _EnTete({required this.fil, required this.onFil, required this.miseAJour});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget onglet(String code, String texte, [int badge = 0]) {
      final actif = code == fil;
      return InkWell(
        onTap: () => onFil(code),
        borderRadius: BorderRadius.circular(8),
        child: Container(
          padding: const EdgeInsets.only(bottom: 6, top: 4),
          decoration: BoxDecoration(
              border: Border(bottom: BorderSide(color: actif ? p.texte : Colors.transparent, width: 3))),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Text(tr(texte),
                style: police(policeTexte,
                    taille: 17, graisse: FontWeight.w800, couleur: actif ? p.texte : p.texteDiscret)),
            if (badge > 0) ...[
              const SizedBox(width: 5),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
                decoration: BoxDecoration(color: const Color(0xFFFF5A8A), borderRadius: BorderRadius.circular(8)),
                child: Text('$badge', style: police(policeTexte, taille: 11, graisse: FontWeight.w800, couleur: Colors.white)),
              ),
            ],
          ]),
        ),
      );
    }

    return Padding(
      padding: const EdgeInsetsDirectional.fromSTEB(20, 16, 8, 10),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const LogoNovaStem(taille: 30, anime: true),
          const Spacer(),
          if (miseAJour)
            Padding(
              padding: const EdgeInsetsDirectional.only(end: 6),
              child: SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: p.texteDiscret)),
            ),
          // Pastille de série (flamme + nombre) → « Mon parcours » ; cachée si la série est à 0 (19/12).
          ListenableBuilder(
            listenable: Listenable.merge([habitude, journal]),
            builder: (context, _) {
              final s = habitude.serie;
              if (s.serie == 0) return const SizedBox.shrink();
              return Padding(
                padding: const EdgeInsetsDirectional.only(end: 2),
                child: PastilleSerie(serie: s, onTap: () => ouvrirParcours(context)),
              );
            },
          ),
          IconButton(
            tooltip: tr('Rechercher'),
            icon: Icon(Icons.search_rounded, color: p.texte),
            onPressed: () => _pousser(context, const EcranRechercheMag()),
          ),
          IconButton(
            tooltip: tr('Personnaliser l’accueil'),
            icon: Icon(Icons.tune_rounded, color: p.texte),
            onPressed: () => ouvrirPersonnalisation(context),
          ),
        ]),
        const SizedBox(height: 8),
        // Les 4 onglets répartis sur toute la largeur (demande de Maxime du 08/11, planche 85).
        // 3e onglet « À venir » (maquette 70). Pas de pastille (choix de Maxime du 02/11 :
        // on ne savait pas quelle carte était « nouvelle »).
        Padding(
          padding: const EdgeInsetsDirectional.only(end: 12),
          child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            for (final (code, texte) in [('science', texteSciences), ('tech', texteTechnologies), ('avenir', 'À venir'), ('passe', 'Passé')])
              Flexible(child: FittedBox(fit: BoxFit.scaleDown, child: onglet(code, texte))),
          ]),
        ),
      ]),
    );
  }
}

class _BandeauHorsLigneMag extends StatelessWidget {
  const _BandeauHorsLigneMag();

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),
      decoration: BoxDecoration(color: p.encre, borderRadius: BorderRadius.circular(14)),
      child: Row(children: [
        Icon(Icons.cloud_off_rounded, size: 18, color: p.surEncre),
        const SizedBox(width: 10),
        Expanded(
          child: Text(tr('Hors ligne · voici le dernier fil enregistré. Les résumés restent lisibles.'),
              style: police(policeTexte, taille: 13, graisse: FontWeight.w600, couleur: p.surEncre, hauteur: 1.35)),
        ),
      ]),
    );
  }
}

// ------------------------------------------------------------------ éléments

class _TitreRubrique extends StatelessWidget {
  final String titre;
  final String? action;
  final VoidCallback? onAction;
  const _TitreRubrique({required this.titre, this.action, this.onAction});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
        Expanded(
          child: Text(titre, style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte)),
        ),
        if (action != null)
          InkWell(
            onTap: onAction,
            borderRadius: BorderRadius.circular(8),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 4),
              child: Text('$action →',
                  style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: const Color(0xFF3D7BFF))),
            ),
          ),
      ]),
    );
  }
}

/// « À la une » : grande carte dans la couleur du domaine (ou avec sa photo libre).
class _CarteUne extends StatelessWidget {
  final Avancee avancee;
  final String libelle;
  final VoidCallback onTap;
  const _CarteUne({required this.avancee, required this.libelle, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final a = avancee;
    final f = familleDe(a.famille);
    final n = a.autresSources.length;
    final contenu = Padding(
      padding: const EdgeInsets.all(18),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.end, children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
          decoration: BoxDecoration(color: Colors.white.withValues(alpha: 0.22), borderRadius: BorderRadius.circular(10)),
          child: Text(libelle.enMajuscules,
              style: police(policeTexte, taille: 11, graisse: FontWeight.w800, couleur: Colors.white)
                  .copyWith(letterSpacing: espaceLettres(1.2))),
        ),
        const SizedBox(height: 10),
        TexteArticle(a.titre,
            maxLines: 4,
            style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1.12)),
        const SizedBox(height: 10),
        Row(children: [
          _etoilesClaires(a.importance),
          Flexible(
            child: Text(' · ${a.source}${n > 0 ? ' ${n == 1 ? tr('+ 1 autre') : tr('+ {n} autres', n: n)}' : ''}',
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: police(policeTexte, taille: 13, couleur: Colors.white.withValues(alpha: 0.9))),
          ),
        ]),
      ]),
    );
    return Material(
      borderRadius: BorderRadius.circular(24),
      clipBehavior: Clip.antiAlias,
      color: f.couleur,
      child: InkWell(
        onTap: onTap,
        onLongPress: () => ouvrirMenuCarte(context, a),
        child: SizedBox(
          height: 250,
          child: Stack(fit: StackFit.expand, children: [
            if (a.image != null) ...[
              ImageGardee(url: a.image!),
              const DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [Color(0x10000000), Color(0xCC000000)],
                  ),
                ),
              ),
              if (estImageVideo(a.image)) Align(alignment: const Alignment(0, -0.35), child: BoutonLecture(video: a.video)),
            ] else
              DecoratedBox(
                decoration: BoxDecoration(
                  gradient: RadialGradient(
                    center: const Alignment(0.7, -0.7),
                    radius: 1.3,
                    colors: [_eclaircir(f.couleur, 0.35), f.couleur, _assombrir(f.couleur, 0.45)],
                    stops: const [0, 0.45, 1],
                  ),
                ),
                child: Align(
                  alignment: const Alignment(1.25, -1.35),
                  child: Icon(f.symbole, size: 190, color: Colors.white.withValues(alpha: 0.13)),
                ),
              ),
            contenu,
          ]),
        ),
      ),
    );
  }
}

/// Petites cartes à faire glisser (Nouveau pour vous, domaines suivis).
class _Carrousel extends StatelessWidget {
  final List<Avancee> liste;
  final List<Avancee> toutes;
  const _Carrousel({required this.liste, required this.toutes});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    // Maquette 103 ter (19/11) : toutes les cartes ont la même taille ; l'image en haut si la fiche
    // en a une, sinon le début de « La découverte » (l'accroche) prend sa place.
    return SizedBox(
      height: 262,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        clipBehavior: Clip.none,
        itemCount: liste.length,
        separatorBuilder: (_, __) => const SizedBox(width: 10),
        itemBuilder: (context, i) {
          final a = liste[i];
          final nouvelle = etat.estNouvelle(a);
          // Majeur (4★) en cuivre, Rupture (5★) en doré, comme dans les listes (choix de Maxime, 02/11)
          final enValeur = decorationEnValeur(context, a.importance, 18);
          return SizedBox(
            width: 172,
            child: DecoratedBox(
              decoration: enValeur ?? const BoxDecoration(),
              child: Material(
              color: enValeur == null ? p.carte : Colors.transparent,
              borderRadius: BorderRadius.circular(18),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () => ouvrirAvancee(context, toutes, a),
                onLongPress: () => ouvrirMenuCarte(context, a),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  if ((a.image ?? '').isNotEmpty)
                    SizedBox(height: 92, child: ImageAvancee(image: a.image!, video: a.video, tailleBouton: 36)),
                  Expanded(
                    child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Row(children: [
                      TuileFamille(famille: familleDe(a.famille), taille: 22),
                      const SizedBox(width: 6),
                      if (nouvelle)
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                          decoration: BoxDecoration(color: const Color(0xFFFF5A8A), borderRadius: BorderRadius.circular(6)),
                          child: Text(tr('NOUVEAU'),
                              style: police(policeTexte, taille: 10, graisse: FontWeight.w800, couleur: Colors.white)),
                        ),
                    ]),
                    const SizedBox(height: 8),
                    TexteArticle(a.titre,
                        maxLines: 4,
                        style: police(policeTitres, taille: 14, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.2)),
                    if ((a.image ?? '').isEmpty && a.decouverte.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Expanded(
                        child: TexteArticle(a.decouverte,
                            maxLines: 5,
                            style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.4)),
                      ),
                    ] else
                      const Spacer(),
                    Etoiles(note: a.importance, taille: 12, avecMot: false),
                  ]),
                ),
                  ),
                ]),
              ),
            ),
            ),
          );
        },
      ),
    );
  }
}

class _LigneTop extends StatelessWidget {
  final int rang;
  final Avancee avancee;
  final VoidCallback onTap;
  const _LigneTop({required this.rang, required this.avancee, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final f = familleDe(avancee.famille);
    // Majeur (4★) en cuivre, Rupture (5★) en doré (choix de Maxime, 02/11)
    final enValeur = decorationEnValeur(context, avancee.importance, 14);
    final couleurRang = couleurRangEnValeur(avancee.importance);
    return InkWell(
      onTap: onTap,
      onLongPress: () => ouvrirMenuCarte(context, avancee),
      child: Container(
        padding: EdgeInsets.symmetric(vertical: 11, horizontal: enValeur == null ? 0 : 10),
        margin: EdgeInsets.symmetric(vertical: enValeur == null ? 0 : 6),
        decoration: enValeur ?? BoxDecoration(border: Border(bottom: BorderSide(color: p.bordure))),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          SizedBox(
            width: 34,
            child: Text('$rang',
                style: police(policeTitres,
                    taille: 34, graisse: FontWeight.w800, couleur: couleurRang ?? p.bordure, hauteur: 0.95)),
          ),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr(f.nom),
                  style: police(policeTexte,
                      taille: 12, graisse: FontWeight.w700, couleur: estSombre(context) ? f.encreSombre : f.encreClaire)),
              const SizedBox(height: 3),
              TexteArticle(avancee.titre,
                  style: police(policeTitres, taille: 15, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.2)),
              const SizedBox(height: 4),
              Etoiles(note: avancee.importance, taille: 12),
            ]),
          ),
          if ((avancee.image ?? '').isNotEmpty) ...[
            const SizedBox(width: 10),
            ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: SizedBox(
                width: 68,
                height: 68,
                child: ImageAvancee(image: avancee.image!, video: avancee.video, boutonLecture: false),
              ),
            ),
          ],
        ]),
      ),
    );
  }
}

/// N° 1 du top de la semaine (maquette 104 B) : grande carte, image (ou visuel du domaine) en fond.
class _CarteTopUne extends StatelessWidget {
  final Avancee avancee;
  final VoidCallback onTap;
  const _CarteTopUne({required this.avancee, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final f = familleDe(avancee.famille);
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        borderRadius: BorderRadius.circular(18),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          onLongPress: () => ouvrirMenuCarte(context, avancee),
          child: SizedBox(
            height: 210,
            child: Stack(fit: StackFit.expand, children: [
              ImageAvancee(image: avancee.image!, video: avancee.video),
              const DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    stops: [0.3, 1],
                    colors: [Color(0x00000000), Color(0xE6000000)],
                  ),
                ),
              ),
              PositionedDirectional(
                start: 14,
                top: 8,
                child: Text('1',
                    style: police(policeTitres, taille: 38, graisse: FontWeight.w800, couleur: Colors.white, hauteur: 1)),
              ),
              PositionedDirectional(
                start: 14,
                end: 14,
                bottom: 12,
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
                  Text(tr(f.nom),
                      style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: Colors.white70)),
                  const SizedBox(height: 3),
                  TexteArticle(avancee.titre,
                      maxLines: 3,
                      style: police(policeTitres, taille: 18, graisse: FontWeight.w700, couleur: Colors.white, hauteur: 1.2)),
                  const SizedBox(height: 5),
                  // 21/11 : avec le mot (« Majeur »…), comme les n° 2 et 3.
                  Etoiles(note: avancee.importance, taille: 13, couleurMot: Colors.white),
                ]),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}

class _LigneSuivi extends StatelessWidget {
  final Avancee avancee;
  final VoidCallback onTap;
  final String? detail;
  const _LigneSuivi({required this.avancee, required this.onTap, this.detail});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final f = familleDe(avancee.famille);
    return InkWell(
      onTap: onTap,
      onLongPress: () => ouvrirMenuCarte(context, avancee),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 8),
        child: Row(children: [
          if ((avancee.image ?? '').isNotEmpty) ...[
            ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: SizedBox(
                  width: 60, height: 60, child: ImageAvancee(image: avancee.image!, video: avancee.video, boutonLecture: false)),
            ),
            const SizedBox(width: 12),
          ],
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                TuileFamille(famille: f, taille: 18),
                const SizedBox(width: 6),
                Expanded(
                  child: surUneLigne(Text(tr(f.nom),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte,
                          taille: 12, graisse: FontWeight.w700, couleur: estSombre(context) ? f.encreSombre : f.encreClaire))),
                ),
              ]),
              const SizedBox(height: 4),
              TexteArticle(avancee.titre,
                  maxLines: 2,
                  style: police(policeTitres, taille: 14.5, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.2)),
              if (detail != null) ...[
                const SizedBox(height: 3),
                Text(detail!, style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
              ],
            ]),
          ),
        ]),
      ),
    );
  }
}

class _TuileDomaine extends StatelessWidget {
  final String famille;
  final int nombre;
  final VoidCallback onTap;
  const _TuileDomaine({required this.famille, required this.nombre, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final f = familleDe(famille);
    // Domaine sans avancée ce mois-ci : tuile pâle « Rien ce mois-ci » (choix de Maxime, 10/11).
    return Opacity(
      opacity: nombre == 0 ? 0.45 : 1,
      child: Material(
      color: f.couleur,
      borderRadius: BorderRadius.circular(16),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsetsDirectional.fromSTEB(12, 10, 10, 10),
          child: Row(children: [
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                Text(tr(f.nom),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: f.icone, hauteur: 1.1)),
                surUneLigne(Text(nombre == 0 ? tr('Rien ce mois-ci') : nombre == 1 ? tr('1 avancée') : tr('{n} avancées', n: nombre),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: f.icone.withValues(alpha: 0.85), hauteur: 1.2))),
              ]),
            ),
            Icon(f.symbole, color: f.icone.withValues(alpha: 0.5), size: 22),
          ]),
        ),
      ),
    ),
    );
  }
}

// ------------------------------------------------------------------ listes

/// Page avec un titre, un bouton retour, des réglages éventuels et une liste de cartes.
class _PageListe extends StatelessWidget {
  final String titre;
  final Widget? droite;
  final List<Widget> enTete;
  final List<Avancee> liste;
  final String? vide;
  const _PageListe({required this.titre, this.droite, this.enTete = const [], required this.liste, this.vide});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      body: SafeArea(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Padding(
            padding: const EdgeInsetsDirectional.fromSTEB(4, 8, 12, 4),
            child: Row(children: [
              IconButton(
                  tooltip: tr('Retour'),
                  icon: Icon(Icons.arrow_back_rounded, color: p.texte),
                  onPressed: () => Navigator.of(context).pop()),
              Expanded(
                child: surUneLigne(Text(titre,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte))),
              ),
              if (droite != null) droite!,
            ]),
          ),
          for (final w in enTete) Padding(padding: const EdgeInsets.fromLTRB(16, 4, 16, 6), child: w),
          Expanded(
            child: liste.isEmpty
                ? MessageCentre(icone: Icons.inbox_outlined, titre: vide ?? tr('Rien à afficher'), detail: '')
                : ListView.builder(
                    padding: const EdgeInsets.fromLTRB(16, 6, 16, 28),
                    // Une annonce toutes les 8 avancées (pubs.dart), jamais en 1re position.
                    itemCount: nbAvecPubs(liste.length),
                    itemBuilder: (context, i) {
                      if (estPub(i)) {
                        // Annonce de la taille exacte d'une avancée sans image (la précédente).
                        return PubListe(
                            carte: CarteAvancee(avancee: liste[indexAvancee(i)], onTap: () {}, sansImage: true, maxLignesTitre: 2));
                      }
                      pubListeApproche(i, liste.length);
                      final k = indexAvancee(i);
                      return Padding(
                        padding: const EdgeInsets.only(bottom: 10),
                        child: CarteBalayable(
                          avancee: liste[k],
                          onTap: () => Navigator.of(context).push(MaterialPageRoute(
                              builder: (_) => EcranDetailFil(liste: List.of(liste), depart: k))),
                        ),
                      );
                    },
                  ),
          ),
        ]),
      ),
    );
  }
}

/// Barre de choix compacte (période…).
class _Segments<T> extends StatelessWidget {
  final List<(T, String)> options;
  final T valeur;
  final ValueChanged<T> onChange;
  final bool surCouleur;
  const _Segments({required this.options, required this.valeur, required this.onChange, this.surCouleur = false});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(
          color: surCouleur ? Colors.white.withValues(alpha: 0.2) : p.pastille, borderRadius: BorderRadius.circular(14)),
      child: Row(children: [
        for (final (v, t) in options)
          Expanded(
            child: GestureDetector(
              onTap: () => onChange(v),
              child: Container(
                height: 36,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                    color: v == valeur ? (surCouleur ? Colors.white : p.carte) : Colors.transparent,
                    borderRadius: BorderRadius.circular(11)),
                child: Text(t,
                    style: police(policeTexte,
                        taille: 13,
                        graisse: FontWeight.w800,
                        couleur: surCouleur ? (v == valeur ? const Color(0xFF17161F) : Colors.white) : (v == valeur ? p.texte : p.texteDiscret))),
              ),
            ),
          ),
      ]),
    );
  }
}

class EcranNouveautesMag extends StatelessWidget {
  final String fil;
  const EcranNouveautesMag({super.key, required this.fil});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([etat, filsAvancees]),
        builder: (context, _) {
          final p = palette(context);
          // Même règle que la rubrique (maquette 107 A) : sans les domaines suivis s'ils ont leurs bulles
          final suivis = etat.rubriqueActive('suivis') ? etat.domainesSuivis : const <String>{};
          final l = filsAvancees.tousDomaines(fil).where((a) => etat.estNouvelle(a) && !suivis.contains(a.famille)).toList()
            ..sort((a, b) => b.publieLe.compareTo(a.publieLe));
          return _PageListe(
            titre: tr('À découvrir'),
            droite: l.isEmpty
                ? null
                : TextButton(
                    onPressed: () {
                      for (final a in l) {
                        etat.marquerLue(a.id);
                      }
                    },
                    child: Text(tr('Tout marquer lu'),
                        style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: const Color(0xFF3D7BFF))),
                  ),
            enTete: [
              if (l.isNotEmpty)
                Text(l.length == 1 ? tr('1 avancée') : tr('{n} avancées', n: l.length),
                    style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            ],
            liste: l,
            // Pendant le téléchargement : « Mise à jour… » plutôt que « Vous êtes à jour »
            vide: filsAvancees.enCours.contains(fil) ? tr('Mise à jour…') : tr('Tu es à jour'),
          );
        },
      );
}

/// 26/11 (Maxime) : écran ouvert depuis une notification de plusieurs avancées. Il montre les avancées
/// récentes (3 jours) des domaines notifiés, au niveau d'importance choisi dans les réglages des
/// notifications — lues comprises, pour retrouver celle qu'on vient d'ouvrir.
class EcranNotifiees extends StatelessWidget {
  final String fil;
  const EcranNotifiees({super.key, required this.fil});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([etat, filsAvancees]),
        builder: (context, _) {
          final p = palette(context);
          final l = filsAvancees.tousDomaines(fil).where((a) {
            final d = a.ajouteLe;
            final min = etat.minDeFamille(a.famille);
            return d != null && DateTime.now().difference(d) < dureeNouveaute && min > 0 && a.importance >= min;
          }).toList()
            ..sort((a, b) => b.publieLe.compareTo(a.publieLe));
          return _PageListe(
            titre: tr('Mes domaines suivis'),
            enTete: [
              if (l.isNotEmpty)
                Text(l.length == 1 ? tr('1 avancée') : tr('{n} avancées', n: l.length),
                    style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            ],
            liste: l,
            vide: filsAvancees.enCours.contains(fil) ? tr('Mise à jour…') : tr('Tu es à jour'),
          );
        },
      );
}

class EcranTopMag extends StatefulWidget {
  final String fil;
  const EcranTopMag({super.key, required this.fil});

  @override
  State<EcranTopMag> createState() => _EcranTopMagState();
}

class _EcranTopMagState extends State<EcranTopMag> {
  int _jours = 7;
  String? _famille; // null = tout
  bool _importance = true;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([etat, filsAvancees]),
        builder: (context, _) {
          final p = palette(context);
          var l = surPeriode(filsAvancees.visibles(widget.fil), _jours);
          if (_famille != null) l = l.where((a) => a.famille == _famille).toList();
          l = _importance ? parImportance(l) : (l..sort((a, b) => b.publieLe.compareTo(a.publieLe)));
          final visibles = famillesDuFil(widget.fil).where(etat.famillesVisibles(widget.fil).contains).toList();
          Widget puce(String? code) {
            final actif = code == _famille;
            final f = code == null ? null : familleDe(code);
            return Padding(
              padding: const EdgeInsetsDirectional.only(end: 7),
              child: GestureDetector(
                onTap: () => setState(() => _famille = code),
                child: Container(
                  height: 36,
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  decoration: BoxDecoration(
                    color: actif ? (f?.couleur ?? p.encre) : p.carte,
                    borderRadius: BorderRadius.circular(18),
                    border: Border.all(color: actif ? Colors.transparent : p.bordure),
                  ),
                  child: Row(mainAxisSize: MainAxisSize.min, children: [
                    if (f != null && !actif) ...[
                      Container(width: 10, height: 10, decoration: BoxDecoration(color: f.couleur, shape: BoxShape.circle)),
                      const SizedBox(width: 6),
                    ],
                    Text(f == null ? tr('Tout') : tr(f.nom),
                        style: police(policeTexte,
                            taille: 13, graisse: FontWeight.w700, couleur: actif ? (f?.icone ?? p.surEncre) : p.texte)),
                  ]),
                ),
              ),
            );
          }

          return _PageListe(
            titre: tr('Le top'),
            droite: TextButton.icon(
              onPressed: () => setState(() => _importance = !_importance),
              icon: Icon(Icons.swap_vert_rounded, color: p.texte, size: 18),
              label: Text(tr(_importance ? texteTriImportant : texteTriRecent),
                  style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: p.texte)),
            ),
            enTete: [
              _Segments<int>(
                options: [for (final (t, j) in _periodesTop) (j, tr(t))],
                valeur: _jours,
                onChange: (j) => setState(() => _jours = j),
              ),
              SizedBox(
                height: 36,
                child: ListView(scrollDirection: Axis.horizontal, children: [puce(null), for (final f in visibles) puce(f)]),
              ),
            ],
            liste: l,
            vide: tr('Pas encore d’avancée ici'),
          );
        },
      );
}

class EcranDomaineMag extends StatefulWidget {
  final String fil;
  final String famille;
  const EcranDomaineMag({super.key, required this.fil, required this.famille});

  @override
  State<EcranDomaineMag> createState() => _EcranDomaineMagState();
}

class _EcranDomaineMagState extends State<EcranDomaineMag> {
  int _jours = 31;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([etat, filsAvancees]),
        builder: (context, _) {
          final p = palette(context);
          final f = familleDe(widget.famille);
          final toutes = (filsAvancees.fils[widget.fil] ?? const <Avancee>[])
              .where((a) => a.famille == widget.famille && !etat.estMasquee(a))
              .toList();
          var l = surPeriode(toutes, _jours)..sort((a, b) => b.publieLe.compareTo(a.publieLe));
          if (etat.triDomainesImportance) l = parImportance(l);
          final importantes = l.where((a) => a.importance >= 3).length;
          final suivi = etat.domainesSuivis.contains(widget.famille);
          return Scaffold(
            backgroundColor: p.fond,
            body: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Container(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topRight,
                    end: Alignment.bottomLeft,
                    colors: [_eclaircir(f.couleur, 0.2), _assombrir(f.couleur, 0.25)],
                  ),
                ),
                child: SafeArea(
                  bottom: false,
                  child: Padding(
                    padding: const EdgeInsetsDirectional.fromSTEB(4, 8, 16, 16),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Row(children: [
                        IconButton(
                            tooltip: tr('Retour'),
                            icon: Icon(Icons.arrow_back_rounded, color: f.icone),
                            onPressed: () => Navigator.of(context).pop()),
                        Expanded(
                          child: surUneLigne(Text(tr(f.nom),
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: police(policeTitres, taille: 26, graisse: FontWeight.w800, couleur: f.icone)), mini: .6),
                        ),
                        TextButton.icon(
                          style: TextButton.styleFrom(
                            backgroundColor: suivi ? f.icone : f.icone.withValues(alpha: 0.2),
                            shape: const StadiumBorder(),
                          ),
                          onPressed: () {
                            etat.basculerSuivi(widget.famille);
                            if (!suivi) {
                              afficherMessage(context, tr('Ce domaine apparaîtra dans « Mes domaines suivis ».'),
                                  icone: Icons.check_rounded);
                            }
                          },
                          icon: Icon(suivi ? Icons.check_rounded : Icons.add_rounded,
                              size: 18, color: suivi ? f.couleur : f.icone),
                          label: Text(tr(suivi ? 'Suivi' : 'Suivre'),
                              style: police(policeTexte,
                                  taille: 13, graisse: FontWeight.w800, couleur: suivi ? f.couleur : f.icone)),
                        ),
                      ]),
                      Padding(
                        padding: const EdgeInsetsDirectional.fromSTEB(12, 0, 0, 10),
                        child: Row(children: [
                          Expanded(
                            child: Text(
                                '${l.length == 1 ? tr('1 avancée') : tr('{n} avancées', n: l.length)} · ★★★+ $importantes',
                                style: police(policeTexte, taille: 14, couleur: f.icone.withValues(alpha: 0.9))),
                          ),
                          // Tri : même style de bouton que « Suivre ».
                          TextButton.icon(
                            style: TextButton.styleFrom(
                              backgroundColor: f.icone.withValues(alpha: 0.2),
                              shape: const StadiumBorder(),
                            ),
                            onPressed: etat.basculerTriDomaines,
                            icon: Icon(etat.triDomainesImportance ? Icons.star_rounded : Icons.schedule_rounded, size: 18, color: f.icone),
                            label: Text(tr(etat.triDomainesImportance ? texteTriImportant : texteTriRecent),
                                style: police(policeTexte, taille: 13, graisse: FontWeight.w800, couleur: f.icone)),
                          ),
                        ]),
                      ),
                      Padding(
                        padding: const EdgeInsetsDirectional.only(start: 12),
                        child: _Segments<int>(
                          surCouleur: true,
                          options: [(7, tr('Semaine')), (31, tr('Mois')), (366, tr('Année'))],
                          valeur: _jours,
                          onChange: (j) => setState(() => _jours = j),
                        ),
                      ),
                    ]),
                  ),
                ),
              ),
              Expanded(
                child: l.isEmpty
                    ? MessageCentre(icone: Icons.inbox_outlined, titre: tr('Pas encore d’avancée ici'), detail: '')
                    : ListView.builder(
                        padding: const EdgeInsets.fromLTRB(16, 14, 16, 28),
                        itemCount: nbAvecPubs(l.length),
                        itemBuilder: (context, i) {
                          if (estPub(i)) {
                            return PubListe(
                                carte: CarteAvancee(avancee: l[indexAvancee(i)], onTap: () {}, sansImage: true, maxLignesTitre: 2));
                          }
                          pubListeApproche(i, l.length);
                          final k = indexAvancee(i);
                          return Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: CarteBalayable(
                              avancee: l[k],
                              onTap: () => Navigator.of(context)
                                  .push(MaterialPageRoute(builder: (_) => EcranDetailFil(liste: List.of(l), depart: k))),
                            ),
                          );
                        },
                      ),
              ),
            ]),
          );
        },
      );
}

class EcranAnneeMag extends StatelessWidget {
  final String fil;
  const EcranAnneeMag({super.key, required this.fil});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([etat, filsAvancees]),
        builder: (context, _) {
          final p = palette(context);
          final l = surPeriode(filsAvancees.visibles(fil), 366);
          final mois = <DateTime, List<Avancee>>{};
          for (final a in l) {
            mois.putIfAbsent(DateTime(a.publieLe.year, a.publieLe.month), () => []).add(a);
          }
          final cles = mois.keys.toList()..sort((a, b) => b.compareTo(a));
          return Scaffold(
            backgroundColor: p.fond,
            body: SafeArea(
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                Padding(
                  padding: const EdgeInsetsDirectional.fromSTEB(4, 8, 12, 4),
                  child: Row(children: [
                    IconButton(
                        tooltip: tr('Retour'),
                        icon: Icon(Icons.arrow_back_rounded, color: p.texte),
                        onPressed: () => Navigator.of(context).pop()),
                    Expanded(
                      child: Text(tr('Toute l’année'),
                          style: police(policeTitres, taille: 22, graisse: FontWeight.w800, couleur: p.texte)),
                    ),
                  ]),
                ),
                Expanded(
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(16, 6, 16, 28),
                    children: [
                      for (final m in cles)
                        Builder(builder: (context) {
                          final duMois = mois[m]!..sort((a, b) => b.publieLe.compareTo(a.publieLe));
                          final meilleure = parImportance(duMois).first;
                          final importantes = duMois.where((a) => a.importance >= 3).length;
                          return Container(
                            margin: const EdgeInsets.only(bottom: 10),
                            padding: const EdgeInsets.all(14),
                            decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
                            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
                                Expanded(
                                  child: Text(enTeteMois(m),
                                      style: police(policeTitres, taille: 21, graisse: FontWeight.w800, couleur: p.texte)),
                                ),
                                Text(
                                    '${duMois.length == 1 ? tr('1 avancée') : tr('{n} avancées', n: duMois.length)} · ★★★+ $importantes',
                                    style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                              ]),
                              const SizedBox(height: 10),
                              Text(tr('L’avancée du mois').enMajuscules,
                                  style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: p.texteDiscret)
                                      .copyWith(letterSpacing: espaceLettres(0.8))),
                              const SizedBox(height: 4),
                              InkWell(
                                onTap: () => ouvrirAvancee(context, duMois, meilleure),
                                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                                  TexteArticle(meilleure.titre,
                                      style: police(policeTitres,
                                          taille: 15, graisse: FontWeight.w600, couleur: p.texte, hauteur: 1.2)),
                                  const SizedBox(height: 4),
                                  Etoiles(note: meilleure.importance, taille: 12),
                                ]),
                              ),
                              const SizedBox(height: 8),
                              InkWell(
                                onTap: () => _pousser(
                                    context,
                                    _PageListe(
                                      titre: enTeteMois(m),
                                      liste: duMois,
                                    )),
                                child: Padding(
                                  padding: const EdgeInsets.symmetric(vertical: 4),
                                  child: Text('${tr('Voir le mois')} →',
                                      style: police(policeTexte,
                                          taille: 14, graisse: FontWeight.w700, couleur: const Color(0xFF3D7BFF))),
                                ),
                              ),
                            ]),
                          );
                        }),
                    ],
                  ),
                ),
              ]),
            ),
          );
        },
      );
}

// Recherche : voir recherche.dart (maquettes 102, 19/11).

// ------------------------------------------------------------------ personnaliser

const Map<String, (String, String)> _nomsRubriques = {
  'une': ('À la une', 'La plus grande avancée du jour'),
  'nouveau': ('À découvrir', 'Les nouveautés des domaines que tu ne suis pas'),   // ex-« Nouveau pour vous » (25/11)
  'top': ('Le top de la semaine', 'Les 3 plus importantes'),
  'domaines': ('Ce mois-ci par domaine', 'Les tuiles de couleur'),
  'suivis': ('Mes domaines suivis', 'Une rubrique par domaine suivi'),
  'avenir': ('À venir', 'Les prochains rendez-vous, avec compte à rebours'),
};

/// « Personnaliser l'accueil » : afficher ou masquer chaque rubrique, et changer leur ordre.
void ouvrirPersonnalisation(BuildContext context) {
  final p = palette(context);
  var liste = List.of(etat.rubriques);
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: p.carte,
    builder: (context) => StatefulBuilder(
      builder: (context, majFeuille) => SafeArea(
        // La feuille défile sur les petits écrans (19/12).
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Text(tr('Personnaliser l’accueil'),
                style: police(policeTitres, taille: 23, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 4),
            Text(tr('Glisser ≡ pour changer l’ordre des rubriques.'),
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            const SizedBox(height: 8),
            // Flexible + shrinkWrap (18/12) : la liste défile si l'écran est trop petit pour toutes les rubriques.
            Flexible(
              child: ReorderableListView(
                buildDefaultDragHandles: false,
                shrinkWrap: true,
                onReorder: (de, vers) => majFeuille(() {
                  if (vers > de) vers -= 1;
                  final x = liste.removeAt(de);
                  liste.insert(vers, x);
                  etat.changerRubriques(liste);
                }),
                children: [
                  for (var i = 0; i < liste.length; i++)
                    SizedBox(
                      key: ValueKey(liste[i].$1),
                      height: 72,
                      child: Row(children: [
                        ReorderableDragStartListener(
                          index: i,
                          child: Padding(
                            padding: const EdgeInsetsDirectional.only(end: 12),
                            child: Icon(Icons.drag_handle_rounded, color: p.texteDiscret),
                          ),
                        ),
                        Expanded(
                          child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
                            Text(tr(_nomsRubriques[liste[i].$1]!.$1),
                                style: police(policeTexte, taille: 15, graisse: FontWeight.w700, couleur: p.texte)),
                            Text(tr(_nomsRubriques[liste[i].$1]!.$2),
                                style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
                          ]),
                        ),
                        Switch(
                          value: liste[i].$2,
                          activeTrackColor: p.encre,
                          onChanged: (v) => majFeuille(() {
                            liste[i] = (liste[i].$1, v);
                            etat.changerRubriques(liste);
                          }),
                        ),
                      ]),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 10),
            // Les jeux ne sont plus une rubrique (20/12) : ils ont leur onglet « Jouer ».
            Row(children: [
              Icon(Icons.sports_esports_rounded, size: 18, color: p.texteDiscret),
              const SizedBox(width: 8),
              Expanded(
                child: Text(tr('Les jeux du jour et ta collection sont dans l’onglet Jouer, en bas de l’écran.'),
                    style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
              ),
            ]),
            const SizedBox(height: 12),
            SizedBox(
              height: 52,
              child: FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: p.encre,
                  foregroundColor: p.surEncre,
                  shape: const StadiumBorder(),
                  textStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700),
                ),
                onPressed: () => Navigator.of(context).pop(),
                child: Text(tr('Terminé')),
              ),
            ),
          ]),
        ),
      ),
    ),
  );
}
