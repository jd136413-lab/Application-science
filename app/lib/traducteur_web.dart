// Version web : pas de traduction des articles (ML Kit n'existe que sur mobile).

const bool traductionArticlesPossible = false;

Future<void> preparerTraduction(String langue) async {}

Future<String> traduireArticle(String texte, String langue, {String? anglais}) async => texte;

Future<String?> traduireVers(String texte, {required String de, required String vers}) async => null;
