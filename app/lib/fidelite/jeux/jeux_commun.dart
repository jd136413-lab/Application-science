// Le jeu du jour : petits éléments d'écran partagés par les deux jeux (couleurs, cartes, chiffres clés).

import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../etat.dart';
import '../../langues.dart';
import '../../nombres.dart';
import '../../reglages.dart';
import '../../widgets.dart';

/// Langue des questions et des nombres : français si l'appli est en français, sinon anglais.
String get langueJeux => etat.langue == 'fr' ? 'fr' : 'en';

const Color bleuJeu = Color(0xFF3D7BFF); // Juste Chiffre (même bleu que les liens « Voir tout → »)
const Color vertJuste = Color(0xFF12A37F);
const Color rougeDoux = Color(0xFFE5566F);

/// Couleur de « Ce jour-là » (ocre, comme la maquette 132), lisible en clair et en sombre.
Color ocreJeu(BuildContext context) => estSombre(context) ? const Color(0xFFFFA36B) : const Color(0xFFC2571A);

/// Espaces insécables dans les nombres des textes (« 400 000 » ne se coupe plus en fin de ligne)
/// et avant les ponctuations doubles du français (« décrites ? »).
String insecables(String s) => s
    .replaceAllMapped(RegExp(r'(\d) (?=\d{3}\b)'), (m) => '${m[1]}\u00A0')
    .replaceAllMapped(RegExp(r' ([?!:;»%])'), (m) => '\u00A0${m[1]}')
    .replaceAll('« ', '«\u00A0');

/// Couleur d'un score sur 100 : vert, jaune, orange, rose (jamais un rouge agressif).
Color couleurPoints(int pts) => pts >= 80
    ? vertJuste
    : pts >= 50
        ? const Color(0xFFE0A800)
        : pts >= 25
            ? const Color(0xFFFF8A3D)
            : rougeDoux;

/// Carte blanche (ou gris foncé en sombre) arrondie, comme les cartes de l'appli.
class CarteJeu extends StatelessWidget {
  final Widget child;
  final EdgeInsets padding;
  final Color? couleur;
  const CarteJeu({super.key, required this.child, this.padding = const EdgeInsets.all(18), this.couleur});

  @override
  Widget build(BuildContext context) => Container(
        width: double.infinity,
        padding: padding,
        decoration: BoxDecoration(color: couleur ?? palette(context).carte, borderRadius: BorderRadius.circular(20)),
        child: child,
      );
}

/// Petit titre en capitales (« DÉFI N° 1 · SAMEDI 19 DÉCEMBRE »).
class SurTitre extends StatelessWidget {
  final String texte;
  final Color? couleur;
  const SurTitre(this.texte, {super.key, this.couleur});

  @override
  Widget build(BuildContext context) => Text(texte.enMajuscules,
      style: police(policeTexte, taille: 11.5, graisse: FontWeight.w800, couleur: couleur ?? palette(context).texteDiscret)
          .copyWith(letterSpacing: espaceLettres(1.1)));
}

/// Famille de la question (petite tuile de couleur + nom).
class LigneFamille extends StatelessWidget {
  final String famille;
  final Widget? droite;
  const LigneFamille(this.famille, {super.key, this.droite});

  @override
  Widget build(BuildContext context) {
    final f = familleDe(famille);
    return Row(children: [
      TuileFamille(famille: f, taille: 22),
      const SizedBox(width: 8),
      Expanded(
        child: Text(tr(f.nom),
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: police(policeTexte,
                taille: 13, graisse: FontWeight.w700, couleur: estSombre(context) ? f.encreSombre : f.encreClaire)),
      ),
      if (droite != null) droite!,
    ]);
  }
}

