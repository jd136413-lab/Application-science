// « En bref » d'une fiche de carte (23/12/2026, Maxime : proposition n° 1, « L'essentiel en grand »).
//
// Le début d'un article Wikipédia commence souvent par ce qui n'intéresse personne : prononciation, autres noms, dates déjà
// écrites au-dessus, classement. Ici, sans aucune IA : on garde la définition, nettoyée, on lui ajoute LA phrase qui dit pourquoi
// la carte vaut le coup (découverte, record, ce à quoi on la reconnaît, usage…), et tout le reste devient la suite, sans répéter.

import 'package:flutter/material.dart';

import '../../langues.dart';
import '../../reglages.dart';
import '../../widgets.dart';

typedef Bref = ({String essentiel, List<String> suite});

final _debutCourant = RegExp(r'^(?:Ils?|Elles?|Les?|La|L[’' "'" r']|Cet?|Cette|Ces|C[’' "'" r']|Une?|Des|En|Son|Sa|Ses|On|The|It|He|She|They|This|A|An|In|El|Los|Las|Es|Der|Die|Das|Er|Sie|Il|Lo|O|Os|As)[\s\p{L}]', unicode: true);

/// Coupe un texte en phrases, sans se tromper sur « J. K. Rowling », « Dr. » ou « av. J.-C. ».
List<String> phrasesDe(String texte) {
  final l = <String>[];
  var debut = 0;
  final t = texte.trim();
  for (final m in RegExp(r'[.!?…।؟]["»”)]*\s+(?=["«“¿¡]?[\s\u00a0]?[\p{Lu}\p{Lo}])|[。！？]\s*|\n+', unicode: true).allMatches(t)) {
    if (t[m.start] == '.') {
      final mot = RegExp(r'[^\s(«“"’]+$').firstMatch(t.substring(debut, m.start))?[0] ?? '';
      if (RegExp(r'^(?:M|MM|Mr|Mrs|Dr|Pr|Mgr|St|Ste|Ch|Th|Ph|Jr|apr|av|env|cf|sp|vol|bzw|ca|approx)$').hasMatch(mot)) continue;
      // « J. K. Rowling » continue, « la vitamine C. Elle… » s'arrête
      if (RegExp(r'^\p{Lu}$', unicode: true).hasMatch(mot) && !_debutCourant.hasMatch(t.substring(m.end))) continue;
    }
    final x = t.substring(debut, m.end).trim();
    if (x.isNotEmpty) l.add(x);
    debut = m.end;
  }
  final reste = t.substring(debut).trim();
  if (reste.isNotEmpty) l.add(reste);
  return l;
}

/// Enlève les parenthèses (même l'une dans l'autre) et les crochets : prononciation, dates, nom d'origine.
String sansParentheses(String t) {
  final b = StringBuffer();
  var n = 0;
  for (final c in t.characters) {
    if (c == '(' || c == '[' || c == '（') {
      n++;
    } else if (c == ')' || c == ']' || c == '）') {
      if (n > 0) n--;
    } else if (n == 0) {
      b.write(c);
    }
  }
  return n > 0 ? t : _propre(b.toString()); // parenthèse jamais fermée : on ne touche à rien
}

String _propre(String t) => t
    .replaceAll(RegExp(r'\s+'), ' ')
    .replaceAll(RegExp(r'\s+(?=[,.])'), '')
    .replaceAll(RegExp(r',(?:\s*,)+'), ',')
    .replaceAll(RegExp(r',\.'), '.')
    .trim();

final _verbe = RegExp(r'(?<!\p{L})(?:est|était|fut|sont|étaient|is|was|are|were)(?!\p{L})', unicode: true);

/// Longueur ressentie : un caractère chinois ou japonais vaut deux lettres.
int _long(String t) => _serre(t) ? t.length * 2 : t.length;
bool _serre(String t) => RegExp(r'[\u3040-\u30ff\u4e00-\u9fff]').hasMatch(t);

