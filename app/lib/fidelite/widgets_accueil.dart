// Widgets de l'écran d'accueil Android (planche 123, 19/12/2026).
//
// Deux widgets, posés par la personne sur le bureau de son téléphone (« Les 3 du jour » retiré le 20/12) :
//  - « À la une »         : la découverte la plus importante du moment (image, étoiles, source) ;
//  - « Le jeu du jour »   : Juste Chiffre + quiz « Ce jour-là » (à jouer / fait) et la série.
//
// Ce fichier fait le lien entre l'appli et les widgets :
//  1. les réglages de chaque widget (contenu, apparence, comportement), gardés sur le téléphone ;
//  2. les données montrées (calculées ici, en Dart, puis envoyées en UNE fois au téléphone sous forme
//     de texte JSON, clé `nw_donnees`, via le plugin home_widget) ;
//  3. l'ouverture de l'appli depuis un widget (la bonne fiche ou le bon écran).
// Le dessin sur le bureau est fait par le code Android natif : app/android_extra/kotlin/.../WidgetsNovaSTEM.kt
// (copié dans le projet Android par .github/workflows/app.yml). Rien n'est envoyé sur Internet, rien n'est payant.
//
// Mise à jour : à chaque ouverture de l'appli, dès que les données changent (lecture, jeu, fiches chargées,
// langue, domaines) et, sans l'appli, toutes les 3 heures environ par Android lui-même (le widget se redessine
// avec les dernières données gardées : changement de jour, date de mise à jour).
import 'dart:async';
import 'dart:convert';
import 'dart:io' show File, Directory;
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:home_widget/home_widget.dart';
import 'package:intl/intl.dart';
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../detail.dart';
import '../donnees.dart';
import '../etat.dart';
import '../fils.dart';
import '../langues.dart';
import '../memoire.dart' show cacheImages, enteteImages;
import '../modele.dart';
import '../navigation.dart';
import '../reglages.dart';
import '../stats.dart';
import '../texte_article.dart';
import '../widgets.dart' show estImageVideo;
import 'ecran_tableau.dart' show ouvrirTableau;
import 'elements.dart';
import 'habitude.dart';
import 'jeux/ecran_jeux.dart';
import 'jeux/jeux_commun.dart' show couleurPoints, rougeDoux, vertJuste;
import 'jeux/jeux_logique.dart';
import 'journal.dart';
import 'serie.dart';
import 'cartes/etat_cartes.dart';

/// Les widgets, dans l'ordre de l'écran de réglages.
const List<String> typesWidgets = ['une', 'jeu'];

/// Classe Android (AppWidgetProvider) de chaque widget.
const Map<String, String> classesAndroid = {
  'une': 'fr.novum.novum.WidgetUne',
  'jeu': 'fr.novum.novum.WidgetJeu',
};

/// Widgets Android possibles ici ? (pas sur le web ; le banc d'essai peut forcer l'écran de réglages).
bool get widgetsPossibles => (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) || _bancWidgets;
const bool _bancWidgets = bool.fromEnvironment('BANC_WIDGETS');

/// Réglages d'un widget. Tous ont un sens pour les deux widgets, sauf mention contraire.
class ReglagesWidget {
  // --- Contenu ---
  String fil; //          « À la une » : 'les_deux', 'science' ou 'tech'
  List<String> domaines; // « À la une » : codes de familles ; vide = mes domaines (ceux de l'accueil)
  int importanceMin; //   « À la une » : 1 à 5 étoiles au moins
  String jeux; //         « Le jeu du jour » : 'les_deux', 'chiffre' ou 'quiz'
  // --- Apparence ---
  String theme; //  'auto' (comme le téléphone), 'clair', 'sombre', 'couleur' (couleur du domaine)
  int opacite; //   opacité du fond, 0 (transparent) à 100 %
  int coins; //     arrondi des coins : 0, 8, 16 ou 24 dp
  int texte; //     taille du texte en % : 90, 100 ou 115
  bool image, etoiles, source, serie; // éléments affichés
  bool tableau; //  « Le jeu du jour » : prochain élément du tableau périodique et sa barre d'atomes (20/12)
  // --- Comportement ---
  String ouvrir; // 'fiche' (la fiche ou le jeu) ou 'accueil'

