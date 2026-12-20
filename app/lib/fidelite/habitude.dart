// Mémoire de la partie « habitude » de la fidélisation (19/12/2026) : série, tableau périodique.
// Tout est gardé sur le téléphone (clé 'fidelite_habitude' de shared_preferences).
// (« Les 3 du jour » ont été retirées le 20/12 à la demande de Maxime.)
//
// Écoute le journal de fidélité : chaque fiche lue, jeu du jour, partie de vocabulaire ou partage fait
// avancer les défis du tableau périodique (version 3 « pochettes », 20/12) ; les pochettes gagnées et les
// paliers de série sont fêtés sobrement (un petit bandeau en haut de l'écran, qui s'efface tout seul).

import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../etat.dart';
import '../langues.dart';
import '../modele.dart';
import '../navigation.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'elements.dart';
import 'jeux/mots_logique.dart';
import 'journal.dart';
import 'nova.dart';
import 'pochettes_ui.dart';
import 'raretes.dart';
import 'serie.dart';
import 'tableau_periodique.dart';

class Habitude extends ChangeNotifier {
  static const _cle = 'fidelite_habitude';

  final Tableau tableau = Tableau();

  /// Plus longue série (gardée même quand le journal oublie les très vieux jours).
  int record = 0;

  /// Paliers déjà fêtés ('7@2026-12-19').
  final Set<String> paliersFetes = {};

  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _chargement;
  (String, Avancee?, String?)? _dernierVu;

  /// Ouvre la mémoire (une seule fois ; peut être appelé de partout).
  Future<void> charger() => _chargement ??= _charger();

  Future<void> _charger() async {
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString(_cle);
      if (brut != null) {
        final j = jsonDecode(brut) as Map<String, dynamic>;
        record = (j['record'] as num?)?.toInt() ?? 0;
        paliersFetes.addAll([for (final x in (j['paliers'] as List? ?? const [])) x.toString()]);
        if (j['tableau'] is Map) tableau.depuisJson(Map<String, dynamic>.from(j['tableau'] as Map));
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer l'appli.
    }
    if (!journal.charge) await journal.charger();
    final jour = cleJour(journal.maintenant());
    // Première fois : pochette de bienvenue, les fiches déjà lues comptent (sans célébration).
    tableau.amorcer(etat.lues.length, jour);
    tableau.semaine(jour);
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    _jours(jour);
    _dernierVu = journal.derniere;
    journal.addListener(_surJournal);
    _charge = true;
    sauver();
    notifyListeners();
  }

  Future<void> sauver() async {
    try {
      final p = await SharedPreferences.getInstance();
      await p.setString(
          _cle,
          jsonEncode({
            'record': record,
            'paliers': paliersFetes.toList(),
            'tableau': tableau.versJson(),
          }));
    } catch (_) {}
  }


  /// Jours actifs, record et semaines complètes → tableau.
  Gain _jours(String jour) {
    final actifs = journal.joursAvec(actionsActives);
    final parSemaine = <String, int>{};
    for (final j in actifs) {
      final l = lundiDe(j);
      parSemaine[l] = (parSemaine[l] ?? 0) + 1;
    }
    return tableau.jours(actifs.length, record, parSemaine.values.where((n) => n >= 5).length, jour);
  }

  /// Pochette de la semaine et nouveaux défis du lundi (à l'ouverture du tableau ou de l'onglet Jouer).
  void verifierSemaine() {
    if (!_charge) return;
    final g = tableau.semaine(cleJour(journal.maintenant()));
    if (!g.vide) {
      sauver();
      notifyListeners();
    }
  }

  /// Après une ouverture de pochette ou une fabrication : sauvegarde, et fête les paliers gagnés au passage.
  void apresTableau(Gain g) {
    sauver();
    notifyListeners();
    if (g.pochettes.isNotEmpty) _celebrerPochettes(g);
  }

  /// Série actuelle (avec le record gardé).
  EtatSerie get serie => serieActuelle(recordGarde: record);

