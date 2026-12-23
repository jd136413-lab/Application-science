// Version web : pas de notifications (elles n'existent que dans l'app mobile).

const bool notificationsPossibles = false;

Future<void> initialiserNotifications() async {}

Future<bool> demanderAvis() async => false;

Future<bool> demanderAutorisation() async => false;

Future<void> synchroniserSujets(Set<String> voulus) async {}

Future<bool> programmerRappel({
  required int id,
  required DateTime quandUtc,
  required String titre,
  required String texte,
  required String payload,
}) async =>
    false;

Future<void> annulerRappel(int id) async {}

Future<bool> programmerRendezVous({
  required int id,
  required DateTime quand,
  required String titre,
  required String texte,
}) async =>
    false;

Future<void> programmerAlertePochettes({
  required int id,
  required DateTime quand,
  required String titre,
  required String texte,
  required String payload,
}) async {}

Future<bool?> notificationsAutorisees() async => null;

int idRappelEvenement(String id) => 0;

Future<void> abonnerEvenement(String id) async {}

Future<void> desabonnerEvenement(String id) async {}

Future<void> abonnerSujetAdmin(String sujet, bool oui) async {}
