// Publicités (Google AdMob) et achat « Retirer les annonces » (Google Play), sur Android.
//
// Emplacements (scénario D, planche 80, choix de Maxime du 03/11/2026) :
//   - un bloc sur l'accueil, après « Nouveau pour vous » (BlocPub(accueil: true)) ;
//   - une annonce toutes les 8 avancées dans les listes, jamais en 1re position (BlocPub()) ;
//   - une annonce toutes les 8 cartes dans « À venir » et, depuis le 29/12/2026, dans « Passé » (PubEvenement()) ;
//   - un petit bandeau en bas d'une avancée ou d'un événement ouvert (BandeauPub()) ;
//   - partie « Jouer » (21/12/2026, demande de Maxime, même style) : un bandeau fixe en bas de l'onglet Jouer
//     et de chaque écran de cartes et de jeu (BandeauPub(jeux: true)) ;
//     22/12 : le même bandeau en bas de « Toutes les cartes » et des catégories, une petite annonce au bas du tableau
//     des éléments, de « Mes raretés » et de « Doubles et fabrication », et après la 8e carte d'une recherche.
// 27/12/2026 (rapport AdMob de Maxime : beaucoup de demandes, presque aucune pub vue) :
//   - aucune pub sur les téléphones-robots de Google ;
//   - une annonce n'est demandée que lorsque sa place approche (avant : 8 à chaque ouverture) ;
//   - la place des bandeaux est toujours gardée : une annonce en retard s'affiche sans rien faire bouger.
// Jamais : « À la une », notifications, favoris, réglages, présentation ; ni pendant une question d'un jeu ou
// l'ouverture d'une pochette (AdMob déconseille les bannières sur un écran où l'on joue : clics par erreur).
//
// Consentement RGPD : formulaire de Google (UMP), réglé dans AdMob →
// « Confidentialité et messages ». Il s'affiche au premier lancement en Europe.

import 'dart:async';
import 'dart:io' show Platform;

import 'package:flutter/material.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import 'package:in_app_purchase/in_app_purchase.dart';

import 'etat.dart';
import 'langues.dart';
import 'pubs_commun.dart';
import 'reglages.dart';
import 'stats.dart' show appareilDeTest, detecterAppareilDeTest;
import 'widgets.dart';

// Emplacements de TEST de Google : utilisés sur le téléphone de Maxime
// (« hors statistiques »), pour ne jamais toucher à ses propres vraies pubs
// (interdit par AdMob).
const String _testBandeau = 'ca-app-pub-3940256099942544/9214589741';

bool _demarre = false;
Future<void>? _preparation;
DateTime? _debutAccueil;

/// Appelé TRÈS TÔT au démarrage de l'app (18/11/2026), quand la présentation du premier
/// lancement est déjà faite : consentement, démarrage d'AdMob et préchargement se font
/// pendant que l'app charge ses données. Les pubs sont ainsi prêtes en arrivant sur l'accueil.
void prechargerPubs() {
  if (!Platform.isAndroid) return;
  _preparation ??= _preparer();
}

Future<void> _preparer() async {
  if (!pubsConfigurees || !etat.pubsVoulues) return;
  try {
    // 0) Téléphone-robot de Google (test automatique de chaque version envoyée) : aucune pub. Le téléphone de
    // Maxime (« hors statistiques ») garde ses pubs de test, même si l'appli ne vient pas du Play Store.
    await detecterAppareilDeTest();
    if (appareilDeTest && !etat.statsExclues) return;
    // 1) Consentement RGPD (formulaire de Google, seulement si nécessaire).
    final fini = Completer<void>();
    ConsentInformation.instance.requestConsentInfoUpdate(
      ConsentRequestParameters(),
      () => ConsentForm.loadAndShowConsentFormIfRequired((_) {
        if (!fini.isCompleted) fini.complete();
      }),
      (_) {
        if (!fini.isCompleted) fini.complete();
      },
    );
    await fini.future.timeout(const Duration(minutes: 3), onTimeout: () {});
    if (!await ConsentInformation.instance.canRequestAds()) return;
    // 2) Démarrage d'AdMob. Annonces « tout public » seulement.
    await MobileAds.instance.initialize();
    await MobileAds.instance.updateRequestConfiguration(
      RequestConfiguration(maxAdContentRating: MaxAdContentRating.pg),
    );
    pubsPretes.value = true;
    // 3) Préchargement de la seule annonce visible dès l'ouverture : celle de l'accueil.
    _reserve.prevoir(FormatPub.accueil);
    etat.addListener(() => etat.pubsVoulues ? _reserve.remplir() : _reserve.vider());
  } catch (_) {
    // Pas de pub plutôt qu'une app qui plante.
  }
}