  void _surJournal() {
    final d = journal.derniere;
    if (d == null || identical(d, _dernierVu)) return;
    _dernierVu = d;
    // Traité juste après : on ne note rien dans le journal pendant qu'il prévient ses écouteurs.
    scheduleMicrotask(() => _traiter(d));
  }

  /// Dernier gain (pochettes, défis) et l'action qui l'a donné ('jeu_chiffre', 'quiz_jour', 'vocabulaire',
  /// 'lecture', 'partage') : affiché discrètement sous les jeux. Pas gardé après la fermeture.
  Gain? dernierGain;
  String? actionDernierGain;

  void _traiter((String, Avancee?, String?) d) {
    final (action, a, detail) = d;
    final jour = cleJour(journal.maintenant());
    final sem = tableau.semaine(jour);
    var g = Gain.rien;
    switch (action) {
      case 'lecture':
        if (a != null) g = tableau.lecture(a.id, jour, etoiles: a.importance);
      case 'jeu_chiffre':
        g = tableau.jeuChiffre(int.tryParse(detail ?? '') ?? 0, jour);
      case 'quiz_jour':
        g = tableau.quiz(detail == 'juste', jour);
      case 'vocabulaire':
        g = tableau.vocabulaire(motsEnVrac.nombreMaitrises, jour);
      case 'partage':
        g = tableau.partage(jour);
      default:
        if (sem.vide) return;
    }
    // Série : record et paliers (et les grands défis de fidélité du tableau).
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    final gj = _jours(jour);
    final tout = Gain([...sem.pochettes, ...g.pochettes, ...gj.pochettes], [...g.paliers, ...gj.paliers],
        [...g.defisSemaine, ...gj.defisSemaine], g.poussiere + gj.poussiere);
    if (action != 'lecture' || !tout.vide) {
      dernierGain = tout;
      actionDernierGain = action;
    }
    final palier = s.palierDuJour;
    int? aFeter;
    if (palier != null && paliersFetes.add('$palier@$jour')) aFeter = palier;
    sauver();
    notifyListeners();
    if (aFeter != null) {
      _celebrerPalier(aFeter);
    } else if (tout.pochettes.isNotEmpty) {
      _celebrerPochettes(tout);
    } else if (tout.defisSemaine.isNotEmpty) {
      _bandeau(const IconePochette(taille: 40), tr('Défi de la semaine réussi'),
          trv('+{n} poussières d’étoile', {'n': '${tout.poussiere}'}), 'tableau');
    }
  }

  // ------------------------------------------------------------------ célébrations discrètes

  /// Ouvre un écran par-dessus tout (écran « Mon parcours » ou tableau), depuis un bandeau.
  static void Function(String quoi)? ouvrir;

  void _celebrerPochettes(Gain g) {
    final n = g.pochettes.length;
    final p = g.pochettes.firstWhere((x) => x.type == TypePochette.labo,
        orElse: () => g.pochettes.firstWhere((x) => x.type == TypePochette.rare, orElse: () => g.pochettes.first));
    final titre = n > 1
        ? tr('{n} nouvelles pochettes !', n: n)
        : switch (p.type) {
            TypePochette.labo => tr('Pochette Laboratoire !'),
            TypePochette.rare => tr('Pochette rare !'),
            TypePochette.normale => tr('Nouvelle pochette !'),
          };
    _bandeau(IconePochette(taille: 40, type: p.type), titre, texteOrigine(p), 'tableau');
  }

  void _celebrerPalier(int palier) {
    _bandeau(const Nova(taille: 40, humeur: HumeurNova.fiere), tr('{n} jours d’affilée !', n: palier),
        tr('Nova est fière de ta curiosité.'), 'parcours');
  }

  OverlayEntry? _entree;

  void _bandeau(Widget image, String titre, String detail, String quoi) {
    final overlay = navigateur.currentState?.overlay;
    if (overlay == null) return;
    _entree?.remove();
    late final OverlayEntry entree;
    entree = OverlayEntry(
      builder: (context) => _Bandeau(
        image: image,
        titre: titre,
        detail: detail,
        onTap: () => ouvrir?.call(quoi),
        onFin: () {
          if (_entree == entree) _entree = null;
          entree.remove();
        },
      ),
    );
    _entree = entree;
    overlay.insert(entree);
  }
}

