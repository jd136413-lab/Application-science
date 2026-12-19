// Écrans du rendez-vous quotidien (planche 118, 19/12/2026) — la logique est dans rendez_vous.dart.
//  - EcranRendezVous : choix de l'heure (dernière étape du premier lancement, et Réglages) ;
//  - CarteRendezVous : petite carte d'accueil, une seule fois, pour les personnes déjà installées ;
//  - LigneRendezVousReglages : la ligne « Rendez-vous quotidien » de Réglages → Notifications.

import 'package:flutter/material.dart';

import '../etat.dart';
import '../langues.dart';
import '../notifications.dart';
import '../reglages.dart';
import '../stats.dart';
import '../widgets.dart';
import 'nova.dart';
import 'rendez_vous.dart';

/// Heure affichée : « 8 h », « 12 h 30 » en français ; format du téléphone ailleurs (8:00 AM…).
String heureAffichee(BuildContext context, int minutes) {
  if (etat.langue == 'fr') return heureLisible(minutes, 'fr');
  return MaterialLocalizations.of(context).formatTimeOfDay(TimeOfDay(hour: minutes ~/ 60, minute: minutes % 60),
      alwaysUse24HourFormat: MediaQuery.of(context).alwaysUse24HourFormat);
}

/// Enregistre le choix ; pour une heure, demande d'abord l'accord d'Android (13 et plus) si besoin.
/// Renvoie le message de confirmation à afficher.
Future<String> enregistrerRendezVous(BuildContext context, int minutes, {String origine = 'reglages'}) async {
  if (minutes < 0) {
    await rendezVous.choisir(rdvAucun);
    stat('notif_formule', valeur: 'rdv_aucun_$origine');
    return tr('Pas de rappel. Tu pourras en choisir un dans Réglages → Notifications.');
  }
  final ok = notificationsPossibles ? await demanderAutorisation() : true;
  final heure = context.mounted ? heureAffichee(context, minutes) : heureLisible(minutes, 'fr');
  await rendezVous.choisir(minutes, autorise: ok);
  stat('notif_formule', valeur: 'rdv_${minutes ~/ 60}h${(minutes % 60).toString().padLeft(2, '0')}_$origine');
  if (!ok) return tr('Les notifications sont bloquées : autorise-les dans les réglages du téléphone.');
  return trv('C’est noté : rendez-vous chaque jour à {heure}.', {'heure': heure});
}

/// Les choix proposés : (minutes, nom, détail, icône).
const List<(int, String, String, IconData)> _horaires = [
  (rdvMatin, 'Matin', 'Avec le petit-déjeuner', Icons.wb_twilight_rounded),
  (rdvMidi, 'Midi', 'À la pause de midi', Icons.light_mode_rounded),
  (rdvSoir, 'Soir', 'En rentrant le soir', Icons.nights_stay_rounded),
];

class EcranRendezVous extends StatefulWidget {
  /// true : dernière étape du premier lancement ([onFini] est appelé ensuite) ; false : depuis les Réglages.
  final bool premierLancement;
  final VoidCallback? onFini;
  const EcranRendezVous({super.key, this.premierLancement = false, this.onFini});

  @override
  State<EcranRendezVous> createState() => _EcranRendezVousState();
}

class _EcranRendezVousState extends State<EcranRendezVous> {
  late int _choix = (rendezVous.minutes ?? -1) >= 0 ? rendezVous.minutes! : rdvMatin;
  bool _enCours = false;
  bool? _autorise;

  @override
  void initState() {
    super.initState();
    if (!widget.premierLancement) {
      notificationsAutorisees().then((v) {
        if (mounted) setState(() => _autorise = v);
      });
    }
  }

  bool get _horaireFixe => _horaires.any((h) => h.$1 == _choix);

  Future<void> _autreHeure() async {
    final t = await showTimePicker(
      context: context,
      initialTime: TimeOfDay(hour: _choix ~/ 60, minute: _choix % 60),
      helpText: tr('Ton rendez-vous science'),
    );
    if (t != null) setState(() => _choix = t.hour * 60 + t.minute);
  }

