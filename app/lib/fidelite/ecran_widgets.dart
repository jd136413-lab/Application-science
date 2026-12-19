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
                  Text(tr('À la une, Les 3 du jour, Le jeu du jour'),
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
  'trois': Icons.task_alt_rounded,
  'jeu': Icons.extension_rounded,
};
const Map<String, String> _noms = {'une': 'À la une', 'trois': 'Les 3 du jour', 'jeu': 'Le jeu du jour'};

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
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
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
      case 'trois':
        return [
          _Info(icone: Icons.info_outline_rounded, texte: 'Les mêmes 3 fiches que l’accueil : les plus importantes du jour dans tes domaines, jamais déjà lues.'),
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
      'trois' => const {'fiche': 'Les 3 du jour', 'accueil': 'L’accueil'},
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
            _Interrupteur('Série (flamme et nombre de jours)', r.serie, (v) => _modifier((r) => r.serie = v)),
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

/// Faux fond d'écran de téléphone, pour juger l'aperçu comme sur le bureau.
class _Fond extends StatelessWidget {
  final Widget child;
  const _Fond({required this.child});

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.fromLTRB(14, 22, 14, 14),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(24),
          gradient: const LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Color(0xFF34458A), Color(0xFF26285A), Color(0xFF3A2350)],
          ),
        ),
        child: child,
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

class _Info extends StatelessWidget {
  final IconData icone;
  final String texte;
  const _Info({required this.icone, required this.texte});

  @override
  Widget build(BuildContext context) {
    final p = palette(context);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icone, size: 20, color: p.texteDiscret),
        const SizedBox(width: 10),
        Expanded(child: Text(tr(texte), style: police(policeTexte, taille: 14, couleur: p.texte))),
      ]),
    );
  }
}

// ------------------------------------------------------------------------ aperçu

/// Couleurs d'un widget : les mêmes que le code Android (WidgetsNovaSTEM.kt, fonction couleurs).
class CouleursWidget {
  final Color fond, texte, discret, carte, bordure, orange, vert;
  const CouleursWidget(this.fond, this.texte, this.discret, this.carte, this.bordure, this.orange, this.vert);

  static CouleursWidget de(ReglagesWidget r, Brightness telephone, {Color? accent, Color? encre}) {
    final sombre = r.theme == 'sombre' || (r.theme != 'clair' && telephone == Brightness.dark);
    if (r.theme == 'couleur' && accent != null) {
      final e = encre ?? Colors.white;
      return CouleursWidget(accent, e, e.withValues(alpha: 0.78), e.withValues(alpha: 0.16), e.withValues(alpha: 0.30), e, e);
    }
    return sombre
        ? const CouleursWidget(Color(0xFF1A1A22), Color(0xFFF2F1F6), Color(0xFFA9A8B6), Color(0xFF2A2A35),
            Color(0xFF3A3A46), Color(0xFFFF8A3D), Color(0xFF3CC79F))
        : const CouleursWidget(Color(0xFFFFFFFF), Color(0xFF17161F), Color(0xFF5E5C6B), Color(0xFFF2F1F6),
            Color(0xFFDDDBE5), Color(0xFFE8650A), Color(0xFF0E8F6E));
  }

  /// Couleur du domaine lisible sur le fond (même règle que accentLisible côté Android).
  Color lisible(Color accent) {
    double lum(Color c) => (0.299 * c.r + 0.587 * c.g + 0.114 * c.b);
    final fondSombre = lum(fond) < 0.5;
    if (fondSombre && lum(accent) < 0.45) return Color.lerp(accent, Colors.white, 0.45)!;
    if (!fondSombre && lum(accent) > 0.55) return Color.lerp(accent, Colors.black, 0.35)!;
    return accent;
  }
}

/// Aperçu d'un widget, à la taille d'un vrai widget (en dp) puis réduit si l'écran est étroit.
class ApercuWidget extends StatelessWidget {
  final String type, taille;
  final ReglagesWidget reglages;
  const ApercuWidget({super.key, required this.type, required this.taille, required this.reglages});

