// « Mon musée » : poussière en continu, réserve d'un jour, achat d'emplacements, bonus de salle (23/12/2026).
import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/musee.dart';

final t0 = DateTime(2026, 12, 23, 8);

Collection _col(List<(String, int)> cartes) {
  final c = Collection();
  for (final (i, (album, r)) in cartes.indexed) {
    final x = CarteCollection({'q': 'c$i', 'fr': 'Carte $i', 'n': i}, album, r);
    c.cartes[x.id] = Possedee(x, '2026-12-23T08:00');
  }
  c.museeAvancer(t0);
  return c;
}

void main() {
  test('réglages cohérents : un gain par rareté, un prix par emplacement, toujours plus cher', () {
    expect(gainMusee.length, nomsRaretes.length);
    expect(prixEmplacements.length, emplacementsMusee - emplacementsOfferts);
    for (final l in [gainMusee, prixEmplacements, prixCarte]) {
      for (var k = 1; k < l.length; k++) {
        expect(l[k], greaterThan(l[k - 1]));
      }
    }
  });

  test('la poussière tombe en continu, et la réserve s’arrête après un jour', () {
    final c = _col([('vivant', 9), ('ciel', 6)]); // 10 + 7 = 17 par jour
    expect(c.museePoser(0, 'c0', t0), isTrue);
    expect(c.museePoser(1, 'c1', t0), isTrue);
    expect(c.museeParJour, 17);
    // en 12 heures, appelé souvent ou une seule fois : pareil
    for (var m = 1; m <= 720; m++) {
      c.museeAvancer(t0.add(Duration(minutes: m)));
    }
    expect(c.musee.reserve, closeTo(8.5, .001));
    expect(c.museeAvantPlein!.inMinutes, closeTo(720, 1));
    c.museeAvancer(t0.add(const Duration(days: 9)));
    expect(c.musee.reserve, closeTo(17, .001));
    expect(c.museeAvantPlein, Duration.zero);
    expect(c.museeRemplie, 1);
    // horloge reculée : rien de perdu, rien de gagné
    c.museeAvancer(t0);
    expect(c.musee.reserve, closeTo(17, .001));
    expect(c.museeRecolter(t0), 17);
    expect(c.poussiere, 17);
    expect(c.musee.places[0]!.rapporte, closeTo(10, .01));
  });

  test('la récolte garde la fraction pour la fois suivante', () {
    final c = _col([('vivant', 0)]);
    c.museePoser(0, 'c0', t0); // 1 par jour
    expect(c.museeRecolter(t0.add(const Duration(hours: 12))), 0);
    expect(c.museeRecolter(t0.add(const Duration(hours: 24))), 1);
  });

  test('bonus de 20 % pour 4 cartes de la même catégorie', () {
    final c = _col([for (var i = 0; i < 4; i++) ('vivant', 5), ('ciel', 5)])..poussiere = prixEmplacements[0];
    for (var k = 0; k < 3; k++) {
      c.museePoser(k, 'c$k', t0);
    }
    expect(c.museePoser(3, 'c3', t0), isFalse); // pas encore ouvert
    expect(c.museeOuvrir(), isTrue);
    expect(c.poussiere, 0);
    expect(c.museeOuvrir(), isFalse); // plus de poussière
    c.museePoser(3, 'c4', t0);
    expect(c.museeParJour, 24);
    c.museePoser(3, 'c3', t0);
    expect(c.museeParJour, closeTo(28.8, .001));
    // une carte déjà exposée change de place, sans double
    c.museePoser(0, 'c3', t0);
    expect(c.musee.places.whereType<Exposee>().map((x) => x.id).toSet().length, 4);
  });

  test('retirer une carte ne fait rien perdre de la réserve', () {
    final c = _col([('vivant', 9), ('ciel', 0)]);
    c.museePoser(0, 'c0', t0);
    c.museePoser(1, 'c1', t0);
    c.museeRetirer(0, t0.add(const Duration(hours: 24)));
    expect(c.musee.reserve, closeTo(11, .001));
    c.museeAvancer(t0.add(const Duration(hours: 48)));
    expect(c.musee.reserve, closeTo(11, .001));
  });

  test('« Remplir » choisit le mieux, bonus compris, et ne fait jamais moins bien', () {
    // 4 rares du vivant avec bonus (4 × 4 × 1,2 = 19,2) valent mieux que 3 rares et 1 très rare du ciel (17)
    final c = _col([for (var i = 0; i < 4; i++) ('vivant', 3), ('ciel', 4)])..poussiere = prixEmplacements[0];
    c.museeOuvrir();
    expect(c.museeRemplir(t0), isTrue);
    expect(c.museeParJour, closeTo(19.2, .001));
    expect(c.museeRemplir(t0), isFalse);
    // des Légendaires de catégories différentes passent avant un bonus sur des Communes
    final d = _col([for (var i = 0; i < 4; i++) ('vivant', 0), ('ciel', 9), ('savants', 9), ('matiere', 9), ('decouvertes', 9)])..poussiere = prixEmplacements[0];
    d.museeOuvrir();
    d.museeRemplir(t0);
    expect(d.museeParJour, 40);
  });

  test('enregistré et relu à l’identique ; une ancienne collection reçoit un musée vide', () {
    final c = _col([('vivant', 9), ('ciel', 2)])..poussiere = 500;
    c.museeOuvrir();
    c.museePoser(3, 'c0', t0);
    c.museeAvancer(t0.add(const Duration(hours: 6)));
    final r = Collection.depuisTexte(c.versTexte());
    expect(r.musee.ouverts, 4);
    expect(r.carteExposee(3)!.id, 'c0');
    expect(r.musee.reserve, closeTo(2.5, .001));
    r.museeAvancer(t0.add(const Duration(hours: 12)));
    expect(r.musee.reserve, closeTo(5, .001));
    final vieux = Collection.depuisTexte('{"v":1,"c":[],"po":3}');
    expect(vieux.musee.ouverts, emplacementsOfferts);
    expect(vieux.musee.nombre, 0);
  });

  test('une carte retirée du jeu garde sa place avec sa remplaçante', () {
    final c = _col([('vivant', 9)]);
    c.museePoser(0, 'c0', t0);
    c.remplacer(c.cartes['c0']!.carte, CarteCollection({'q': 'neuve', 'n': 5}, 'vivant', 9));
    expect(c.carteExposee(0)!.id, 'neuve');
  });
}
