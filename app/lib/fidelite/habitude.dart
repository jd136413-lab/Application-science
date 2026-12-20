// Mémoire de la partie « habitude » de la fidélisation (19/12/2026) : série, tableau périodique.
// Tout est gardé sur le téléphone (clé 'fidelite_habitude' de shared_preferences).
// (« Les 3 du jour » ont été retirées le 20/12 à la demande de Maxime.)
//
// Écoute le journal de fidélité : chaque fiche lue, jeu du jour ou partie de vocabulaire rapporte des
// atomes au tableau périodique (version 2, 20/12) ; les nouveaux éléments et les paliers de série sont
// fêtés sobrement (un petit bandeau en haut de l'écran, qui s'efface tout seul).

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
    // Première fois : les fiches déjà lues comptent pour le tableau (sans célébration).
    tableau.amorcer(etat.lues.length, jour);
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    tableau.jours(journal.joursAvec(actionsActives).length, record, jour);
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


  /// Série actuelle (avec le record gardé).
  EtatSerie get serie => serieActuelle(recordGarde: record);

  void _surJournal() {
    final d = journal.derniere;
    if (d == null || identical(d, _dernierVu)) return;
    _dernierVu = d;
    // Traité juste après : on ne note rien dans le journal pendant qu'il prévient ses écouteurs.
    scheduleMicrotask(() => _traiter(d));
  }

  /// Dernier gain d'atomes et l'action qui l'a donné ('jeu_chiffre', 'quiz_jour', 'vocabulaire',
  /// 'lecture') : affiché discrètement sous les jeux (« +20 atomes »). Pas gardé après la fermeture.
  Gain? dernierGain;
  String? actionDernierGain;

  void _traiter((String, Avancee?, String?) d) {
    final (action, a, detail) = d;
    final jour = cleJour(journal.maintenant());
    var g = Gain.rien;
    switch (action) {
      case 'lecture':
        if (a != null) g = tableau.lecture(a.id, jour);
      case 'jeu_chiffre':
        g = tableau.jeuChiffre(int.tryParse(detail ?? '') ?? 0, jour);
      case 'quiz_jour':
        g = tableau.quiz(detail == 'juste', jour);
      case 'vocabulaire':
        final m = (detail ?? '').split('/');
        final bonnes = int.tryParse(m.first) ?? 0;
        final total = m.length > 1 ? int.tryParse(m[1]) ?? questionsParPartie : questionsParPartie;
        g = tableau.vocabulaire(bonnes, total, motsEnVrac.nombreMaitrises, jour);
      default:
        return;
    }
    // Série : record et paliers (et les exploits de fidélité du tableau).
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    final gj = tableau.jours(journal.joursAvec(actionsActives).length, record, jour);
    final nouveaux = [...g.elements, ...gj.elements];
    dernierGain = Gain(g.atomes, nouveaux);
    actionDernierGain = action;
    for (final x in nouveaux) {
      journal.noter('element', detail: x);
    }
    final palier = s.palierDuJour;
    int? aFeter;
    if (palier != null && paliersFetes.add('$palier@$jour')) aFeter = palier;
    sauver();
    notifyListeners();
    if (aFeter != null) {
      _celebrerPalier(aFeter);
    } else if (nouveaux.isNotEmpty) {
      _celebrerElement(nouveaux);
    }
  }

  // ------------------------------------------------------------------ célébrations discrètes

  /// Ouvre un écran par-dessus tout (écran « Mon parcours » ou tableau), depuis un bandeau.
  static void Function(String quoi)? ouvrir;

  void _celebrerElement(List<String> symboles) {
    // Un légendaire passe devant (c'est l'exploit qu'on fête).
    final s = symboles.firstWhere(estLegendaire, orElse: () => symboles.first);
    final el = parSymbole[s]!;
    final legendaire = estLegendaire(s);
    final titre = legendaire
        ? trv('Élément légendaire : {nom}', {'nom': el.nom})
        : trv('Nouvel élément : {nom}', {'nom': el.nom});
    final detail = symboles.length > 1
        ? tr('Et {n} autres éléments dans ton tableau', n: symboles.length - 1)
        : legendaire
            ? tr(exploitDe[s]!.texte)
            : trv('{n} éléments sur 118 dans ton tableau', {'n': '${tableau.nombreGagnes}'});
    _bandeau(CaseMini(element: el, gagne: true, taille: 40), titre, detail, 'tableau');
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
/// est gagnée ; en filigrane sinon. Les légendaires ont un liseré doré.
class CaseMini extends StatelessWidget {
  final ElementChimique element;
  final bool gagne;
  final double taille;
  const CaseMini({super.key, required this.element, required this.gagne, this.taille = 40});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = element.couleur;
    final legendaire = estLegendaire(element.symbole);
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
        border: legendaire
            ? Border.all(color: couleurEtoiles, width: math.max(1.5, taille * 0.06))
            : (gagne ? null : Border.all(color: p.bordure, width: 1.2)),
      ),
      alignment: Alignment.center,
      child: Text(element.symbole,
          style: police(policeTitres, taille: taille * 0.42, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
    );
  }
}
