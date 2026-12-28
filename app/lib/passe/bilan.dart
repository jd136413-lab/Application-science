// Le résumé d'un événement passé (28/12/2026) : ce qui s'est vraiment produit.
//
// Une page n'a pas de modèle figé : c'est une suite de MORCEAUX (étapes, vote, note, prix, score, courbe…) choisis par
// celui qui écrit le résumé, selon ce que CET événement a à montrer. Liste des formes et consigne : agent/bilans.py.
// Rangé dans la colonne « blocs » de upcoming_events, comme un bloc de clé « bilan » : les versions de l'appli qui ne
// le connaissent pas affichent simplement son texte.
//
// Lecture prudente : un morceau vide, incomplet ou d'une forme inconnue ne casse jamais la page.

enum Ton { bon, moyen, mauvais, neutre }

Ton lireTon(Object? v) => switch ('$v') { 'bon' => Ton.bon, 'moyen' => Ton.moyen, 'mauvais' => Ton.mauvais, _ => Ton.neutre };

String _t(Object? v) => v == null || v is Map || v is List ? '' : v.toString().trim();

double? _n(Object? v) {
  final n = v is num ? v.toDouble() : double.tryParse(_t(v).replaceAll(',', '.'));
  return n == null || !n.isFinite ? null : n;
}

DateTime? _jour(Object? v) {
  final d = DateTime.tryParse(_t(v));
  return d == null ? null : DateTime.utc(d.year, d.month, d.day);
}

/// Un élément d'un morceau. Selon la forme, seuls certains champs servent.
class ElementBilan {
  /// Nom ou titre, détail, valeur écrite (« 11,2 % »).
  final String titre, detail, valeur;

  /// Valeur chiffrée (barres, parts, courbe, repère de jauge).
  final double? nombre;

  /// fait, ici, attente, rate (étapes) ; oui, non, attente, info (liste).
  final String etat;
  final Ton ton;
  final List<String> lignes;
  final bool fort;
  const ElementBilan({
    this.titre = '',
    this.detail = '',
    this.valeur = '',
    this.nombre,
    this.etat = '',
    this.ton = Ton.neutre,
    this.lignes = const [],
    this.fort = false,
  });

  factory ElementBilan.lire(Object? j) {
    if (j is! Map) return ElementBilan(titre: _t(j));
    return ElementBilan(
      titre: _t(j['t']),
      detail: _t(j['d']),
      valeur: _t(j['v']),
      nombre: _n(j['n']),
      etat: _t(j['e']),
      ton: lireTon(j['ton']),
      lignes: [for (final x in (j['l'] is List ? j['l'] as List : const [])) if (_t(x).isNotEmpty) _t(x)],
      fort: j['fort'] == true,
    );
  }

  bool get vide => titre.isEmpty && detail.isEmpty && valeur.isEmpty && lignes.isEmpty;
}

class Morceau {
  final String forme, titre, texte, unite;
  final List<ElementBilan> elements;
  final double? min, max, nombre;
  final String valeur;
  final Ton ton;
  const Morceau(this.forme,
      {this.titre = '',
      this.texte = '',
      this.unite = '',
      this.elements = const [],
      this.min,
      this.max,
      this.nombre,
      this.valeur = '',
      this.ton = Ton.neutre});

  static const formes = {
    'etapes', 'liste', 'fiche', 'chiffres', 'barres', 'parts', 'colonnes', 'classement', 'score', 'jauge', 'courbe',
    'texte', 'citation', 'personnes', 'lieux', 'alerte', 'mots', //
  };