/// La pub de l'accueil est prête (ou Google n'en a pas : plus rien en cours).
bool _accueilPret() =>
    _reserve.nbPretes(FormatPub.accueil) + _reserve.prises(FormatPub.accueil) >= 1 ||
    (pubsPretes.value && !_reserve.chargeEncore(FormatPub.accueil));

/// Appelé une fois l'accueil affiché (après la présentation du premier lancement).
Future<void> demarrerPubs() async {
  if (_demarre || !Platform.isAndroid) return;
  _demarre = true;
  _debutAccueil = DateTime.now();
  unawaited(_demarrerAchats());
  if (!pubsConfigurees || !etat.pubsVoulues) return;
  prechargerPubs();
  // Déjà prêtes (préchargées pendant le démarrage) : pas d'écran de chargement du tout.
  if (pubsPretes.value && _accueilPret()) return;
  // 11/12 (étude « nouvel utilisateur ») : pas d'attente pendant les 24 premières heures. La
  // première impression compte le plus ; les pubs arrivent quand elles sont prêtes.
  final debut = etat.premierLancementLe;
  if (debut != null && DateTime.now().difference(debut) < const Duration(hours: 24)) return;
  // Sinon, écran de chargement jusqu'à ce que la pub de l'accueil soit prête, 4 s au plus.
  ecranChargementPubs.value = true;
  Timer(const Duration(seconds: 4), _finChargement); // 4 s au plus (choix de Maxime, 10/11)
  void verifier() {
    if (_accueilPret()) {
      _reserve.change.removeListener(verifier);
      _finChargement();
    }
  }
  _reserve.change.addListener(verifier);
  await _preparation;
  if (!pubsPretes.value) _finChargement();
  verifier();
}

/// Pendant les 20 premières secondes sur l'accueil, une pub d'accueil arrivée en retard
/// est quand même affichée (avec une petite animation) au lieu de laisser la case vide.
bool get _accueilRecent =>
    _debutAccueil != null && DateTime.now().difference(_debutAccueil!) < const Duration(seconds: 20);

void _finChargement() => ecranChargementPubs.value = false;

// ---------------------------------------------------------------------------
// Réserve d'annonces préchargées (08/11/2026, demande de Maxime : une annonce ne
// doit jamais « apparaître » sous les yeux de la personne).
//
// Règle d'affichage d'un emplacement :
//   - s'il y a une annonce prête au moment où l'emplacement est construit, il la prend ;
//   - sinon il reste vide (0 pixel) et n'en prend une que lorsqu'il est SOUS le bas
//     de l'écran (jamais visible au moment où elle arrive, aucun saut du contenu lu) ;
//   - un bandeau (fiche, événement, « Jouer ») garde sa place : l'annonce s'y pose dès qu'elle arrive.
//
// Demandes à Google (27/12/2026) : autant d'annonces que d'emplacements construits qui attendent (Flutter construit une
// case de liste juste avant qu'elle n'arrive à l'écran), plus une d'avance quand une place approche (prevoir).
// ---------------------------------------------------------------------------

enum FormatPub {
  /// Accueil (planche 85, format B) : pleine largeur, jusqu'à 250 px de haut.
  accueil,

  /// Listes d'avancées (planche 84 B) : pleine largeur, dans la place d'une avancée sans image.
  liste,

  /// « À venir » (planche 84 B) : pleine largeur, dans la place d'un événement.
  evenement,

  /// Bandeau adaptatif en bas d'une avancée ouverte.
  bandeau,

  /// Partie « Jouer » : bandeau fixe en bas de chaque écran.
  jeuxBandeau;

  bool get estBandeau => this == bandeau || this == jeuxBandeau;

