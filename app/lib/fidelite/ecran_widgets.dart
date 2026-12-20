// Écran « Widgets de l'écran d'accueil » (Réglages, planche 123, 19/12/2026).
//
// Pour chacun des 3 widgets : un aperçu fidèle, en direct (mêmes couleurs, mêmes tailles, mêmes données que
// le vrai widget dessiné par Android), puis les réglages groupés :
//  - Contenu (ce qui est montré), Apparence (thème, opacité) : toujours visibles ;
//  - « Plus de réglages » (replié) : domaines, coins, taille du texte, éléments affichés, ce qu'ouvre un toucher.
// Bouton « Ajouter à l'écran d'accueil » (le téléphone propose de poser le widget) ou, si le téléphone ne le
// permet pas, les 3 étapes à suivre. « Remettre par défaut » pour revenir aux réglages de départ.
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../etat.dart';
import '../langues.dart';
import '../reglages.dart';
import '../widgets.dart';
import 'serie.dart';
import 'widgets_accueil.dart';

/// Ligne des Réglages qui ouvre l'écran (cachée là où il n'y a pas de widgets Android, comme sur le web).
class LigneWidgetsReglages extends StatelessWidget {
  const LigneWidgetsReglages({super.key});

  @override
  Widget build(BuildContext context) {
    if (!widgetsPossibles) return const SizedBox.shrink();
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.only(top: 10),
      child: Material(
        color: p.carte,
        borderRadius: BorderRadius.circular(18),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const EcranWidgets())),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(children: [
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(tr('Widgets de l’écran d’accueil'),
                      style: police(policeTexte, taille: 16, graisse: FontWeight.w600, couleur: p.texte)),
                  const SizedBox(height: 2),
                  Text(tr('À la une, Le jeu du jour'),
                      style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
                ]),
              ),
              Icon(Icons.chevron_right_rounded, color: p.texte),
            ]),
          ),
        ),
      ),
    );
  }
}

const Map<String, IconData> _icones = {
  'une': Icons.auto_awesome_rounded,
  'jeu': Icons.sports_esports_rounded, // la même manette que dans l'en-tête de l'accueil (20/12)
};
const Map<String, String> _noms = {'une': 'À la une', 'jeu': 'Le jeu du jour'};

class EcranWidgets extends StatefulWidget {
  final String depart;
  const EcranWidgets({super.key, this.depart = 'une'});

  @override
  State<EcranWidgets> createState() => _EcranWidgetsState();
}

class _EcranWidgetsState extends State<EcranWidgets> {
  late String _type = widget.depart;
  String _taille = 'moyen'; // aperçu seulement : sur le téléphone, la taille du widget décide
  bool _plus = false;

