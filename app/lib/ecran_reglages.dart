// Écran Réglages : thème, notifications, langue, domaines, à propos.

import 'accueil_magazine.dart' show ouvrirPersonnalisation;
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import 'echelle_importance.dart';
import 'ecran_notifications.dart';
import 'boite_idees.dart';
import 'etat.dart';
import 'fidelite/ecran_widgets.dart';
import 'langues.dart';
import 'memoire.dart';
import 'notifications.dart';
import 'premier_lancement.dart';
import 'propositions.dart';
import 'pubs.dart';
import 'regions_monde.dart';
import 'reglages.dart';
import 'stats.dart';
import 'traducteur.dart';
import 'widgets.dart';

class EcranReglages extends StatelessWidget {
  const EcranReglages({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);

    Widget titreSection(String t) => Padding(
          padding: const EdgeInsets.fromLTRB(4, 22, 4, 8),
          child: Text(tr(t).enMajuscules,
              style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: p.texteDiscret)),
        );

    Widget bloc({required Widget child, VoidCallback? onTap}) => Material(
          color: p.carte,
          borderRadius: BorderRadius.circular(18),
          clipBehavior: Clip.antiAlias,
          child: InkWell(onTap: onTap, child: Padding(padding: const EdgeInsets.all(16), child: child)),
        );