  /// Demandés seulement une fois l'onglet Jouer ouvert (l'onglet est construit dès le démarrage, mais caché).
  bool get attendJeux => this == jeuxBandeau;
}

/// L'onglet Jouer a-t-il été ouvert depuis le démarrage ?
bool _jeuxOuverts = false;

/// Appelé quand on ouvre l'onglet Jouer (coquille.dart) : son bandeau peut demander son annonce.
void preparerPubsJeux() {
  if (_jeuxOuverts) return;
  _jeuxOuverts = true;
  _reserve.remplir();
}

/// Liste de [n] avancées, case [i] construite : si une annonce est prévue 3 cases plus bas, on la demande maintenant.
void pubListeApproche(int i, int n) {
  if (i + 3 < nbAvecPubs(n) && estPub(i + 3)) Future.microtask(() => _reserve.prevoir(FormatPub.liste));
}

class _Reserve {
  /// Emplacements construits qui n'ont pas encore d'annonce.
  final Map<FormatPub, int> _attentes = {for (final f in FormatPub.values) f: 0};

  /// Formats dont une place approche : une annonce d'avance.
  final Set<FormatPub> _prevus = {};

  /// Nombre d'annonces utiles maintenant.
  int _besoin(FormatPub f) {
    if (f.attendJeux && !_jeuxOuverts) return 0;
    final n = _attentes[f]!;
    return n == 0 && _prevus.contains(f) ? 1 : n;
  }

  void prevoir(FormatPub f) {
    _prevus.add(f);
    remplir();
  }

  void attendre(FormatPub f) {
    _attentes[f] = _attentes[f]! + 1;
    Future.microtask(remplir);
  }

  void nePlusAttendre(FormatPub f) => _attentes[f] = _attentes[f]! - 1;

  /// Une annonce préchargée trop ancienne n'est plus servie (Google conseille moins d'une heure).
  static const Duration duree = Duration(minutes: 50);

  final Map<FormatPub, List<(BannerAd, DateTime)>> _pretes = {for (final f in FormatPub.values) f: []};
  final Map<FormatPub, int> _enCours = {for (final f in FormatPub.values) f: 0};
  final Map<FormatPub, int> _echecs = {for (final f in FormatPub.values) f: 0};
  final Map<FormatPub, Timer?> _relances = {};
  final Map<BannerAd, AdSize> _tailles = {};

  /// Taille réelle de l'annonce (sinon celle demandée).
  AdSize taille(BannerAd ad) => _tailles[ad] ?? ad.size;
  void oublier(BannerAd ad) => _tailles.remove(ad);

  /// Prévient les emplacements en attente qu'une annonce est prête.
  final ValueNotifier<int> change = ValueNotifier(0);

  /// Prévient les annonces affichées qu'une taille a changé.
  final ValueNotifier<int> renouvelees = ValueNotifier(0);

  String _id(FormatPub f) {
    final test = etat.statsExclues;
    switch (f) {
      // Test : emplacement de test « bannière ADAPTATIVE » de Google (l'emplacement de test
      // fixe ne renvoie qu'une bande de 50 px, d'où la pub minuscule vue le 08/11).
      case FormatPub.accueil:
        return test ? _testBandeau : idPubAccueil;
      case FormatPub.liste:
      case FormatPub.evenement:
        return test ? _testBandeau : idPubListe;
      case FormatPub.bandeau:
        return test ? _testBandeau : idPubBandeau;
      case FormatPub.jeuxBandeau:
        return test ? _testBandeau : idPubBandeau;
    }
  }

  /// Hauteur maximale de l'annonce (bannière « adaptative intégrée » : Google choisit
  /// une image pleine largeur, au plus aussi haute que ça).
  static const Map<FormatPub, int> hauteurMax = {
    FormatPub.accueil: 250,
    FormatPub.liste: 116, // + la ligne « Publicité » = la place d'une avancée sans image (titre sur 2 lignes)
    FormatPub.evenement: 76, // la place d'un événement (sans ligne « Publicité »)
  };

