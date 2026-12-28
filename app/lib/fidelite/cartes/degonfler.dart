// Ouvre un fichier .gz déjà téléchargé. Sur le site, c'est le navigateur qui s'en charge, à côté de la page : le faire
// ici bloquait l'écran un instant à chaque morceau de cartes (28/12/2026).
export 'degonfler_dart.dart' if (dart.library.js_interop) 'degonfler_web.dart';
