// Point d'entrée de l'application NovaSTEM.
//
// L'écran s'affiche IMMÉDIATEMENT (logo), puis la connexion à la base se fait
// en arrière-plan : impossible de rester bloqué sur un écran noir. Toute
// erreur est affichée en clair à l'écran.

import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/date_symbol_data_local.dart';

import 'passe/passe.dart' show evenementsPasses, ecranEvenement;
import 'a_venir.dart';
import 'accueil_magazine.dart' show EcranNotifiees;
import 'coquille.dart';
import 'detail.dart';
import 'donnees.dart';
import 'fidelite/cartes/demo_paquet.dart';
import 'fidelite/cartes/demo_reflets.dart';
import 'fidelite/habitude.dart';
import 'fidelite/heure_sure.dart';
import 'fidelite/jeux/ecran_jouer.dart';
import 'fidelite/jeux/jeux_logique.dart';
import 'fidelite/journal.dart';
import 'fidelite/cartes/alerte_pochettes.dart';
import 'fidelite/rendez_vous.dart';
import 'fidelite/parcours.dart' show ouvrirDepuisBandeau;
import 'fidelite/widgets_accueil.dart' show widgetsAccueil;
import 'etat.dart';
import 'fils.dart';
import 'dates.dart';
import 'langues.dart';
import 'memoire.dart';
import 'navigation.dart';
import 'notifications.dart';
import 'presentation.dart';
import 'reglages.dart';
import 'stats.dart';
import 'texte_article.dart';
import 'preparer_langue.dart';
import 'widgets.dart';
import 'pubs.dart' show prechargerPubs;

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  // L'app s'étend sous la barre du bas du téléphone (boutons ◀ ● ■), qui devient transparente.
  SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
  // Une erreur d'affichage montre un message lisible au lieu d'un écran vide.
  ErrorWidget.builder = (details) => Material(
        color: const Color(0xFFF2F1F6),
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text('${tr('Erreur d’affichage')}\n${details.exceptionAsString()}',
              style: const TextStyle(color: Color(0xFF17161F), fontSize: 14)),
        ),
      );
  runApp(const AppNovaStem());
}

class AppNovaStem extends StatefulWidget {
  const AppNovaStem({super.key});

  @override
  State<AppNovaStem> createState() => _AppNovaStemState();
}

class _AppNovaStemState extends State<AppNovaStem> {
  late Future<void> _demarrage = _demarrer();
  Future<void>? _telephone, _base; // déjà fait : « Réessayer » reprend où ça s'est arrêté
  AppLifecycleListener? _cycle;

  Future<void> _demarrer() async {
    if (!configurationPresente) {
      throw 'Configuration manquante : les secrets SUPABASE_URL et SUPABASE_PUBLISHABLE_KEY '
          'ne sont pas arrivés jusqu’à la compilation.';
    }
    await (_telephone ??= _lireTelephone().onError<Object>((e, s) {
      _telephone = null;
      Error.throwWithStackTrace(e, s);
    }));
    // Trop lente, la connexion continue : « Réessayer » l'attend de nouveau. En erreur, elle est refaite.
    await (_base ??= initialiserSupabase().onError<Object>((e, s) {
      _base = null;
      Error.throwWithStackTrace(e, s);
    })).timeout(const Duration(seconds: 15));
    await _finirDemarrage();
  }

  /// Tout ce qui est gardé sur le téléphone.
  Future<void> _lireTelephone() async {
    await etat.charger(); // mémoire du téléphone : domaines, favoris, thème, langue
    await heureSure.charger(); // l'heure d'internet : changer celle du téléphone ne fait rien gagner (25/12/2026)
    await journal.charger(); // journal de fidélité (série, jeux, tableau…), sur le téléphone seulement
    await habitude.charger(); // série, tableau périodique (19/12/2026)
    await rendezVous.charger(); // heure du rendez-vous quotidien (19/12/2026)
    Habitude.ouvrir = ouvrirDepuisBandeau; // bandeaux de célébration → Mon parcours / tableau
    // Pubs préparées dès maintenant (consentement, AdMob, préchargement), en parallèle du reste.
    if (etat.premierLancementFait) prechargerPubs();
    await chargerTraductionsGardees(); // traductions déjà faites par le téléphone
    unawaited(preparerLangue(etat.langue)); // traductions du jour des fiches, questions des jeux
    await initializeDateFormatting(); // dates dans toutes les langues
    reglerDates();
  }