  @override
  void initState() {
    super.initState();
    widgetsAccueil.charger();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Scaffold(
      backgroundColor: p.fond,
      appBar: AppBar(
        backgroundColor: p.fond,
        surfaceTintColor: Colors.transparent,
        title: Text(tr('Widgets de l’écran d’accueil'),
            style: police(policeTitres, taille: 19, graisse: FontWeight.w800, couleur: p.texte)),
      ),
      body: ListenableBuilder(
        listenable: Listenable.merge([widgetsAccueil, etat]),
        builder: (context, _) {
          final r = widgetsAccueil.reglages[_type]!;
          return ListView(
            padding: const EdgeInsets.fromLTRB(16, 4, 16, 32),
            children: [
              _choixWidget(p),
              const SizedBox(height: 14),
              _Fond(
                child: Column(children: [
                  ApercuWidget(type: _type, taille: _taille, reglages: r),
                  const SizedBox(height: 14),
                  _choixTaille(),
                ]),
              ),
              const SizedBox(height: 12),
              SizedBox(
                height: 50,
                child: FilledButton.icon(
                  style: FilledButton.styleFrom(
                    backgroundColor: p.encre,
                    foregroundColor: p.surEncre,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                  ),
                  onPressed: _ajouter,
                  icon: const Icon(Icons.add_to_home_screen_rounded, size: 20),
                  label: Text(tr('Ajouter à l’écran d’accueil'),
                      style: police(policeTexte, taille: 15, graisse: FontWeight.w700, couleur: p.surEncre)),
                ),
              ),
              _titre(p, 'Contenu'),
              _Bloc(children: _contenu(p, r)),
              _titre(p, 'Apparence'),
              _Bloc(children: [
                _Reglage(
                  titre: 'Thème',
                  child: _Segments<String>(
                    valeur: r.theme,
                    choix: const {'auto': 'Auto', 'clair': 'Clair', 'sombre': 'Sombre', 'couleur': 'Couleur'},
                    onChanged: (v) => _modifier((r) => r.theme = v),
                  ),
                  aide: r.theme == 'couleur'
                      ? (_type == 'jeu' ? 'Fond violet NovaSTEM' : 'Fond de la couleur du domaine de la fiche')
                      : (r.theme == 'auto' ? 'Suit le mode clair ou sombre du téléphone' : null),
                ),
                _Reglage(
                  titre: 'Opacité du fond',
                  valeur: '${r.opacite} %',
                  child: Slider(
                    value: r.opacite.toDouble(),
                    min: 0,
                    max: 100,
                    divisions: 10,
                    label: '${r.opacite} %',
                    onChanged: (v) => _modifier((r) => r.opacite = v.round()),
                  ),
                  aide: r.opacite < 40 ? 'Fond presque transparent : le texte dépend du fond d’écran' : null,
                ),
              ]),
              const SizedBox(height: 12),
              _Bloc(children: [
                InkWell(
                  borderRadius: BorderRadius.circular(12),
                  onTap: () => setState(() => _plus = !_plus),
                  child: Padding(
                    padding: const EdgeInsets.symmetric(vertical: 4),
                    child: Row(children: [
                      Icon(Icons.tune_rounded, size: 20, color: p.texte),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(tr('Plus de réglages'),
                            style: police(policeTexte, taille: 15, graisse: FontWeight.w700, couleur: p.texte)),
                      ),
                      AnimatedRotation(
                        turns: _plus ? 0.5 : 0,
                        duration: const Duration(milliseconds: 200),
                        child: Icon(Icons.expand_more_rounded, color: p.texteDiscret),
                      ),
                    ]),
                  ),
                ),
                AnimatedSize(
                  duration: const Duration(milliseconds: 220),
                  curve: Curves.easeOut,
                  alignment: Alignment.topCenter,
                  child: _plus
                      ? Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: _avance(p, r))
                      : const SizedBox(width: double.infinity),
                ),
              ]),
              const SizedBox(height: 8),
              Center(
                child: TextButton.icon(
                  onPressed: () => widgetsAccueil.remettreParDefaut(_type),
                  icon: Icon(Icons.restart_alt_rounded, size: 18, color: p.texteDiscret),
                  label: Text(tr('Remettre par défaut'),
                      style: police(policeTexte, taille: 14, graisse: FontWeight.w600, couleur: p.texteDiscret)),
                ),
              ),
              const SizedBox(height: 4),
              Text(_noteMaj(), textAlign: TextAlign.center, style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
            ],
          );
        },
      ),
    );
  }

  void _modifier(void Function(ReglagesWidget r) f) => widgetsAccueil.modifier(_type, f);

  String _noteMaj() {
    final t = tr('Mis à jour à chaque ouverture de NovaSTEM, puis toutes les 3 heures environ, sans réseau ni batterie en plus.');
    final d = widgetsAccueil.derniereMaj;
    return d == null ? t : '$t\n${trv('Dernière mise à jour : {heure}', {'heure': DateFormat.Hm(etat.langue).format(d)})}';
  }

  Widget _titre(Palette p, String t) => Padding(
        padding: const EdgeInsets.fromLTRB(4, 22, 4, 8),
        child: Text(tr(t).toUpperCase(), style: police(policeTexte, taille: 12, graisse: FontWeight.w700, couleur: p.texteDiscret)),
      );

  Widget _choixWidget(Palette p) => Container(
        padding: const EdgeInsets.all(4),
        decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(18)),
        child: Row(children: [
          for (final t in typesWidgets)
            Expanded(
              child: Material(
                color: _type == t ? p.carte : Colors.transparent,
                borderRadius: BorderRadius.circular(14),
                child: InkWell(
                  borderRadius: BorderRadius.circular(14),
                  onTap: () => setState(() => _type = t),
                  child: Padding(
                    padding: const EdgeInsets.symmetric(vertical: 9, horizontal: 4),
                    child: Column(children: [
                      Icon(_icones[t], size: 20, color: _type == t ? p.texte : p.texteDiscret),
                      const SizedBox(height: 3),
                      Text(tr(_noms[t]!),
                          textAlign: TextAlign.center,
                          maxLines: 2,
                          style: police(policeTexte,
                              taille: 12.5, graisse: FontWeight.w700, couleur: _type == t ? p.texte : p.texteDiscret)),
                    ]),
                  ),
                ),
              ),
            ),
        ]),
      );

  /// Choix de la taille de l'aperçu (sur le téléphone, c'est la taille du widget posé qui décide).
  Widget _choixTaille() => Wrap(spacing: 6, runSpacing: 6, alignment: WrapAlignment.center, children: [
        for (final (t, nom, cases) in [('petit', 'Petit', '2×2'), ('moyen', 'Moyen', '4×2'), ('grand', 'Grand', '4×4')])
          Semantics(
            button: true,
            selected: _taille == t,
            child: Material(
              color: _taille == t ? Colors.white : Colors.white.withValues(alpha: 0.14),
              shape: const StadiumBorder(),
              child: InkWell(
                customBorder: const StadiumBorder(),
                onTap: () => setState(() => _taille = t),
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 8),
                  child: Text('${tr(nom)} · $cases',
                      style: TextStyle(
                          fontSize: 12.5,
                          fontWeight: FontWeight.w700,
                          color: _taille == t ? const Color(0xFF17161F) : Colors.white)),
                ),
              ),
            ),
          ),
      ]);

  List<Widget> _contenu(Palette p, ReglagesWidget r) {
    switch (_type) {
      case 'une':
        return [
          _Reglage(
            titre: 'Fil',
            child: _Segments<String>(
              valeur: r.fil,
              choix: const {'les_deux': 'Les deux', 'science': 'Sciences', 'tech': 'Technologies'},
              onChanged: (v) => _modifier((r) {
                r.fil = v;
                r.domaines.removeWhere((d) => !_famillesDuFil(v).contains(d));
              }),
            ),
          ),
          _Reglage(
            titre: 'Importance minimale',
            valeur: r.importanceMin <= 1 ? tr('Toutes') : trv('{n} étoiles et plus', {'n': '${r.importanceMin}'}),
            child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
              for (var i = 1; i <= 5; i++)
                IconButton(
                  tooltip: trv('{n} étoiles et plus', {'n': '$i'}),
                  onPressed: () => _modifier((r) => r.importanceMin = i),
                  icon: Icon(Icons.star_rounded, size: 30, color: i <= r.importanceMin ? couleurEtoiles : p.bordure),
                ),
            ]),
            aide: 'Avec plus d’étoiles, le widget montre moins de fiches, mais les plus marquantes',
          ),
        ];
      default:
        return [
          _Reglage(
            titre: 'Jeux montrés',
            child: _Segments<String>(
              valeur: r.jeux,
              choix: const {'les_deux': 'Les deux', 'chiffre': 'Le Juste Chiffre', 'quiz': 'Ce jour-là'},
              onChanged: (v) => _modifier((r) => r.jeux = v),
            ),
          ),
        ];
    }
  }

  List<String> _famillesDuFil(String fil) =>
      fil == 'science' ? famillesSciences : (fil == 'tech' ? famillesTech : [...famillesSciences, ...famillesTech]);

  List<Widget> _avance(Palette p, ReglagesWidget r) {
    final ouvrir = switch (_type) {
      'une' => const {'fiche': 'La fiche', 'accueil': 'L’accueil'},
      _ => const {'fiche': 'Le jeu', 'accueil': 'L’accueil'},
    };
    return [
      const SizedBox(height: 12),
      if (_type == 'une')
        _Reglage(
          titre: 'Domaines',
          valeur: r.domaines.isEmpty ? tr('Mes domaines') : '${r.domaines.length}',
          child: Wrap(spacing: 6, runSpacing: 6, children: [
            for (final code in _famillesDuFil(r.fil))
              FilterChip(
                selected: r.domaines.contains(code),
                showCheckmark: false,
                avatar: Icon(familleDe(code).symbole, size: 16,
                    color: r.domaines.contains(code) ? familleDe(code).icone : familleDe(code).couleur),
                label: Text(tr(familleDe(code).nom)),
                labelStyle: police(policeTexte,
                    taille: 13,
                    graisse: FontWeight.w600,
                    couleur: r.domaines.contains(code) ? familleDe(code).icone : p.texte),
                selectedColor: familleDe(code).couleur,
                backgroundColor: p.pastille,
                side: BorderSide.none,
                shape: const StadiumBorder(),
                onSelected: (oui) => _modifier((r) => oui ? r.domaines.add(code) : r.domaines.remove(code)),
              ),
          ]),
          aide: 'Aucun choisi : les domaines de ton accueil',
        ),
      _Reglage(
        titre: 'Coins',
        aide: r.coins == 16 ? 'Sur Android 12 et plus : le même arrondi que tes autres widgets' : null,
        child: Row(children: [
          for (final (c, nom) in [(0, 'Carrés'), (8, 'Légers'), (16, 'Arrondis'), (24, 'Très ronds')])
            Expanded(
              child: InkWell(
                borderRadius: BorderRadius.circular(12),
                onTap: () => _modifier((r) => r.coins = c),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 6),
                  child: Column(children: [
                    AnimatedContainer(
                      duration: const Duration(milliseconds: 180),
                      width: 40,
                      height: 30,
                      decoration: BoxDecoration(
                        color: r.coins == c ? p.encre : p.pastille,
                        borderRadius: BorderRadius.circular(c / 2.2),
                      ),
                    ),
                    const SizedBox(height: 5),
                    Text(tr(nom),
                        textAlign: TextAlign.center,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: police(policeTexte,
                            taille: 12,
                            graisse: r.coins == c ? FontWeight.w700 : FontWeight.w500,
                            couleur: r.coins == c ? p.texte : p.texteDiscret)),
                  ]),
                ),
              ),
            ),
        ]),
      ),
      _Reglage(
        titre: 'Taille du texte',
        child: _Segments<int>(
          valeur: r.texte,
          choix: const {90: 'Petite', 100: 'Normale', 115: 'Grande'},
          onChanged: (v) => _modifier((r) => r.texte = v),
        ),
      ),
      _Reglage(
        titre: 'Afficher',
        child: Column(children: [
          if (_type == 'une') ...[
            _Interrupteur('Image', r.image, (v) => _modifier((r) => r.image = v)),
            _Interrupteur('Étoiles', r.etoiles, (v) => _modifier((r) => r.etoiles = v)),
            _Interrupteur('Source', r.source, (v) => _modifier((r) => r.source = v)),
          ] else
          ...[
            _Interrupteur('Série (flamme et nombre de jours)', r.serie, (v) => _modifier((r) => r.serie = v)),
            _Interrupteur('Tableau périodique (prochain élément)', r.tableau, (v) => _modifier((r) => r.tableau = v)),
          ],
        ]),
      ),
      _Reglage(
        titre: 'Toucher le widget ouvre',
        child: _Segments<String>(valeur: r.ouvrir, choix: ouvrir, onChanged: (v) => _modifier((r) => r.ouvrir = v)),
      ),
    ];
  }

  Future<void> _ajouter() async {
    final ok = await widgetsAccueil.epingler(_type);
    if (ok || !mounted) return;
    final p = palette(context);
    final nom = tr(_noms[_type]!);
    await showModalBottomSheet<void>(
      context: context,
      backgroundColor: p.carte,
      showDragHandle: true,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      builder: (context) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(22, 0, 22, 18),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Ajouter à l’écran d’accueil'),
                style: police(policeTitres, taille: 20, graisse: FontWeight.w800, couleur: p.texte)),
            const SizedBox(height: 14),
            for (final (i, etape) in [
              tr('Appui long sur un espace vide de l’écran d’accueil.'),
              tr('Touche « Widgets », puis cherche NovaSTEM.'),
              trv('Fais glisser « {nom} » où tu veux. Pour l’agrandir : appui long, puis tire les bords.', {'nom': nom}),
            ].indexed)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Container(
                    width: 28,
                    height: 28,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(color: p.encre, shape: BoxShape.circle),
                    child: Text('${i + 1}',
                        style: police(policeTexte, taille: 14, graisse: FontWeight.w800, couleur: p.surEncre)),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Padding(
                      padding: const EdgeInsets.only(top: 4),
                      child: Text(etape, style: police(policeTexte, taille: 15, couleur: p.texte)),
                    ),
                  ),
                ]),
              ),
            Text(tr('Tes réglages s’appliquent tout seuls au widget posé.'),
                style: police(policeTexte, taille: 13, couleur: p.texteDiscret)),
          ]),
        ),
      ),
    );
  }
}

