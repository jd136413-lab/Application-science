// Mémoire locale de l'app, enregistrée sur le téléphone (aucun compte) :
// premier lancement terminé, domaines choisis, favoris, thème.

import 'dart:async';
import 'dart:convert';
import 'dart:math' show Random;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'langues.dart';
import 'modele.dart';
import 'notifications.dart';
import 'reglages.dart';
import 'stats.dart';
import 'preparer_langue.dart';

class EtatApp extends ChangeNotifier {
  SharedPreferences? _prefs;

  bool premierLancementFait = false;
  Set<String> domaines = {}; // codes de familles choisis (vide = tout)
  ThemeMode theme = ThemeMode.system;
  String? langueChoisie; // null = suivre la langue du téléphone
  String? paysChoisi; // null = pays du téléphone (Réglages → Pays, visibilité des événements du ciel)
  final Map<String, Map<String, dynamic>> _favoris = {}; // id → données
  /// Événements gardés (29/12/2026), à venir ou passés : id → données, tenues à jour à chaque chargement.
  final Map<String, Map<String, dynamic>> _evenementsFavoris = {};
  int ouvertures = 0; // nombre de lancements de l'app (pour la demande d'avis)
  int favorisAjoutes = 0;
  bool avisDemande = false;
  /// Appareil exclu des statistiques (téléphone de Maxime) : 7 appuis sur la version dans Réglages.
  bool statsExclues = false;
  /// Mode administrateur (Maxime seulement, 17/11/2026) : code secret vérifié par Supabase
  /// (fonction admin_verifier). Sans le bon code, rien n'apparaît et rien n'est lisible.
  String? adminCode;
  /// Sujet de notification réservé à l'administrateur (renvoyé par Supabase avec le code).
  String? adminSujet;
  /// Réglages administrateur : « Me prévenir des nouvelles propositions ».
  bool adminNotif = false;
  /// Identifiant aléatoire de ce téléphone (onglet Soumettre : « Mes propositions »).
  String appareilId = '';
  bool get admin => adminCode != null && adminSujet != null;
  /// Publicités (07/11/2026). « Membre fondateur » : l'app était déjà installée
  /// avant l'arrivée des pubs → jamais de pub (choix de Maxime).
  bool fondateur = false;
  /// Achat « Retirer les annonces » fait sur ce compte Google Play.
  bool sansPubAchete = false;
  /// Téléphone de Maxime seulement : achat de test « annulé » pour revoir les pubs de test.
  /// L'achat restauré automatiquement au démarrage est alors ignoré.
  bool achatTestIgnore = false;
  /// Niveaux d'importance (1 à 5) déjà expliqués par la bulle de la fiche.
  Set<int> niveauxVus = {};
  List<String> lues = []; // avancées déjà ouvertes (cartes grisées)
  /// Moment de la visite précédente : ce qui a été ajouté depuis est « Nouveau ».
  DateTime? visitePrecedente;
  List<String> masquees = []; // avancées masquées (balayage vers la gauche)
  Set<String> sourcesMasquees = {}; // sources masquées (appui long → « Masquer cette source »)
  /// Onglet Vocabulaire : les « mots à connaître » des avancées ouvertes.
  List<MotAppris> vocabulaire = [];

  // Notifications (Réglages → Notifications)
  bool notifActives = false;