  /// null si le morceau n'a rien à montrer. Un morceau dont les données ne vont pas avec sa forme (parts sans nombres,
  /// courbe d'un seul point, forme d'une version plus récente) devient une fiche ou un texte, jamais un trou.
  static Morceau? lire(Object? j) {
    if (j is! Map) return null;
    var forme = _t(j['forme']);
    var elements = [
      for (final x in (j['items'] is List ? j['items'] as List : const [])) ElementBilan.lire(x),
    ].where((e) => !e.vide).toList();
    final texte = _t(j['d']), valeur = _t(j['v']);
    final min = _n(j['min']) ?? 0, max = _n(j['max']), nombre = _n(j['n']);
    List<ElementBilan> chiffres() => [for (final e in elements) if (e.nombre != null) e];
    final chiffree = switch (forme) {
      'barres' => chiffres().length == elements.length && elements.length >= 2 && elements.every((e) => e.nombre! >= 0),
      'parts' => chiffres().length == elements.length &&
          elements.length >= 2 &&
          elements.every((e) => e.nombre! >= 0) &&
          elements.fold(0.0, (s, e) => s + e.nombre!) > 0,
      'courbe' => chiffres().length == elements.length && elements.length >= 3,
      'jauge' => nombre != null && max != null && max > min && nombre >= min && nombre <= max && valeur.isNotEmpty,
      'score' => elements.length == 2 && elements.every((e) => e.valeur.isNotEmpty && e.titre.isNotEmpty),
      _ => true,
    };
    if (!chiffree) {
      if (forme == 'jauge') {
        elements = [ElementBilan(valeur: valeur, detail: texte)];
        if (valeur.isEmpty && texte.isEmpty) return null;
        return Morceau(valeur.isEmpty ? 'texte' : 'chiffres', titre: _t(j['titre']), texte: valeur.isEmpty ? texte : '', elements: elements);
      }
      forme = 'fiche';
    }
    if (!formes.contains(forme)) forme = elements.isEmpty ? 'texte' : (elements.any((e) => e.valeur.isNotEmpty) ? 'fiche' : 'liste');
    final sansElements = forme == 'texte' || forme == 'citation' || forme == 'alerte' || forme == 'jauge';
    if (sansElements ? (texte.isEmpty && valeur.isEmpty) : elements.isEmpty) return null;
    return Morceau(forme,
        titre: _t(j['titre']),
        texte: texte,
        unite: _t(j['unite']),
        elements: elements,
        min: min,
        max: max,
        nombre: nombre,
        valeur: valeur,
        ton: lireTon(j['ton']));
  }
}

class SourceBilan {
  final String nom, url;
  const SourceBilan(this.nom, this.url);
}

class Bilan {
  /// Titre au passé, résumé en une ou deux phrases, étiquette (« Réussi », « Accord partiel », « Pas encore »).
  final String titre, resume, etiquette, lieu, dessin, suite;
  final Ton ton;
  final DateTime? date, fin;

  /// Date connue au jour près ? Sinon seulement le mois.
  final bool moisSeul;
  final List<Morceau> morceaux;
  final List<SourceBilan> sources;
  const Bilan({
    required this.titre,
    required this.resume,
    this.etiquette = '',
    this.lieu = '',
    this.dessin = '',
    this.suite = '',
    this.ton = Ton.neutre,
    this.date,
    this.fin,
    this.moisSeul = false,
    this.morceaux = const [],
    this.sources = const [],
  });

  /// Le bloc « bilan » d'une carte, ou null.
  static Bilan? dansBlocs(Object? blocs) {
    if (blocs is! List) return null;
    for (final b in blocs) {
      if (b is Map && b['cle'] == 'bilan') return Bilan.lire(b);
    }
    return null;
  }

  static Bilan? lire(Map j) {
    final titre = _t(j['titre']), resume = _t(j['texte']);
    if (titre.isEmpty || resume.isEmpty) return null;
    return Bilan(
      titre: titre,
      resume: resume,
      etiquette: _t(j['etiquette']),
      ton: lireTon(j['ton']),
      lieu: _t(j['lieu']),
      dessin: _t(j['dessin']),
      suite: _t(j['suite']),
      date: _jour(j['date']),
      fin: _jour(j['fin']),
      moisSeul: j['precision'] == 'mois',
      morceaux: [
        for (final x in (j['morceaux'] is List ? j['morceaux'] as List : const []))
          if (Morceau.lire(x) case final m?) m,
      ],
      sources: [
        for (final x in (j['sources'] is List ? j['sources'] as List : const []))
          if (x is Map && _t(x['nom']).isNotEmpty && _t(x['url']).startsWith('http')) SourceBilan(_t(x['nom']), _t(x['url'])),
      ],
    );
  }
}
