// Journal de fidélité (18/12/2026) : ce que la personne fait dans l'appli, jour par jour,
// gardé UNIQUEMENT sur le téléphone (rien n'est envoyé, aucun compte, aucun coût).
//
// Toutes les fonctions de fidélisation s'appuient dessus :
//  - la série (jours d'affilée), les « 3 du jour », le tableau périodique, les jeux, les widgets.
// Chaque fonction note ce qui se passe avec journal.noter('action', ...) ; les écrans écoutent
// journal (ChangeNotifier) pour se redessiner.
//
// Actions connues (à compléter, une chaîne courte par action) :
//   'ouverture'        l'appli est ouverte (une fois par lancement)
//   'lecture'          une fiche est ouverte            (avancee obligatoire)
//   'trois_fini'       les « 3 du jour » sont toutes lues
//   'partage'          une fiche est partagée (lien ou image)   (avancee)
//   'reaction'         une réaction discrète est posée         (avancee, detail = code de la réaction)
//   'jeu_chiffre'      le Juste Chiffre du jour est joué        (detail = points obtenus)
//   'quiz_jour'        le quiz « Ce jour-là » est joué          (detail = 'juste' ou 'faux')
//   'widget'           l'appli est ouverte depuis un widget
//   'element'          un élément du tableau périodique est débloqué (detail = symbole)

import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../modele.dart';

/// Jour local au format 2026-12-18 (clé du journal).
String cleJour(DateTime d) =>
    '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

class JournalFidelite extends ChangeNotifier {
  static const _cle = 'fidelite_journal';
  static const _cleTotaux = 'fidelite_totaux';
  static const _joursGardes = 800; // un peu plus de 2 ans : assez pour les objectifs au long cours

  /// jour (2026-12-18) -> action -> nombre de fois ce jour-là
  final Map<String, Map<String, int>> parJour = {};

  /// action -> total depuis toujours (n'est jamais tronqué)
  final Map<String, int> totaux = {};

  /// Familles des fiches lues depuis toujours (famille -> nombre) : utile au tableau périodique.
  final Map<String, int> famillesLues = {};

  bool _charge = false;
  bool get charge => _charge;

  /// Horloge remplaçable dans les tests.
  DateTime Function() maintenant = DateTime.now;

  Future<void> charger() async {
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString(_cle);
      if (brut != null) {
        final j = jsonDecode(brut) as Map<String, dynamic>;
        for (final e in (j['jours'] as Map<String, dynamic>? ?? const {}).entries) {
          parJour[e.key] = {for (final a in (e.value as Map<String, dynamic>).entries) a.key: (a.value as num).toInt()};
        }
        for (final e in (j['familles'] as Map<String, dynamic>? ?? const {}).entries) {
          famillesLues[e.key] = (e.value as num).toInt();
        }
      }
      final t = p.getString(_cleTotaux);
      if (t != null) {
        for (final e in (jsonDecode(t) as Map<String, dynamic>).entries) {
          totaux[e.key] = (e.value as num).toInt();
        }
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer l'appli.
    }
    _charge = true;
    notifyListeners();
  }

  Future<void> _sauver() async {
    try {
      // On ne garde que les derniers jours (les totaux, eux, restent).
      if (parJour.length > _joursGardes) {
        final cles = parJour.keys.toList()..sort();
        for (final k in cles.take(parJour.length - _joursGardes)) {
          parJour.remove(k);
        }
      }
      final p = await SharedPreferences.getInstance();
      await p.setString(_cle, jsonEncode({'jours': parJour, 'familles': famillesLues}));
      await p.setString(_cleTotaux, jsonEncode(totaux));
    } catch (_) {}
  }

  /// Note une action. [avancee] : la fiche concernée ; [detail] : précision libre et courte.
  void noter(String action, {Avancee? avancee, String? detail}) {
    final jour = cleJour(maintenant());
    final j = parJour.putIfAbsent(jour, () => {});
    j[action] = (j[action] ?? 0) + 1;
    totaux[action] = (totaux[action] ?? 0) + 1;
    if (action == 'lecture' && avancee != null && avancee.famille.isNotEmpty) {
      famillesLues[avancee.famille] = (famillesLues[avancee.famille] ?? 0) + 1;
    }
    _dernier = (action, avancee, detail);
    notifyListeners();
    _sauver();
  }

  /// Dernière action notée (pour les écouteurs qui veulent savoir quoi exactement).
  (String, Avancee?, String?)? _dernier;
  (String, Avancee?, String?)? get derniere => _dernier;

  int aujourdhui(String action) => parJour[cleJour(maintenant())]?[action] ?? 0;
  int le(DateTime jour, String action) => parJour[cleJour(jour)]?[action] ?? 0;
  int total(String action) => totaux[action] ?? 0;

  /// Jours où au moins une des [actions] a eu lieu.
  Set<String> joursAvec(Iterable<String> actions) => {
        for (final e in parJour.entries)
          if (actions.any((a) => (e.value[a] ?? 0) > 0)) e.key,
      };

  /// Pour les tests : tout effacer.
  @visibleForTesting
  void vider() {
    parJour.clear();
    totaux.clear();
    famillesLues.clear();
    notifyListeners();
  }
}

final journal = JournalFidelite();