  Future<AdSize?> _taille(FormatPub f) async {
    final vue = WidgetsBinding.instance.platformDispatcher.views.first;
    final ecran = (vue.physicalSize.width / vue.devicePixelRatio).truncate();
    if (f.estBandeau) return AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(ecran);
    // Largeur d'une carte : l'écran moins les marges de 16 px de chaque côté.
    return AdSize.getInlineAdaptiveBannerAdSize(ecran - 32, hauteurMax[f]!);
  }

  int nbPretes(FormatPub f) => _pretes[f]!.length;
  bool chargeEncore(FormatPub f) => _enCours[f]! > 0;
  final Map<FormatPub, int> _prises = {for (final f in FormatPub.values) f: 0};
  /// Annonces déjà placées dans un emplacement depuis le démarrage.
  int prises(FormatPub f) => _prises[f]!;

  void remplir() {
    if (!pubsAffichees) return;
    for (final f in FormatPub.values) {
      _jeterAnciennes(f);
      if (_relances[f]?.isActive ?? false) continue;
      while (_pretes[f]!.length + _enCours[f]! < _besoin(f)) {
        _enCours[f] = _enCours[f]! + 1;
        unawaited(_charger(f));
      }
    }
  }

  Future<void> _charger(FormatPub f) async {
    AdSize? taille;
    try {
      taille = await _taille(f);
    } catch (_) {}
    if (taille == null) {
      _enCours[f] = _enCours[f]! - 1;
      return;
    }
    // AdMob renouvelle tout seul l'annonce d'un bandeau (toutes les 30 à 60 s) et rappelle alors les fonctions
    // ci-dessous. Seule la PREMIÈRE réponse compte ici : sinon la même annonce repart dans la réserve et se retrouve à
    // deux endroits (« Erreur d'affichage », vu par Maxime le 23/12/2026), ou est détruite alors qu'elle est affichée.
    var repondu = false;
    BannerAd(
      adUnitId: _id(f),
      size: taille,
      request: const AdRequest(),
      listener: BannerAdListener(
        onAdLoaded: (ad) async {
          if (repondu) {
            // annonce renouvelée : elle peut avoir une autre hauteur
            if (_tailles.containsKey(ad) && await _mesurer(ad as BannerAd)) renouvelees.value++;
            return;
          }
          repondu = true;
          _echecs[f] = 0;
          final banniere = ad as BannerAd;
          await _mesurer(banniere);
          _enCours[f] = _enCours[f]! - 1; // après la mesure : sinon une 2e annonce serait demandée entre-temps
          if (!pubsAffichees) {
            oublier(banniere);
            ad.dispose();
            return;
          }
          _pretes[f]!.add((banniere, DateTime.now()));
          change.value++;
        },
        onAdFailedToLoad: (ad, _) {
          if (repondu) return; // renouvellement raté : l'annonce déjà affichée reste en place
          repondu = true;
          ad.dispose();
          _enCours[f] = _enCours[f]! - 1;
          _prevus.remove(f); // nouvel essai seulement si un emplacement attend vraiment
          change.value++;
          // Pas d'annonce disponible (fréquent au début) : on réessaie plus tard,
          // de plus en plus espacé (1 min, 2 min, 4 min… 15 min au plus).
          final n = _echecs[f] = _echecs[f]! + 1;
          final attente = Duration(seconds: (60 * (1 << (n - 1).clamp(0, 4))).clamp(60, 900));
          _relances[f]?.cancel();
          _relances[f] = Timer(attente, remplir);
        },
      ),
    ).load();
  }

  /// Taille réelle choisie par Google (bannière adaptative). Vrai si elle a changé.
  Future<bool> _mesurer(BannerAd ad) async {
    try {
      final reelle = await ad.getPlatformAdSize();
      final avant = taille(ad);
      if (reelle == null || (reelle.width == avant.width && reelle.height == avant.height && _tailles.containsKey(ad))) return false;
      _tailles[ad] = reelle;
      return true;
    } catch (_) {
      return false; // annonce déjà retirée
    }
  }

  void _jeterAnciennes(FormatPub f) {
    final l = _pretes[f]!;
    final maintenant = DateTime.now();
    while (l.isNotEmpty && maintenant.difference(l.first.$2) > duree) {
      final ad = l.removeAt(0).$1;
      oublier(ad);
      ad.dispose();
    }
  }