    return ListenableBuilder(
      listenable: etat,
      builder: (context, _) {
        final nbDomaines = etat.domaines.length;
        return ListView(
          padding: const EdgeInsets.fromLTRB(16, 28, 16, 28),
          children: [
            Padding(
              padding: const EdgeInsetsDirectional.only(start: 4),
              child: Text(tr(texteOngletReglages),
                  style: police(policeTitres, taille: 34, graisse: FontWeight.w800, couleur: p.texte)),
            ),
            titreSection('Thème'),
            Container(
              padding: const EdgeInsets.all(4),
              decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(16)),
              child: Row(children: [
                for (final (mode, texte) in [
                  (ThemeMode.system, 'Automatique'),
                  (ThemeMode.light, 'Clair'),
                  (ThemeMode.dark, 'Sombre'),
                ])
                  Expanded(
                    child: Material(
                      color: etat.theme == mode ? p.carte : Colors.transparent,
                      borderRadius: BorderRadius.circular(12),
                      child: InkWell(
                        borderRadius: BorderRadius.circular(12),
                        onTap: () => etat.changerTheme(mode),
                        child: SizedBox(
                          height: 42,
                          child: Center(
                            child: Text(tr(texte),
                                style: police(policeTexte,
                                    taille: 14,
                                    graisse: FontWeight.w700,
                                    couleur: etat.theme == mode ? p.texte : p.texteDiscret)),
                          ),
                        ),
                      ),
                    ),
                  ),
              ]),
            ),
            titreSection('Notifications'),
            bloc(
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute(builder: (_) => const EcranNotifications()),
              ),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(tr('Notifications'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    const SizedBox(height: 2),
                    Text(resumeNotifications(), style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                  ]),
                ),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            const LigneWidgetsReglages(), // widgets de l'écran d'accueil Android (planche 123, 19/12)
            titreSection('Langue'),
            bloc(
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute(builder: (_) => const EcranLangue()),
              ),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(tr('Langue de l’application'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    const SizedBox(height: 2),
                    Text(
                        etat.langueChoisie == null
                            ? '${tr('Automatique')} · ${languesDisponibles[etat.langue]}'
                            : languesDisponibles[etat.langue]!,
                        style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                  ]),
                ),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            const SizedBox(height: 10),
            bloc(
              onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranPays())),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(tr('Pays'), style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    const SizedBox(height: 2),
                    Text(
                        etat.paysChoisi == null
                            ? '${tr('Automatique')}${paysDuTelephone() != null ? ' · ${drapeau(paysDuTelephone()!)} ${nomPays(paysDuTelephone()!)}' : ''}'
                            : '${drapeau(etat.paysChoisi!)} ${nomPays(etat.paysChoisi!)}',
                        style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                  ]),
                ),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            titreSection('Centres d’intérêt'),
            bloc(
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute(builder: (_) => const EcranDomaines(premierLancement: false)),
              ),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(tr('Mes domaines'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    const SizedBox(height: 6),
                    Row(children: [
                      for (final code in etat.domaines.take(6))
                        Padding(
                          padding: const EdgeInsetsDirectional.only(end: 4),
                          child: Container(
                            width: 14,
                            height: 14,
                            decoration: BoxDecoration(
                                color: familleDe(code).couleur, borderRadius: BorderRadius.circular(4)),
                          ),
                        ),
                      Text(
                          nbDomaines == 0
                              ? tr('Tout')
                              : nbDomaines == 1
                                  ? tr('1 domaine choisi')
                                  : tr('{n} domaines choisis', n: nbDomaines),
                          style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                    ]),
                  ]),
                ),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            const SizedBox(height: 8),
            bloc(
              onTap: () => ouvrirPersonnalisation(context),
              child: Row(children: [
                Expanded(
                    child: Text(tr('Personnaliser l’accueil'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte))),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            if (etat.masquees.isNotEmpty || etat.sourcesMasquees.isNotEmpty) ...[
              const SizedBox(height: 8),
              bloc(
                onTap: () => _ouvrirMasques(context),
                child: Row(children: [
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(tr('Contenu masqué'),
                          style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                      const SizedBox(height: 4),
                      Text(
                          '${tr('Avancées masquées : {n}', n: etat.masquees.length)} · '
                          '${tr('Sources masquées : {n}', n: etat.sourcesMasquees.length)}',
                          style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                    ]),
                  ),
                  Icon(Icons.chevron_right_rounded, color: p.texte),
                ]),
              ),
            ],
            if (!kIsWeb && pubsConfigurees) ...[
              titreSection('Annonces'),
              const _BlocAnnonces(),
            ],
            titreSection('Comprendre NovaSTEM'),
            bloc(
              onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranCommentOnNote())),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(tr('Comment on note les avancées'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    const SizedBox(height: 4),
                    Text(tr('Ce que veulent dire les 1 à 5 étoiles'), style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                  ]),
                ),
                Icon(Icons.chevron_right_rounded, color: p.texte),
              ]),
            ),
            titreSection('Stockage'),
            const _BlocStockage(),
            titreSection('À propos'),
            bloc(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(tr('Nos sources'),
                    style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                const SizedBox(height: 8),
                Text(tr(texteNosSources),
                    style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.5)),
              ]),
            ),
            const SizedBox(height: 8),
            bloc(
              onTap: () => launchUrl(
                Uri.parse(etat.langue == 'fr' ? lienConfidentialiteFr : lienConfidentialiteEn),
                mode: LaunchMode.externalApplication,
              ),
              child: Row(children: [
                Expanded(
                  child: Text(tr('Politique de confidentialité'),
                      style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                ),
                Icon(Icons.open_in_new_rounded, color: p.texte, size: 20),
              ]),
            ),
            const SizedBox(height: 8),
            // « Noter NovaSTEM » (11/12, étude : aucune note affichée sur Google Play ; la fenêtre
            // d'avis automatique ne s'ouvre qu'une fois, à la 10e ouverture ou au 5e favori).
            if (!kIsWeb) ...[
              bloc(
                onTap: () {
                  stat('avis', valeur: 'reglages');
                  launchUrl(Uri.parse(lienGooglePlay), mode: LaunchMode.externalApplication);
                },
                child: Row(children: [
                  Expanded(
                    child: Text(tr('Noter NovaSTEM'),
                        style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                  ),
                  Icon(Icons.star_outline_rounded, color: p.texte, size: 20),
                ]),
              ),
              const SizedBox(height: 8),
            ],
            bloc(
              onTap: () => launchUrl(Uri.parse(lienContact), mode: LaunchMode.externalApplication),
              child: Row(children: [
                Expanded(
                  child: Text(tr('Nous contacter'),
                      style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                ),
                Icon(Icons.mail_outline_rounded, color: p.texte, size: 20),
              ]),
            ),
            if (etat.admin) ...[
              const SizedBox(height: 18),
              const _BlocAdmin(),
            ],
            const SizedBox(height: 18),
            const Center(child: _LigneVersion()),
          ],
        );
      },
    );
  }
}