/// La définition, débarrassée de ce qui est déjà sur la fiche (dates, autres noms, classement).
String _definition(String phrase, String langue) {
  var t = sansParentheses(phrase);
  String essaie(RegExp r, String Function(Match) par) {
    // « né à Paris, où son père est un ingénieur, est un physicien » : couper là dirait une bêtise, on ne coupe pas
    if (RegExp(r'(?<!\p{L})(?:où|qui|que|dont|père|mère|fils|fille|frère|sœur|époux|épouse|who|whose|which|where|father|mother|daughter)(?!\p{L})', unicode: true)
        .hasMatch(r.firstMatch(t)?[0] ?? '')) {
      return t;
    }
    final x = _propre(t.replaceFirstMapped(r, par));
    return x.length >= 25 && _verbe.hasMatch(x) ? x : t;
  }

  if (langue == 'fr') {
    // « X, né le 14 mars 1879 à Ulm et mort le … à Princeton, est un physicien »
    t = essaie(RegExp(r'^(.{2,90}?),?\s+née?s?\s(?=[^.]*\d)[^.]*?,?\s(est|était|fut|sont|étaient)\s(?=une?\b|le\b|la\b|les\b|des\b|l[’' "'" r'])'), (m) => '${m[1]} ${m[2]} ');
    // « Sirius, également appelée Alpha Canis Majoris selon la désignation de Bayer, est »
    t = essaie(RegExp(r',?\s(?:ou|(?:plus |parfois |autrefois |souvent )?(?:(?:également|aussi|communément|anciennement|simplement|couramment)\s(?:appelée?s?|connue?s?|nommée?s?|dénommée?s?|dite?s?|désignée?s?|orthographiée?s?)|(?:appelée?s?|connue?s?|nommée?s?)\s(?:également|aussi|communément|simplement)))\s[^.]*?,\s(?=est\b|était\b|fut\b|sont\b)'), (m) => ' ');
    // « de l'ordre des Piciformes et de la famille des Picidae » : la famille est dans le tableau juste au-dessus
    t = _propre(t.replaceAll(
        RegExp(r'(?:,|,?\s(?:et\s)?(?:de|du|appartenant|dans|classée?s?\sdans))\s(?:et\s)?(?:de\s|du\s)?(?:à\s|au\s|dans\s)?(?:la\s|le\s|l[’' "'" r'])?(?:sous-|super-|infra-)?(?:famille|ordre|genre|tribu|classe|embranchement|clade)\s(?:des?\s(?:la\s|l[’' "'" r'])?|du\s|d[’' "'" r'])?[\p{L}-]+', unicode: true),
        ''));
  } else if (langue == 'en') {
    t = essaie(RegExp(r',\s(?:also|commonly|formerly|sometimes|better|known)\s(?:simply\s)?(?:as|known|called|spelled|written)[^.]*?,\s(?=is\b|was\b|are\b|were\b)'), (m) => ' ');
    t = _propre(t.replaceAll(RegExp(r',?\s(?:and\s)?(?:in|of|from|belonging\sto)\sthe\s(?:sub|super|infra)?(?:family|order|genus|tribe|class)\s(?:of\s)?[\p{L}-]+', unicode: true), ''));
  }
  final propre = _propre(t);
  return _long(propre) >= 20 ? propre : phrase;
}

// « \b » de Dart ne connaît pas les accents (« utilisé » n'aurait pas de fin) : on le remplace
RegExp _mots(String r, {bool casse = true}) => RegExp(
    r.replaceAll(r'\b', r'(?:(?<=[\p{L}\d])(?![\p{L}\d])|(?<![\p{L}\d])(?=[\p{L}\d]))').replaceAll(r'\w', r'[\p{L}\d]'),
    unicode: true, caseSensitive: casse);