  Future<void> _valider(int minutes) async {
    if (_enCours) return;
    setState(() => _enCours = true);
    final message = await enregistrerRendezVous(context, minutes, origine: widget.premierLancement ? 'accueil1' : 'reglages');
    if (!mounted) return;
    afficherMessage(context, message,
        icone: minutes < 0 || rendezVous.refuse ? Icons.notifications_off_outlined : Icons.notifications_active_rounded);
    if (widget.premierLancement) {
      widget.onFini?.call();
    } else {
      Navigator.of(context).pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final premier = widget.premierLancement;
    final exemple = texteDuRendezVous(DateTime.now());

    Widget option(int minutes, String nom, String detail, IconData icone, {VoidCallback? onTap}) {
      final choisi = onTap == null ? _choix == minutes : !_horaireFixe;
      return Padding(
        padding: const EdgeInsets.only(bottom: 10),
        child: Semantics(
          selected: choisi,
          button: true,
          child: Material(
            color: p.carte,
            borderRadius: BorderRadius.circular(18),
            child: InkWell(
              borderRadius: BorderRadius.circular(18),
              onTap: onTap ?? () => setState(() => _choix = minutes),
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 180),
                padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(18),
                  border: Border.all(color: choisi ? logoEncreBleue : p.bordure, width: choisi ? 2 : 1.5),
                ),
                child: Row(children: [
                  Container(
                    width: 38,
                    height: 38,
                    decoration: BoxDecoration(
                      color: choisi ? logoEncreBleue.withValues(alpha: 0.14) : p.pastille,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(icone, size: 20, color: choisi ? logoEncreBleue : p.texteDiscret),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(nom, style: police(policeTexte, taille: 16, graisse: FontWeight.w800, couleur: p.texte)),
                      Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                    ]),
                  ),
                  const SizedBox(width: 8),
                  if (onTap == null || !_horaireFixe)
                    Text(heureAffichee(context, onTap == null ? minutes : _choix),
                        style: police(policeTitres, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
                  const SizedBox(width: 10),
                  Icon(choisi ? Icons.radio_button_checked_rounded : Icons.radio_button_off_rounded,
                      size: 22, color: choisi ? logoEncreBleue : p.bordure),
                ]),
              ),
            ),
          ),
        ),
      );
    }

    final apercu = Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(18)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Container(
          width: 34,
          height: 34,
          alignment: Alignment.center,
          decoration: BoxDecoration(color: p.encre, shape: BoxShape.circle),
          child: Text(logoSymbole,
              style: police(policeLogo, taille: 15, graisse: FontWeight.w700, couleur: p.surEncre, hauteur: 1)),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('$nomApp · ${heureAffichee(context, _choix)}',
                style: police(policeTexte, taille: 12, couleur: p.texteDiscret)),
            const SizedBox(height: 2),
            Text(tr(exemple.$1),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.3)),
            Text(tr(exemple.$2), style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
          ]),
        ),
      ]),
    );

    return Scaffold(
      backgroundColor: p.fond,
      appBar: premier
          ? null
          : AppBar(
              backgroundColor: p.fond,
              foregroundColor: p.texte,
              elevation: 0,
              scrolledUnderElevation: 0,
              title: Text(tr('Rendez-vous quotidien'),
                  style: police(policeTexte, taille: 18, graisse: FontWeight.w800, couleur: p.texte)),
            ),
      body: SafeArea(
        child: Column(children: [
          Expanded(
            child: SingleChildScrollView(
              padding: EdgeInsets.fromLTRB(20, premier ? 24 : 4, 20, 12),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                if (premier) ...[
                  const Center(child: Nova(taille: 72)),
                  const SizedBox(height: 14),
                ],
                Text(tr('Ta dose de science, c’est quand ?'),
                    textAlign: premier ? TextAlign.center : TextAlign.start,
                    style: police(policeTitres, taille: premier ? 26 : 22, graisse: FontWeight.w800, couleur: p.texte, hauteur: 1.15)),
                const SizedBox(height: 6),
                Text(tr('Une notification par jour pour tes 3 découvertes du jour. Jamais si tu es déjà passé ce jour-là.'),
                    textAlign: premier ? TextAlign.center : TextAlign.start,
                    style: police(policeTexte, taille: 14.5, couleur: p.texteDiscret, hauteur: 1.45)),
                if (_autorise == false && rendezVous.actif) ...[
                  const SizedBox(height: 12),
                  _Avertissement(texte: tr('Les notifications sont bloquées : autorise-les dans les réglages du téléphone.')),
                ],
                const SizedBox(height: 18),
                for (final (m, nom, detail, icone) in _horaires) option(m, tr(nom), tr(detail), icone),
                option(_choix, tr('Autre heure'), tr('Choisis l’heure qui te va'), Icons.schedule_rounded,
                    onTap: _autreHeure),
                const SizedBox(height: 8),
                Text(tr('Ce que tu recevras').toUpperCase(),
                    style: police(policeTexte, taille: 12, graisse: FontWeight.w800, couleur: p.texteDiscret)),
                const SizedBox(height: 8),
                apercu,
              ]),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 4),
            child: SizedBox(
              width: double.infinity,
              height: 54,
              child: FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: p.encre,
                  foregroundColor: p.surEncre,
                  shape: const StadiumBorder(),
                  textStyle: police(policeTexte, taille: 16, graisse: FontWeight.w700),
                ),
                onPressed: _enCours ? null : () => _valider(_choix),
                child: Text(trv('Chaque jour à {heure}', {'heure': heureAffichee(context, _choix)})),
              ),
            ),
          ),
          TextButton(
            onPressed: _enCours ? null : () => _valider(rdvAucun),
            child: Text(tr('Pas de rappel'),
                style: police(policeTexte, taille: 14, graisse: FontWeight.w600, couleur: p.texteDiscret)),
          ),
          const SizedBox(height: 6),
        ]),
      ),
    );
  }
}