/// Choix de la langue : automatique (celle du téléphone) ou une langue précise.
class EcranLangue extends StatelessWidget {
  const EcranLangue({super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: etat,
      builder: (context, _) {
        Widget ligne(String? code, String nom, {String? detail}) {
          final choisie = etat.langueChoisie == code;
          return ListTile(
            contentPadding: const EdgeInsets.symmetric(horizontal: 20),
            title: Text(nom, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
            subtitle: detail == null
                ? null
                : Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            trailing: choisie ? Icon(Icons.check_rounded, color: p.texte) : null,
            onTap: () => etat.changerLangue(code),
          );
        }

        return Scaffold(
          backgroundColor: p.fond,
          appBar: AppBar(
            backgroundColor: p.fond,
            foregroundColor: p.texte,
            elevation: 0,
            scrolledUnderElevation: 0,
            title: Text(tr('Langue de l’application'),
                style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          body: ListView(children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 12),
              child: Text(
                  traductionArticlesPossible
                      ? tr('Les articles arrivent déjà traduits. S’il en manque un, ton téléphone le traduit lui-même ; la première fois, il télécharge pour cela la langue (environ 30 Mo).')
                      : tr('Les articles arrivent déjà traduits. S’il en manque un, il s’affiche en anglais.'),
                  style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.45)),
            ),
            ligne(null, tr('Automatique (langue du téléphone)'), detail: languesDisponibles[langueDuTelephone()]),
            Divider(color: p.bordure, height: 1),
            for (final e in languesDisponibles.entries) ligne(e.key, e.value),
          ]),
        );
      },
    );
  }
}


/// Réglages → Pays (demande de Maxime, 02/11) : sert à dire si un événement du ciel
/// (éclipse, étoiles filantes…) est visible chez vous. Automatique = pays du téléphone.
class EcranPays extends StatefulWidget {
  const EcranPays({super.key});

  @override
  State<EcranPays> createState() => _EcranPaysState();
}

class _EcranPaysState extends State<EcranPays> {
  String _recherche = '';

  static String _simple(String t) => t
      .toLowerCase()
      .replaceAll(RegExp('[àâä]'), 'a')
      .replaceAll(RegExp('[éèêë]'), 'e')
      .replaceAll(RegExp('[îï]'), 'i')
      .replaceAll(RegExp('[ôö]'), 'o')
      .replaceAll(RegExp('[ùûü]'), 'u')
      .replaceAll('ç', 'c');

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return ListenableBuilder(
      listenable: etat,
      builder: (context, _) {
        final liste = tousLesPays.toList()..sort((a, b) => _simple(nomPays(a)).compareTo(_simple(nomPays(b))));
        final filtre = _recherche.isEmpty
            ? liste
            : liste.where((c) => _simple(nomPays(c)).contains(_simple(_recherche)) || c.toLowerCase() == _recherche.toLowerCase()).toList();
        final tel = paysDuTelephone();
        Widget ligne(String? code, String nom, {String? detail}) {
          final choisi = etat.paysChoisi == code;
          return ListTile(
            contentPadding: const EdgeInsets.symmetric(horizontal: 20),
            title: Text(nom, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
            subtitle: detail == null ? null : Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            trailing: choisi ? Icon(Icons.check_rounded, color: p.texte) : null,
            onTap: () {
              etat.changerPays(code);
              Navigator.of(context).pop();
            },
          );
        }

        return Scaffold(
          backgroundColor: p.fond,
          appBar: AppBar(
            backgroundColor: p.fond,
            foregroundColor: p.texte,
            elevation: 0,
            scrolledUnderElevation: 0,
            title: Text(tr('Pays'), style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
          ),
          body: ListView(children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 10),
              child: Text(tr('Sert à te dire si une éclipse ou une pluie d’étoiles filantes est visible chez toi. Les heures suivent toujours l’horloge du téléphone.'),
                  style: police(policeTexte, taille: 14, couleur: p.texteDiscret, hauteur: 1.45)),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: TextField(
                onChanged: (t) => setState(() => _recherche = t.trim()),
                style: police(policeTexte, taille: 15, couleur: p.texte),
                decoration: InputDecoration(
                  hintText: tr('Rechercher un pays'),
                  prefixIcon: Icon(Icons.search_rounded, color: p.texteDiscret),
                  filled: true,
                  fillColor: p.carte,
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide.none),
                ),
              ),
            ),
            if (_recherche.isEmpty) ...[
              ligne(null, tr('Automatique (pays du téléphone)'), detail: tel == null ? null : '${drapeau(tel)} ${nomPays(tel)}'),
              Divider(color: p.bordure, height: 1),
            ],
            for (final c in filtre) ligne(c, '${drapeau(c)}  ${nomPays(c)}'),
          ]),
        );
      },
    );
  }
}