  static const Map<String, Size> tailles = {
    'petit': Size(160, 160),
    'moyen': Size(340, 165),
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
    final b = Theme.of(context).brightness;
    switch (type) {
      case 'trois':
        final fiches = widgetsAccueil.fichesTrois();
        final prochaine = fiches.where((f) => !f.lue).firstOrNull ?? fiches.firstOrNull;
        final c = CouleursWidget.de(r, b, accent: prochaine?.couleur ?? const Color(0xFF5B4CF0), encre: prochaine?.encre);
        return _Cadre(r: r, c: c, padding: taille == 'grand' ? 14 : 12, child: _Trois(taille: taille, r: r, c: c, fiches: fiches));
      case 'jeu':
        final c = CouleursWidget.de(r, b, accent: const Color(0xFF5B4CF0), encre: Colors.white);
        return _Cadre(r: r, c: c, padding: taille == 'grand' ? 14 : (taille == 'petit' ? 10 : 12), child: _Jeu(taille: taille, r: r, c: c));
      default:
        final fiches = widgetsAccueil.fichesUne(r);
        final f = fiches.firstOrNull;
        final c = CouleursWidget.de(r, b, accent: f?.couleur, encre: f?.encre);
        if (f == null) {
          return _Cadre(r: r, c: c, padding: 14, child: _Vide(c: c, texte: tr('Aucune fiche avec ces réglages')));
        }
        return _Une(taille: taille, r: r, c: c, fiches: fiches);
    }
  }
}

/// Fond du widget : couleur, opacité, coins.
class _Cadre extends StatelessWidget {
  final ReglagesWidget r;
  final CouleursWidget c;
  final double padding;
  final Widget child;
  const _Cadre({required this.r, required this.c, required this.padding, required this.child});

  @override
  Widget build(BuildContext context) => AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: EdgeInsets.all(padding),
        decoration: BoxDecoration(
          color: c.fond.withValues(alpha: r.opacite / 100),
          borderRadius: BorderRadius.circular(r.coins.toDouble()),
        ),
        child: child,
      );
}

class _Vide extends StatelessWidget {
  final CouleursWidget c;
  final String texte;
  const _Vide({required this.c, required this.texte});

  @override
  Widget build(BuildContext context) =>
      Center(child: Text(texte, textAlign: TextAlign.center, style: TextStyle(fontSize: 13, color: c.discret)));
}

TextStyle _st(double taille, Color couleur, {bool gras = false}) => TextStyle(
      fontSize: taille,
      color: couleur,
      fontWeight: gras ? FontWeight.w700 : FontWeight.w400,
      height: 1.2,
      fontFamily: 'Roboto',
    );

/// En-tête : logo, nom, puis la série ou une info à droite (comme nw_entete.xml).
class _Entete extends StatelessWidget {
  final String titre;
  final CouleursWidget c;
  final String? info;
  final int serie;
  final Color? couleurTitre;
  const _Entete({required this.titre, required this.c, this.info, this.serie = 0, this.couleurTitre});

  @override
  Widget build(BuildContext context) => Row(children: [
        ClipRRect(
          borderRadius: BorderRadius.circular(4),
          child: Image.asset('assets/icone/icone.png', width: 16, height: 16),
        ),
        const SizedBox(width: 6),
        Expanded(
          child: Text(titre.toUpperCase(),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: _st(10.5, couleurTitre ?? c.discret, gras: true).copyWith(letterSpacing: 0.6)),
        ),
        if (serie > 0) ...[
          Icon(Icons.local_fire_department_rounded, size: 14, color: c.orange),
          Text('$serie', style: _st(12, c.orange, gras: true)),
        ] else if (info != null && info!.isNotEmpty)
          Text(info!, style: _st(10.5, couleurTitre ?? c.discret)),
      ]);
}

