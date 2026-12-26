// Carte d'une avancée dans le fil : carte texte, ou carte photo si une
// image libre de droits existe.

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import 'etat.dart';

import 'langues.dart';
import 'modele.dart';
import 'reglages.dart';
import 'stats.dart';
import 'texte_article.dart';
import 'widgets.dart';

class CarteAvancee extends StatelessWidget {
  final Avancee avancee;
  final VoidCallback onTap;
  /// Vrai : la carte s'affiche sans photo (sert de gabarit invisible pour donner
  /// aux annonces des listes exactement la taille d'une avancée sans image).
  final bool sansImage;
  /// Gabarit des annonces : titre limité à 2 lignes, pour une case de taille régulière.
  final int? maxLignesTitre;
  /// Mots cherchés, surlignés dans le titre (écran de recherche).
  final List<String> surligne;
  const CarteAvancee(
      {super.key,
      required this.avancee,
      required this.onTap,
      this.sansImage = false,
      this.maxLignesTitre,
      this.surligne = const []});

  void _menu(BuildContext context) => ouvrirMenuCarte(context, avancee);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final f = familleDe(avancee.famille);
    final encre = estSombre(context) ? f.encreSombre : f.encreClaire;

    final lue = etat.estLue(avancee.id);
    final nouvelle = etat.estNouvelle(avancee);
    final rupture = avancee.importance == 5;
    final majeur = avancee.importance == 4;
    final sombre = estSombre(context);
    final texte = lue ? p.texteDiscret : p.texte;
    final decoration = (rupture || majeur)
        ? decorationEnValeur(context, avancee.importance, arrondiCarte)!
        : BoxDecoration(
            color: lue ? (sombre ? const Color(0xFF15151B) : const Color(0xFFECEBF1)) : p.carte,
            borderRadius: BorderRadius.circular(arrondiCarte),
          );

    return DecoratedBox(
      decoration: decoration,
      child: Material(
      color: Colors.transparent,
      borderRadius: BorderRadius.circular(arrondiCarte),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () {
          stat('lecture', a: avancee);
          etat.marquerLue(avancee.id);
          onTap();
        },
        onLongPress: () => _menu(context),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (avancee.image != null && !sansImage) ...[
                _Photo(url: avancee.image!, credit: avancee.creditImage, video: avancee.video),
                const SizedBox(height: 14),
              ],
              Row(children: [
                TuileFamille(famille: f),
                const SizedBox(width: 10),
                Expanded(
                  child: surUneLigne(Text(tr(f.nom),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 13, graisse: FontWeight.w700, couleur: lue ? p.texteDiscret : encre))),
                ),
                if (nouvelle)
                  Container(
                    margin: const EdgeInsetsDirectional.only(end: 8),
                    padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                    decoration: BoxDecoration(color: logoEncreRose, borderRadius: BorderRadius.circular(8)),
                    child: Text(tr('NOUVEAU'),
                        style: police(policeTexte, taille: 10.5, graisse: FontWeight.w800, couleur: Colors.white)
                            .copyWith(letterSpacing: espaceLettres(0.5))),
                  )
                else if (lue)
                  Padding(
                    padding: const EdgeInsetsDirectional.only(end: 8),
                    child: Text('✓ ${tr('Lu')}',
                        style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: p.texteDiscret)),
                  ),
                Text(dateCourte(avancee.publieLe), style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
              ]),
              const SizedBox(height: 12),
              TexteArticle(avancee.titre,
                  surligne: surligne,
                  maxLines: maxLignesTitre,
                  style: police(policeTitres,
                      taille: tailleTitreCarte, graisse: FontWeight.w600, couleur: texte, hauteur: 1.22)),
              const SizedBox(height: 12),
              Row(children: [
                Etoiles(note: avancee.importance),
                const SizedBox(width: 8),
                Expanded(
                  child: surUneLigne(Text('· ${avancee.source}',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: police(policeTexte, taille: 13, couleur: p.texteDiscret))),
                ),
              ]),
            ],
          ),
        ),
      ),
    ),
    );
  }
}

class _Photo extends StatelessWidget {
  final String url;
  final String? credit;
  final String? video;
  const _Photo({required this.url, this.credit, this.video});

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(14),
      child: SizedBox(
        height: 176,
        width: double.infinity,
        child: Stack(fit: StackFit.expand, children: [
          ImageGardee(url: url),
          if (estImageVideo(url)) BoutonLecture(video: video),
          if (credit != null && credit!.isNotEmpty)
            PositionedDirectional(
              end: 8,
              bottom: 8,
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(color: Colors.black54, borderRadius: BorderRadius.circular(8)),
                child: Text(credit!, style: police(policeTexte, taille: 11, graisse: FontWeight.w600, couleur: Colors.white)),
              ),
            ),
        ]),
      ),
    );
  }
}