// --------------------------------------------------------------- éléments de l'écran

/// Faux fond d'écran de téléphone (dégradé et taches de lumière douces, comme les fonds d'Android 12),
/// pour juger l'aperçu comme sur le bureau : assez coloré pour voir un widget clair comme un sombre.
class _Fond extends StatelessWidget {
  final Widget child;
  const _Fond({required this.child});

  static Widget _tache(Alignment ou, double taille, Color c) => Align(
        alignment: ou,
        child: FractionallySizedBox(
          widthFactor: taille,
          heightFactor: taille,
          child: DecoratedBox(
            decoration: BoxDecoration(gradient: RadialGradient(colors: [c, c.withValues(alpha: 0)])),
          ),
        ),
      );

  @override
  Widget build(BuildContext context) => ClipRRect(
        borderRadius: BorderRadius.circular(26),
        child: Stack(children: [
          const Positioned.fill(
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [Color(0xFF1F4E6E), Color(0xFF2B2F6B), Color(0xFF5A2D63)],
                ),
              ),
            ),
          ),
          Positioned.fill(child: _tache(const Alignment(-1.1, -1.0), 1.1, const Color(0x9943C6C0))),
          Positioned.fill(child: _tache(const Alignment(1.2, 0.2), 1.0, const Color(0x80FF8A65))),
          Positioned.fill(child: _tache(const Alignment(-0.6, 1.2), 0.9, const Color(0x66E86AB0))),
          Padding(padding: const EdgeInsets.fromLTRB(14, 22, 14, 14), child: child),
        ]),
      );
}

