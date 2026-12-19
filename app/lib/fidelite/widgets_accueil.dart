// Widgets de l'écran d'accueil Android (planche 123, 19/12/2026).
//
// Trois widgets, posés par la personne sur le bureau de son téléphone :
//  - « À la une »         : la découverte la plus importante du moment (image, étoiles, source) ;
//  - « Les 3 du jour »    : la sélection du jour et sa progression (0/3 → 3/3) ;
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
import 'habitude.dart';
import 'jeux/ecran_jeux.dart';
import 'jeux/jeux_logique.dart';
import 'journal.dart';
import 'serie.dart';
import 'trois_du_jour.dart';

/// Les 3 widgets, dans l'ordre de l'écran de réglages.
const List<String> typesWidgets = ['une', 'trois', 'jeu'];

/// Classe Android (AppWidgetProvider) de chaque widget.
const Map<String, String> classesAndroid = {
  'une': 'fr.novum.novum.WidgetUne',
  'trois': 'fr.novum.novum.WidgetTrois',
  'jeu': 'fr.novum.novum.WidgetJeu',
};

/// Widgets Android possibles ici ? (pas sur le web ; le banc d'essai peut forcer l'écran de réglages).
bool get widgetsPossibles => (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) || _bancWidgets;
const bool _bancWidgets = bool.fromEnvironment('BANC_WIDGETS');

/// Réglages d'un widget. Tous ont un sens pour les 3 widgets, sauf mention contraire.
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
  // --- Comportement ---
  String ouvrir; // 'fiche' (la fiche, les 3 du jour ou le jeu) ou 'accueil'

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
      ouvrir: lire('ouvrir', d.ouvrir, ['fiche', 'accueil']),
    );
  }
}

/// Une fiche telle que montrée par un widget (préparée ici, dessinée par Android ou par l'aperçu).
class FicheWidget {
  final String id, titre, famille, source, url;
  final Color couleur, encre;
  final int importance;
  final bool lue;
  String image = ''; // chemin du fichier image sur le téléphone ('' = pas d'image)
  FicheWidget(this.id, this.titre, this.famille, this.couleur, this.encre, this.importance, this.source, this.url,
      this.lue);

  factory FicheWidget.de(Avancee a) {
    final f = familleDe(a.famille);
    return FicheWidget(a.id, insecables(texteDansLaLangue(a.titre)), tr(f.nom), f.couleur, f.icone, a.importance,
        a.source, a.image ?? '', etat.estLue(a.id));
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
        'lue': lue,
      };
}

/// État des jeux du jour pour le widget « Le jeu du jour ».
class JeuxWidget {
  final bool chiffreFait, quizFait, quizJuste, chiffreDispo, quizDispo;
  final int points, numero;
  final String question; // question du Juste Chiffre du jour (pas sa réponse !)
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

  /// Fiches des « 3 du jour » (les mêmes que la rubrique de l'accueil).
  List<FicheWidget> fichesTrois() => [for (final a in troisDuJour()?.fiches ?? const <Avancee>[]) FicheWidget.de(a)];

  JeuxWidget etatJeux() {
    final langue = etat.langue;
    final q = jeux.chiffreDuJour;
    return JeuxWidget(
      chiffreDispo: q != null,
      quizDispo: jeux.quizDuJour.isNotEmpty,
      chiffreFait: jeux.partieDuJour != null,
      points: jeux.partieDuJour?.points ?? 0,
      quizFait: jeux.reponseDuJour != null,
      quizJuste: jeux.reponseDuJour?.juste ?? false,
      numero: jeux.numeroDefi,
      question: q?.texte(langue).question ?? '',
    );
  }

  EtatSerie serie() => serieActuelle(recordGarde: habitude.record);

  /// Textes affichés par les widgets Android (traduits ici : Android n'a pas les 20 langues de l'appli).
  Map<String, String> textes() => {
        'une': tr('À la une'),
        'trois': tr('Les 3 du jour'),
        'jeu': tr('Le jeu du jour'),
        'chiffre': tr('Le Juste Chiffre'),
        'quiz': tr('Ce jour-là'),
        'a_jouer': tr('À jouer'),
        'juste': '${tr('Bonne réponse')} ✓',
        'faux': tr('Joué ✓'),
        'a_jour': '${tr('Tu es à jour')} ✓',
        'suivante': tr('Suivante'),
        'nouveau': tr('Nouvelle sélection : touche pour la découvrir'),
        'vide': tr('Ouvre NovaSTEM une fois pour remplir ce widget.'),
        'aucune': tr('Aucune fiche avec ces réglages'),
        'jours': '{n} ${tr('jours d’affilée')}',
        'jour1': tr('1 jour d’affilée'),
        'points': '{n} ${tr('points')}',
        'defi': tr('Défi n° {n}'),
      };

  /// Tout ce que les widgets Android affichent, en un seul texte JSON.
  Future<Map<String, dynamic>> _donnees() async {
    final maintenant = journal.maintenant();
    final une = fichesUne();
    await _preparerImages(une);
    final trois = fichesTrois();
    final s = serie();
    final j = etatJeux();
    final langue = etat.langue;
    return {
      'version': 1,
      'jour': cleJour(maintenant),
      'heure': DateFormat.Hm(langue).format(maintenant),
      'date': DateFormat.MMMd(langue).format(maintenant),
      'reglages': {for (final t in typesWidgets) t: reglages[t]!.versJson()},
      'textes': textes(),
      'une': [for (final f in une) f.versJson()],
      'trois': [for (final f in trois) f.versJson()],
      'jeu': {
        'chiffre_dispo': j.chiffreDispo,
        'quiz_dispo': j.quizDispo,
        'chiffre_fait': j.chiffreFait,
        'points': j.points,
        'quiz_fait': j.quizFait,
        'quiz_juste': j.quizJuste,
        'numero': j.numero,
        'question': j.question,
      },
      'serie': s.serie,
      'serie_auj': s.aujourdhuiActif,
    };
  }

  /// Copie les images de « À la une » dans un dossier de l'appli lisible par le widget
  /// (les images viennent de la mémoire d'images de l'appli : rien n'est retéléchargé si elles y sont).
  Future<void> _preparerImages(List<FicheWidget> fiches) async {
    if (kIsWeb) return;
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

  /// Un widget a été touché. Adresses : novastem://widget/fiche/<id>, /trois/<rang>, /jeu/<0 ou 1>, /accueil.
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
      case 'trois':
        // Attendre les fiches (2 s au plus) puis ouvrir la première non lue.
        for (var i = 0; i < 20 && troisDuJour() == null; i++) {
          await Future<void>.delayed(const Duration(milliseconds: 100));
        }
        final t = troisDuJour();
        final ctx = nav.context;
        if (t == null || t.fiches.isEmpty || !ctx.mounted) {
          demandeHautDuFil.value++;
          return;
        }
        final rang = int.tryParse(valeur) ?? t.fiches.indexWhere((a) => !etat.estLue(a.id));
        ouvrirTroisDuJour(ctx, t, rang < 0 || rang >= t.fiches.length ? 0 : rang);
      case 'jeu':
        await jeux.assurerCharge();
        final ctx = nav.context;
        if (ctx.mounted) ouvrirJeux(ctx, valeur == '1' ? 1 : 0);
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
