// Les 30 secondes d'une question (demande de Maxime, 25/12/2026) : une barre qui se vide et les secondes qui restent.
// Le temps lui-même est tenu par jeux_logique.dart ; ici on ne fait que le montrer.

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';

import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';
import 'jeux_commun.dart';
import 'jeux_logique.dart';

class Chrono extends StatefulWidget {
  final String jeu;
  final String question;

  /// Sur la feuille claire « Écrire un nombre exact » : les secondes seules, en couleur foncée.
  final Color? encre;
  const Chrono({super.key, required this.jeu, required this.question, this.encre});

  static const double hauteur = 24;

  @override
  State<Chrono> createState() => _ChronoState();
}

class _ChronoState extends State<Chrono> with SingleTickerProviderStateMixin {
  late final Ticker _images = createTicker((_) => _maj());
  double _part = 1;
  int _secondes = tempsQuestion.inSeconds;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_images.isActive) return;
    // lecteur d'écran (téléphone qui parle) : écouter la question et les réponses prend bien plus longtemps
    final lent = MediaQuery.accessibleNavigationOf(context);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && widget.encre == null) jeux.ouvrirQuestion(widget.jeu, widget.question, temps: tempsQuestion * (lent ? 4 : 1));
    });
    _images.start();
  }

  @override
  void dispose() {
    _images.dispose();
    super.dispose();
  }

  void _maj() {
    final (reste, temps) = jeux.tempsRestant(widget.jeu);
    final s = (reste.inMilliseconds / 1000).ceil();
    // un petit coup dans la main à chacune des 5 dernières secondes
    if (s < _secondes && s <= 5 && s > 0 && widget.encre == null) HapticFeedback.selectionClick();
    setState(() {
      _secondes = s;
      _part = reste.inMicroseconds / temps.inMicroseconds;
    });
  }

  @override
  Widget build(BuildContext context) {
    final encre = widget.encre;
    final presse = _secondes <= 10;
    final couleur = presse ? const Color(0xFFFFD54A) : Colors.white;
    final chiffres = Text(ecrireNombre(_secondes.toDouble(), langueJeux),
        textAlign: TextAlign.end,
        textScaler: TextScaler.noScaling,
        style: police(policeTexte, taille: 17, graisse: FontWeight.w800, couleur: encre ?? couleur, hauteur: 1));
    return Semantics(
      label: tr('Secondes restantes : {n}', n: (_secondes / 10).ceil() * 10), // par dizaines : ne pas couper la lecture
      child: ExcludeSemantics(
        child: SizedBox(
          height: Chrono.hauteur,
          child: Row(mainAxisSize: encre == null ? MainAxisSize.max : MainAxisSize.min, children: [
            Icon(Icons.timer_outlined, size: 18, color: encre ?? couleur),
            const SizedBox(width: 8),
            if (encre == null)
              Expanded(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: SizedBox(
                    height: 8,
                    child: ColoredBox(
                      color: Colors.white.withValues(alpha: .22),
                      child: FractionallySizedBox(
                          alignment: AlignmentDirectional.centerStart, widthFactor: _part.clamp(0, 1), child: ColoredBox(color: couleur)),
                    ),
                  ),
                ),
              ),
            SizedBox(width: 30, child: chiffres),
          ]),
        ),
      ),
    );
  }
}