// ce qui rend une phrase intéressante, et ce qui la rend inutile en grand
final _fort = {
  'fr': _mots(r'découv|invent|démontr|Nobel|Fields|(?<![a-z])fond(?:e|a|ateur|atrice)\b|mis(?:e)? au point|à l[’' "'" r']origine d|connue?s? pour|célèbre|pionni|\b(?:le|la|les|des) plus\b(?! souvent| tard| tôt)|premi[eè]re?s?\b|record|\bseule?\b|révolutionn|théorie de|auteure? d'),
  'en': _mots(r'discover|invent|\bprove|Nobel|Fields|founded|founder|known for|famous|pioneer|\bmost\b|\blargest|\bsmallest|\bfastest|\bbrightest|\bfirst\b|\bonly\b|record'),
  'es': _mots(r'descubr|descubier|invent|Nobel|fundó|conocid[oa] por|\b(?:el|la|los|las) (?:\w+ )?más\b|primer|único|única|récord'),
  'pt': _mots(r'descobr|descobert|invent|Nobel|fundou|conhecid[oa] por|\b(?:o|a|os|as) (?:\w+ )?mais\b|primeir|únic|recorde'),
  'it': _mots(r'scopr|scopert|scoprì|invent|Nobel|fondò|not[oa] per|\b(?:il|la|i|le) più\b|\bprim[oaie]\b|\bunic[oa]\b|record'),
  'de': _mots(r'entdeck|erfand|erfund|Nobel|gründe|bekannt für|größte|kleinste|hellste|schnellste|\berste|einzige|Rekord', casse: false),
  'nl': _mots(r'ontdek|uitvind|uitgevond|Nobel|bekend om|grootste|kleinste|helderste|snelste|\beerste\b|\benige\b|record'),
  'pl': _mots(r'odkry|wynal|Nobl|najwięk|najmniej|najjaśn|najszyb|pierwsz|jedyn'),
  'ru': _mots(r'откры|изобр|Нобел|самы[йех]|самая|крупнейш|перв[ыоа]|единств'),
  'uk': _mots(r'відкри|винай|Нобел|найб|наймен|перш[иоа]|єдин'),
};
final _utile = {
  'fr': _mots(r'se reconna[iî]t|se distingue|se caractérise|mesure|envergure|longueur|atteindre|dépasse|pèse|utilisée?s?\b|sert (?:à|d|de)|permet|menacée?|en danger|protégée?|endémique|\bvit\b|se nourrit|provoque|stimul|soigne|toxique|mortel|venimeu|migrat|années-lumière'),
  'en': _mots(r'recogni[sz]|distinguish|characteri[sz]|reach|weigh|\bused\b|endangered|threatened|endemic|\blives?\b|feeds|causes|toxic|deadly|venom|migrat|light-years'),
};
final _terne = {
  'fr': _mots(r'famille des|\bgenre\b|synonym|décrite? (?:par|pour)|taxon|(?:nom|terme|mot)\b[^.]{0,40}(?:vient|provient|dérive|signifie)|étymolog|connue?s? sous|surnomm|désignation|\bnée?s? |\bmort[e]? (?:le|en|à)|fils de|fille de|(?:ses|des) études|par exemple|également|par ailleurs|homonym'),
  'en': _mots(r'\bfamily\b|\bgenus\b|synonym|described by|taxon|name (?:comes|derives|means)|etymolog|known as|nickname|\bborn\b|\bdied\b|son of|daughter of|studied|for example|also\b'),
};
// une phrase qui s'appuie sur la précédente ne se sort pas de sa place
final _dependante = {
  'fr': _mots(r'^(?:Ce(?:t|tte|s|la|lui|lle|ux|lles)?\b|C[’' "'" r']|Cependant|Toutefois|Néanmoins|Mais\b|Ainsi|Aussi\b|En effet|En revanche|De plus|En outre|Par (?:contre|ailleurs|conséquent)|Du fait|Donc|Puis\b|Ensuite|Enfin|Or\b|On en|Leurs?\b|Son\b|Sa\b|Ses\b|Il en\b|Elle en\b|Certain|D[’' "'" r']autres|Lors de ce|À ce|Comme son nom|Parmi (?:eux|elles)|Les deux|Tou(?:s|tes)\b)'),
  'en': _mots(r'^(?:Th(?:is|ese|ose|at|us|ey|eir)\b|However|Although|But\b|Therefore|In addition|Moreover|Furthermore|Then\b|Later|Finally|Its\b|His\b|Her\b|Some\b|Other|Both\b|Among them|As its name)'),
};
final _pronom = {
  'fr': _mots(r'\b(?:il|elle|ils|elles)\b|^On l[’' "'" r'ea]|^L[’' "'" r'](?:espèce|envergure)', casse: false),
  'en': _mots(r'\b(?:he|she|it|they)\b', casse: false),
};

// après « Sa fille Irène est chimiste », le « elle » suivant n'est peut-être plus la carte
final _autrePersonne = RegExp(r'(?<!\p{L})(?:père|mère|fils|fille|frère|sœur|(?<!les )(?<!futur )époux|épouse|mari|élève|father|mother|(?:his|her) son|daughter|brother|sister|husband|wife|student)(?!\p{L})', unicode: true, caseSensitive: false);

// page d'homonymie : une liste, pas la carte
final _homonymie = RegExp(r'peut (?:désigner|faire référence)|peuvent désigner|may (?:also )?refer to|puede referirse|pode referir|può riferirsi|steht für:|kan verwijzen', caseSensitive: false);

const int _tailleEssentiel = 260;

/// Faux pour un texte vide ou une page d'homonymie.
bool enBrefPossible(String texte) => texte.trim().isNotEmpty && !_homonymie.hasMatch(phrasesDe(texte).first);