  /// Une annonce prête, ou null.
  BannerAd? prendre(FormatPub f) {
    _jeterAnciennes(f);
    final l = _pretes[f]!;
    if (l.isEmpty) return null;
    _prises[f] = _prises[f]! + 1;
    _prevus.remove(f);
    return l.removeAt(0).$1;
  }

  void vider() {
    for (final l in _pretes.values) {
      for (final (ad, _) in l) {
        ad.dispose();
      }
      l.clear();
    }
    change.value++;
  }
}

final _Reserve _reserve = _Reserve();

/// Pour les essais (test/pubs_test.dart) : fait comme si AdMob venait de démarrer.
@visibleForTesting
void demarrerPubsPourEssai() {
  pubsPretes.value = true;
  _reserve.remplir();
}

/// Pour les essais : la vraie préparation (robots, consentement, AdMob).
@visibleForTesting
Future<void> preparerPubsPourEssai() => _preparer();

/// Petite mention « Publicité » au-dessus de chaque pub (bien la distinguer du contenu).
Widget _mention(BuildContext context) => Padding(
      padding: const EdgeInsets.only(bottom: 4),
      child: Text(tr('Publicité').enMajuscules,
          style: police(policeTexte, taille: 10.5, graisse: FontWeight.w800, couleur: palette(context).texteDiscret)
              .copyWith(letterSpacing: espaceLettres(0.8))),
    );

/// Un emplacement d'annonce. [gabarit] : carte invisible qui donne sa taille exacte à
/// l'emplacement (une avancée sans image, un événement).
class _Emplacement extends StatefulWidget {
  final FormatPub format;
  final Widget? gabarit;
  final EdgeInsets marge;
  final double arrondi;
  const _Emplacement({required this.format, this.gabarit, this.marge = EdgeInsets.zero, this.arrondi = 20});

  @override
  State<_Emplacement> createState() => _EmplacementState();
}

class _EmplacementState extends State<_Emplacement> {
  BannerAd? _pub;
  ScrollPosition? _defilement;
  bool _premiere = true;

  /// Compté parmi les emplacements qui attendent une annonce.
  bool _attend = false;

  /// Bandeaux : place gardée même sans annonce (elle peut arriver à tout moment sans que rien ne bouge à l'écran).
  double _hauteurPlace = 60;

  @override
  void initState() {
    super.initState();
    _reserve.change.addListener(_essayer);
    if (widget.format.estBandeau) {
      _reserve._taille(widget.format).then((t) {
        if (mounted && t != null) setState(() => _hauteurPlace = t.height.toDouble());
      }, onError: (_) {});
    }
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final pos = Scrollable.maybeOf(context)?.position;
    if (pos != _defilement) {
      _defilement?.removeListener(_essayer);
      _defilement = pos;
      _defilement?.addListener(_essayer);
    }
    if (!_premiere) return;
    _premiere = false;
    _prendre(); // construit pour la 1re fois : une annonce déjà prête est bienvenue
    if (_pub == null) {
      _attend = true;
      _reserve.attendre(widget.format);
    }
  }

  void _nePlusAttendre() {
    if (!_attend) return;
    _attend = false;
    _reserve.nePlusAttendre(widget.format);
  }

  bool _assezLarge() => true; // bannières adaptatives : toujours à la largeur de l'écran

  void _prendre() {
    if (_pub != null || !pubsAffichees || !_assezLarge()) return;
    final ad = _reserve.prendre(widget.format);
    if (ad == null) return;
    _pub = ad;
    _nePlusAttendre();
    _reserve.change.removeListener(_essayer);
    _defilement?.removeListener(_essayer);
    _defilement = null;
    if (mounted) setState(() {});
  }

  /// Plus tard : seulement si l'emplacement est sous le bas de l'écran (invisible).
  void _essayer() {
    if (_pub != null || !mounted) return;
    if (widget.format.estBandeau) {
      _prendre(); // sa place est gardée : rien ne bouge
      return;
    }
    // Pendant l'écran de chargement, rien n'est visible derrière : on peut prendre l'annonce
    // tout de suite, elle sera déjà en place quand l'accueil apparaît (bug vu le 08/11).
    if (ecranChargementPubs.value || (widget.format == FormatPub.accueil && _accueilRecent)) {
      _prendre();
      return;
    }
    final box = context.findRenderObject();
    if (box is! RenderBox || !box.attached || !box.hasSize) return;
    final y = box.localToGlobal(Offset.zero).dy;
    if (y > MediaQuery.sizeOf(context).height) _prendre();
  }