Widget _etoiles(int note, Color vide, double taille) => Row(mainAxisSize: MainAxisSize.min, children: [
      for (var i = 1; i <= 5; i++) Text('★', style: TextStyle(fontSize: taille, color: i <= note ? couleurEtoiles : vide, height: 1.2)),
    ]);

Widget _image(FicheWidget f, double rayon) => ClipRRect(
      borderRadius: BorderRadius.circular(rayon),
      child: f.url.isEmpty ? const SizedBox.shrink() : ImageGardee(url: f.url),
    );

String _heure() => DateFormat.Hm(etat.langue).format(DateTime.now());

class _Une extends StatelessWidget {
  final String taille;
  final ReglagesWidget r;
  final CouleursWidget c;
  final List<FicheWidget> fiches;
  const _Une({required this.taille, required this.r, required this.c, required this.fiches});

  @override
  Widget build(BuildContext context) {
    final f = fiches.first;
    final avecImage = r.image && f.url.isNotEmpty;
    final nom = tr('À la une');
    final famille = r.theme == 'couleur' ? c.discret : c.lisible(f.couleur);
    if (taille == 'petit') {
      final sur = avecImage ? Colors.white : c.texte;
      return ClipRRect(
        borderRadius: BorderRadius.circular(r.coins.toDouble()),
        child: Stack(fit: StackFit.expand, children: [
          Container(color: c.fond.withValues(alpha: r.opacite / 100)),
          if (avecImage) ...[
            ImageGardee(url: f.url),
            const DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  stops: [0.25, 1],
                  colors: [Color(0x00000000), Color(0xD9000000)],
                ),
              ),
            ),
          ],
          Padding(
            padding: const EdgeInsets.all(12),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              _Entete(titre: nom, c: c, info: _heure(), couleurTitre: avecImage ? Colors.white.withValues(alpha: 0.9) : null),
              const Spacer(),
              if (r.etoiles) _etoiles(f.importance, avecImage ? Colors.white.withValues(alpha: 0.4) : c.bordure, 12),
              const SizedBox(height: 2),
              Text(f.titre, maxLines: 4, overflow: TextOverflow.ellipsis, style: _st(14, sur, gras: true)),
            ]),
          ),
        ]),
      );
    }
    final infos = [
      Text(f.famille, maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(taille == 'grand' ? 12 : 11.5, famille, gras: true)),
      const SizedBox(height: 1),
      Text(f.titre, maxLines: taille == 'grand' ? 3 : 3, overflow: TextOverflow.ellipsis,
          style: _st(taille == 'grand' ? 17 : 15, c.texte, gras: true)),
    ];
    final bas = Row(children: [
      if (r.etoiles) _etoiles(f.importance, c.bordure, taille == 'grand' ? 13 : 12),
      if (r.source) ...[
        const SizedBox(width: 6),
        Expanded(
          child: Text(f.source, maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(taille == 'grand' ? 12 : 11.5, c.discret)),
        ),
      ],
    ]);
    if (taille == 'moyen') {
      return _Cadre(
        r: r,
        c: c,
        padding: 12,
        child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          if (avecImage) ...[
            Expanded(flex: 8, child: _image(f, r.coins.clamp(6, 14).toDouble())),
            const SizedBox(width: 12),
          ],
          Expanded(
            flex: 15,
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              _Entete(titre: nom, c: c, info: _heure()),
              const Spacer(),
              ...infos,
              const Spacer(),
              bas,
            ]),
          ),
        ]),
      );
    }
    return _Cadre(
      r: r,
      c: c,
      padding: 14,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _Entete(titre: nom, c: c, info: _heure()),
        const SizedBox(height: 10),
        if (avecImage) Expanded(child: SizedBox(width: double.infinity, child: _image(f, r.coins.clamp(6, 14).toDouble()))),
        if (!avecImage) const Spacer(flex: 1),
        const SizedBox(height: 8),
        ...infos,
        const SizedBox(height: 4),
        bas,
        if (fiches.length > 1) ...[
          const SizedBox(height: 10),
          Container(height: 1, color: c.bordure),
          for (final a in fiches.skip(1))
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Row(children: [
                Container(
                  width: 8,
                  height: 8,
                  decoration: BoxDecoration(color: r.theme == 'couleur' ? c.texte : a.couleur, shape: BoxShape.circle),
                ),
                const SizedBox(width: 8),
                Expanded(child: Text(a.titre, maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(13, c.texte, gras: true))),
              ]),
            ),
        ],
      ]),
    );
  }
}

