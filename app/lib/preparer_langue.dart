// Tout ce qu'il faut pour lire l'appli dans une langue autre que le français et l'anglais (26/12/2026) : le fichier des
// fiches déjà traduites, les questions des jeux et, seulement si ce fichier n'existe pas (encore) pour cette langue, le
// dictionnaire du téléphone (30 Mo). Appelé au démarrage, au retour dans l'appli et quand la langue change.

import 'fidelite/jeux/jeux_logique.dart';
import 'modele.dart' show languesTraduitesParAgent;
import 'traducteur.dart';
import 'traductions_pretes.dart';

Future<void> preparerLangue(String langue) async {
  if (langue == 'fr' || languesTraduitesParAgent.contains(langue)) return;
  await jeux.changerLangue(langue);
  if (!await traductionsPretes.charger(langue)) await preparerTraduction(langue);
}