/// Feuille « Contenu masqué » : réafficher les avancées masquées et les sources.
void _ouvrirMasques(BuildContext context) {
  final p = palette(context);
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: p.carte,
    shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
    builder: (feuille) => ListenableBuilder(
      listenable: etat,
      builder: (feuille, _) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 10, 20, 20),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Center(
              child: Container(
                  width: 40,
                  height: 4,
                  decoration: BoxDecoration(color: p.bordure, borderRadius: BorderRadius.circular(2))),
            ),
            const SizedBox(height: 14),
            Text(tr('Contenu masqué'),
                style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 12),
            if (etat.masquees.isNotEmpty)
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  style: OutlinedButton.styleFrom(
                      foregroundColor: p.texte, side: BorderSide(color: p.bordure, width: 1.5), shape: const StadiumBorder()),
                  onPressed: etat.reafficherAvancees,
                  icon: const Icon(Icons.visibility_rounded),
                  label: Text('${tr('Réafficher les avancées masquées')} (${etat.masquees.length})'),
                ),
              ),
            if (etat.sourcesMasquees.isNotEmpty) ...[
              const SizedBox(height: 16),
              Flexible(
                child: ListView(shrinkWrap: true, children: [
                  for (final s in etat.sourcesMasquees.toList()..sort())
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: Icon(Icons.block_rounded, color: p.texteDiscret),
                      title: Text(s, style: police(policeTexte, taille: 15, couleur: p.texte)),
                      trailing: TextButton(
                        onPressed: () => etat.masquerSource(s, visible: true),
                        child: Text(tr('Afficher'),
                            style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texte)),
                      ),
                    ),
                ]),
              ),
            ],
          ]),
        ),
      ),
    ),
  );
}


/// Réglages → Annonces : « Retirer les annonces » (achat unique), « Restaurer mes achats »,
/// choix de confidentialité (RGPD), ou un merci pour les membres fondateurs.
class _BlocAnnonces extends StatefulWidget {
  const _BlocAnnonces();

  @override
  State<_BlocAnnonces> createState() => _BlocAnnoncesState();
}

class _BlocAnnoncesState extends State<_BlocAnnonces> {
  final Future<bool> _confidentialite = choixConfidentialiteDisponible();

  Future<void> _acheter() async {
    final ok = await acheterSansPub();
    if (!ok && mounted) {
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(tr('Achat indisponible pour le moment. Réessaie plus tard.'))));
    }
  }

  Future<void> _restaurer() async {
    await restaurerAchats();
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(tr('Recherche de tes achats…'))));
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget ligne(String titre, String detail, {IconData? icone, VoidCallback? onTap}) => Material(
          color: p.carte,
          borderRadius: BorderRadius.circular(18),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(children: [
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(titre, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                    if (detail.isNotEmpty) ...[
                      const SizedBox(height: 4),
                      Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.4)),
                    ],
                  ]),
                ),
                if (icone != null) Icon(icone, color: p.texte, size: 20),
              ]),
            ),
          ),
        );

    return ListenableBuilder(
      listenable: Listenable.merge([etat, prixSansPub]),
      builder: (context, _) {
        final enfants = <Widget>[];
        if (etat.sansPubAchete) {
          enfants.add(ligne(tr('Annonces retirées'), tr('Merci pour ton soutien !'), icone: Icons.favorite_rounded));
          // Téléphone de Maxime (« hors statistiques ») seulement : revenir aux pubs de test
          // après un achat d'essai. Pour racheter, rembourser d'abord la commande dans la Play Console.
          if (etat.statsExclues) {
            enfants.add(Align(
              alignment: AlignmentDirectional.centerStart,
              child: TextButton(
                onPressed: etat.annulerAchatTest,
                child: Text('Annuler l’achat (test)',
                    style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: const Color(0xFF3D7BFF))),
              ),
            ));
          }
        } else if (etat.fondateur && !etat.statsExclues) {
          enfants.add(ligne(tr('Membre fondateur'),
              tr('Tu utilisais NovaSTEM avant l’arrivée des annonces : tu n’en verras jamais. Merci !'),
              icone: Icons.workspace_premium_rounded));
        } else {
          final prix = prixSansPub.value;
          enfants.add(ligne(
            prix == null ? tr('Retirer les annonces') : '${tr('Retirer les annonces')} · $prix',
            tr('Un seul paiement, pour toujours. Il aide à faire vivre NovaSTEM.'),
            icone: Icons.block_rounded,
            onTap: achatsDisponibles ? _acheter : null,
          ));
          enfants.add(Align(
            alignment: AlignmentDirectional.centerStart,
            child: TextButton(
              onPressed: _restaurer,
              child: Text(tr('Restaurer mes achats'),
                  style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: const Color(0xFF3D7BFF))),
            ),
          ));
        }
        enfants.add(FutureBuilder<bool>(
          future: _confidentialite,
          builder: (context, snap) => snap.data != true
              ? const SizedBox.shrink()
              : Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: ligne(tr('Choix de confidentialité des annonces'), '',
                      icone: Icons.privacy_tip_outlined, onTap: ouvrirChoixConfidentialite),
                ),
        ));
        return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: enfants);
      },
    );
  }
}