  ReglagesWidget({
    this.fil = 'les_deux',
    List<String>? domaines,
    this.importanceMin = 1,
    this.jeux = 'les_deux',
    this.theme = 'auto',
    this.opacite = 100,
    this.coins = 16,
    this.texte = 100,
    this.image = true,
    this.etoiles = true,
    this.source = true,
    this.serie = true,
    this.tableau = true,
    this.ouvrir = 'fiche',
  }) : domaines = domaines ?? [];

  Map<String, dynamic> versJson() => {
        'fil': fil,
        'domaines': domaines,
        'importance_min': importanceMin,
        'jeux': jeux,
        'theme': theme,
        'opacite': opacite,
        'coins': coins,
        'texte': texte,
        'image': image,
        'etoiles': etoiles,
        'source': source,
        'serie': serie,
        'tableau': tableau,
        'ouvrir': ouvrir,
      };

  static ReglagesWidget depuis(Object? j) {
    final d = ReglagesWidget();
    if (j is! Map) return d;
    T lire<T>(String cle, T defaut, [List<T>? permis]) {
      final v = j[cle];
      if (v is! T) return defaut;
      return permis == null || permis.contains(v) ? v : defaut;
    }

    return ReglagesWidget(
      fil: lire('fil', d.fil, ['les_deux', 'science', 'tech']),
      domaines: [for (final x in (j['domaines'] as List? ?? const [])) if (familles.containsKey('$x')) '$x'],
      importanceMin: lire('importance_min', d.importanceMin, [1, 2, 3, 4, 5]),
      jeux: lire('jeux', d.jeux, ['les_deux', 'chiffre', 'quiz']),
      theme: lire('theme', d.theme, ['auto', 'clair', 'sombre', 'couleur']),
      opacite: lire<int>('opacite', d.opacite).clamp(0, 100),
      coins: lire('coins', d.coins, [0, 8, 16, 24]),
      texte: lire('texte', d.texte, [90, 100, 115]),
      image: lire('image', d.image),
      etoiles: lire('etoiles', d.etoiles),
      source: lire('source', d.source),
      serie: lire('serie', d.serie),
      tableau: lire('tableau', d.tableau),
      ouvrir: lire('ouvrir', d.ouvrir, ['fiche', 'accueil']),
    );
  }
}

/// Une fiche telle que montrée par un widget (préparée ici, dessinée par Android ou par l'aperçu).
class FicheWidget {
  final String id, titre, famille, source, url;
  final Color couleur, encre;
  final IconData symbole; // grande icône du domaine (en filigrane sur le fond, dans les pastilles)
  final int importance;
  String image = ''; // chemin du fichier image sur le téléphone ('' = pas d'image)
  String fichierSymbole = ''; // l'icône du domaine en image (blanche), pour Android
  FicheWidget(this.id, this.titre, this.famille, this.couleur, this.encre, this.importance, this.source, this.url,
      {this.symbole = Icons.auto_awesome_rounded});

  factory FicheWidget.de(Avancee a) {
    final f = familleDe(a.famille);
    return FicheWidget(a.id, insecables(texteDansLaLangue(a.titre)), tr(f.nom), f.couleur, f.icone, a.importance,
        a.source, a.image ?? '', symbole: f.symbole);
  }

  Map<String, dynamic> versJson() => {
        'id': id,
        'titre': titre,
        'famille': famille,
        'couleur': couleur.toARGB32(),
        'encre': encre.toARGB32(),
        'importance': importance,
        'source': source,
        'image': image,
        'symbole': fichierSymbole,
        'style': {for (final m in modesWidget) m: StyleWidget.de(m, couleur).versJson()},
      };
}

/// Mode de couleurs d'un widget d'après ses réglages : 'couleur', ou 'clair' / 'sombre' (le thème « auto » suit
/// le téléphone). Même règle que le code Android (DessinWidgets.mode).
String modeWidget(ReglagesWidget r, Brightness telephone) => switch (r.theme) {
      'couleur' => 'couleur',
      'clair' => 'clair',
      'sombre' => 'sombre',
      _ => telephone == Brightness.dark ? 'sombre' : 'clair',
    };

