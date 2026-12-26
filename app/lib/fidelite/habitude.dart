// Mémoire de la partie « habitude » de la fidélisation (19/12/2026) : la série de jours.
// Tout est gardé sur le téléphone (clé 'fidelite_habitude' de shared_preferences).
// (« Les 3 du jour » retirées le 20/12 ; le 21/12, à la demande de Maxime, le tableau périodique n'a plus de
// pochettes, défis ni poussière à lui : ses éléments se gagnent en cartes « Supernova » des cartes à
// collectionner, voir cartes/.) Les paliers de série sont fêtés sobrement (un petit bandeau en haut de l'écran).

import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../langues.dart';
import '../navigation.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'cartes/etat_cartes.dart';
import 'elements.dart';
import 'journal.dart';
import 'nova.dart';
import 'serie.dart';

class Habitude extends ChangeNotifier {
  static const _cle = 'fidelite_habitude';

  /// Plus longue série (gardée même quand le journal oublie les très vieux jours).
  int record = 0;

  /// Paliers déjà fêtés ('7@2026-12-19').
  final Set<String> paliersFetes = {};

  bool _charge = false;
  bool get charge => _charge;
  Future<void>? _chargement;
  (String, Object?, String?)? _dernierVu;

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
      }
    } catch (_) {
      // Mémoire illisible : on repart de zéro plutôt que de bloquer l'appli.
    }
    if (!journal.charge) await journal.charger();
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    _dernierVu = journal.derniere;
    journal.addListener(_surJournal);
    _charge = true;
    sauver();
    notifyListeners();
    unawaited(cartes.bonusSerie(s)); // jour déjà compté avant d'ouvrir l'appli de nouveau
  }

  Future<void> sauver() async {
    try {
      final p = await SharedPreferences.getInstance();
      await p.setString(
          _cle,
          jsonEncode({
            'record': record,
            'paliers': paliersFetes.toList(),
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

  void _traiter((String, Object?, String?) d) {
    final jour = cleJour(journal.maintenant());
    final s = serieActuelle(recordGarde: record);
    record = s.record;
    final palier = s.palierDuJour;
    int? aFeter;
    if (palier != null && paliersFetes.add('$palier@$jour')) aFeter = palier;
    sauver();
    notifyListeners();
    unawaited(cartes.bonusSerie(s).then((n) {
      if (n > 0 || aFeter != null) _celebrerSerie(s.serie, n);
    }));
  }

  // ------------------------------------------------------------------ célébrations discrètes

  /// Ouvre un écran par-dessus tout (écran « Mon parcours »), depuis un bandeau.
  static void Function(String quoi)? ouvrir;

  /// Une fois par jour au plus : la série et ses pochettes bonus, ou un palier atteint.
  void _celebrerSerie(int serie, int pochettes) => _bandeau(
      const Nova(taille: 40, humeur: HumeurNova.fiere),
      tr('{n} jours d’affilée !', n: serie),
      pochettes > 0 ? texteBonusSerie(pochettes) : tr('Nova est fière de ta curiosité.'),
      'parcours');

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
                    padding: const EdgeInsetsDirectional.fromSTEB(12, 10, 14, 10),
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

/// Petite case d'élément : pleine, de la couleur de sa famille chimique, si elle est gagnée ; en filigrane sinon.
class CaseMini extends StatelessWidget {
  final ElementChimique element;
  final bool gagne;
  final double taille;
  const CaseMini({super.key, required this.element, required this.gagne, this.taille = 40});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final c = element.couleur;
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
        border: gagne ? null : Border.all(color: p.bordure, width: 1.2),
      ),
      alignment: Alignment.center,
      child: Text(element.symbole,
          style: police(policeTitres, taille: taille * 0.42, graisse: FontWeight.w800, couleur: encre, hauteur: 1)),
    );
  }
}