/// Place prise sur le téléphone par le fil hors ligne et les images, avec « Vider ».
class _BlocStockage extends StatefulWidget {
  const _BlocStockage();

  @override
  State<_BlocStockage> createState() => _BlocStockageState();
}

class _BlocStockageState extends State<_BlocStockage> {
  late Future<(int, int)> _tailles = _mesurer();

  Future<(int, int)> _mesurer() async => (await tailleFils(), await tailleImages());

  String _mo(int octets) {
    final mo = octets / (1024 * 1024);
    return mo < 0.1 ? '0,1' : (mo < 10 ? mo.toStringAsFixed(1).replaceAll('.', ',') : mo.round().toString());
  }

  Future<void> _vider() async {
    await viderMemoire();
    stat('memoire_videe');
    if (!mounted) return;
    setState(() => _tailles = _mesurer());
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(tr('Mémoire vidée'))));
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Material(
      color: p.carte,
      borderRadius: BorderRadius.circular(18),
      child: Padding(
        padding: const EdgeInsetsDirectional.fromSTEB(16, 12, 8, 12),
        child: Row(children: [
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr('Données gardées sur ce téléphone'),
                  style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
              const SizedBox(height: 4),
              FutureBuilder<(int, int)>(
                future: _tailles,
                builder: (context, snap) {
                  final t = snap.data;
                  final texte = t == null
                      ? '…'
                      : '${tr('Fil hors ligne')} ${_mo(t.$1)} Mo · ${tr('images')} ${_mo(t.$2)} Mo '
                          '(${tr('{n} Mo max.', n: limiteImages ~/ (1024 * 1024))})';
                  return Text(texte, style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.4));
                },
              ),
            ]),
          ),
          TextButton(
            onPressed: _vider,
            child: Text(tr('Vider'), style: police(policeTexte, taille: 14, graisse: FontWeight.w700, couleur: p.texte)),
          ),
        ]),
      ),
    );
  }
}

/// Ligne de version. Caché : 7 appuis rapides excluent ce téléphone des
/// statistiques (pour que les essais de Maxime ne faussent pas les chiffres) ;
/// 7 appuis de plus le réintègrent.
class _LigneVersion extends StatefulWidget {
  const _LigneVersion();
  @override
  State<_LigneVersion> createState() => _LigneVersionState();
}

class _LigneVersionState extends State<_LigneVersion> {
  int _appuis = 0;
  DateTime _dernier = DateTime(2000);

  void _appui() {
    final maintenant = DateTime.now();
    _appuis = maintenant.difference(_dernier) < const Duration(milliseconds: 800) ? _appuis + 1 : 1;
    _dernier = maintenant;
    if (_appuis < 7) return;
    _appuis = 0;
    etat.basculerStatsExclues();
    setState(() {});
    afficherMessage(
        context,
        etat.statsExclues
            ? 'Ce téléphone n’est plus compté dans les statistiques'
            : 'Ce téléphone est de nouveau compté dans les statistiques',
        icone: Icons.bar_chart_rounded);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: _appui,
      // Appui long : mode administrateur (code secret vérifié par Supabase, 17/11/2026).
      onLongPress: () => etat.admin ? _quitterAdmin(context) : demanderCodeAdmin(context),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 24),
        child: Text(
            tr(texteVersion).replaceFirst('1.0', versionApp) + (etat.statsExclues ? ' · hors statistiques' : ''),
            textAlign: TextAlign.center,
            style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
      ),
    );
  }
}