/// Les 3 façons de colorer un widget (le thème « auto » choisit clair ou sombre selon le téléphone).
const List<String> modesWidget = ['clair', 'sombre', 'couleur'];

/// Violet NovaSTEM : couleur du widget « Le jeu du jour ».
const Color violetWidget = Color(0xFF5B4CF0);

/// Couleurs d'un widget pour un mode ('clair', 'sombre' ou 'couleur') et une couleur d'accent (le domaine de la
/// fiche, ou le violet NovaSTEM pour le jeu), refaites le 20/12 (« rend les widgets plus stylés »).
/// Calculées ici, puis envoyées telles quelles au code Android ET utilisées par l'aperçu des réglages :
/// les deux dessins ont exactement les mêmes couleurs.
class StyleWidget {
  final String mode;
  final Color accent;
  final List<Color> degrade; // fond : dégradé « radial » parti du coin en haut à droite (comme la carte de l'accueil)
  final Color filigrane; //     grande icône pâle dans le coin
  final Color texte, discret, surface, trait, etoileVide;
  final Color pastille, surPastille; // pastille du domaine / du nom du widget
  final Color voile; //          dégradé sombre posé sur une photo, pour lire le texte
  final Color piste; //          fond des barres de progression
  final Color serie; //          flamme et nombre de jours
  final Color aJouer, surAJouer; // pastille « À jouer »
  final Color chiffre, quiz; //  couleur de chaque jeu (icône)
  final Color tuileChiffre, tuileQuiz, iconeFond, iconeEncre; // tuiles des jeux

  const StyleWidget._(this.mode, this.accent, this.degrade, this.filigrane, this.texte, this.discret, this.surface,
      this.trait, this.etoileVide, this.pastille, this.surPastille, this.voile, this.piste, this.serie, this.aJouer,
      this.surAJouer, this.chiffre, this.quiz, this.tuileChiffre, this.tuileQuiz, this.iconeFond, this.iconeEncre);

  bool get sombre => mode != 'clair';

  factory StyleWidget.de(String mode, Color accent) {
    const bleu = Color(0xFF3D7BFF);
    switch (mode) {
      case 'couleur':
        const blanc = Colors.white;
        return StyleWidget._(mode, accent, [eclaircirWidget(accent, 0.35), accent, assombrirWidget(accent, 0.45)],
            blanc.withValues(alpha: 0.14), blanc, blanc.withValues(alpha: 0.8), assombrirWidget(accent, 0.3),
            blanc.withValues(alpha: 0.22), blanc.withValues(alpha: 0.4), blanc.withValues(alpha: 0.22), blanc,
            assombrirWidget(accent, 0.62), blanc.withValues(alpha: 0.22), const Color(0xFFFFC27A), blanc, accent,
            bleu, const Color(0xFFC2571A), blanc.withValues(alpha: 0.16), blanc.withValues(alpha: 0.16), blanc, accent);
      case 'sombre':
        const fond = Color(0xFF1A1A22);
        return StyleWidget._(mode, accent, [Color.lerp(fond, accent, 0.42)!, Color.lerp(fond, accent, 0.16)!, const Color(0xFF16161D)],
            eclaircirWidget(accent, 0.25).withValues(alpha: 0.2), const Color(0xFFF2F1F6), const Color(0xFFA9A8B6), fond,
            const Color(0xFF34343F), Colors.white.withValues(alpha: 0.25), accent, Colors.white, Colors.black,
            Colors.white.withValues(alpha: 0.15), const Color(0xFFFF8A3D), const Color(0xFFFF5A8A), Colors.white,
            const Color(0xFF6E9BFF), const Color(0xFFFFA36B), bleu.withValues(alpha: 0.2), const Color(0xFFFFA36B).withValues(alpha: 0.16),
            Colors.transparent, Colors.white);
      default:
        return StyleWidget._(mode, accent, [Color.lerp(Colors.white, accent, 0.26)!, Color.lerp(Colors.white, accent, 0.1)!, Colors.white],
            accent.withValues(alpha: 0.13), const Color(0xFF17161F), const Color(0xFF5E5C6B), Colors.white,
            const Color(0xFFE6E4EC), const Color(0xFFDDDBE5), accent, Colors.white, Colors.black,
            const Color(0xFF17161F).withValues(alpha: 0.12), const Color(0xFFE8650A), const Color(0xFFFF5A8A), Colors.white,
            bleu, const Color(0xFFC2571A), bleu.withValues(alpha: 0.09), const Color(0xFFC2571A).withValues(alpha: 0.08),
            Colors.transparent, Colors.white);
    }
  }