class _Bloc extends StatelessWidget {
  final List<Widget> children;
  const _Bloc({required this.children});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
        decoration: BoxDecoration(color: palette(context).carte, borderRadius: BorderRadius.circular(18)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: children),
      );
}

/// Un réglage : titre (et valeur actuelle à droite), le contrôle, puis une aide discrète si utile.
class _Reglage extends StatelessWidget {
  final String titre;
  final String? valeur, aide;
  final Widget child;
  const _Reglage({required this.titre, required this.child, this.valeur, this.aide});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          Expanded(child: Text(tr(titre), style: police(policeTexte, taille: 15, graisse: FontWeight.w600, couleur: p.texte))),
          if (valeur != null) Text(valeur!, style: police(policeTexte, taille: 13.5, graisse: FontWeight.w600, couleur: p.texteDiscret)),
        ]),
        const SizedBox(height: 8),
        child,
        if (aide != null)
          Padding(
            padding: const EdgeInsets.only(top: 6),
            child: Text(tr(aide!), style: police(policeTexte, taille: 12.5, couleur: p.texteDiscret)),
          ),
      ]),
    );
  }
}

/// Choix exclusif en segments, même style que le choix du thème des Réglages.
class _Segments<T> extends StatelessWidget {
  final T valeur;
  final Map<T, String> choix;
  final ValueChanged<T> onChanged;
  const _Segments({super.key, required this.valeur, required this.choix, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Container(
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(color: p.pastille, borderRadius: BorderRadius.circular(14)),
      child: Row(children: [
        for (final e in choix.entries)
          Expanded(
            child: Material(
              color: e.key == valeur ? p.carte : Colors.transparent,
              borderRadius: BorderRadius.circular(11),
              child: InkWell(
                borderRadius: BorderRadius.circular(11),
                onTap: () => onChanged(e.key),
                child: Container(
                  constraints: const BoxConstraints(minHeight: 38),
                  alignment: Alignment.center,
                  padding: const EdgeInsets.symmetric(horizontal: 3, vertical: 6),
                  child: Text(tr(e.value),
                      textAlign: TextAlign.center,
                      maxLines: 2,
                      style: police(policeTexte,
                          taille: 13,
                          graisse: FontWeight.w700,
                          couleur: e.key == valeur ? p.texte : p.texteDiscret)),
                ),
              ),
            ),
          ),
      ]),
    );
  }
}

class _Interrupteur extends StatelessWidget {
  final String texte;
  final bool valeur;
  final ValueChanged<bool> onChanged;
  const _Interrupteur(this.texte, this.valeur, this.onChanged);

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return InkWell(
      onTap: () => onChanged(!valeur),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 2),
        child: Row(children: [
          Expanded(child: Text(tr(texte), style: police(policeTexte, taille: 14.5, couleur: p.texte))),
          Switch(value: valeur, onChanged: onChanged),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------------ aperçu
//
// Même dessin que le code Android (WidgetsNovaSTEM.kt et mises en page nw_*), refait le 20/12 : mêmes marges,
// mêmes tailles de texte, mêmes couleurs (StyleWidget, widgets_accueil.dart), même fond (_Decor = fonction decor).

/// Aperçu d'un widget, à la taille d'un vrai widget (en dp) puis réduit si l'écran est étroit.
class ApercuWidget extends StatelessWidget {
  final String type, taille;
  final ReglagesWidget reglages;
  const ApercuWidget({super.key, required this.type, required this.taille, required this.reglages});

  static const Map<String, Size> tailles = {
    'petit': Size(165, 165),
    'moyen': Size(340, 170),
    'grand': Size(340, 340),
  };

  @override
  Widget build(BuildContext context) {
    final s = tailles[taille]!;
    return ListenableBuilder(
      listenable: Listenable.merge([etat]),
      builder: (context, _) => LayoutBuilder(
        builder: (context, contraintes) {
          final echelle = (contraintes.maxWidth / s.width).clamp(0.0, 1.0);
          return Center(
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 250),
              curve: Curves.easeOut,
              width: s.width * echelle,
              height: s.height * echelle,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(reglages.coins * echelle),
                boxShadow: reglages.opacite < 30
                    ? null
                    : [BoxShadow(color: Colors.black.withValues(alpha: 0.22), blurRadius: 18, offset: const Offset(0, 6))],
              ),
              child: FittedBox(
                child: SizedBox(
                  width: s.width,
                  height: s.height,
                  child: MediaQuery(
                    data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(reglages.texte / 100)),
                    child: _ApercuContenu(type: type, taille: taille, r: reglages),
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _ApercuContenu extends StatelessWidget {
  final String type, taille;
  final ReglagesWidget r;
  const _ApercuContenu({required this.type, required this.taille, required this.r});

  @override
  Widget build(BuildContext context) {
    final mode = modeWidget(r, Theme.of(context).brightness);
    if (type == 'jeu') return _Jeu(taille: taille, r: r, st: StyleWidget.de(mode, violetWidget));
    final fiches = widgetsAccueil.fichesUne(r);
    if (fiches.isEmpty) {
      final st = StyleWidget.de(mode, violetWidget);
      return Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
            color: st.surface.withValues(alpha: r.opacite / 100), borderRadius: BorderRadius.circular(r.coins.toDouble())),
        child: Center(
          child: Text(tr('Aucune fiche avec ces réglages'), textAlign: TextAlign.center, style: _st(13, st.discret)),
        ),
      );
    }
    return _Une(taille: taille, r: r, st: StyleWidget.de(mode, fiches.first.couleur), fiches: fiches);
  }
}

TextStyle _st(double taille, Color couleur, {bool gras = false, double hauteur = 1.18}) => TextStyle(
      fontSize: taille,
      color: couleur,
      fontWeight: gras ? FontWeight.w700 : FontWeight.w400,
      height: hauteur,
      fontFamily: 'Roboto',
    );

/// Fond « décoré » (fonction decor côté Android) : la photo et ses voiles, ou le dégradé du style et la grande
/// icône en filigrane dans le coin en haut à droite.
class _Decor extends StatelessWidget {
  final StyleWidget st;
  final IconData symbole;
  final String? photo;
  final double rayon, opacite;
  final bool basArrondi;
  const _Decor({required this.st, required this.symbole, this.photo, required this.rayon, this.opacite = 1, this.basArrondi = true});

  @override
  Widget build(BuildContext context) {
    final bas = basArrondi ? Radius.circular(rayon) : Radius.zero;
    return ClipRRect(
      borderRadius: BorderRadius.only(
          topLeft: Radius.circular(rayon), topRight: Radius.circular(rayon), bottomLeft: bas, bottomRight: bas),
      child: LayoutBuilder(builder: (context, c) {
        final l = c.maxWidth, h = c.maxHeight;
        if (photo != null) {
          return Stack(fit: StackFit.expand, children: [
            ImageGardee(url: photo!),
            Positioned(
              left: 0,
              right: 0,
              top: 0,
              height: h * 0.34,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [st.voile.withValues(alpha: 0.42), st.voile.withValues(alpha: 0)],
                  ),
                ),
              ),
            ),
            Positioned(
              left: 0,
              right: 0,
              bottom: 0,
              height: h * 0.72,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    stops: const [0, 0.5, 1],
                    colors: [st.voile.withValues(alpha: 0), st.voile.withValues(alpha: 0.5), st.voile.withValues(alpha: 0.88)],
                  ),
                ),
              ),
            ),
          ]);
        }
        final cote = [l * 0.92, h * 0.92, 190.0].reduce((a, b) => a < b ? a : b);
        return Stack(clipBehavior: Clip.hardEdge, children: [
          Positioned.fill(
            child: Opacity(
              opacity: opacite,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: RadialGradient(center: const Alignment(0.7, -0.7), radius: 1.3, colors: st.degrade, stops: const [0, 0.45, 1]),
                ),
              ),
            ),
          ),
          Positioned(
            left: l - cote * 0.7,
            top: -cote * 0.18,
            width: cote,
            height: cote,
            child: Icon(symbole,
                size: cote, color: st.filigrane.withValues(alpha: st.filigrane.a * (opacite < 0.4 ? 0.4 : opacite))),
          ),
        ]);
      }),
    );
  }
}