// ------------------------------------------------------------------ mode administrateur

/// Demande le code administrateur et l'envoie à Supabase pour vérification.
Future<void> demanderCodeAdmin(BuildContext context) async {
  final p = palette(context);
  final c = TextEditingController();
  final code = await showDialog<String>(
    context: context,
    builder: (ctx) => AlertDialog(
      backgroundColor: p.carte,
      title: Text('Code', style: police(policeTitres, taille: 20, graisse: FontWeight.w700, couleur: p.texte)),
      content: TextField(
        controller: c,
        obscureText: true,
        autofocus: true,
        style: police(policeTexte, taille: 16, couleur: p.texte),
        onSubmitted: (v) => Navigator.pop(ctx, v),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: Text(tr(texteAnnuler))),
        FilledButton(onPressed: () => Navigator.pop(ctx, c.text), child: const Text('OK')),
      ],
    ),
  );
  c.dispose();
  if (code == null || code.trim().isEmpty) return;
  String? sujet;
  try {
    sujet = await verifierCodeAdmin(code.trim());
  } catch (_) {
    sujet = null;
  }
  if (!context.mounted) return;
  if (sujet == null) {
    afficherMessage(context, 'Code refusé', icone: Icons.lock_outline_rounded);
    return;
  }
  etat.activerAdmin(code.trim(), sujet);
  afficherMessage(context, 'Mode administrateur activé', icone: Icons.admin_panel_settings_outlined);
}

Future<void> _quitterAdmin(BuildContext context) async {
  final p = palette(context);
  final oui = await showDialog<bool>(
    context: context,
    builder: (ctx) => AlertDialog(
      backgroundColor: p.carte,
      title: Text('Quitter le mode administrateur ?',
          style: police(policeTitres, taille: 19, graisse: FontWeight.w700, couleur: p.texte)),
      content: Text(ongletSoumettre ? 'L’onglet Soumettre et la boîte à idées disparaîtront de ce téléphone.'
          : 'La suppression de fiches ne sera plus possible depuis ce téléphone.',
          style: police(policeTexte, taille: 14.5, couleur: p.texteDiscret)),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr(texteAnnuler))),
        FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Quitter')),
      ],
    ),
  );
  if (oui != true) return;
  final sujet = etat.adminSujet;
  if (sujet != null) await abonnerSujetAdmin(sujet, false);
  etat.quitterAdmin();
}

/// Réglages → Administration (mode administrateur seulement).
class _BlocAdmin extends StatelessWidget {
  const _BlocAdmin();

  Future<void> _notif(BuildContext context, bool v) async {
    final sujet = etat.adminSujet;
    if (sujet == null) return;
    if (v && !await demanderAutorisation()) {
      if (context.mounted) {
        afficherMessage(context, 'Notifications refusées dans les réglages du téléphone', icone: Icons.notifications_off_outlined);
      }
      return;
    }
    await abonnerSujetAdmin(sujet, v);
    etat.changerAdminNotif(v);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(
        padding: const EdgeInsetsDirectional.only(start: 4, bottom: 8),
        child: Text('ADMINISTRATION',
            style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: const Color(0xFF8B5CF6))),
      ),
      if (ongletSoumettre) Material(
        color: p.carte,
        borderRadius: BorderRadius.circular(18),
        clipBehavior: Clip.antiAlias,
        child: Column(children: [
          ListTile(
            leading: Icon(Icons.inbox_rounded, color: p.texte),
            title: Text('Boîte à idées',
                style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
            subtitle: Text('Améliorations et propositions des lecteurs',
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            trailing: Icon(Icons.chevron_right_rounded, color: p.texteDiscret),
            onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranBoiteIdees())),
          ),
          if (notificationsPossibles)
            SwitchListTile(
              value: etat.adminNotif,
              onChanged: (v) => _notif(context, v),
              title: Text('Me prévenir des nouvelles propositions',
                  style: police(policeTexte, taille: 15, graisse: FontWeight.w600, couleur: p.texte)),
              subtitle: Text('Vérifié toutes les heures',
                  style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
            ),
        ]),
      ),
      Padding(
        padding: const EdgeInsetsDirectional.only(start: 4, top: 6),
        child: Text('Appui long sur le numéro de version pour quitter ce mode.',
            style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
      ),
    ]);
  }
}