  /// Fond de l'icône d'un jeu : la couleur du jeu (clair, sombre) ou blanc (couleur).
  Color fondIcone(Color jeu) => mode == 'couleur' ? iconeFond : jeu;

  /// Icône d'un jeu sur son fond : blanche, ou de la couleur du jeu sur fond blanc.
  Color encreIcone(Color jeu) => mode == 'couleur' ? jeu : iconeEncre;

  Map<String, dynamic> versJson() => {
        'degrade': [for (final c in degrade) c.toARGB32()],
        'filigrane': filigrane.toARGB32(),
        'texte': texte.toARGB32(),
        'discret': discret.toARGB32(),
        'surface': surface.toARGB32(),
        'trait': trait.toARGB32(),
        'etoile_vide': etoileVide.toARGB32(),
        'pastille': pastille.toARGB32(),
        'sur_pastille': surPastille.toARGB32(),
        'voile': voile.toARGB32(),
        'piste': piste.toARGB32(),
        'serie': serie.toARGB32(),
        'a_jouer': aJouer.toARGB32(),
        'sur_a_jouer': surAJouer.toARGB32(),
        'chiffre': chiffre.toARGB32(),
        'quiz': quiz.toARGB32(),
        'tuile_chiffre': tuileChiffre.toARGB32(),
        'tuile_quiz': tuileQuiz.toARGB32(),
        'fond_chiffre': fondIcone(chiffre).toARGB32(),
        'fond_quiz': fondIcone(quiz).toARGB32(),
        'encre_chiffre': encreIcone(chiffre).toARGB32(),
        'encre_quiz': encreIcone(quiz).toARGB32(),
      };
}

/// Même calcul que la carte « À la une » de l'accueil (accueil_magazine.dart).
Color assombrirWidget(Color c, double f) {
  final h = HSLColor.fromColor(c);
  return h.withLightness((h.lightness * (1 - f)).clamp(0.0, 1.0)).toColor();
}

Color eclaircirWidget(Color c, double f) {
  final h = HSLColor.fromColor(c);
  return h.withLightness((h.lightness + (1 - h.lightness) * f).clamp(0.0, 1.0)).toColor();
}

/// Couleur d'un résultat de jeu dans un mode : la couleur du score (clair, sombre) ou blanc (couleur).
Color couleurResultat(String mode, Color c) => mode == 'couleur' ? Colors.white : c;

/// Tableau périodique pour « Le jeu du jour » (21/12 : les éléments sont des cartes Méga spéciale) : pochettes
/// de cartes à ouvrir, sinon les éléments gagnés sur 118 ; la case montre le dernier élément gagné.
/// [atomes] : éléments gagnés, [prix] : 118 (noms gardés pour Android, qui fait la barre atomes / prix).
class TableauWidget {
  final String symbole, nom;
  final int z, atomes, prix, gagnes, total, pochettes;
  final Color couleur;
  const TableauWidget(this.symbole, this.nom, this.z, this.couleur, this.atomes, this.prix, this.gagnes, this.total, [this.pochettes = 0]);
  double get part => prix <= 0 ? 1 : (atomes / prix).clamp(0.0, 1.0);

  /// « 2 pochettes à ouvrir » ou « Prochain : {nom} » (Android remplace {nom}).
  String get modeleTitre => pochettes == 1
      ? tr('1 pochette à ouvrir')
      : pochettes > 1
          ? tr('{n} pochettes à ouvrir', n: pochettes)
          : trv('{n} éléments sur 118', {'n': '$gagnes'});