  @override
  void dispose() {
    _nePlusAttendre();
    _reserve.change.removeListener(_essayer);
    _defilement?.removeListener(_essayer);
    final pub = _pub;
    if (pub != null) {
      _reserve.oublier(pub);
      pub.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedSize(
        duration: const Duration(milliseconds: 350),
        curve: Curves.easeOutCubic,
        alignment: Alignment.topCenter,
        child: _construire(context),
      );

  Widget _construire(BuildContext context) => ListenableBuilder(
        listenable: Listenable.merge([pubsPretes, etat, _reserve.renouvelees]),
        builder: (context, _) {
          final pub = _pub;
          if (pubsAffichees && pub == null && widget.format.estBandeau) return SizedBox(width: double.infinity, height: _hauteurPlace);
          if (!pubsAffichees || pub == null) return const SizedBox.shrink();
          final t = _reserve.taille(pub);
          final annonce = SizedBox(width: t.width.toDouble(), height: t.height.toDouble(), child: AdWidget(ad: pub));
          if (widget.format.estBandeau) {
            return SizedBox(width: double.infinity, height: t.height.toDouble(), child: Center(child: annonce));
          }
          final p = palette(context);
          // Format B (planches 84-85) : l'annonce fait toute la largeur de la case.
          // La mention « Publicité » est posée juste AU-DESSUS de l'annonce, jamais dessus
          // (AdMob interdit de recouvrir une annonce).
          final avecMention = widget.format != FormatPub.evenement;
          final contenu = Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            if (avecMention)
              Padding(padding: const EdgeInsetsDirectional.fromSTEB(12, 0, 0, 0), child: _mention(context)),
            Center(child: annonce),
          ]);
          final gabarit = widget.gabarit;
          if (gabarit == null) {
            // Accueil : la case prend la hauteur de l'annonce (jusqu'à 250 px).
            return Padding(
              padding: widget.marge,
              child: ClipRRect(
                borderRadius: BorderRadius.circular(widget.arrondi),
                child: ColoredBox(
                  color: p.carte,
                  child: Padding(padding: EdgeInsets.only(top: avecMention ? 8 : 0), child: contenu),
                ),
              ),
            );
          }
          // Listes et « À venir » : exactement la taille de la carte voisine (invisible dessous).
          return Padding(
            padding: widget.marge,
            child: Stack(children: [
              IgnorePointer(
                child: ExcludeSemantics(
                  child: Visibility(
                    visible: false,
                    maintainSize: true,
                    maintainAnimation: true,
                    maintainState: true,
                    child: gabarit,
                  ),
                ),
              ),
              Positioned.fill(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(widget.arrondi),
                  child: ColoredBox(color: p.carte, child: Center(child: contenu)),
                ),
              ),
            ]),
          );
        },
      );
}

/// Bloc d'annonce de l'accueil (300 × 250), après « Nouveau pour vous ».
class BlocPub extends StatelessWidget {
  final bool accueil;
  const BlocPub({super.key, this.accueil = false});

  @override
  Widget build(BuildContext context) =>
      const _Emplacement(format: FormatPub.accueil, marge: EdgeInsets.only(bottom: 22));
}

/// Annonce dans une liste d'avancées : même taille que [carte] (une avancée sans image).
class PubListe extends StatelessWidget {
  final Widget carte;
  const PubListe({super.key, required this.carte});

  @override
  Widget build(BuildContext context) => _Emplacement(
      format: FormatPub.liste, gabarit: carte, marge: const EdgeInsets.only(bottom: 10), arrondi: arrondiCarte);
}

/// Annonce dans « À venir » et « Passé » : même taille que [carte] (un événement).
class PubEvenement extends StatelessWidget {
  final Widget carte;
  const PubEvenement({super.key, required this.carte});