/// Carte du fil qu'on peut balayer : vers la droite = favori (la carte reste),
/// vers la gauche = masquer (avec « Annuler »).
/// Maquette 93 A (15/11) : le fond est une pastille aux 4 coins arrondis, séparée
/// de la carte par un petit espace, qui s'allonge avec le geste.
class CarteBalayable extends StatefulWidget {
  final Avancee avancee;
  final VoidCallback onTap;
  const CarteBalayable({super.key, required this.avancee, required this.onTap});

  @override
  State<CarteBalayable> createState() => _CarteBalayableState();
}

class _CarteBalayableState extends State<CarteBalayable> {
  double _progres = 0; // 0 = carte en place, 1 = carte sortie

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final avancee = widget.avancee;
    Widget fond(AlignmentDirectional cote, Color couleur, IconData icone, String texte, Color encre) => LayoutBuilder(
          builder: (_, cs) {
            const espace = 8.0;
            final largeur = (cs.maxWidth * _progres - espace).clamp(0.0, cs.maxWidth);
            return Align(
              alignment: cote,
              child: Container(
                width: largeur,
                height: cs.maxHeight,
                clipBehavior: Clip.antiAlias,
                decoration: BoxDecoration(color: couleur, borderRadius: BorderRadius.circular(arrondiCarte)),
                child: largeur < 44
                    ? null
                    : Center(
                        child: Column(mainAxisSize: MainAxisSize.min, children: [
                          Icon(icone, color: encre, size: 26),
                          if (largeur > 110) ...[
                            const SizedBox(height: 4),
                            Padding(
                              padding: const EdgeInsets.symmetric(horizontal: 8),
                              child: Text(texte,
                                  textAlign: TextAlign.center,
                                  maxLines: 2,
                                  overflow: TextOverflow.fade,
                                  style: police(policeTexte, taille: 12.5, graisse: FontWeight.w700, couleur: encre)),
                            ),
                          ],
                        ]),
                      ),
              ),
            );
          },
        );
    final favori = etat.estFavori(avancee.id);
    return Dismissible(
      key: ValueKey('carte-${avancee.id}'),
      onUpdate: (d) {
        if ((d.progress - _progres).abs() > 0.004 || d.progress == 0) setState(() => _progres = d.progress);
      },
      background: fond(AlignmentDirectional.centerStart, couleurEtoiles,
          favori ? Icons.bookmark_remove_rounded : Icons.bookmark_add_rounded,
          tr(favori ? 'Retirer des favoris' : 'Ajouter aux favoris'), const Color(0xFF2B2000)),
      secondaryBackground:
          fond(AlignmentDirectional.centerEnd, p.pastille, Icons.visibility_off_rounded, tr('Masquer'), p.texte),
      dismissThresholds: const {DismissDirection.startToEnd: 0.3, DismissDirection.endToStart: 0.4},
      confirmDismiss: (sens) async {
        if (sens == DismissDirection.startToEnd) {
          etat.basculerFavori(avancee);
          afficherMessage(context, tr(etat.estFavori(avancee.id) ? 'Ajouté aux favoris' : 'Retiré des favoris'),
              icone: Icons.bookmark_rounded);
          return false; // la carte reste à sa place
        }
        return true;
      },
      onDismissed: (_) {
        HapticFeedback.lightImpact();
        etat.masquer(avancee.id);
        stat('masquee', a: avancee);
        afficherMessage(context, tr('Avancée masquée'),
            icone: Icons.visibility_off_rounded, annuler: () => etat.demasquer(avancee.id));
      },
      child: CarteAvancee(avancee: avancee, onTap: widget.onTap),
    );
  }
}

/// Menu de l'appui long : favori, partager, lire l'article, masquer la source.
void ouvrirMenuCarte(BuildContext context, Avancee a) {
  HapticFeedback.mediumImpact();
  final p = palette(context);
  showModalBottomSheet<void>(
    context: context,
    backgroundColor: p.carte,
    shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
    builder: (feuille) {
      Widget ligne(IconData icone, String texte, VoidCallback action) => ListTile(
            leading: Icon(icone, color: p.texte),
            title: Text(texte, style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
            onTap: () {
              Navigator.of(feuille).pop();
              action();
            },
          );
      final favori = etat.estFavori(a.id);
      return SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(8, 10, 8, 12),
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            Container(
                width: 40,
                height: 4,
                decoration: BoxDecoration(color: p.bordure, borderRadius: BorderRadius.circular(2))),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 14, 16, 8),
              child: TexteArticle(a.titre,
                  style: police(policeTitres, taille: 17, graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.25)),
            ),
            ligne(favori ? Icons.bookmark_remove_rounded : Icons.bookmark_add_outlined,
                tr(favori ? 'Retirer des favoris' : 'Ajouter aux favoris'), () {
              etat.basculerFavori(a);
              afficherMessage(context, tr(etat.estFavori(a.id) ? 'Ajouté aux favoris' : 'Retiré des favoris'),
                  icone: Icons.bookmark_rounded);
            }),
            ligne(Icons.share_outlined, tr('Partager'), () async {
              final r = await SharePlus.instance.share(ShareParams(
                  text: '${texteDansLaLangue(a.titre)}\n${lienPartage(a.id)}\n\n${tr('Découvert sur NovaSTEM')}'));
              // Compté seulement si une application a vraiment été choisie
              // (fenêtre de partage fermée sans envoyer = pas de partage).
              if (r.status == ShareResultStatus.success) stat('partage', a: a);
            }),
            ligne(Icons.north_east_rounded, tr(texteLireArticle), () {
              final uri = Uri.tryParse(a.lien);
              if (uri != null) {
                etat.marquerLue(a.id);
                stat('lecture', a: a, valeur: 'menu'); // ouvert sans passer par la fiche
                statArticle(a);
                ouvrirArticle(uri);
              }
            }),
            if (a.source.isNotEmpty)
              ligne(Icons.block_rounded, tr('Masquer cette source'), () {
                etat.masquerSource(a.source);
                stat('source_masquee', a: a, valeur: a.source);
                afficherMessage(context, tr('Les avancées de {s} sont masquées').replaceAll('{s}', a.source),
                    icone: Icons.visibility_off_rounded,
                    annuler: () => etat.masquerSource(a.source, visible: true));
              }),
          ]),
        ),
      );
    },
  );
}