  /// « encore {n} éléments » (Android remplace {n}) ou « à ouvrir dans l'appli ».
  String get modeleEncore => pochettes > 0 ? tr('à ouvrir dans l’appli') : tr('encore {n} éléments');

  String get titre => modeleTitre.replaceAll('{nom}', nom);
  String get encore => modeleEncore.replaceAll('{n}', '${(prix - atomes).clamp(0, prix)}');
}

/// État des jeux du jour pour le widget « Le jeu du jour ».
class JeuxWidget {
  final bool chiffreFait, quizFait, quizJuste, chiffreDispo, quizDispo;
  final int points, numero;
  final String question; // question du Juste Chiffre du jour (pas sa réponse !)
  Color get couleurChiffre => couleurPoints(points);
  Color get couleurQuiz => quizJuste ? vertJuste : rougeDoux;
  const JeuxWidget({
    this.chiffreFait = false,
    this.quizFait = false,
    this.quizJuste = false,
    this.chiffreDispo = false,
    this.quizDispo = false,
    this.points = 0,
    this.numero = 0,
    this.question = '',
  });
}

/// Gestionnaire des widgets : réglages, données, envoi au téléphone, ouverture depuis un widget.
class WidgetsAccueil extends ChangeNotifier {
  final Map<String, ReglagesWidget> reglages = {for (final t in typesWidgets) t: _parDefaut(t)};
  bool _charge = false;
  bool get charge => _charge;
  DateTime? derniereMaj; // dernière fois que les widgets ont reçu des données
  Timer? _attente;
  bool _demarre = false;

  /// Réglages par défaut : clairs et lisibles. Seul « Le jeu du jour » n'a pas d'image ni de source.
  static ReglagesWidget _parDefaut(String type) =>
      type == 'jeu' ? ReglagesWidget(image: false, source: false) : ReglagesWidget();

  Future<void> charger() async {
    if (_charge) return;
    try {
      final p = await SharedPreferences.getInstance();
      final brut = p.getString('widgets_reglages');
      if (brut != null) {
        final j = jsonDecode(brut);
        if (j is Map) {
          for (final t in typesWidgets) {
            if (j[t] != null) reglages[t] = ReglagesWidget.depuis(j[t]);
          }
        }
      }
    } catch (_) {}
    _charge = true;
    notifyListeners();
  }

  Future<void> _sauver() async {
    final p = await SharedPreferences.getInstance();
    await p.setString('widgets_reglages', jsonEncode({for (final t in typesWidgets) t: reglages[t]!.versJson()}));
  }

  /// Modifie un réglage (appelé par l'écran de réglages) : aperçu redessiné, widgets mis à jour.
  void modifier(String type, void Function(ReglagesWidget r) changement) {
    changement(reglages[type]!);
    notifyListeners();
    unawaited(_sauver());
    planifier(delai: const Duration(milliseconds: 600));
  }

  void remettreParDefaut(String type) {
    reglages[type] = _parDefaut(type);
    notifyListeners();
    unawaited(_sauver());
    planifier(delai: const Duration(milliseconds: 300));
  }

  // ------------------------------------------------------------------ données

  /// Fiches de « À la une » selon les réglages : la plus importante des 2 derniers jours d'abord
  /// (puis de la semaine, puis tout ce qui est chargé), suivie de 2 autres pour le grand format.
  List<FicheWidget> fichesUne([ReglagesWidget? r]) {
    r ??= reglages['une']!;
    final fils = r.fil == 'les_deux' ? ['science', 'tech'] : [r.fil];
    final doms = r.domaines.isNotEmpty ? r.domaines.toSet() : etat.domaines;
    List<Avancee> filtrer(Set<String> doms) => [
          for (final f in fils) ...?filsAvancees.fils[f],
        ].where((a) => !etat.estMasquee(a) && (doms.isEmpty || doms.contains(a.famille)) && a.importance >= r!.importanceMin).toList();
    var tout = filtrer(doms);
    // « Mes domaines » sans aucun domaine de ce fil (ex. fil Technologies, domaines de l'accueil tous
    // scientifiques) : le widget prend tout le fil plutôt que de rester vide (test du 19/12).
    if (tout.isEmpty && r.domaines.isEmpty) tout = filtrer(const {});
    final maintenant = journal.maintenant();
    final choix = <Avancee>[];
    for (final jours in [2, 7, 100000]) {
      final recents = parImportance(tout.where((a) => maintenant.difference(a.publieLe).inDays < jours).toList());
      for (final a in recents) {
        if (choix.length < 3 && !choix.any((c) => c.id == a.id)) choix.add(a);
      }
      if (choix.length >= 3) break;
    }
    return [for (final a in choix) FicheWidget.de(a)];
  }