/// En-tête : logo, nom, puis la série (pastille) ou une info à droite (comme nw_entete.xml).
class _Entete extends StatelessWidget {
  final String titre;
  final Color couleur;
  final String? info;
  final int serie;
  final StyleWidget? st;
  const _Entete({required this.titre, required this.couleur, this.info, this.serie = 0, this.st});

  @override
  Widget build(BuildContext context) => SizedBox(
        height: 20,
        child: Row(children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(5),
            child: Image.asset('assets/icone/icone.png', width: 18, height: 18),
          ),
          const SizedBox(width: 7),
          Expanded(
            child: Text(titre.toUpperCase(),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: _st(10.5, couleur, gras: true).copyWith(letterSpacing: 0.84)),
          ),
          if (serie > 0 && st != null)
            Container(
              height: 20,
              margin: const EdgeInsetsDirectional.only(start: 6),
              padding: const EdgeInsetsDirectional.only(start: 5, end: 8),
              decoration: BoxDecoration(
                color: st!.serie.withValues(alpha: st!.mode == 'couleur' ? 0.24 : 0.16),
                borderRadius: BorderRadius.circular(10),
              ),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(Icons.local_fire_department_rounded, size: 14, color: st!.serie),
                const SizedBox(width: 2),
                Text('$serie', style: _st(12, st!.serie, gras: true, hauteur: 1)),
              ]),
            )
          else if (info != null && info!.isNotEmpty)
            Padding(
              padding: const EdgeInsetsDirectional.only(start: 6),
              child: Text(info!, style: _st(10.5, couleur)),
            ),
        ]),
      );
}

