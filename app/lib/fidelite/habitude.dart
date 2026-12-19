// Mémoire de la partie « habitude » de la fidélisation (19/12/2026) : 3 du jour, série, tableau
// périodique. Tout est gardé sur le téléphone (clé 'fidelite_habitude' de shared_preferences).
//
// Écoute le journal de fidélité : chaque fiche lue, jeu joué ou « 3 du jour » terminées fait
// avancer le tableau périodique, et les paliers de série sont fêtés (sobrement : un petit bandeau
// en haut de l'écran, qui s'efface tout seul).

import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../etat.dart';
import '../langues.dart';
import '../modele.dart';
import '../navigation.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'elements.dart';
import 'journal.dart';
import 'nova.dart';
import 'serie.dart';
import 'tableau_periodique.dart';
import 'trois_du_jour.dart';

class Habitude extends ChangeNotifier {
  static const _cle = 'fidelite_habitude';

  final Tableau tableau = Tableau();

  /// Les 3 du jour : jour du choix (2026-12-19) et fiches choisies (figées pour la journée).
  String troisJour = '';
  List<String> troisIds = [];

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
        troisJour = (j['trois_jour'] as String?) ?? '';
        troisIds = [for (final x in (j['trois'] as List? ?? const [])) x.toString()];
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
    tableau.jours(journal.joursAvec(actionsActives).length, jour);
    final s = serieActuelle(recordGarde: record);
    record = s.record;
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
            'trois_jour': troisJour,
            'trois': troisIds,
            'record': record,
            'paliers': paliersFetes.toList(),
            'tableau': tableau.versJson(),
          }));
    } catch (_) {}
  }

  /// Fige les 3 du jour (sans prévenir les écouteurs : appelé pendant le dessin de l'accueil).
  void fixerTrois(String jour, List<String> ids) {
    troisJour = jour;
    troisIds = List.of(ids);
    sauver();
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

  void _traiter((String, Avancee?, String?) d) {
    final (action, a, _) = d;
    final jour = cleJour(journal.maintenant());
    final ev = <EvenementTableau>[];
    switch (action) {
      case 'lecture':
        if (a != null) ev.addAll(tableau.lecture(a.id, a.importance, '${a.titre} ${a.texteResume}', jour));
        verifierTroisFini(a);
      case 'jeu_chiffre' || 'quiz_jour':
        ev.addAll(tableau.bonus(action, jour));
      case 'trois_fini':
        ev.addAll(tableau.bonus('trois', jour));
      default:
        return;
    }
    if (actionsActives.contains(action)) ev.addAll(tableau.jours(journal.joursAvec(actionsActives).length, jour));
    for (final e in ev) {
      if (e.niveau == Niveau.decouvert) journal.noter('element', detail: e.symbole);
    }
    // Série : record et paliers.
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    final palier = s.palierDuJour;
    int? aFeter;
    if (palier != null && paliersFetes.add('$palier@$jour')) aFeter = palier;
    sauver();
    notifyListeners();
    if (aFeter != null) {
      _celebrerPalier(aFeter);
    } else {
      final aMontrer = ev.where((e) => e.niveau == Niveau.decouvert || e.niveau == Niveau.maitrise).toList();
      if (aMontrer.isNotEmpty) _celebrerElement(aMontrer);
    }
  }

  /// Fusion lancée depuis le tableau.
  EvenementTableau? fusionner(String symbole) {
    final e = tableau.fusionner(symbole, cleJour(journal.maintenant()));
    if (e == null) return null;
    journal.noter('element', detail: symbole);
    sauver();
    notifyListeners();
    return e;
  }

  // ------------------------------------------------------------------ célébrations discrètes

  /// Ouvre un écran par-dessus tout (écran « Mon parcours » ou tableau), depuis un bandeau.
  static void Function(String quoi)? ouvrir;

  void _celebrerElement(List<EvenementTableau> ev) {
    final e = ev.first;
    final el = e.element;
    final titre = e.niveau == Niveau.maitrise
        ? trv('{nom} maîtrisé', {'nom': el.nom})
        : trv('Nouvel élément : {nom}', {'nom': el.nom});
    final detail = ev.length > 1
        ? tr('Et {n} autres progrès dans ton tableau', n: ev.length - 1)
        : trv('{n} éléments sur 118 dans ton tableau', {'n': '${tableau.nombreDecouverts}'});
    _bandeau(CaseMini(element: el, niveau: tableau.niveau(el), taille: 40), titre, detail, 'tableau');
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
    _minuteur = Timer(const Duration(milliseconds: 3600), _fermer);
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

/// Petite case d'élément (bandeaux, listes) : couleur de sa famille chimique selon le niveau.
class CaseMini extends StatelessWidget {
  final ElementChimique element;
  final Niveau niveau;
  final double taille;
  const CaseMini({super.key, required this.element, required this.niveau, this.taille = 40});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = element.couleur;
    final plein = niveau == Niveau.etudie || niveau == Niveau.maitrise;
    final fond = switch (niveau) {
      Niveau.verrouille => Colors.transparent,
      Niveau.decouvert => c.withValues(alpha: estSombre(context) ? 0.28 : 0.18),
      _ => c,
    };
    final encre = plein
        ? (categoriesClaires.contains(element.categorie) ? const Color(0xFF2A1A00) : Colors.white)
        : (niveau == Niveau.verrouille ? p.texteDiscret : (estSombre(context) ? Color.lerp(c, Colors.white, 0.45)! : Color.lerp(c, Colors.black, 0.25)!));
    return Container(
      width: taille,
      height: taille,
      decoration: BoxDecoration(
        color: fond,
        borderRadius: BorderRadius.circular(taille * 0.24),
        border: niveau == Niveau.verrouille
            ? Border.all(color: p.bordure, width: 1.4)
            : niveau == Niveau.maitrise
                ? Border.all(color: couleurEtoiles, width: taille * 0.06)
                : null,
      ),
      alignment: Alignment.center,
      child: Text(element.symbole,
          style: police(policeTitres, taille: taille * 0.42, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
    );
  }
}