  JeuxWidget etatJeux() {
    final langue = etat.langue;
    final q = jeux.chiffreDuJour;
    return JeuxWidget(
      chiffreDispo: q != null,
      quizDispo: jeux.quizDuJour != null,
      chiffreFait: jeux.partieDuJour != null,
      points: jeux.partieDuJour?.points ?? 0,
      quizFait: jeux.reponseDuJour != null,
      quizJuste: jeux.reponseDuJour?.juste ?? false,
      numero: jeux.numeroDefi,
      question: q?.texte(langue).question ?? '',
    );
  }

  EtatSerie serie() => serieActuelle(recordGarde: habitude.record);

  /// Tableau périodique : pochettes de cartes à ouvrir, éléments gagnés, dernier élément gagné.
  TableauWidget? etatTableau() {
    final col = cartes.col;
    final els = col.cartes.values.where((p) => p.carte.z != null).toList()..sort((a, b) => b.depuis.compareTo(a.depuis));
    final n = col.elementsGagnes.length;
    if (els.isEmpty) {
      return TableauWidget('?', '', 0, const Color(0xFF8E8C99), 0, elements.length, 0, elements.length, col.pochettesEnAttente);
    }
    final e = elements[els.first.carte.z! - 1];
    return TableauWidget(e.symbole, e.nom, e.z, e.couleur, n, elements.length, n, elements.length, col.pochettesEnAttente);
  }

  /// Textes affichés par les widgets Android (traduits ici : Android n'a pas les 20 langues de l'appli).
  Map<String, String> textes() => {
        'une': tr('À la une'),
        'jeu': tr('Le jeu du jour'),
        'chiffre': tr('Le Juste Chiffre'),
        'quiz': tr('Ce jour-là'),
        'a_jouer': tr('À jouer'),
        'jeux': tr('Jeux'),
        'juste': tr('Bonne réponse !'),
        'faux': tr('Raté cette fois'),
        'chiffre_sous': tr('Estime un nombre de la science'),
        'quiz_sous': tr('Une question d’histoire des sciences'),
        'aussi': tr('Aussi à la une'),
        'record': tr('Record : {n} jours'),
        'lancer': tr('Joue aujourd’hui pour lancer ta série'),
        'prochain': etatTableau()?.modeleTitre ?? '',
        'encore': etatTableau()?.modeleEncore ?? tr('encore {n} éléments'),
        'elements': tr('{n} éléments sur 118'),
        'tableau': tr('Tableau périodique'),
        'vide': tr('Ouvre NovaSTEM une fois pour remplir ce widget.'),
        'aucune': tr('Aucune fiche avec ces réglages'),
        'jours': '{n} ${tr('jours d’affilée')}',
        'jour1': tr('1 jour d’affilée'),
        'points': tr('{n} points'),
        'defi': tr('Défi n° {n}'),
      };