/// Pastille (nw_pilule) : [fond] null = texte seul.
Widget _pastille(String texte, double taille, Color? fond, Color couleur, {double ph = 8, double pv = 3}) => Container(
      padding: EdgeInsets.symmetric(horizontal: ph, vertical: pv),
      decoration: fond == null ? null : BoxDecoration(color: fond, borderRadius: BorderRadius.circular(100)),
      child: Text(texte, maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(taille, couleur, gras: true, hauteur: 1.1)),
    );

Widget _etoiles(int note, Color vide, double taille) => Text.rich(
      TextSpan(children: [
        for (var i = 1; i <= 5; i++) TextSpan(text: '★', style: TextStyle(color: i <= note ? couleurEtoiles : vide)),
      ]),
      style: TextStyle(fontSize: taille, height: 1.15),
    );

String _heure() => DateFormat.Hm(etat.langue).format(DateTime.now());

/// Arrondi des tuiles intérieures (nw_tuile_6, _10, _14), d'après les coins du widget.
double _rayonTuile(int coins) => coins <= 8 ? 6 : (coins < 20 ? 10 : 14);

class _Une extends StatelessWidget {
  final String taille;
  final ReglagesWidget r;
  final StyleWidget st;
  final List<FicheWidget> fiches;
  const _Une({required this.taille, required this.r, required this.st, required this.fiches});

