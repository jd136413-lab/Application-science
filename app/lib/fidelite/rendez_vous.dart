// Rendez-vous quotidien (planche 118, 19/12/2026) : la personne choisit l'heure de sa « dose de science »
// (au premier lancement, ou dans Réglages → Notifications). Le téléphone affiche alors chaque jour,
// à cette heure-là, une notification LOCALE (rien n'est envoyé par internet, aucun coût).
//
// Règles :
//  - jamais si la personne est déjà venue ce jour-là : à chaque ouverture (et retour dans l'appli),
//    on reprogramme les 7 prochains jours en sautant aujourd'hui ;
//  - après 7 jours sans venir, plus rien (pas d'insistance) ;
//  - texte varié d'un jour à l'autre ; le lendemain, le titre d'une vraie fiche pas encore lue si on en a une.
// Les écrans (choix de l'heure, carte d'accueil, ligne des Réglages) sont dans ecran_rendez_vous.dart.

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../etat.dart';
import '../fils.dart' show filsAvancees;
import '../langues.dart';
import '../modele.dart';
import '../notifications.dart';
import '../texte_article.dart' show texteDansLaLangue;
import 'journal.dart';

/// Les 3 horaires proposés (minutes depuis minuit) : matin 8 h, midi 12 h 30, soir 19 h.
const int rdvMatin = 8 * 60, rdvMidi = 12 * 60 + 30, rdvSoir = 19 * 60;

/// Valeur enregistrée pour « Pas de rappel ».
const int rdvAucun = -1;

/// Numéros des 7 notifications programmées (une par jour), loin de ceux déjà utilisés
/// (201-202 nouvelles avancées, 900000+ rappels « À venir »).
const int idPremierRendezVous = 7300;
const int joursProgrammes = 7;

/// Contenu de la notification : ouvre l'accueil (voir main.dart).
const String payloadRendezVous = 'rdv';

/// Rendez-vous quotidien RETIRÉ le 20/12/2026 (demande de Maxime : « enlève rdv quotidien et mets que les
/// notifications normales »). Le code reste pour pouvoir le remettre ; à l'ouverture, les rappels déjà
/// programmés (versions 1.0.83 à 1.0.85) sont annulés.
const bool rendezVousActif = false;

/// Le rendez-vous a-t-il un sens ici ? Pas sur la version web (pas de notifications), sauf banc d'essai.
const bool _bancRendezVous = bool.fromEnvironment('BANC_RDV');
bool get rendezVousPossible => rendezVousActif && (notificationsPossibles || _bancRendezVous);

/// Heures des prochains rendez-vous, à partir de [maintenant] : [jours] dates au plus, une par jour.
/// Aujourd'hui est sauté si la personne est déjà venue ([dejaVenu]) ou si l'heure est passée.
/// [minutes] : heure choisie (minutes depuis minuit), ou [rdvAucun] → aucune.
List<DateTime> prochainsRendezVous(DateTime maintenant, int minutes,
    {required bool dejaVenu, int jours = joursProgrammes}) {
  if (minutes < 0 || minutes >= 24 * 60) return const [];
  final res = <DateTime>[];
  // DateTime(année, mois, jour + i, …) : passe tout seul les fins de mois, d'année et les changements d'heure.
  for (var i = 0; res.length < jours && i <= jours; i++) {
    final quand = DateTime(maintenant.year, maintenant.month, maintenant.day + i, minutes ~/ 60, minutes % 60);
    if (i == 0 && (dejaVenu || !quand.isAfter(maintenant))) continue;
    res.add(quand);
  }
  return res;
}

/// Heure lisible : « 8 h », « 12 h 30 » (français), « 8:00 », « 12:30 » (autres langues).
String heureLisible(int minutes, String langue) {
  final h = minutes ~/ 60, m = minutes % 60;
  if (langue == 'fr') return m == 0 ? '$h h' : '$h h ${m.toString().padLeft(2, '0')}';
  return '$h:${m.toString().padLeft(2, '0')}';
}

/// Textes français des notifications (traduits par tr()), un par jour, en boucle.
const List<(String, String)> textesRendezVous = [
  ('À la une aujourd’hui', 'Deux minutes pour savoir ce qui a vraiment avancé.'),
  ('C’est l’heure de ta dose de science', 'Les avancées les plus importantes du jour t’attendent.'),
  ('Quoi de neuf dans la science ?', 'Les découvertes du jour sont prêtes, triées par importance.'),
  ('Le jeu du jour t’attend', 'Une question, une seule chance : sauras-tu viser juste ?'),
  ('Une minute de science ?', 'Les découvertes du jour, expliquées simplement.'),
];