  /// Tout ce que les widgets Android affichent, en un seul texte JSON.
  Future<Map<String, dynamic>> _donnees() async {
    final maintenant = journal.maintenant();
    final une = fichesUne();
    await _preparerImages(une);
    final s = serie();
    final j = etatJeux();
    await cartes.charger();
    final t = etatTableau();
    final langue = etat.langue;
    final symboleJeu = await _symbole(Icons.sports_esports_rounded);
    return {
      'version': 1,
      'jour': cleJour(maintenant),
      'heure': DateFormat.Hm(langue).format(maintenant),
      'date': DateFormat.MMMd(langue).format(maintenant),
      'reglages': {for (final t in typesWidgets) t: reglages[t]!.versJson()},
      'textes': textes(),
      'une': [for (final f in une) f.versJson()],
      'jeu': {
        'chiffre_dispo': j.chiffreDispo,
        'quiz_dispo': j.quizDispo,
        'chiffre_fait': j.chiffreFait,
        'points': j.points,
        'quiz_fait': j.quizFait,
        'quiz_juste': j.quizJuste,
        'numero': j.numero,
        'question': j.question,
        'symbole': symboleJeu,
        'style': {for (final m in modesWidget) m: StyleWidget.de(m, violetWidget).versJson()},
        // Couleur du résultat du jour dans chaque mode (score du Juste Chiffre, quiz juste ou raté).
        'couleur_chiffre': {for (final m in modesWidget) m: couleurResultat(m, j.couleurChiffre).toARGB32()},
        'couleur_quiz': {for (final m in modesWidget) m: couleurResultat(m, j.couleurQuiz).toARGB32()},
      },
      if (t != null)
        'tableau': {
          'symbole': t.symbole,
          'nom': t.nom,
          'z': t.z,
          'couleur': t.couleur.toARGB32(),
          'atomes': t.atomes,
          'prix': t.prix,
          'gagnes': t.gagnes,
          'total': t.total,
        },
      'record': s.record,
      'serie': s.serie,
      'serie_auj': s.aujourdhuiActif,
    };
  }

  /// Copie les images de « À la une » dans un dossier de l'appli lisible par le widget
  /// (les images viennent de la mémoire d'images de l'appli : rien n'est retéléchargé si elles y sont).
  Future<void> _preparerImages(List<FicheWidget> fiches) async {
    if (kIsWeb) return;
    for (final f in fiches) {
      f.fichierSymbole = await _symbole(f.symbole);
    }
    try {
      final dossier = Directory('${(await getApplicationSupportDirectory()).path}/widgets');
      if (!dossier.existsSync()) dossier.createSync(recursive: true);
      for (var i = 0; i < fiches.length; i++) {
        final f = fiches[i];
        if (f.url.isEmpty || estImageVideo(f.url)) continue;
        final cible = File('${dossier.path}/une_${f.id.hashCode.toUnsigned(32)}.img');
        if (!cible.existsSync()) {
          final source = await cacheImages.getSingleFile(f.url, headers: enteteImages);
          await source.copy(cible.path);
        }
        f.image = cible.path;
      }
      // Ménage : seules les images des fiches montrées restent.
      final gardees = {for (final f in fiches) f.image};
      for (final x in dossier.listSync()) {
        if (x is File && !gardees.contains(x.path)) x.deleteSync();
      }
    } catch (_) {
      // Pas de réseau ou image refusée : le widget s'affiche sans image.
    }
  }

  /// Une icône Material en image PNG blanche (192 px), pour le code Android qui n'a pas la police d'icônes
  /// de l'appli : grande icône en filigrane, pastilles. Faite une fois par icône, gardée dans widgets/symboles.
  Future<String> _symbole(IconData icone) async {
    if (kIsWeb) return '';
    try {
      final dossier = Directory('${(await getApplicationSupportDirectory()).path}/widgets/symboles');
      if (!dossier.existsSync()) dossier.createSync(recursive: true);
      final f = File('${dossier.path}/s${icone.codePoint.toRadixString(16)}.png');
      if (f.existsSync()) return f.path;
      const cote = 192.0;
      final enregistreur = ui.PictureRecorder();
      final toile = Canvas(enregistreur);
      final tp = TextPainter(
        textDirection: ui.TextDirection.ltr,
        text: TextSpan(
          text: String.fromCharCode(icone.codePoint),
          style: TextStyle(
              fontFamily: icone.fontFamily, package: icone.fontPackage, fontSize: cote, height: 1, color: Colors.white),
        ),
      )..layout();
      tp.paint(toile, Offset((cote - tp.width) / 2, (cote - tp.height) / 2));
      final img = await enregistreur.endRecording().toImage(cote.toInt(), cote.toInt());
      final png = await img.toByteData(format: ui.ImageByteFormat.png);
      if (png == null) return '';
      await f.writeAsBytes(png.buffer.asUint8List());
      return f.path;
    } catch (_) {
      return '';
    }
  }