final habitude = Habitude();

/// Petit bandeau de célébration en haut de l'écran (3,5 s, glisse et s'efface tout seul).
class _Bandeau extends StatefulWidget {
  final Widget image;
  final String titre, detail;
  final VoidCallback onTap, onFin;
  const _Bandeau({required this.image, required this.titre, required this.detail, required this.onTap, required this.onFin});

  @override
  State<_Bandeau> createState() => _BandeauState();
}

class _BandeauState extends State<_Bandeau> with SingleTickerProviderStateMixin {
  late final AnimationController _a = AnimationController(vsync: this, duration: const Duration(milliseconds: 380));
  Timer? _minuteur;

  @override
  void initState() {
    super.initState();
    _a.forward();
    _minuteur = Timer(const Duration(milliseconds: 3200), _fermer);
  }

  Future<void> _fermer() async {
    _minuteur?.cancel();
    if (!mounted) return;
    await _a.reverse();
    widget.onFin();
  }

  @override
  void dispose() {
    _minuteur?.cancel();
    _a.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final courbe = CurvedAnimation(parent: _a, curve: Curves.easeOutCubic, reverseCurve: Curves.easeInCubic);
    return Positioned(
      top: MediaQuery.paddingOf(context).top + 8,
      left: 12,
      right: 12,
      child: SafeArea(
        bottom: false,
        top: false,
        child: AnimatedBuilder(
          animation: courbe,
          builder: (context, child) => Opacity(
            opacity: courbe.value,
            child: Transform.translate(offset: Offset(0, -24 * (1 - courbe.value)), child: child),
          ),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 440),
              child: Material(
                color: p.carte,
                elevation: 6,
                shadowColor: Colors.black26,
                borderRadius: BorderRadius.circular(18),
                child: InkWell(
                  borderRadius: BorderRadius.circular(18),
                  onTap: () {
                    _fermer();
                    widget.onTap();
                  },
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(12, 10, 14, 10),
                    child: Row(children: [
                      widget.image,
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
                          Text(widget.titre,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: police(policeTexte, taille: 15, graisse: FontWeight.w800, couleur: p.texte)),
                          const SizedBox(height: 2),
                          Text(widget.detail,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret, hauteur: 1.3)),
                        ]),
                      ),
                      Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
                    ]),
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Petite case d'élément (bandeaux, listes) : pleine, de la couleur de sa famille chimique, si elle
/// est gagnée ; en filigrane sinon. Les très rares, fugaces et artificiels ont un liseré de leur rareté.
class CaseMini extends StatelessWidget {
  final ElementChimique element;
  final bool gagne;
  final double taille;
  const CaseMini({super.key, required this.element, required this.gagne, this.taille = 40});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = element.couleur;
    final r = rareteDe(element.z);
    final precieux = r.index >= Rarete.tresRare.index;
    final encre = gagne
        ? (categoriesClaires.contains(element.categorie) ? const Color(0xFF2A1A00) : Colors.white)
        : (estSombre(context) ? Color.lerp(c, Colors.white, 0.45)! : Color.lerp(c, Colors.black, 0.25)!).withValues(alpha: 0.75);
    return Container(
      width: taille,
      height: taille,
      decoration: BoxDecoration(
        color: gagne ? null : c.withValues(alpha: estSombre(context) ? 0.16 : 0.1),
        gradient: gagne
            ? LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [Color.lerp(c, Colors.white, 0.2)!, c])
            : null,
        borderRadius: BorderRadius.circular(taille * 0.24),
        border: precieux && gagne
            ? Border.all(color: couleursRaretes[r]!, width: math.max(1.5, taille * 0.06))
            : (gagne ? null : Border.all(color: p.bordure, width: 1.2)),
      ),
      alignment: Alignment.center,
      child: Text(element.symbole,
          style: police(policeTitres, taille: taille * 0.42, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
    );
  }
}