/// Titre et texte (en français) de la notification du jour [jour]. [vedette] : titre d'une fiche
/// importante pas encore lue (titre « À la une aujourd’hui »), utilisé pour le premier jour programmé seulement.
(String, String) texteDuRendezVous(DateTime jour, {String? vedette}) {
  final debutAnnee = DateTime(jour.year);
  final n = DateTime(jour.year, jour.month, jour.day).difference(debutAnnee).inDays + jour.year;
  final (titre, corps) = textesRendezVous[n % textesRendezVous.length];
  if (vedette != null && vedette.trim().isNotEmpty) return (textesRendezVous.first.$1, vedette.trim());
  return (titre, corps);
}

class RendezVous extends ChangeNotifier {
  static const _cleMinutes = 'rdv_minutes';
  static const _cleCarte = 'rdv_carte_vue';
  static const _cleRefus = 'rdv_refuse';

  /// Heure choisie (minutes depuis minuit), [rdvAucun] = pas de rappel, null = jamais choisi.
  int? minutes;

  /// Carte d'accueil déjà montrée et traitée (personnes installées avant le 19/12/2026).
  bool carteVue = false;

  /// Le téléphone a refusé les notifications au moment du choix.
  bool refuse = false;

  /// Horloge remplaçable dans les tests.
  DateTime Function() maintenant = DateTime.now;

  bool get actif => (minutes ?? rdvAucun) >= 0;

  Future<void> charger() async {
    try {
      final p = await SharedPreferences.getInstance();
      minutes = p.getInt(_cleMinutes);
      carteVue = p.getBool(_cleCarte) ?? false;
      refuse = p.getBool(_cleRefus) ?? false;
    } catch (_) {}
    notifyListeners();
  }

  Future<void> _sauver() async {
    try {
      final p = await SharedPreferences.getInstance();
      if (minutes == null) {
        await p.remove(_cleMinutes);
      } else {
        await p.setInt(_cleMinutes, minutes!);
      }
      await p.setBool(_cleCarte, carteVue);
      await p.setBool(_cleRefus, refuse);
    } catch (_) {}
  }

  /// Nouveau choix ([rdvAucun] = pas de rappel). [autorise] : réponse du téléphone (null = pas demandé).
  Future<void> choisir(int valeur, {bool? autorise}) async {
    minutes = valeur;
    carteVue = true;
    if (autorise != null) refuse = !autorise;
    notifyListeners();
    await _sauver();
    await reprogrammer();
  }

  /// Carte d'accueil fermée sans choisir : on ne la remontre plus.
  Future<void> fermerCarte() async {
    carteVue = true;
    notifyListeners();
    await _sauver();
  }

  /// Carte « Ton rendez-vous science » sur l'accueil : seulement pour les personnes installées avant
  /// cette version (les nouvelles choisissent au premier lancement), une seule fois.
  bool get carteDue => rendezVousPossible && etat.premierLancementFait && minutes == null && !carteVue;

  /// Annule puis reprogramme les 7 prochaines notifications. Appelé à l'ouverture, au retour dans
  /// l'appli et à chaque changement d'heure. [auPremierPlan] : l'appli est ouverte, donc la personne
  /// est venue aujourd'hui (même si le journal n'a pas encore noté l'ouverture).
  Future<void> reprogrammer({bool auPremierPlan = true}) async {
    if (!notificationsPossibles) return;
    try {
      for (var i = 0; i < joursProgrammes; i++) {
        await annulerRappel(idPremierRendezVous + i);
      }
      if (!rendezVousActif) return;
      final m = minutes;
      if (m == null || m < 0) return;
      final dates = prochainsRendezVous(maintenant(), m, dejaVenu: auPremierPlan || journal.aujourdhui('ouverture') > 0);
      final vedette = _vedette();
      for (final (i, quand) in dates.indexed) {
        final (titre, corps) = texteDuRendezVous(quand, vedette: i == 0 ? vedette : null);
        await programmerRendezVous(
            id: idPremierRendezVous + i,
            quand: quand,
            titre: tr(titre),
            texte: i == 0 && vedette != null ? corps : tr(corps));
      }
    } catch (_) {
      // Un souci de notification ne doit jamais gêner l'appli.
    }
  }

  /// Titre (dans la langue de l'appli) de la fiche la plus importante des 3 derniers jours, dans les
  /// domaines choisis, pas encore lue : l'accroche du prochain rendez-vous. Null si rien d'assez fort.
  String? _vedette() {
    final limite = maintenant().subtract(const Duration(days: 3));
    final dom = etat.domaines;
    final l = <Avancee>[
      for (final fil in const ['science', 'tech'])
        ...?filsAvancees.fils[fil]?.where((a) =>
            a.importance >= 3 &&
            !etat.estLue(a.id) &&
            (dom.isEmpty || dom.contains(a.famille)) &&
            (a.ajouteLe ?? a.publieLe).isAfter(limite)),
    ]..sort((a, b) => b.importance.compareTo(a.importance));
    return l.isEmpty ? null : texteDansLaLangue(l.first.titre);
  }
}

final rendezVous = RendezVous();