  // ------------------------------------------------------------- envoi

  /// Demande une mise à jour des widgets un peu plus tard (plusieurs changements → un seul envoi).
  void planifier({Duration delai = const Duration(seconds: 2)}) {
    _attente?.cancel();
    _attente = Timer(delai, () => unawaited(mettreAJour()));
  }

  bool _enCours = false;

  /// Envoie les données au téléphone et redessine les 3 widgets.
  Future<void> mettreAJour() async {
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android || _enCours) return;
    _enCours = true;
    try {
      final d = await _donnees();
      await HomeWidget.saveWidgetData<String>('nw_donnees', jsonEncode(d));
      for (final c in classesAndroid.values) {
        await HomeWidget.updateWidget(qualifiedAndroidName: c);
      }
      derniereMaj = journal.maintenant();
      notifyListeners();
    } catch (_) {
      // Widget pas encore posé, ou plugin absent : sans importance.
    } finally {
      _enCours = false;
    }
  }

  /// Au lancement de l'appli : réglages, écoute des changements, ouverture depuis un widget.
  Future<void> demarrer() async {
    if (_demarre) return;
    _demarre = true;
    await charger();
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android) return;
    for (final source in <Listenable>[journal, filsAvancees, jeux, habitude, etat]) {
      source.addListener(planifier);
    }
    planifier(delai: const Duration(seconds: 3));
    try {
      final depart = await HomeWidget.initiallyLaunchedFromHomeWidget();
      if (depart != null) unawaited(ouvrirDepuisWidget(depart));
      HomeWidget.widgetClicked.listen((u) {
        if (u != null) unawaited(ouvrirDepuisWidget(u));
      });
    } catch (_) {}
  }

  // ------------------------------------------------------- ouverture

  /// Un widget a été touché. Adresses : novastem://widget/fiche/<id>, /jeu/<0 ou 1>, /jouer (onglet Jouer),
  /// /tableau (tableau périodique), /accueil.
  Future<void> ouvrirDepuisWidget(Uri u) async {
    if (u.host != 'widget') return;
    journal.noter('widget');
    stat('widget', valeur: u.pathSegments.isEmpty ? 'accueil' : u.pathSegments.first);
    for (var i = 0; i < 50 && navigateur.currentState == null; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
    final nav = navigateur.currentState;
    if (nav == null || !etat.premierLancementFait) return;
    nav.popUntil((r) => r.isFirst);
    final m = u.pathSegments;
    final quoi = m.isEmpty ? 'accueil' : m.first;
    final valeur = m.length > 1 ? m[1] : '';
    switch (quoi) {
      case 'fiche':
        try {
          final a = await chargerAvancee(valeur);
          if (a != null) {
            stat('lecture', a: a, valeur: 'widget');
            etat.marquerLue(a.id);
            nav.push(MaterialPageRoute(builder: (_) => EcranDetail(avancee: a)));
            return;
          }
        } catch (_) {}
        demandeHautDuFil.value++;
      case 'jeu':
        // Le jeu s'ouvre par-dessus l'onglet Jouer (le retour y ramène).
        demandeOngletJouer.value++;
        await jeux.assurerCharge();
        final ctx = nav.context;
        if (ctx.mounted) ouvrirJeux(ctx, valeur == '1' ? 1 : 0);
      case 'jouer':
        demandeOngletJouer.value++;
      case 'tableau':
        demandeOngletJouer.value++;
        final ctx = nav.context;
        if (ctx.mounted) ouvrirTableau(ctx);
      default:
        demandeHautDuFil.value++; // l'accueil, remis en haut
    }
  }

  /// Ajoute un widget sur l'écran d'accueil (Android 8 et plus, si le lanceur le permet).
  /// Renvoie false si ce n'est pas possible : l'écran montre alors les 3 étapes à suivre.
  Future<bool> epingler(String type) async {
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android) return false;
    try {
      if (await HomeWidget.isRequestPinWidgetSupported() != true) return false;
      await HomeWidget.requestPinWidget(qualifiedAndroidName: classesAndroid[type]);
      return true;
    } catch (_) {
      return false;
    }
  }
}

final widgetsAccueil = WidgetsAccueil();