class _Trois extends StatelessWidget {
  final String taille;
  final ReglagesWidget r;
  final CouleursWidget c;
  final List<FicheWidget> fiches;
  const _Trois({required this.taille, required this.r, required this.c, required this.fiches});

  @override
  Widget build(BuildContext context) {
    final n = fiches.length.clamp(0, 3);
    final lues = fiches.take(3).where((f) => f.lue).length;
    final fini = n > 0 && lues >= n;
    final compte = n == 0 ? '0/3' : '$lues/$n';
    final serie = r.serie ? widgetsAccueil.serie().serie : 0;
    final prochaine = fiches.where((f) => !f.lue).firstOrNull;
    final barre = Row(children: [
      for (var i = 0; i < 3; i++) ...[
        if (i > 0) const SizedBox(width: 4),
        Expanded(
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 250),
            height: taille == 'moyen' ? 5 : 6,
            decoration: BoxDecoration(
              color: i < n && fiches[i].lue ? (fini ? c.vert : c.orange) : c.carte,
              borderRadius: BorderRadius.circular(3),
            ),
          ),
        ),
      ],
    ]);
    final nom = tr('Les 3 du jour');
    if (taille == 'petit') {
      return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _Entete(titre: nom, c: c),
        const Spacer(),
        Text(compte, style: _st(30, c.texte, gras: true)),
        const SizedBox(height: 6),
        barre,
        const SizedBox(height: 8),
        Text(
          fini ? '${tr('Tu es à jour')} ✓' : '${tr('Suivante')} · ${prochaine?.titre ?? ''}',
          maxLines: 3,
          overflow: TextOverflow.ellipsis,
          style: _st(13, fini ? c.vert : c.texte, gras: true),
        ),
        const Spacer(),
      ]);
    }
    final grand = taille == 'grand';
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      _Entete(titre: nom, c: c, info: grand ? null : compte, serie: serie),
      if (grand) ...[
        const SizedBox(height: 6),
        Text(compte, style: _st(34, c.texte, gras: true)),
      ],
      const SizedBox(height: 6),
      barre,
      if (fini) ...[
        const SizedBox(height: 6),
        Text('${tr('Tu es à jour')} ✓', style: _st(13, c.vert, gras: true)),
      ],
      const SizedBox(height: 4),
      Expanded(
        child: Column(children: [
          for (final f in fiches.take(3))
            Expanded(
              child: Container(
                margin: EdgeInsets.only(top: grand ? 6 : 0),
                padding: EdgeInsets.symmetric(horizontal: grand ? 12 : 0),
                decoration: grand ? BoxDecoration(color: c.carte, borderRadius: BorderRadius.circular(14)) : null,
                child: Row(children: [
                  Container(
                    width: 8,
                    height: 8,
                    decoration: BoxDecoration(color: r.theme == 'couleur' ? c.texte : f.couleur, shape: BoxShape.circle),
                  ),
                  SizedBox(width: grand ? 10 : 8),
                  Expanded(
                    child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
                      if (grand)
                        Text(f.famille,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: _st(11, r.theme == 'couleur' ? c.discret : c.lisible(f.couleur), gras: true)),
                      Text(f.titre,
                          maxLines: grand ? 2 : 1,
                          overflow: TextOverflow.ellipsis,
                          style: _st(grand ? 14 : 13, f.lue ? c.discret : c.texte, gras: true)),
                    ]),
                  ),
                  if (f.lue) Icon(Icons.check_circle_rounded, size: 18, color: c.vert),
                ]),
              ),
            ),
        ]),
      ),
    ]);
  }
}