/// Ouvre l'article dans l'app (onglet Chrome intégré / Safari intégré) ;
/// si ce n'est pas possible, dans le navigateur du téléphone.
Future<bool> ouvrirArticle(Uri uri) async {
  try {
    if (await launchUrl(uri, mode: LaunchMode.inAppBrowserView)) return true;
  } catch (_) {}
  try {
    return await launchUrl(uri, mode: LaunchMode.externalApplication);
  } catch (_) {
    return false; // aucun navigateur : rien plutôt qu'un plantage
  }
}

/// Carte grise qui « respire » pendant le chargement (maquette 22).
class SqueletteCarte extends StatefulWidget {
  final int decalage;
  const SqueletteCarte({super.key, this.decalage = 0});

  @override
  State<SqueletteCarte> createState() => _SqueletteCarteState();
}

class _SqueletteCarteState extends State<SqueletteCarte> with SingleTickerProviderStateMixin {
  late final AnimationController _anim =
      AnimationController(vsync: this, duration: const Duration(milliseconds: 1400))..repeat(reverse: true);

  @override
  void initState() {
    super.initState();
    _anim.value = (widget.decalage * 0.25) % 1;
  }

  @override
  void dispose() {
    _anim.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    Widget barre(double largeur, double hauteur) => FractionallySizedBox(
          alignment: AlignmentDirectional.centerStart,
          widthFactor: largeur,
          child: Container(
              height: hauteur,
              decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(6))),
        );
    return FadeTransition(
      opacity: Tween<double>(begin: 1, end: 0.45).animate(CurvedAnimation(parent: _anim, curve: Curves.easeInOut)),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(arrondiCarte)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Container(
                width: 34,
                height: 34,
                decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(11))),
            const SizedBox(width: 10),
            Expanded(child: barre(0.5, 12)),
          ]),
          const SizedBox(height: 14),
          barre(0.95, 17),
          const SizedBox(height: 8),
          barre(0.7, 17),
          const SizedBox(height: 14),
          barre(0.55, 12),
        ]),
      ),
    );
  }
}


/// Cartes mises en valeur : fond teinté léger + bordure + lueur (maquette 22, version 2).
/// « Rupture » (5 étoiles) en doré ; « Majeur » (4 étoiles) en cuivre (maquette 41, choix 6).
/// Utilisée par la carte du fil et par l'accueil magazine (sauf « À la une »). Null sous 4 étoiles.
BoxDecoration? decorationEnValeur(BuildContext context, int importance, double rayon) {
  if (importance < 4) return null;
  final p = palette(context);
  final sombre = estSombre(context);
  final rupture = importance >= 5;
  final fond = rupture
      ? (sombre ? const Color(0xFF3A3012) : const Color(0xFFFFF6D6))
      : (sombre ? const Color(0xFF33231A) : const Color(0xFFFDEBDD));
  final bord = rupture
      ? (sombre ? const Color(0xFF6B5A1A) : const Color(0xFFF2D27A))
      : (sombre ? const Color(0xFF7A4C2C) : const Color(0xFFE9B68F));
  final lueur = rupture ? couleurEtoiles : const Color(0xFFC86E32);
  return BoxDecoration(
    borderRadius: BorderRadius.circular(rayon),
    gradient: LinearGradient(
      begin: Alignment.topLeft,
      end: Alignment.bottomRight,
      stops: const [0, 0.7],
      colors: [fond, p.carte],
    ),
    border: Border.all(color: bord, width: 1.5),
    boxShadow: [BoxShadow(color: lueur.withValues(alpha: 0.30), blurRadius: 22, offset: const Offset(0, 6))],
  );
}

/// Couleur du rang dans « Le top de la semaine » : cuivre (4★), doré (5★), sinon null.
Color? couleurRangEnValeur(int importance) =>
    importance >= 5 ? couleurEtoiles : importance == 4 ? const Color(0xFFC86E32) : null;