  /// Une alerte quand toutes les pochettes de cartes sont prêtes (fidelite/cartes/alerte_pochettes.dart).
  bool alertePochettes = false;
  /// Présentation de l'onglet Actualités : accueil « magazine » (maquette 64, 01/11/2026)
  /// ou liste classique (onglets de période). Réglages → Présentation de l'accueil.
  bool accueilMagazine = true;
  Set<String> rappels = {}; // onglet « À venir » : événements avec « Me le rappeler »
  bool triDomainesImportance = false; // page d'un domaine et « Mes domaines suivis » : false = plus récent
  /// Rubriques de l'accueil magazine, dans l'ordre, avec leur état (affichée ou non).
  List<(String, bool)> rubriques = List.of(rubriquesParDefaut);
  /// Domaines suivis (bouton « Suivre » de la page d'un domaine).
  Set<String> domainesSuivis = {};
  /// Proposition d'activer les notifications (maquette 50) : nombre de « Plus tard »
  /// (3 = on ne propose plus), date avant laquelle on ne repropose pas, et date du
  /// premier lancement (null = app installée avant cette version → carte D).
  int notifPropositions = 0;
  DateTime? notifPropositionApres;
  DateTime? premierLancementLe;
  String notifFil = 'both'; // 'science', 'tech' ou 'both'
  int notifMin = 2; // importance minimale (1 à 5) ; par défaut ★★ Notable (2 à 3 par jour)
  /// « Sur mesure » : réglage propre à une famille. Absente = suit [notifMin] ;
  /// 0 = coupée ; 1 à 5 = son importance minimale.
  Map<String, int> notifParFamille = {};