  Future<void> _finirDemarrage() async {
    await detecterAppareilDeTest(); // robots de Google : pas de statistiques
    // Notifications : jamais bloquant (Firebase absent, pas de réseau…).
    journal.noter('ouverture');
    stat('ouverture', valeur: etat.langue); // statistiques anonymes
    unawaited(statsActivite()); // utilisateurs par langue (une fois par jour et par mois)
    unawaited(statsFidelite()); // revient-on à J1, J7, J30 ?
    unawaited(widgetsAccueil.demarrer()); // widgets de l'écran d'accueil : à jour à chaque ouverture (19/12)
    // App restée ouverte en arrière-plan plusieurs jours : comptée aussi à son retour.
    // Retour dans l'app après un moment : nouvelles avancées téléchargées sans tirer la liste.
    _cycle ??= AppLifecycleListener(onResume: () {
      unawaited(statsActivite());
      unawaited(statsFidelite());
      unawaited(heureSure.auRetour().then((_) => alertePochettes.demarrer()));
      unawaited(rendezVous.reprogrammer()); // rendez-vous : aujourd'hui sauté, 7 jours devant
      unawaited(preparerLangue(etat.langue));
      filsAvancees.rafraichirSiAncien();
      widgetsAccueil.planifier(); // widgets de l'écran d'accueil remis à jour au retour dans l'appli
    });
    unawaited(limiterImages()); // images gardées : 100 Mo au plus
    unawaited(etat.verifierDemandeAvis());
    demandeOuverture.addListener(_ouvrirDepuisNotification);
    unawaited(initialiserNotifications().then((_) {
      unawaited(rendezVous.reprogrammer()); // notifications locales du rendez-vous quotidien
      alertePochettes.demarrer(); // « Me prévenir quand tout est prêt » (onglet Jouer), dès l'ouverture
      return synchroniserSujets(etat.sujetsNotif);
    }));
  }

  /// Une notification a été touchée : ouvre l'avancée, ou le fil « Aujourd'hui ».
  Future<void> _ouvrirDepuisNotification() async {
    final contenu = demandeOuverture.value;
    if (contenu == null) return;
    // Attendre que l'app soit prête (premier écran affiché).
    for (var i = 0; i < 50 && navigateur.currentState == null; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
    final nav = navigateur.currentState;
    if (nav == null || !etat.premierLancementFait) return;
    nav.popUntil((r) => r.isFirst);
    if (contenu == payloadRendezVous) {
      // Rendez-vous quotidien (19/12) : l'accueil, remis en haut.
      stat('notif_ouverte', valeur: 'rendez_vous');
      demandeHautDuFil.value++;
      return;
    }
    if (contenu == payloadPochettes) {
      stat('notif_ouverte', valeur: 'pochettes');
      demandeOngletJouer.value++;
      return;
    }
    if (contenu.startsWith('avenir:')) {
      // Rappel « Me le rappeler » de l'onglet « À venir »
      final id = contenu.substring(7);
      if (evenementsAVenir.liste == null) await evenementsAVenir.charger();
      Evenement? chercher() => [...?evenementsAVenir.liste, ...?evenementsPasses.liste].where((x) => x.id == id).firstOrNull;
      var e = chercher();
      if (e == null || (e.passe && e.bilan == null)) {
        // Rendez-vous passé (28/12) : son résumé vient peut-être d'être écrit.
        await evenementsPasses.charger();
        e = [...?evenementsPasses.liste].where((x) => x.id == id).firstOrNull ?? e;
      }
      if (e != null) nav.push(MaterialPageRoute(builder: (_) => ecranEvenement(e!)));
      return;
    }
    if (contenu.startsWith('$payloadSuivis:')) {
      // 26/11 : plusieurs avancées notifiées → leur liste (domaines suivis), et la vedette par-dessus
      final m = contenu.split(':');
      final fil = m.length > 1 && (m[1] == 'science' || m[1] == 'tech') ? m[1] : 'science';
      stat('notif_ouverte', valeur: 'suivis_$fil');
      unawaited(filsAvancees.mettreAJour(fil));
      nav.push(MaterialPageRoute(builder: (_) => EcranNotifiees(fil: fil)));
      if (m.length > 2 && m[2].isNotEmpty) {
        try {
          final a = await chargerAvancee(m[2]);
          if (a != null) {
            stat('lecture', a: a, valeur: 'notification');
            etat.marquerLue(a.id);
            nav.push(MaterialPageRoute(builder: (_) => EcranDetail(avancee: a)));
          }
        } catch (_) {}
      }
      return;
    }
    if (contenu == payloadFil || contenu.startsWith('$payloadFil:')) {
      filDemande = contenu.contains(':') ? contenu.split(':').last : null;
      stat('notif_ouverte', valeur: filDemande ?? 'fil');
      demandeFilAujourdhui.value++;
      return;
    }
    try {
      final a = await chargerAvancee(contenu);
      if (a != null) {
        stat('notif_ouverte', a: a);
        stat('lecture', a: a, valeur: 'notification');
        etat.marquerLue(a.id);
        nav.push(MaterialPageRoute(builder: (_) => EcranDetail(avancee: a)));
      }
    } catch (_) {
      demandeFilAujourdhui.value++; // pas de réseau : au moins le fil
    }
  }

  ThemeData _theme(Palette p, Brightness luminosite) => ThemeData(
        useMaterial3: true,
        brightness: luminosite,
        scaffoldBackgroundColor: p.fond,
        colorScheme: ColorScheme.fromSeed(
          seedColor: logoEncreBleue,
          brightness: luminosite,
          surface: p.carte,
        ),
      );

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: etat,
      builder: (context, _) => MaterialApp(
        navigatorKey: navigateur,
        title: nomApp,
        debugShowCheckedModeBanner: false,
        theme: _theme(paletteClaire, Brightness.light),
        darkTheme: _theme(paletteSombre, Brightness.dark),
        themeMode: etat.theme,
        // Langue : textes des boutons système, sens de lecture (arabe, ourdou…).
        locale: Locale(etat.langue),
        supportedLocales: [for (final code in languesDisponibles.keys) Locale(code)],
        localizationsDelegates: GlobalMaterialLocalizations.delegates,
        // Barres du téléphone (heure en haut, boutons en bas) : transparentes, icônes
        // claires ou foncées selon le thème, pour se fondre dans l'app.
        builder: (context, enfant) {
          final sombre = Theme.of(context).brightness == Brightness.dark;
          final icones = sombre ? Brightness.light : Brightness.dark;
          return AnnotatedRegion<SystemUiOverlayStyle>(
            value: SystemUiOverlayStyle(
              statusBarColor: Colors.transparent,
              statusBarIconBrightness: icones,
              statusBarBrightness: sombre ? Brightness.dark : Brightness.light,
              systemNavigationBarColor: Colors.transparent,
              systemNavigationBarDividerColor: Colors.transparent,
              systemNavigationBarIconBrightness: icones,
              systemNavigationBarContrastEnforced: false,
            ),
            child: enfant!,
          );
        },
        home: FutureBuilder<void>(
          future: _demarrage,
          builder: (context, snap) {
            if (snap.connectionState != ConnectionState.done) return const _Demarrage();
            if (snap.hasError) {
              return _Probleme(erreur: snap.error!, onReessayer: () {
                setState(() {
                  _demarrage = _demarrer()..ignore(); // l’erreur est montrée par l’écran
                });
              });
            }
            // La clé reconstruit tous les écrans quand on change de langue.
            return KeyedSubtree(
              key: ValueKey(etat.langue),
              child: surSite ? switch (Uri.base.queryParameters['demo']) { 'reflets' => const DemoReflets(), 'paquet' => const DemoPaquet(), _ => const _JouerSurLeSite() } : (etat.premierLancementFait ? const Coquille() : const PremierLancement()),
            );
          },
        ),
      ),
    );
  }
}