  @override
  Widget build(BuildContext context) {
    final f = fiches.first;
    final photo = r.image && f.url.isNotEmpty && !estImageVideo(f.url) ? f.url : null;
    final surPhoto = photo != null;
    final texte = surPhoto ? Colors.white : st.texte;
    final discret = surPhoto ? const Color(0xE0FFFFFF) : st.discret;
    final vide = surPhoto ? const Color(0x66FFFFFF) : st.etoileVide;
    final g = taille == 'grand';
    final autres = g ? (fiches.length - 1).clamp(0, 2) : 0;
    final rayon = r.coins.toDouble();
    final source = r.source && taille != 'petit' ? f.source : '';
    final contenu = Padding(
      padding: EdgeInsets.all(taille == 'petit' ? 12 : (g ? 16 : 14)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _Entete(titre: tr('À la une'), couleur: discret, info: _heure()),
        const Spacer(),
        _pastille(f.famille, taille == 'petit' ? 10.5 : 11, surPhoto ? const Color(0x38FFFFFF) : st.pastille,
            surPhoto ? Colors.white : st.surPastille),
        SizedBox(height: taille == 'petit' ? 6 : (g ? 8 : 7)),
        Text(f.titre,
            maxLines: 3,
            overflow: TextOverflow.ellipsis,
            style: _st(taille == 'petit' ? 14 : (g ? 18 : 16), texte, gras: true, hauteur: 1.2)),
        if (taille == 'petit') ...[
          if (r.etoiles) ...[const SizedBox(height: 5), _etoiles(f.importance, vide, 11)],
        ] else if (r.etoiles || source.isNotEmpty) ...[
          const SizedBox(height: 6),
          Row(children: [
            if (r.etoiles) _etoiles(f.importance, vide, g ? 13 : 12),
            if (source.isNotEmpty)
              Expanded(
                child: Text(r.etoiles ? '  ·  $source' : source,
                    maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(g ? 12.5 : 11.5, discret)),
              ),
          ]),
        ],
      ]),
    );
    final haut = Stack(fit: StackFit.expand, children: [
      _Decor(st: st, symbole: f.symbole, photo: photo, rayon: rayon, opacite: r.opacite / 100, basArrondi: autres == 0),
      contenu,
    ]);
    if (autres == 0) return haut;
    return Container(
      decoration: BoxDecoration(color: st.surface.withValues(alpha: r.opacite / 100), borderRadius: BorderRadius.circular(rayon)),
      child: Column(children: [
        Expanded(child: haut),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 14),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            SizedBox(
              height: 14,
              child: Text(tr('Aussi à la une').toUpperCase(),
                  style: _st(10.5, st.discret, gras: true, hauteur: 1.1).copyWith(letterSpacing: 0.84)),
            ),
            for (final a in fiches.skip(1).take(autres))
              Container(
                height: 44,
                margin: const EdgeInsets.only(top: 6),
                child: Row(children: [
                  Container(
                    width: 34,
                    height: 34,
                    decoration: BoxDecoration(
                      color: st.mode == 'couleur' ? const Color(0x33FFFFFF) : a.couleur,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(a.symbole, size: 18, color: Colors.white),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(a.titre, maxLines: 2, overflow: TextOverflow.ellipsis, style: _st(13, st.texte, gras: true)),
                  ),
                ]),
              ),
          ]),
        ),
      ]),
    );
  }
}

class _Jeu extends StatelessWidget {
  final String taille;
  final ReglagesWidget r;
  final StyleWidget st;
  const _Jeu({required this.taille, required this.r, required this.st});