  @override
  Widget build(BuildContext context) =>
      _Emplacement(format: FormatPub.evenement, gabarit: carte, marge: const EdgeInsets.only(bottom: 9), arrondi: 18);
}

/// Repère invisible placé un peu avant une annonce d'« À venir » : quand il approche de l'écran, on la demande.
class ApprochePubEvenement extends StatefulWidget {
  const ApprochePubEvenement({super.key});

  @override
  State<ApprochePubEvenement> createState() => _ApprochePubEvenementState();
}

class _ApprochePubEvenementState extends State<ApprochePubEvenement> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => _reserve.prevoir(FormatPub.evenement));
  }

  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}

/// Petit bandeau fixe en bas d'une avancée ou d'un événement ouvert, ou d'un écran de « Jouer » (largeur de l'écran).
/// Sa place est gardée en attendant l'annonce.
class BandeauPub extends StatelessWidget {
  final bool jeux;
  const BandeauPub({super.key, this.jeux = false});

  @override
  Widget build(BuildContext context) => _Emplacement(format: jeux ? FormatPub.jeuxBandeau : FormatPub.bandeau);
}

// ---------------------------------------------------------------------------
// Achat « Retirer les annonces » (produit intégré Google Play, non consommable)
// ---------------------------------------------------------------------------

/// Prix affiché par Google Play (ex. « 3,99 € »), null tant qu'il n'est pas connu.
final ValueNotifier<String?> prixSansPub = ValueNotifier(null);
ProductDetails? _produit;
StreamSubscription<List<PurchaseDetails>>? _abonnement;

/// L'achat peut-il être proposé (Google Play joignable, produit créé dans la Play Console) ?
bool get achatsDisponibles => _produit != null;

Future<void> _demarrerAchats() async {
  try {
    final iap = InAppPurchase.instance;
    if (!await iap.isAvailable()) return;
    _abonnement ??= iap.purchaseStream.listen(_traiter, onError: (_) {});
    final r = await iap.queryProductDetails({idProduitSansPub});
    if (r.productDetails.isNotEmpty) {
      _produit = r.productDetails.first;
      prixSansPub.value = _produit!.price;
    }
    // App réinstallée ou nouveau téléphone : l'achat revient tout seul (lié au compte Google).
    if (!etat.sansPubAchete && !etat.achatTestIgnore) await iap.restorePurchases();
  } catch (_) {}
}

bool _restaurationManuelle = false;

void _traiter(List<PurchaseDetails> achats) {
  for (final a in achats) {
    if (a.productID == idProduitSansPub) {
      if (a.status == PurchaseStatus.purchased) etat.marquerSansPub();
      if (a.status == PurchaseStatus.restored) etat.marquerSansPub(automatique: !_restaurationManuelle);
    }
    // Confirmer l'achat à Google (sinon il est remboursé automatiquement au bout de 3 jours).
    if (a.pendingCompletePurchase) InAppPurchase.instance.completePurchase(a);
  }
}

/// Ouvre la fenêtre de paiement de Google Play. Faux si l'achat est impossible.
Future<bool> acheterSansPub() async {
  final produit = _produit;
  if (produit == null) return false;
  try {
    return await InAppPurchase.instance.buyNonConsumable(purchaseParam: PurchaseParam(productDetails: produit));
  } catch (_) {
    return false;
  }
}

/// Bouton « Restaurer mes achats ».
Future<void> restaurerAchats() async {
  _restaurationManuelle = true;
  try {
    await InAppPurchase.instance.restorePurchases();
  } catch (_) {}
}

// ---------------------------------------------------------------------------
// Choix de confidentialité des annonces (RGPD : pouvoir changer d'avis à tout moment)
// ---------------------------------------------------------------------------

Future<bool> choixConfidentialiteDisponible() async {
  if (!pubsConfigurees) return false;
  try {
    return await ConsentInformation.instance.getPrivacyOptionsRequirementStatus() ==
        PrivacyOptionsRequirementStatus.required;
  } catch (_) {
    return false;
  }
}

Future<void> ouvrirChoixConfidentialite() async {
  try {
    await ConsentForm.showPrivacyOptionsForm((_) {});
  } catch (_) {}
}