/// [texte] : début de l'article. [nom] : nom de la carte. L'essentiel (une ou deux phrases), puis la suite en petits paragraphes.
Bref resumerEnBref(String texte, {String langue = 'fr', String? nom}) {
  final brutes = phrasesDe(texte);
  if (brutes.isEmpty || _homonymie.hasMatch(brutes.first)) return (essentiel: '', suite: const []);
  final def = _definition(brutes.first, langue), reste = [for (final x in brutes.skip(1)) _propre(x)];

  // le nom entier, ou son dernier grand mot (« Curie »), même au pluriel
  final mot = nom == null || nom.isEmpty ? null : (nom.split(RegExp(r'[\s-]')).where((m) => m.length > 3).lastOrNull ?? nom);
  final nomSeul = mot == null ? null : RegExp(
      // « vaccination » : « le premier vaccin » en parle aussi
      mot.length >= 10 && !nom!.contains(' ') ? '(?<!\\p{L})${RegExp.escape(mot.substring(0, mot.length - 5))}' : '(?<!\\p{L})${RegExp.escape(mot)}s?(?!\\p{L})', unicode: true, caseSensitive: false);

  bool parleDeLaCarte(int i) {
    final x = reste[i];
    if (nomSeul != null && nomSeul.hasMatch(x)) return true;
    // « il » ou « elle » : seulement si toutes les phrases d'avant parlent déjà de la carte
    if (!(_pronom[langue]?.hasMatch(x) ?? true)) return false;
    return i == 0 || (parleDeLaCarte(i - 1) && !_autrePersonne.hasMatch(reste[i - 1]));
  }

  double note(int i) {
    final x = reste[i];
    if (_long(x) < 18 || _long(def) + _long(x) > _tailleEssentiel || !RegExp(r'[.!?…।؟。！？"»”]$').hasMatch(x)) return -9;
    if (_dependante[langue]?.hasMatch(x) ?? false) return -9;
    if (i + 1 < reste.length && (_dependante[langue]?.hasMatch(reste[i + 1]) ?? false) && i > 0) return -9; // la suivante perdrait son sens
    if (!parleDeLaCarte(i)) return -9;
    var n = -.12 * i;
    if (_fort[langue]?.hasMatch(x) ?? x.contains('Nobel')) n += 3;
    if (_utile[langue]?.hasMatch(x) ?? false) n += 2;
    if (RegExp(r'\bpremi[eè]re?\b|\bseule?\b|(?:le|la) plus |\bfirst\b|\bonly\b').hasMatch(x) && n > 2) n += .8;
    if (RegExp(r'\d').hasMatch(x)) n += .5;
    if (_terne[langue]?.hasMatch(x) ?? false) n -= 2.6;
    return n;
  }

  int? choisie;
  var mieux = 1.2;
  for (var i = 0; i < reste.length; i++) {
    final n = note(i);
    if (n > mieux) (mieux, choisie) = (n, i);
  }
  // définition trop maigre et rien de marquant : la phrase suivante, si elle tient debout toute seule
  if (choisie == null && _long(def) < 90 && reste.isNotEmpty && note(0) > -2) choisie = 0;

  final essentiel = choisie == null ? def : _colle(def, reste[choisie]);
  final suite = [
    for (final (i, x) in reste.indexed)
      if (i != choisie && !_dejaDit(x, essentiel)) x
  ];
  return (essentiel: essentiel, suite: _paragraphes(suite));
}

String _colle(String a, String b) => _serre(a) ? '$a$b' : '$a $b';

/// Vrai si presque tous les mots de [x] sont déjà dans [y].
bool _dejaDit(String x, String y) {
  Set<String> mots(String t) => {for (final m in RegExp(r'[\p{L}\d]{4,}', unicode: true).allMatches(t.toLowerCase())) m[0]!};
  final a = mots(x), b = mots(y);
  return a.length >= 3 && a.where(b.contains).length / a.length >= .8;
}

List<String> _paragraphes(List<String> phrases) {
  final l = <String>[];
  for (final x in phrases) {
    l.isNotEmpty && l.last.length + x.length < 240 ? l.last = _colle(l.last, x) : l.add(x);
  }
  return l;
}

/// Le cadre : l'essentiel en grand sur la couleur de la catégorie, puis la suite, qui s'ouvre avec un bouton.
class CadreEnBref extends StatefulWidget {
  final String? texte; // null : en train d'arriver
  final bool traduit;
  final Color couleur;
  final String langue;
  final String? nom;
  final bool ouvert;
  const CadreEnBref({super.key, required this.texte, this.traduit = false, required this.couleur, this.langue = 'fr', this.nom, this.ouvert = false});