  Future<void> charger() async {
    try {
      final p = await SharedPreferences.getInstance();
      _prefs = p;
      premierLancementFait = p.getBool('premier_lancement_fait') ?? false;
      domaines = (p.getStringList('domaines') ?? []).toSet();
      theme = ThemeMode.values.firstWhere((t) => t.name == p.getString('theme'), orElse: () => ThemeMode.system);
      final l = p.getString('langue');
      langueChoisie = languesDisponibles.containsKey(l) ? l : null;
      final pc = p.getString('pays') ?? '';
      paysChoisi = pc.length == 2 ? pc : null;
      notifActives = p.getBool('notif_actives') ?? false;
      alertePochettes = p.getBool('alerte_pochettes') ?? false;
      notifPropositions = p.getInt('notif_propositions') ?? 0;
      accueilMagazine = p.getBool('accueil_magazine') ?? true;
      triDomainesImportance = p.getBool('tri_domaines_importance') ?? false;
      rappels = (p.getStringList('rappels_a_venir') ?? const []).toSet();
      domainesSuivis = (p.getStringList('domaines_suivis') ?? []).toSet();
      final rub = p.getStringList('rubriques_accueil');
      if (rub != null) {
        final lues = <(String, bool)>[
          for (final x in rub)
            if (rubriquesParDefaut.any((r) => r.$1 == x.split(':').first)) (x.split(':').first, x.endsWith(':1')),
        ];
        // Rubrique ajoutée dans une version plus récente : à sa place par défaut (juste après la
        // rubrique qui la précède dans rubriquesParDefaut, ou en tête), avec son état par défaut.
        // (Une rubrique enregistrée qui n'existe plus, comme 'trois' ou 'jeux' retirées le 20/12, est ignorée plus haut.)
        for (var i = 0; i < rubriquesParDefaut.length; i++) {
          final r = rubriquesParDefaut[i];
          if (lues.any((x) => x.$1 == r.$1)) continue;
          var pos = 0;
          for (var j = i - 1; j >= 0; j--) {
            final k = lues.indexWhere((x) => x.$1 == rubriquesParDefaut[j].$1);
            if (k >= 0) {
              pos = k + 1;
              break;
            }
          }
          lues.insert(pos, r);
        }
        rubriques = lues;
        // 22/11 (maquette 108 A) : si l'ordre n'a jamais été changé, passer au nouvel ordre par
        // défaut, une seule fois. « À venir » s'active seulement si personne ne l'avait touché.
        if (p.getBool('ordre_accueil_108') != true) {
          // (Les rubriques plus récentes que cet ancien ordre sont ignorées dans la comparaison.)
          if ([for (final r in rubriques) if (ancienOrdreRubriques.contains(r.$1)) r.$1].join(',') ==
              ancienOrdreRubriques.join(',')) {
            final avenirTouche = rubriques.any((r) => r.$1 == 'avenir' && r.$2);
            rubriques = [
              for (final (c, on) in rubriquesParDefaut)
                (c, c == 'avenir' ? (avenirTouche || on) : rubriques.firstWhere((r) => r.$1 == c).$2),
            ];
            p.setStringList('rubriques_accueil', [for (final (c, on) in rubriques) '$c:${on ? 1 : 0}']);
          }
          p.setBool('ordre_accueil_108', true);
        }
      }
      // 01/11 (choix de Maxime) : les domaines choisis au premier lancement sont
      // aussi « suivis » et la rubrique « Mes domaines suivis » s'affiche. Fait une fois.
      if (p.getBool('suivis_depuis_choix') != true) {
        domainesSuivis = {...domainesSuivis, ...domaines};
        if (domainesSuivis.isNotEmpty) {
          rubriques = [for (final (c, on) in rubriques) (c, c == 'suivis' ? true : on)];
        }
        p.setBool('suivis_depuis_choix', true);
        p.setStringList('domaines_suivis', domainesSuivis.toList());
        p.setStringList('rubriques_accueil', [for (final (c, on) in rubriques) '$c:${on ? 1 : 0}']);
      }
      notifPropositionApres = DateTime.tryParse(p.getString('notif_proposition_apres') ?? '');
      premierLancementLe = DateTime.tryParse(p.getString('premier_lancement_le') ?? '');
      notifFil = p.getString('notif_fil') ?? 'both';
      if ((p.getInt('notif_version') ?? 1) < 2) {
        // Anciens réglages (formules, barème d'avant le 21/10) → nouveau modèle.
        final ancien = p.getInt('notif_min');
        if (ancien != null) notifMin = const [2, 1, 1, 2, 4, 5][ancien.clamp(1, 5)];
        final nf = p.getStringList('notif_familles');
        if (nf != null) {
          for (final f in [...famillesSciences, ...famillesTech]) {
            if (!nf.contains(f)) notifParFamille[f] = 0;
          }
        }
        p.setInt('notif_version', 2);
        p.setInt('notif_min', notifMin);
        p.setStringList('notif_par_famille', [for (final e in notifParFamille.entries) '${e.key}:${e.value}']);
      } else {
        notifMin = (p.getInt('notif_min') ?? 2).clamp(1, 5);
        for (final x in p.getStringList('notif_par_famille') ?? <String>[]) {
          final morceaux = x.split(':');
          final v = morceaux.length == 2 ? int.tryParse(morceaux[1]) : null;
          if (v != null) notifParFamille[morceaux[0]] = v.clamp(0, 5);
        }
      }
      ouvertures = (p.getInt('ouvertures') ?? 0) + 1;
      favorisAjoutes = p.getInt('favoris_ajoutes') ?? 0;
      avisDemande = p.getBool('avis_demande') ?? false;
      statsExclues = p.getBool('stats_exclues') ?? false;
      adminCode = p.getString('admin_code');
      adminSujet = p.getString('admin_sujet');
      adminNotif = p.getBool('admin_notif') ?? false;
      appareilId = p.getString('appareil_id') ?? '';
      if (appareilId.length < 20) {
        final r = Random.secure();
        appareilId = List.generate(32, (_) => '0123456789abcdef'[r.nextInt(16)]).join();
        p.setString('appareil_id', appareilId);
      }
      // Calculé une seule fois, à la première ouverture de la version avec pubs :
      // premier lancement déjà terminé = l'app était là avant les pubs.
      fondateur = p.getBool('pubs_fondateur') ?? premierLancementFait;
      p.setBool('pubs_fondateur', fondateur);
      sansPubAchete = p.getBool('sans_pub_achete') ?? false;
      achatTestIgnore = p.getBool('achat_test_ignore') ?? false;
      niveauxVus = (p.getStringList('niveaux_vus') ?? <String>[]).map(int.tryParse).whereType<int>().toSet();
      p.setInt('ouvertures', ouvertures);
      lues = p.getStringList('lues') ?? [];
      final v = p.getString('derniere_visite');
      visitePrecedente = v == null ? null : DateTime.tryParse(v);
      p.setString('derniere_visite', DateTime.now().toIso8601String());
      masquees = p.getStringList('masquees') ?? [];
      sourcesMasquees = (p.getStringList('sources_masquees') ?? []).toSet();
      final voc = p.getString('vocabulaire');
      if (voc != null) {
        vocabulaire = [
          for (final m in jsonDecode(voc) as List) MotAppris.depuisJson(Map<String, dynamic>.from(m as Map)),
        ];
      }
      final fav = p.getString('favoris');
      if (fav != null) {
        final liste = jsonDecode(fav) as List;
        for (final m in liste) {
          final map = Map<String, dynamic>.from(m as Map);
          _favoris[map['id'].toString()] = map;
        }
      }
      final evs = p.getString('evenements_favoris');
      if (evs != null) {
        for (final m in jsonDecode(evs) as List) {
          final map = Map<String, dynamic>.from(m as Map);
          _evenementsFavoris[map['id'].toString()] = map;
        }
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer l'app.
    }
  }

  void _enregistrer() {
    final p = _prefs;
    if (p == null) return;
    p.setBool('premier_lancement_fait', premierLancementFait);
    p.setStringList('domaines', domaines.toList());
    p.setString('theme', theme.name);
    p.setString('langue', langueChoisie ?? '');
    p.setString('pays', paysChoisi ?? '');
    p.setString('favoris', jsonEncode(_favoris.values.toList()));
    p.setString('evenements_favoris', jsonEncode(_evenementsFavoris.values.toList()));
    p.setStringList('masquees', masquees);
    p.setStringList('lues', lues);
    p.setInt('favoris_ajoutes', favorisAjoutes);
    p.setBool('avis_demande', avisDemande);
    p.setBool('stats_exclues', statsExclues);
    if (adminCode != null && adminSujet != null) {
      p.setString('admin_code', adminCode!);
      p.setString('admin_sujet', adminSujet!);
    } else {
      p.remove('admin_code');
      p.remove('admin_sujet');
    }
    p.setBool('admin_notif', adminNotif);
    p.setStringList('niveaux_vus', [for (final n in niveauxVus) '$n']);
    p.setStringList('sources_masquees', sourcesMasquees.toList());
    p.setString('vocabulaire', jsonEncode([for (final m in vocabulaire) m.versJson()]));
    p.setBool('notif_actives', notifActives);
    p.setBool('alerte_pochettes', alertePochettes);
    p.setInt('notif_propositions', notifPropositions);
    p.setBool('accueil_magazine', accueilMagazine);
    p.setBool('tri_domaines_importance', triDomainesImportance);
    p.setStringList('rappels_a_venir', rappels.toList());
    p.setStringList('domaines_suivis', domainesSuivis.toList());
    p.setStringList('rubriques_accueil', [for (final (c, on) in rubriques) '$c:${on ? 1 : 0}']);
    if (notifPropositionApres != null) p.setString('notif_proposition_apres', notifPropositionApres!.toIso8601String());
    if (premierLancementLe != null) p.setString('premier_lancement_le', premierLancementLe!.toIso8601String());
    p.setString('notif_fil', notifFil);
    p.setInt('notif_min', notifMin);
    p.setStringList('notif_par_famille', [for (final e in notifParFamille.entries) '${e.key}:${e.value}']);
  }

  /// Réglages → Pays (null = automatique).
  void changerPays(String? code) {
    paysChoisi = code;
    _enregistrer();
    notifyListeners();
  }

  /// Retient qu'un niveau d'importance a été expliqué (bulle de la fiche).
  void marquerNiveauVu(int n) {
    if (niveauxVus.add(n)) _enregistrer();
  }

  /// Exclut (ou réintègre) ce téléphone dans les statistiques.
  void basculerStatsExclues() {
    statsExclues = !statsExclues;
    _enregistrer();
    notifyListeners();
  }

  // ---- Mode administrateur ----
  void activerAdmin(String code, String sujet) {
    adminCode = code;
    adminSujet = sujet;
    _enregistrer();
    notifyListeners();
  }

  void quitterAdmin() {
    adminCode = null;
    adminSujet = null;
    adminNotif = false;
    _enregistrer();
    notifyListeners();
  }

  void changerAdminNotif(bool v) {
    adminNotif = v;
    _enregistrer();
    notifyListeners();
  }

  // ---- Publicités ----
  /// Ce téléphone doit-il voir des pubs ? Non pour les fondateurs et après l'achat.
  /// Le téléphone de Maxime (« hors statistiques ») voit des pubs de TEST, même fondateur.
  bool get pubsVoulues => !sansPubAchete && (!fondateur || statsExclues);

  /// [automatique] : achat retrouvé tout seul au démarrage (ignoré après « Annuler l'achat (test) »).
  void marquerSansPub({bool automatique = false}) {
    if (automatique && achatTestIgnore) return;
    achatTestIgnore = false;
    _prefs?.setBool('achat_test_ignore', false);
    if (sansPubAchete) return;
    sansPubAchete = true;
    _prefs?.setBool('sans_pub_achete', true);
    notifyListeners();
  }

  /// Bouton caché (téléphone « hors statistiques ») : revoir les pubs de test après un achat d'essai.
  void annulerAchatTest() {
    sansPubAchete = false;
    achatTestIgnore = true;
    _prefs?.setBool('sans_pub_achete', false);
    _prefs?.setBool('achat_test_ignore', true);
    notifyListeners();
  }

  // ---- Premier lancement / domaines ----
  void terminerPremierLancement(Set<String> choix) {
    domaines = {...choix};
    // Les domaines choisis sont aussi « suivis » : rubrique « Mes domaines suivis » affichée.
    domainesSuivis = {...choix};
    if (choix.isNotEmpty) rubriques = [for (final (c, on) in rubriques) (c, c == 'suivis' ? true : on)];
    premierLancementFait = true;
    premierLancementLe = DateTime.now();
    stat('installation', valeur: choix.isEmpty ? 'tout' : (choix.toList()..sort()).join(','));
    _enregistrer();
    notifyListeners();
  }

  void changerDomaines(Set<String> choix) {
    // Domaines suivis : un domaine retiré n'est plus suivi, un domaine ajouté l'est.
    domainesSuivis = {...domainesSuivis.intersection(choix), ...choix.difference(domaines)};
    domaines = {...choix};
    _enregistrer();
    notifyListeners();
  }

  /// Familles à afficher pour un fil. Si aucune famille de ce fil n'est
  /// choisie, on montre tout le fil (pour ne jamais avoir un fil vide).
  Set<String> famillesVisibles(String fil) {
    final duFil = famillesDuFil(fil).toSet();
    final choisies = domaines.intersection(duFil);
    return choisies.isEmpty ? duFil : choisies;
  }

  // ---- Thème ----
  void changerTheme(ThemeMode t) {
    theme = t;
    _enregistrer();
    notifyListeners();
  }

  // ---- Langue ----
  /// Langue utilisée par l'app : le choix des Réglages, sinon celle du téléphone.
  String get langue => langueChoisie ?? _langueDuSite ?? langueDuTelephone();

  /// Page « Jouer » du site : la langue de la page autour (?l=en), quand elle n'est pas celle du navigateur (28/12/2026).
  static final String? _langueDuSite = () {
    final l = surSite ? Uri.base.queryParameters['l'] : null;
    return languesDisponibles.containsKey(l) ? l : null;
  }();

  void changerLangue(String? code) {
    langueChoisie = code;
    _enregistrer();
    notifyListeners();
    unawaited(preparerLangue(langue));
  }

  // ---- Notifications ----
  /// Importance minimale d'une famille (0 = coupée).
  int minDeFamille(String code) => notifParFamille[code] ?? notifMin;

  /// Sujets Firebase à suivre : un par famille gardée et par niveau
  /// d'importance accepté (ex. n_space_4 et n_space_5 pour « Majeur et plus »).
  Set<String> get sujetsNotif {
    if (!notifActives) return {};
    final fils = notifFil == 'both' ? ['science', 'tech'] : [notifFil];
    return {
      for (final fil in fils)
        for (final f in famillesDuFil(fil))
          if (minDeFamille(f) > 0)
            for (var i = minDeFamille(f); i <= 5; i++) 'n_${f}_$i',
    };
  }

  void changerAlertePochettes(bool oui) {
    alertePochettes = oui;
    _enregistrer();
    notifyListeners();
  }

  void changerNotifications({bool? actives, String? fil, int? min}) {
    if (actives != null) notifActives = actives;
    if (fil != null) notifFil = fil;
    if (min != null) notifMin = min;
    _enregistrer();
    notifyListeners();
    synchroniserSujets(sujetsNotif);
  }

  // ---- Accueil magazine ----
  void ajouterRappel(String id) {
    if (rappels.add(id)) {
      _enregistrer();
      notifyListeners();
    }
  }

  void retirerRappel(String id) {
    if (rappels.remove(id)) {
      _enregistrer();
      notifyListeners();
    }
  }

  /// Bouton « Plus récent / Plus important » de la page d'un domaine (gardé sur le téléphone).
  void basculerTriDomaines() {
    triDomainesImportance = !triDomainesImportance;
    _enregistrer();
    notifyListeners();
  }

  void changerAccueil(bool magazine) {
    accueilMagazine = magazine;
    _enregistrer();
    notifyListeners();
  }

  void changerRubriques(List<(String, bool)> nouvelles) {
    rubriques = List.of(nouvelles);
    _enregistrer();
    notifyListeners();
  }

  bool rubriqueActive(String code) => rubriques.any((r) => r.$1 == code && r.$2);

  void basculerSuivi(String famille) {
    domainesSuivis.contains(famille) ? domainesSuivis.remove(famille) : domainesSuivis.add(famille);
    domainesSuivis = {...domainesSuivis};
    _enregistrer();
    notifyListeners();
  }

  /// Proposition de notifications : « Plus tard » → reproposée dans 7 jours, puis
  /// 30 jours, puis plus jamais (3 propositions au plus). [definitif] : on arrête.
  void reporterPropositionNotif({bool definitif = false}) {
    notifPropositions = definitif ? 3 : notifPropositions + 1;
    notifPropositionApres = DateTime.now().add(Duration(days: notifPropositions <= 1 ? 7 : 30));
    _enregistrer();
    notifyListeners();
  }

  /// Notifications acceptées depuis la proposition : réglage par défaut (★★ Notable
  /// et plus, les deux fils), limité aux domaines choisis au premier lancement.
  void activerNotifsDepuisProposition() {
    if (domaines.isNotEmpty) {
      for (final f in [...famillesSciences, ...famillesTech]) {
        if (!domaines.contains(f)) notifParFamille[f] = 0;
      }
    }
    notifPropositions = 3;
    changerNotifications(actives: true);
  }

  /// « Sur mesure » : [valeur] null = suivre le réglage général, 0 = couper, 1 à 5 = minimum propre.
  void changerFamilleNotif(String code, int? valeur) {
    if (valeur == null) {
      notifParFamille.remove(code);
    } else {
      notifParFamille[code] = valeur;
    }
    _enregistrer();
    notifyListeners();
    synchroniserSujets(sujetsNotif);
  }

  // ---- Favoris ----
  bool estFavori(String id) => _favoris.containsKey(id);

  void basculerFavori(Avancee a) {
    HapticFeedback.lightImpact(); // petite vibration
    stat(_favoris.containsKey(a.id) ? 'favori_retire' : 'favori', a: a);
    if (_favoris.containsKey(a.id)) {
      _favoris.remove(a.id);
    } else {
      _favoris[a.id] = {...a.brut, 'id': a.id};
      favorisAjoutes++;
      verifierDemandeAvis();
    }
    _enregistrer();
    notifyListeners();
  }

  bool estEvenementFavori(String id) => _evenementsFavoris.containsKey(id);

  List<Map<String, dynamic>> get evenementsFavoris => _evenementsFavoris.values.toList();

  /// Garde ou retire un événement ; [donnees] : la ligne de la base, pour le relire sans réseau.
  void basculerEvenementFavori(String id, Map<String, dynamic> donnees) {
    HapticFeedback.lightImpact();
    if (_evenementsFavoris.remove(id) == null) {
      _evenementsFavoris[id] = {...donnees, 'id': id};
      favorisAjoutes++;
      verifierDemandeAvis();
    }
    _enregistrer();
    notifyListeners();
  }

  /// Une date change, un résumé paraît : les événements gardés suivent.
  void mettreAJourEvenementsFavoris(Iterable<Map<String, dynamic>> lignes) {
    var change = false;
    for (final l in lignes) {
      final id = '${l['id']}';
      final avant = _evenementsFavoris[id];
      if (avant == null || jsonEncode(avant) == jsonEncode({...l, 'id': id})) continue;
      _evenementsFavoris[id] = {...l, 'id': id};
      change = true;
    }
    if (!change) return;
    _enregistrer();
    notifyListeners();
  }

  // ---- Demande d'avis Google Play (une seule fois) ----
  /// Après la 10e ouverture de l'app ou le 5e favori : fenêtre officielle « Noter l'app ».
  Future<void> verifierDemandeAvis() async {
    if (avisDemande || (ouvertures < 10 && favorisAjoutes < 5)) return;
    avisDemande = true;
    _enregistrer();
    await Future<void>.delayed(const Duration(seconds: 4)); // laisser l'écran s'afficher
    if (await demanderAvis()) stat('avis_demande');
  }

  // ---- Lu / nouveau ----
  bool estLue(String id) => lues.contains(id);

  void marquerLue(String id) {
    if (lues.contains(id)) return;
    lues = [...lues, id];
    if (lues.length > 1000) lues = lues.sublist(lues.length - 1000);
    _enregistrer();
    notifyListeners();
  }

  /// « Nouveau » : ajoutée il y a moins de 3 jours et pas encore ouverte.
  bool estNouvelle(Avancee a) {
    final d = a.ajouteLe;
    return d != null && DateTime.now().difference(d) < dureeNouveaute && !estLue(a.id);
  }

  // ---- Avancées et sources masquées ----
  bool estMasquee(Avancee a) => masquees.contains(a.id) || sourcesMasquees.contains(a.source);

  void masquer(String id) {
    masquees = [...masquees.where((x) => x != id), id];
    if (masquees.length > 500) masquees = masquees.sublist(masquees.length - 500); // on garde les 500 dernières
    _enregistrer();
    notifyListeners();
  }

  void demasquer(String id) {
    masquees = masquees.where((x) => x != id).toList();
    _enregistrer();
    notifyListeners();
  }

  void reafficherAvancees() {
    masquees = [];
    _enregistrer();
    notifyListeners();
  }

  void masquerSource(String source, {bool visible = false}) {
    visible ? sourcesMasquees.remove(source) : sourcesMasquees.add(source);
    _enregistrer();
    notifyListeners();
  }

  // ---- Vocabulaire (planches 35-36) ----
  /// Ajoute les « mots à connaître » d'une avancée ouverte (sans doublon).
  /// Un mot nouveau arrive dans « À revoir », avec la mention « Nouveau ».
  void apprendre(Avancee a) {
    var ajout = false;
    for (final m in a.mots) {
      final cle = m.mot.toLowerCase();
      if (vocabulaire.any((v) => v.mot.toLowerCase() == cle)) continue;
      vocabulaire = [
        ...vocabulaire,
        MotAppris(
            mot: m.mot,
            definition: m.definition,
            idAvancee: a.id,
            titreAvancee: a.titre,
            famille: a.famille,
            appris: DateTime.now(),
            statut: 'nouveau',
            traductions: {
              for (final e in traductionsAgent.entries)
                if (e.value[m.mot] != null) e.key: e.value[m.mot]!,
            }),
      ];
      ajout = true;
    }
    if (!ajout) return;
    if (vocabulaire.length > 2000) vocabulaire = vocabulaire.sublist(vocabulaire.length - 2000);
    _enregistrer();
    notifyListeners();
  }

  /// Garde la traduction d'un mot du Vocabulaire (sans prévenir l'écran : rien ne change à l'affichage).
  void garderTraductionMot(String mot, String langue, String traduction) {
    var change = false;
    vocabulaire = [
      for (final v in vocabulaire)
        if (v.mot == mot && v.traductions[langue] != traduction) (() {
          change = true;
          return v.avecTraduction(langue, traduction);
        })() else v,
    ];
    if (change) _enregistrer();
  }

  /// Range un mot dans « Je savais » ('su') ou « À revoir » ('revoir').
  void classerMot(String mot, String statut) {
    vocabulaire = [for (final v in vocabulaire) v.mot == mot ? v.avecStatut(statut) : v];
    _enregistrer();
    notifyListeners();
  }

  List<Avancee> get favoris {
    final l = _favoris.values.map(Avancee.depuisJson).toList();
    l.sort((a, b) => b.publieLe.compareTo(a.publieLe));
    return l;
  }
}

/// L'état unique de l'app, accessible partout.
final etat = EtatApp();

/// Un mot de l'onglet Vocabulaire, gardé sur le téléphone.
class MotAppris {
  final String mot, definition, idAvancee, titreAvancee, famille;
  final DateTime appris;
  /// 'nouveau' (jamais révisé, compté dans « À revoir »), 'revoir' ou 'su'.
  final String statut;
  /// Le mot dans d'autres langues (langue → mot), pour le repérer dans les fiches traduites.
  final Map<String, String> traductions;
  const MotAppris({
    this.traductions = const {},
    required this.mot,
    required this.definition,
    required this.idAvancee,
    required this.titreAvancee,
    required this.famille,
    required this.appris,
    required this.statut,
  });