class _Jeu extends StatelessWidget {
  final String taille;
  final ReglagesWidget r;
  final CouleursWidget c;
  const _Jeu({required this.taille, required this.r, required this.c});

  @override
  Widget build(BuildContext context) {
    final j = widgetsAccueil.etatJeux();
    final EtatSerie s = widgetsAccueil.serie();
    final serie = r.serie ? s.serie : 0;
    Widget tuile(String jeu) {
      final fait = jeu == 'chiffre' ? j.chiffreFait : j.quizFait;
      final etat = !fait
          ? tr('À jouer')
          : (jeu == 'chiffre'
              ? '${j.points} ${tr('points')}'
              : (j.quizJuste ? '${tr('Bonne réponse')} ✓' : tr('Joué ✓')));
      final icone = Icon(
        fait ? Icons.check_circle_rounded : (jeu == 'chiffre' ? Icons.straighten_rounded : Icons.quiz_rounded),
        size: taille == 'petit' ? 20 : 22,
        color: fait ? c.vert : c.orange,
      );
      final textes = [
        Text(tr(jeu == 'chiffre' ? 'Le Juste Chiffre' : 'Ce jour-là'), maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(taille == 'petit' ? 12.5 : 13, c.texte, gras: true)),
        Text(etat, maxLines: 1, overflow: TextOverflow.ellipsis, style: _st(12, fait ? c.vert : c.orange, gras: true)),
      ];
      return Container(
        decoration: BoxDecoration(color: c.carte, borderRadius: BorderRadius.circular(14)),
        padding: taille == 'petit' ? const EdgeInsets.fromLTRB(10, 0, 8, 0) : const EdgeInsets.all(10),
        child: taille == 'petit'
            ? Row(children: [
                icone,
                const SizedBox(width: 8),
                Expanded(child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: textes)),
              ])
            : Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
                icone,
                const SizedBox(height: 6),
                ...textes,
              ]),
      );
    }

    final jeux = [if (r.jeux != 'quiz') 'chiffre', if (r.jeux != 'chiffre') 'quiz'];
    final nom = tr('Le jeu du jour');
    if (taille == 'petit') {
      return Column(children: [
        _Entete(titre: nom, c: c, serie: serie),
        const SizedBox(height: 8),
        for (final (i, x) in jeux.indexed) ...[
          if (i > 0) const SizedBox(height: 6),
          Expanded(child: tuile(x)),
        ],
      ]);
    }
    final tuiles = Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      for (final (i, x) in jeux.indexed) ...[
        if (i > 0) const SizedBox(width: 8),
        Expanded(child: tuile(x)),
      ],
    ]);
    if (taille == 'moyen') {
      return Column(children: [
        _Entete(titre: nom, c: c, serie: serie),
        const SizedBox(height: 8),
        Expanded(child: tuiles),
      ]);
    }
    final question = r.jeux != 'quiz' ? j.question : '';
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      _Entete(titre: nom, c: c),
      if (question.isNotEmpty)
        Expanded(
          child: Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Défi n° {n}').replaceAll('{n}', '${j.numero}'), style: _st(11, c.discret, gras: true)),
            const SizedBox(height: 2),
            Text(question, maxLines: 4, overflow: TextOverflow.ellipsis, style: _st(16, c.texte, gras: true)),
          ]),
        )
      else
        const Spacer(),
      const SizedBox(height: 8),
      SizedBox(height: 96, child: tuiles),
      if (serie > 0) ...[
        const SizedBox(height: 10),
        Row(children: [
          Icon(Icons.local_fire_department_rounded, size: 18, color: c.orange),
          const SizedBox(width: 6),
          Text(serie == 1 ? tr('1 jour d’affilée') : '$serie ${tr('jours d’affilée')}',
              style: _st(13, c.texte, gras: true)),
        ]),
      ],
    ]);
  }
}
