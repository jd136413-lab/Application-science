// Réactions discrètes en bas de fiche (planche 126, demande de Maxime : « réactions discrètes », 19/12/2026).
//
// Une ligne sobre « Ta réaction » et 4 petites icônes rondes (contour) : Bluffant, J'ai appris,
// À suivre, Sceptique. Pas de compteur public. Une seule réaction par fiche ; la retoucher l'enlève.
// Gardé sur le téléphone (shared_preferences), noté dans le journal de fidélité et compté
// anonymement dans la table stats existante (stat('reaction')).

import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../langues.dart';
import '../modele.dart';
import '../reglages.dart';
import '../stats.dart';
import '../widgets.dart';
import 'journal.dart';

/// Une réaction : code enregistré, libellé français (traduit par tr()), icône contour / pleine.
class TypeReaction {
  final String code, libelle;
  final IconData icone, iconePleine;
  const TypeReaction(this.code, this.libelle, this.icone, this.iconePleine);
}

const List<TypeReaction> typesReactions = [
  TypeReaction('bluffant', 'Bluffant', Icons.auto_awesome_outlined, Icons.auto_awesome_rounded),
  TypeReaction('appris', 'J’ai appris', Icons.lightbulb_outline_rounded, Icons.lightbulb_rounded),
  TypeReaction('suivre', 'À suivre', Icons.visibility_outlined, Icons.visibility_rounded),
  TypeReaction('sceptique', 'Sceptique', Icons.help_outline_rounded, Icons.help_rounded),
];

class Reactions extends ChangeNotifier {
  static const _cle = 'fidelite_reactions';
  static const _maximum = 3000; // les plus anciennes partent au-delà (la mémoire reste petite)

  /// id de la fiche -> code de la réaction (ordre d'insertion = ordre chronologique).
  final Map<String, String> _parFiche = {};
  bool _charge = false;

  Future<void> charger() async {
    if (_charge) return;
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString(_cle);
      if (brut != null) {
        for (final e in (jsonDecode(brut) as Map<String, dynamic>).entries) {
          if (e.value is String) _parFiche[e.key] = e.value as String;
        }
      }
    } catch (_) {}
    _charge = true;
    notifyListeners();
  }

  Future<void> _sauver() async {
    try {
      while (_parFiche.length > _maximum) {
        _parFiche.remove(_parFiche.keys.first);
      }
      final p = await SharedPreferences.getInstance();
      await p.setString(_cle, jsonEncode(_parFiche));
    } catch (_) {}
  }

  /// Réaction posée sur cette fiche (code), ou null.
  String? de(String id) => _parFiche[id];

  /// Nombre de réactions de chaque sorte (pour plus tard : « Mon parcours »).
  Map<String, int> get totaux {
    final t = <String, int>{};
    for (final c in _parFiche.values) {
      t[c] = (t[c] ?? 0) + 1;
    }
    return t;
  }

  /// Touche une réaction : la pose, la remplace, ou l'enlève si c'était déjà celle-là.
  /// Renvoie la réaction finale (null = aucune).
  String? toucher(Avancee a, String code) {
    final avant = _parFiche[a.id];
    if (avant == code) {
      _parFiche.remove(a.id);
      stat('reaction', a: a, valeur: 'retire_$code');
    } else {
      _parFiche.remove(a.id); // remise en fin de liste (la plus récente)
      _parFiche[a.id] = code;
      stat('reaction', a: a, valeur: code);
      journal.noter('reaction', avancee: a, detail: code);
    }
    notifyListeners();
    _sauver();
    return _parFiche[a.id];
  }

  @visibleForTesting
  void vider() => _parFiche.clear();
}

final reactions = Reactions();

/// La ligne « Ta réaction » en bas de fiche.
class LigneReactions extends StatefulWidget {
  final Avancee avancee;
  const LigneReactions({super.key, required this.avancee});

  @override
  State<LigneReactions> createState() => _LigneReactionsState();
}

class _LigneReactionsState extends State<LigneReactions> {
  @override
  void initState() {
    super.initState();
    reactions.charger();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final f = familleDe(widget.avancee.famille);
    final encre = estSombre(context) ? f.encreSombre : f.encreClaire;
    return ListenableBuilder(
      listenable: reactions,
      builder: (context, _) {
        final choisie = reactions.de(widget.avancee.id);
        return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(tr('Ta réaction').toUpperCase(),
              style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret)),
          const SizedBox(height: 10),
          // Icônes alignées en haut, même si un libellé traduit passe sur 2 lignes.
          Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            for (final t in typesReactions)
              Expanded(
                child: _BoutonReaction(
                  type: t,
                  choisie: choisie == t.code,
                  couleur: f.couleur,
                  surCouleur: f.icone,
                  encre: encre,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    reactions.toucher(widget.avancee, t.code);
                  },
                ),
              ),
          ]),
        ]);
      },
    );
  }
}

class _BoutonReaction extends StatelessWidget {
  final TypeReaction type;
  final bool choisie;
  final Color couleur, surCouleur, encre;
  final VoidCallback onTap;
  const _BoutonReaction(
      {required this.type,
      required this.choisie,
      required this.couleur,
      required this.surCouleur,
      required this.encre,
      required this.onTap});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final libelle = tr(type.libelle);
    return Semantics(
      button: true,
      selected: choisie,
      label: libelle,
      child: ExcludeSemantics(
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(16),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 4, horizontal: 2),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              AnimatedContainer(
                duration: const Duration(milliseconds: 220),
                curve: Curves.easeOutCubic,
                width: 44,
                height: 44,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: choisie ? couleur : Colors.transparent,
                  border: Border.all(color: choisie ? couleur : p.bordure, width: 1.5),
                ),
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 200),
                  transitionBuilder: (enfant, anim) => ScaleTransition(
                      scale: Tween(begin: 0.7, end: 1.0).animate(CurvedAnimation(parent: anim, curve: Curves.easeOutBack)),
                      child: enfant),
                  child: Icon(choisie ? type.iconePleine : type.icone,
                      key: ValueKey(choisie), size: 21, color: choisie ? surCouleur : p.texteDiscret),
                ),
              ),
              const SizedBox(height: 6),
              Text(libelle,
                  textAlign: TextAlign.center,
                  maxLines: 2,
                  style: police(policeTexte,
                      taille: 12,
                      graisse: choisie ? FontWeight.w800 : FontWeight.w600,
                      couleur: choisie ? encre : p.texteDiscret,
                      hauteur: 1.2)),
            ]),
          ),
        ),
      ),
    );
  }
}