/// Page « Jouer » du site : l'écran Jouer seul (le menu est celui du site).
class _JouerSurLeSite extends StatefulWidget {
  const _JouerSurLeSite();

  @override
  State<_JouerSurLeSite> createState() => _JouerSurLeSiteState();
}

class _JouerSurLeSiteState extends State<_JouerSurLeSite> {
  @override
  void initState() {
    super.initState();
    jeux.assurerCharge();
  }

  @override
  Widget build(BuildContext context) =>
      Scaffold(backgroundColor: palette(context).fond, body: const SafeArea(child: EcranJouer()));
}

/// Écran de démarrage : le logo, le temps de se connecter.
class _Demarrage extends StatelessWidget {
  const _Demarrage();

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: palette(context).fond,
        body: const Center(child: LogoNovaStem(taille: 52)),
      );
}

/// Affiché si le démarrage échoue : trop long (réseau), ou le message exact pour pouvoir corriger ; et de quoi réessayer.
class _Probleme extends StatelessWidget {
  final Object erreur;
  final VoidCallback onReessayer;
  const _Probleme({required this.erreur, required this.onReessayer});

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: palette(context).fond,
        body: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(28),
            child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
              const LogoNovaStem(taille: 40),
              const SizedBox(height: 24),
              Text(erreur is TimeoutException ? tr(texteErreur) : tr('Le démarrage a échoué'),
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: palette(context).texte)),
              const SizedBox(height: 10),
              SelectableText(erreur is TimeoutException ? tr(texteErreurDetail) : '$erreur',
                  textAlign: TextAlign.center, style: TextStyle(fontSize: 14, color: palette(context).texteDiscret)),
              const SizedBox(height: 20),
              FilledButton(
                style: FilledButton.styleFrom(
                    backgroundColor: palette(context).encre, foregroundColor: palette(context).surEncre, shape: const StadiumBorder()),
                onPressed: onReessayer,
                child: Text(tr(texteReessayer)),
              ),
            ]),
          ),
        ),
      );
}