  @override
  Widget build(BuildContext context) {
    final j = widgetsAccueil.etatJeux();
    final EtatSerie s = widgetsAccueil.serie();
    final t = r.tableau ? widgetsAccueil.etatTableau() : null;
    final g = taille == 'grand', petit = taille == 'petit';
    final jeux = [if (r.jeux != 'quiz') 'chiffre', if (r.jeux != 'chiffre') 'quiz'];

    Widget tuile(String jeu) {
      final chiffre = jeu == 'chiffre';
      final fait = chiffre ? j.chiffreFait : j.quizFait;
      final couleurJeu = chiffre ? st.chiffre : st.quiz;
      final Widget etat = fait
          ? _pastille(
              chiffre ? '✓ ${tr('{n} points', n: j.points)}' : (j.quizJuste ? '✓ ${tr('Bonne réponse !')}' : tr('Raté cette fois')),
              petit ? 10.5 : 11.5,
              null,
              couleurResultat(st.mode, chiffre ? j.couleurChiffre : j.couleurQuiz),
              ph: petit ? 6 : 7,
              pv: petit ? 2 : 3)
          : _pastille(tr('À jouer'), g ? 11 : (petit ? 10 : 10.5), st.aJouer, st.surAJouer, ph: petit ? 6 : 7, pv: petit ? 2 : 3);
      final cote = g ? 38.0 : (petit ? 28.0 : 30.0);
      final carre = Container(
        width: cote,
        height: cote,
        decoration: BoxDecoration(color: st.fondIcone(couleurJeu), borderRadius: BorderRadius.circular(10)),
        child: Icon(chiffre ? Icons.straighten_rounded : Icons.history_edu_rounded, size: g ? 22 : 17, color: st.encreIcone(couleurJeu)),
      );
      final nom = Text(tr(chiffre ? 'Le Juste Chiffre' : 'Ce jour-là'),
          maxLines: g ? 2 : 1, overflow: TextOverflow.ellipsis, style: _st(g ? 15 : (petit ? 12 : 13), st.texte, gras: true));
      final fond = BoxDecoration(color: chiffre ? st.tuileChiffre : st.tuileQuiz, borderRadius: BorderRadius.circular(_rayonTuile(r.coins)));
      if (petit) {
        return Container(
          decoration: fond,
          padding: const EdgeInsetsDirectional.only(start: 7, end: 4),
          child: Row(children: [
            carre,
            const SizedBox(width: 7),
            Expanded(
              child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
                nom,
                const SizedBox(height: 3),
                etat,
              ]),
            ),
          ]),
        );
      }
      final sous = chiffre && j.question.isNotEmpty
          ? j.question
          : tr(chiffre ? 'Estime un nombre de la science' : 'Une question d’histoire des sciences');
      return Container(
        decoration: fond,
        padding: EdgeInsets.all(g ? 12 : 10),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [carre, const Spacer(), Flexible(flex: 0, child: etat)]),
          if (!g) const Spacer(),
          SizedBox(height: g ? 10 : 6),
          nom,
          if (g) ...[
            const SizedBox(height: 4),
            Text(sous, maxLines: 2, overflow: TextOverflow.ellipsis, style: _st(12, st.discret)),
          ],
        ]),
      );
    }

    final tuiles = <Widget>[
      for (final (i, x) in jeux.indexed) ...[
        if (i > 0) SizedBox(width: petit ? 0 : 8, height: petit ? 6 : 0),
        Expanded(child: tuile(x)),
      ],
    ];

    Widget? tableau() {
      if (t == null || petit) return null;
      final cote = g ? 46.0 : 28.0;
      final encore = tr('encore {n} atomes', n: (t.prix - t.atomes).clamp(0, t.prix));
      final barre = ClipRRect(
        borderRadius: BorderRadius.circular(8),
        child: SizedBox(
          height: g ? 8 : 6,
          child: Stack(children: [
            Positioned.fill(child: ColoredBox(color: st.piste)),
            FractionallySizedBox(
              widthFactor: t.part,
              child: Container(
                decoration: BoxDecoration(
                    color: st.mode == 'couleur' ? Colors.white : t.couleur, borderRadius: BorderRadius.circular(8)),
              ),
            ),
          ]),
        ),
      );
      return Padding(
        padding: EdgeInsets.only(top: g ? 12 : 9),
        child: Row(children: [
          Container(
            width: cote,
            height: cote,
            decoration: BoxDecoration(
                color: st.mode == 'couleur' ? const Color(0x38FFFFFF) : t.couleur, borderRadius: BorderRadius.circular(10)),
            child: Stack(children: [
              Center(child: Text(t.symbole, style: _st(g ? 19 : 12, Colors.white, gras: true, hauteur: 1))),
              if (g)
                PositionedDirectional(
                    start: 5, top: 4, child: Text('${t.z}', style: _st(8.5, const Color(0xD9FFFFFF), gras: true, hauteur: 1))),
            ]),
          ),
          SizedBox(width: g ? 12 : 9),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Expanded(
                  child: Text(trv('Prochain : {nom}', {'nom': t.nom}),
                      maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(g ? 14 : 11.5, st.texte, gras: true)),
                ),
                if (!g) Padding(padding: const EdgeInsetsDirectional.only(start: 6), child: Text(encore, style: _st(11, st.discret))),
              ]),
              SizedBox(height: g ? 6 : 5),
              barre,
              if (g) ...[
                const SizedBox(height: 5),
                Text('${tr('{n} éléments sur 118', n: t.gagnes)}  ·  $encore',
                    maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(11.5, st.discret)),
              ],
            ]),
          ),
        ]),
      );
    }

    Widget serieBloc() {
      final avec = s.serie > 0;
      final c = avec ? st.serie : st.discret;
      return Padding(
        padding: const EdgeInsets.only(top: 12),
        child: Row(children: [
          Container(
            width: 46,
            height: 46,
            decoration: BoxDecoration(color: c.withValues(alpha: st.mode == 'couleur' ? 0.24 : 0.15), shape: BoxShape.circle),
            child: Icon(Icons.local_fire_department_rounded, size: 28, color: c),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(
                  avec ? (s.serie == 1 ? tr('1 jour d’affilée') : '${s.serie} ${tr('jours d’affilée')}') : tr('Joue aujourd’hui pour lancer ta série'),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: _st(avec ? 19 : 14, st.texte, gras: true)),
              if (avec && s.record > 1) ...[
                const SizedBox(height: 3),
                Text(tr('Record : {n} jours', n: s.record), style: _st(12, st.discret)),
              ],
            ]),
          ),
        ]),
      );
    }

    final tb = tableau();
    return Stack(fit: StackFit.expand, children: [
      _Decor(st: st, symbole: Icons.sports_esports_rounded, rayon: r.coins.toDouble(), opacite: r.opacite / 100),
      Padding(
        padding: EdgeInsets.all(petit ? 12 : (g ? 16 : 14)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          _Entete(
              titre: tr(petit ? 'Jeux' : 'Le jeu du jour'),
              couleur: st.discret,
              serie: g || !r.serie ? 0 : s.serie,
              st: st),
          if (g && r.serie) serieBloc(),
          SizedBox(height: petit ? 8 : (g ? 12 : 9)),
          Expanded(child: petit ? Column(children: tuiles) : Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: tuiles)),
          if (tb != null) tb,
        ]),
      ),
    ]);
  }
}