  bool get aRevoir => statut != 'su';

  MotAppris avecStatut(String s) => MotAppris(
      mot: mot,
      definition: definition,
      idAvancee: idAvancee,
      titreAvancee: titreAvancee,
      famille: famille,
      appris: appris,
      statut: s,
      traductions: traductions);

  /// Copie avec une traduction de plus (ajoutée quand le téléphone traduit le mot).
  MotAppris avecTraduction(String langue, String mot) => MotAppris(
      mot: this.mot,
      definition: definition,
      idAvancee: idAvancee,
      titreAvancee: titreAvancee,
      famille: famille,
      appris: appris,
      statut: statut,
      traductions: {...traductions, langue: mot});

  Map<String, dynamic> versJson() => {
        'mot': mot,
        'def': definition,
        'id': idAvancee,
        'titre': titreAvancee,
        'famille': famille,
        'appris': appris.toIso8601String(),
        'statut': statut,
        if (traductions.isNotEmpty) 'tr': traductions,
      };

  factory MotAppris.depuisJson(Map<String, dynamic> j) => MotAppris(
        mot: (j['mot'] ?? '').toString(),
        definition: (j['def'] ?? '').toString(),
        idAvancee: (j['id'] ?? '').toString(),
        titreAvancee: (j['titre'] ?? '').toString(),
        famille: (j['famille'] ?? 'other').toString(),
        appris: DateTime.tryParse((j['appris'] ?? '').toString()) ?? DateTime.now(),
        statut: (j['statut'] ?? 'nouveau').toString(),
        traductions: {
          if (j['tr'] is Map) for (final e in (j['tr'] as Map).entries) e.key.toString(): e.value.toString(),
        },
      );
}
