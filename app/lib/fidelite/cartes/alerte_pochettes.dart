// « Me prévenir quand tout est prêt » (23/12/2026, demande de Maxime) : une notification du téléphone au moment où les
// 3 pochettes sont arrivées (le nombre annoncé compte aussi les pochettes de la série de jours). Le bouton est sur la carte « Ta collection » de l'onglet Jouer ; le même réglage est dans
// Réglages → Notifications. Une seule alerte par réserve pleine, jamais entre 22 h et 8 h. Rien ne passe par internet.

import 'dart:async';

import 'package:flutter/material.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../notifications.dart';
import '../../pubs_commun.dart' show pubsAffichees;
import '../../reglages.dart';
import '../../widgets.dart';
import '../heure_sure.dart';
import 'collection.dart';
import 'etat_cartes.dart';

const int _idAlerte = 880001;

/// Ce que contient la notification : la toucher ouvre l'onglet Jouer.
const String payloadPochettes = 'pochettes';

/// L'instant où prévenir : toutes les pochettes sont là, et il ne fait pas nuit. null : elles y sont déjà.
DateTime? quandAlerter(Collection c, DateTime maintenant) {
  final manque = pochettesMaxEnAttente - c.pochettesEnAttente, dep = c.derniereArrivee;
  if (manque <= 0 || dep == null) return null;
  final t = dep.add(intervallePochette * manque);
  if (!t.isAfter(maintenant)) return null;
  if (t.hour >= 22) return DateTime(t.year, t.month, t.day + 1, 8);
  if (t.hour < 8) return DateTime(t.year, t.month, t.day, 8);
  return t;
}

/// Le nombre annoncé : la réserve pleine, plus les pochettes bonus (série de jours, jeux finis) pas encore ouvertes.
int pochettesAnnoncees(Collection c) => pochettesMaxEnAttente + c.pochettesBonus;

typedef Programmer = Future<void> Function({required int id, required DateTime quand, required String titre, required String texte, required String payload});

class AlertePochettes {
  /// Le banc d'essai remplace les notifications du téléphone.
  final Programmer programmer;
  final Future<void> Function(int id) annuler;
  AlertePochettes({this.programmer = programmerAlertePochettes, this.annuler = annulerRappel});

  String? _prevue; // ce qui est programmé dans le téléphone (null : pas encore regardé)
  bool _demarree = false;
  Future<void> _suite = Future.value(); // l'une après l'autre : la dernière demande gagne toujours

  /// À l'ouverture de l'appli (une fois les notifications prêtes) et à chaque retour dessus. L'alerte suit ensuite la
  /// collection et le réglage toute seule : chaque pochette ouverte la repousse.
  void demarrer() {
    if (!_demarree) {
      _demarree = true;
      cartes.addListener(_actualiser);
      etat.addListener(_actualiser);
    }
    _prevue = null; // le téléphone a pu l'oublier (redémarrage, mise à jour) : on la repose
    _actualiser();
  }

  void _actualiser() {
    if (!cartes.charge) return; // rien n'a pu être ouvert : l'alerte déjà posée reste juste
    final quand = etat.alertePochettes ? quandAlerter(cartes.col, cartes.maintenant()) : null;
    final n = pochettesAnnoncees(cartes.col);
    final voulue = quand == null ? '' : '${quand.toIso8601String()} $n ${etat.langue}';
    if (voulue == _prevue) return;
    _prevue = voulue;
    final titre = tr('Tes {n} pochettes sont prêtes !', n: n), texte = tr('Ouvre-les pour que les suivantes puissent arriver.');
    _suite = _suite.then((_) async {
      if (voulue != _prevue) return; // déjà dépassée
      await annuler(_idAlerte);
      if (quand != null) await programmer(id: _idAlerte, quand: heureSure.versTelephone(quand), titre: titre, texte: texte, payload: payloadPochettes);
    }).catchError((_) {});
  }
}

final alertePochettes = AlertePochettes();

/// Allume ou coupe l'alerte, et le dit en une phrase en bas de l'écran.
/// [surPub] : la phrase se place au-dessus du bandeau de pub, qu'AdMob interdit de recouvrir.
Future<void> basculerAlertePochettes(BuildContext context, {bool surPub = false}) async {
  final oui = !etat.alertePochettes;
  final ok = !oui || await demanderAutorisation();
  if (ok) etat.changerAlertePochettes(oui);
  if (!context.mounted) return;
  final p = palette(context);
  ScaffoldMessenger.of(context)
    ..hideCurrentSnackBar()
    ..showSnackBar(SnackBar(
      behavior: SnackBarBehavior.floating,
      margin: EdgeInsets.fromLTRB(16, 0, 16, surPub && pubsAffichees ? 76 : 10),
      backgroundColor: p.encre,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      duration: const Duration(seconds: 4),
      content: Row(children: [
        Icon(oui && ok ? Icons.notifications_active_rounded : Icons.notifications_off_rounded, color: couleurEtoiles, size: 22),
        const SizedBox(width: 12),
        Expanded(
            child: Text(
                !ok
                    ? tr('Autorise les notifications de NovaSTEM dans les réglages du téléphone.')
                    : oui
                        ? tr('C’est noté : une alerte dès que tes {n} pochettes sont prêtes.', n: pochettesMaxEnAttente)
                        : tr('C’est noté : plus d’alerte pour les pochettes.'),
                style: police(policeTexte, taille: 14, couleur: p.surEncre, hauteur: 1.4))),
      ]),
    ));
}

/// Le bouton posé sur la carte « Ta collection ». Éteint : une phrase claire. Allumé : une cloche jaune, plus discrète.
class BoutonAlertePochettes extends StatelessWidget {
  /// Petite carte : la cloche seule.
  final bool court;
  const BoutonAlertePochettes({super.key, this.court = false});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: etat,
        builder: (context, _) {
          final oui = etat.alertePochettes, texte = tr('Me prévenir quand tout est prêt');
          return Semantics(
            button: true,
            toggled: oui,
            label: texte,
            excludeSemantics: true,
            child: Tooltip(
              message: oui ? tr('Alerte activée') : texte,
              child: Material(
                color: const Color(0xD914173A),
                shape: const StadiumBorder(side: BorderSide(color: Color(0x40FFFFFF))),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: () => basculerAlertePochettes(context, surPub: true),
                  child: AnimatedSize(
                    duration: const Duration(milliseconds: 220),
                    curve: Curves.easeOutCubic,
                    alignment: AlignmentDirectional.centerEnd,
                    child: ConstrainedBox(
                      constraints: const BoxConstraints(minWidth: 40, minHeight: 40),
                      child: Padding(
                        padding: EdgeInsets.symmetric(horizontal: oui || court ? 9 : 13),
                        child: Row(mainAxisSize: MainAxisSize.min, mainAxisAlignment: MainAxisAlignment.center, children: [
                          Icon(oui ? Icons.notifications_active_rounded : Icons.notifications_none_rounded, size: 20, color: oui ? couleurEtoiles : Colors.white),
                          if (!oui && !court) ...[
                            const SizedBox(width: 7),
                            Flexible(
                              child: FittedBox(
                                fit: BoxFit.scaleDown,
                                child: Text(texte, style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: Colors.white)),
                              ),
                            ),
                          ],
                        ]),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          );
        },
      );
}