  @override
  State<CadreEnBref> createState() => _CadreEnBrefState();
}

class _CadreEnBrefState extends State<CadreEnBref> {
  late bool _ouvert = widget.ouvert;
  late Bref? _bref = _calculer();

  Bref? _calculer() => widget.texte == null ? null : resumerEnBref(widget.texte!, langue: widget.langue, nom: widget.nom);

  @override
  void didUpdateWidget(CadreEnBref avant) {
    super.didUpdateWidget(avant);
    if (avant.texte != widget.texte) _bref = _calculer();
  }

  @override
  Widget build(BuildContext context) {
    final p = palette(context), k = widget.couleur, b = _bref;
    final sombre = Theme.of(context).brightness == Brightness.dark;
    final accent = sombre ? Color.lerp(k, Colors.white, .40)! : Color.lerp(k, Colors.black, .42)!;
    final style = police(policeTexte, taille: 15.5, couleur: p.texte, hauteur: 1.5);
    final n = _long(b?.essentiel ?? '');
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(color: p.carte, borderRadius: BorderRadius.circular(22)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Container(
          padding: const EdgeInsets.fromLTRB(20, 17, 20, 19),
          decoration: BoxDecoration(
              gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [k.withValues(alpha: .30), k.withValues(alpha: .12)])),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('En bref'), style: police(policeTexte, taille: 13.5, graisse: FontWeight.w800, couleur: accent)),
            const SizedBox(height: 8),
            if (b == null)
              const Center(child: Padding(padding: EdgeInsets.all(10), child: SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2.5))))
            else
              Text(b.essentiel, style: police(policeTitres, taille: n < 130 ? 20 : (n < 200 ? 18.5 : (n < 300 ? 17 : 15.5)), graisse: FontWeight.w700, couleur: p.texte, hauteur: 1.3)),
          ]),
        ),
        if (b != null)
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 14, 20, 14),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              if (b.suite.isNotEmpty) LayoutBuilder(builder: (context, c) => _suite(context, b.suite, style, accent, c.maxWidth)),
              Text(tr(widget.traduit ? 'Wikipédia, traduit par ton téléphone' : 'D’après Wikipédia'),
                  textAlign: TextAlign.center, style: police(policeTexte, taille: 11.5, couleur: p.texteDiscret)),
            ]),
          ),
      ]),
    );
  }

  Widget _suite(BuildContext context, List<String> l, TextStyle style, Color accent, double largeur) {
    final m = TextPainter(
        text: TextSpan(text: l.join('\n'), style: style), textDirection: Directionality.of(context), textScaler: MediaQuery.textScalerOf(context), maxLines: 4)
      ..layout(maxWidth: largeur);
    final longue = m.didExceedMaxLines; // quatre lignes ou moins : tout se lit, pas de bouton
    m.dispose();
    final tout = _ouvert || !longue;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      AnimatedSize(
        duration: MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 260),
        curve: Curves.easeOutCubic,
        alignment: Alignment.topCenter,
        child: tout
            ? Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                for (final (i, x) in l.indexed) Padding(padding: EdgeInsets.only(top: i == 0 ? 0 : 10), child: Text(x, style: style)),
              ])
            : ExcludeSemantics(
                child: ShaderMask(
                  blendMode: BlendMode.dstIn,
                  shaderCallback: (r) => const LinearGradient(
                      begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Colors.black, Colors.black, Colors.transparent], stops: [0, .45, 1]).createShader(r),
                  child: Text(l.join(' '), maxLines: 3, style: style),
                ),
              ),
      ),
      if (longue) ...[
        const SizedBox(height: 12),
        Material(
          color: widget.couleur.withValues(alpha: .16),
          borderRadius: BorderRadius.circular(99),
          child: InkWell(
            borderRadius: BorderRadius.circular(99),
            onTap: () => setState(() => _ouvert = !_ouvert),
            child: Container(
              constraints: const BoxConstraints(minHeight: 46),
              alignment: Alignment.center,
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Flexible(child: Text(tr(_ouvert ? 'Voir moins' : 'Lire la suite'), style: police(policeTexte, taille: 14.5, graisse: FontWeight.w800, couleur: accent))),
                const SizedBox(width: 4),
                Icon(_ouvert ? Icons.expand_less_rounded : Icons.expand_more_rounded, size: 21, color: accent),
              ]),
            ),
          ),
        ),
      ],
      const SizedBox(height: 10),
    ]);
  }
}