/// Bouton principal arrondi (même style que « Terminé » de l'appli).
class BoutonJeu extends StatelessWidget {
  final String texte;
  final IconData? icone;
  final VoidCallback? onPressed;
  final Color? couleur;
  final bool contour;
  const BoutonJeu({super.key, required this.texte, this.icone, this.onPressed, this.couleur, this.contour = false});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final fond = couleur ?? p.encre;
    final style = police(policeTexte, taille: 15.5, graisse: FontWeight.w700);
    final enfant = Row(mainAxisSize: MainAxisSize.min, children: [
      if (icone != null) ...[Icon(icone, size: 19), const SizedBox(width: 8)],
      Flexible(child: Text(texte, maxLines: 1, overflow: TextOverflow.ellipsis)),
    ]);
    return SizedBox(
      height: 50,
      width: double.infinity,
      child: contour
          ? OutlinedButton(
              style: OutlinedButton.styleFrom(
                foregroundColor: p.texte,
                side: BorderSide(color: p.bordure, width: 1.4),
                backgroundColor: p.carte,
                shape: const StadiumBorder(),
                textStyle: style,
              ),
              onPressed: onPressed,
              child: enfant,
            )
          : FilledButton(
              style: FilledButton.styleFrom(
                backgroundColor: fond,
                foregroundColor: couleur == null ? p.surEncre : Colors.white,
                disabledBackgroundColor: p.pastille,
                disabledForegroundColor: p.texteDiscret,
                shape: const StadiumBorder(),
                textStyle: style,
              ),
              onPressed: onPressed,
              child: enfant,
            ),
    );
  }
}

/// Explication après la réponse, avec le lien vers la source.
class CarteExplication extends StatelessWidget {
  final String texte;
  final String? source;
  const CarteExplication({super.key, required this.texte, this.source});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final lien = source == null ? null : Uri.tryParse(source!);
    return CarteJeu(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Icon(Icons.lightbulb_outline_rounded, size: 18, color: p.texteDiscret),
          const SizedBox(width: 6),
          SurTitre(tr('Le savais-tu ?')),
        ]),
        const SizedBox(height: 8),
        Text(insecables(texte), style: police(policeTexte, taille: 15, couleur: p.texte, hauteur: 1.45)),
        if (lien != null && lien.hasScheme) ...[
          const SizedBox(height: 6),
          Align(
            alignment: AlignmentDirectional.centerStart,
            child: InkWell(
              borderRadius: BorderRadius.circular(8),
              onTap: () => launchUrl(lien, mode: LaunchMode.externalApplication),
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: 6),
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  // adresse longue avec une grande écriture : raccourcie plutôt que de dépasser
                  Flexible(
                    child: Text('${tr('Source')} · ${lien.host.replaceFirst('www.', '')}',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: bleuJeu)),
                  ),
                  const SizedBox(width: 4),
                  const Icon(Icons.open_in_new_rounded, size: 15, color: bleuJeu),
                ]),
              ),
            ),
          ),
        ],
      ]),
    );
  }
}

/// Une rangée de chiffres clés (Moyenne, Meilleur, Jours joués, Série).
class RangeeStats extends StatelessWidget {
  final String titre;
  final List<(String, String)> chiffres; // (valeur, libellé)
  const RangeeStats({super.key, required this.titre, required this.chiffres});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return CarteJeu(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SurTitre(titre),
        const SizedBox(height: 12),
        Row(children: [
          for (final (v, l) in chiffres)
            Expanded(
              child: Column(children: [
                FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(v, style: police(policeTitres, taille: 24, graisse: FontWeight.w800, couleur: p.texte)),
                ),
                const SizedBox(height: 2),
                Text(l,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    style: police(policeTexte, taille: 12, couleur: p.texteDiscret, hauteur: 1.2)),
              ]),
            ),
        ]),
      ]),
    );
  }
}

/// Message gentil quand il n'y a pas de question (fichier absent, jour pas encore rempli).
class PasDeQuestion extends StatelessWidget {
  final String texte;
  const PasDeQuestion(this.texte, {super.key});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return CarteJeu(
      padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 30),
      child: Column(children: [
        Icon(Icons.hourglass_empty_rounded, size: 34, color: p.texteDiscret),
        const SizedBox(height: 10),
        Text(texte,
            textAlign: TextAlign.center, style: police(policeTexte, taille: 15, couleur: p.texteDiscret, hauteur: 1.45)),
      ]),
    );
  }
}

/// « Nouveau défi dans 9 h 41 » : temps restant avant minuit.
String avantDemain(DateTime maintenant) {
  final minuit = DateTime(maintenant.year, maintenant.month, maintenant.day + 1);
  final m = minuit.difference(maintenant).inMinutes.clamp(1, 24 * 60);
  final h = m ~/ 60, mn = m % 60;
  return dureeEcrite(h, mn, etat.langue);
}