class _Avertissement extends StatelessWidget {
  final String texte;
  const _Avertissement({required this.texte});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    final sombre = estSombre(context);
    return Container(
      padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
      decoration: BoxDecoration(
        color: sombre ? const Color(0xFF3A2E12) : const Color(0xFFFFF1D6),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(children: [
        Icon(Icons.notifications_off_outlined, size: 18, color: sombre ? const Color(0xFFF7D58A) : const Color(0xFF7A4B00)),
        const SizedBox(width: 8),
        Expanded(
          child: Text(texte,
              style: police(policeTexte, taille: 13, couleur: sombre ? const Color(0xFFF7D58A) : const Color(0xFF7A4B00), hauteur: 1.35)),
        ),
      ]),
    );
  }
}

/// Carte d'accueil (une seule fois) pour les personnes installées avant le rendez-vous :
/// sobre, sur fond de carte, avec les 3 horaires en pastilles.
class CarteRendezVous extends StatefulWidget {
  const CarteRendezVous({super.key});

  @override
  State<CarteRendezVous> createState() => _CarteRendezVousState();
}

class _CarteRendezVousState extends State<CarteRendezVous> {
  bool _enCours = false;

  Future<void> _choisir(int minutes) async {
    if (_enCours) return;
    setState(() => _enCours = true);
    final message = await enregistrerRendezVous(context, minutes, origine: 'carte');
    if (!mounted) return;
    afficherMessage(context, message,
        icone: rendezVous.refuse ? Icons.notifications_off_outlined : Icons.notifications_active_rounded);
  }

  Future<void> _autre() async {
    final t = await showTimePicker(
        context: context, initialTime: const TimeOfDay(hour: 19, minute: 0), helpText: tr('Ton rendez-vous science'));
    if (t != null && mounted) await _choisir(t.hour * 60 + t.minute);
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);

    Widget pastille(String texte, VoidCallback onTap, {IconData? icone}) => Material(
          color: p.fond,
          shape: StadiumBorder(side: BorderSide(color: p.bordure, width: 1.2)),
          child: InkWell(
            customBorder: const StadiumBorder(),
            onTap: _enCours ? null : onTap,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                if (icone != null) ...[Icon(icone, size: 15, color: p.texte), const SizedBox(width: 4)],
                Text(texte, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w700, couleur: p.texte)),
              ]),
            ),
          ),
        );

    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.fromLTRB(14, 12, 4, 14),
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(20)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Padding(padding: EdgeInsets.only(top: 2), child: Nova(taille: 40)),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Ton rendez-vous science'),
                style: police(policeTexte, taille: 15.5, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 2),
            Text(tr('À quelle heure veux-tu tes 3 découvertes du jour ?'),
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret, hauteur: 1.35)),
            const SizedBox(height: 10),
            Wrap(spacing: 6, runSpacing: 6, children: [
              for (final (m, _, _, _) in _horaires) pastille(heureAffichee(context, m), () => _choisir(m)),
              pastille(tr('Autre'), _autre, icone: Icons.schedule_rounded),
            ]),
          ]),
        ),
        IconButton(
          tooltip: tr('Fermer'),
          visualDensity: VisualDensity.compact,
          icon: Icon(Icons.close_rounded, size: 20, color: p.texteDiscret),
          onPressed: () {
            stat('notif_formule', valeur: 'rdv_carte_fermee');
            rendezVous.fermerCarte();
          },
        ),
      ]),
    );
  }
}

/// Ligne « Rendez-vous quotidien » des Réglages (section Notifications), dans le style des autres blocs.
class LigneRendezVousReglages extends StatelessWidget {
  const LigneRendezVousReglages({super.key});

  @override
  Widget build(BuildContext context) {
    if (!rendezVousPossible) return const SizedBox.shrink();
    final p = palette(context);
    return ListenableBuilder(
      listenable: rendezVous,
      builder: (context, _) {
        final m = rendezVous.minutes;
        final detail = (m ?? -1) >= 0
            ? trv('Chaque jour à {heure}', {'heure': heureAffichee(context, m!)})
            : tr('Pas de rappel');
        return Padding(
          padding: const EdgeInsets.only(top: 10),
          child: Material(
            color: p.carte,
            borderRadius: BorderRadius.circular(18),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () =>
                  Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranRendezVous())),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Row(children: [
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(tr('Rendez-vous quotidien'),
                          style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                      const SizedBox(height: 2),
                      Text(detail, style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                    ]),
                  ),
                  Icon(Icons.chevron_right_rounded, color: p.texte),
                ]),
              ),
            ),
          ),
        );
      },
    );
  }
}
