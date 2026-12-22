// Infos des cartes (21/12/2026) : formules chimiques, masses, numéro des astéroïdes, sorte de découverte.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/collection.dart';
import 'package:novum/fidelite/cartes/infos_cartes.dart';
import 'package:novum/textes_traduits.dart';

void main() {
  test('composition des formules (indices, parenthèses, hydrates, charges)', () {
    expect(composition('H₂O'), {1: 2, 8: 1});
    expect(composition('SiO2'), {14: 1, 8: 2});
    expect(composition('Ca(OH)₂'), {20: 1, 8: 2, 1: 2});
    expect(composition('CuSO₄·5H₂O'), {29: 1, 16: 1, 8: 9, 1: 10});
    expect(composition('C₆H₁₂O₆'), {6: 6, 1: 12, 8: 6});
    expect(composition('NH₄⁺'), {7: 1, 1: 4});
    expect(composition('Co'), {27: 1});
    expect(composition('CO'), {6: 1, 8: 1});
    expect(composition('(C₂H₄)n'), isNull);
    expect(composition('R-OH'), isNull);
  });

  test('masse molaire', () {
    expect(masseMolaire(composition('H₂O')!), closeTo(18.015, 0.01));
    expect(masseMolaire(composition('SiO₂')!), closeTo(60.08, 0.01));
    expect(masseMolaire(composition('C₆H₁₂O₆')!), closeTo(180.16, 0.02));
    expect(massesAtomiques.length, 118);
  });

  test('formule écrite avec des petits chiffres', () {
    expect(formuleJolie('C6H12O6'), 'C₆H₁₂O₆');
    expect(formuleJolie('Ca(OH)2'), 'Ca(OH)₂');
    expect(formuleJolie('H₂O'), 'H₂O');
  });

  test('numéro officiel lu dans le nom', () {
    expect(numeroOfficiel(CarteCollection({'q': 'Q1', 'fr': '(433) Éros', 'en': '433 Eros'}, 'ciel', 0)), 433);
    expect(numeroOfficiel(CarteCollection({'q': 'Q2', 'fr': 'Sirius'}, 'ciel', 0)), isNull);
  });

  test('sorte de découverte selon le type', () {
    expect(sorteDecouverte('machine à vapeur'), SorteDecouverte.invention);
    expect(sorteDecouverte('théorème'), SorteDecouverte.idee);
    expect(sorteDecouverte('fossile'), SorteDecouverte.decouverte);
    expect(sorteDecouverte(null), SorteDecouverte.decouverte);
    // liste fermée du 22/12/2026
    expect(sorteDecouverte('Informatique'), SorteDecouverte.invention);
    expect(sorteDecouverte('Loi ou principe'), SorteDecouverte.idee);
    expect(sorteDecouverte('Objet ancien'), SorteDecouverte.decouverte);
  });

  test('métiers : retour au masculin puis accord dans chaque langue', () {
    expect(metierMasculin('physicienne'), 'physicien');
    expect(metierMasculin('inventrice'), 'inventeur');
    expect(metierMasculin('chercheuse'), 'chercheur');
    expect(metierMasculin('botaniste'), 'botaniste');
    expect(accordMetier('Physiker', 'de', femme: true), 'Physikerin');
    expect(accordMetier('Biologe', 'de', femme: true), 'Biologin');
    expect(accordMetier('Tierarzt', 'de', femme: true), 'Tierärztin');
    expect(accordMetier('ricercatore', 'it', femme: true), 'ricercatrice');
    expect(accordMetier('ingegnere', 'it', femme: true), 'ingegnera');
    expect(accordMetier('cirurgião', 'pt', femme: true), 'cirurgiã');
    expect(accordMetier('físico teórico', 'es', femme: true), 'física teórica');
    expect(accordMetier('investigador', 'es', femme: true), 'investigadora');
    expect(accordMetier('naturalista', 'es', femme: true), 'naturalista');
    expect(accordMetier('físico', 'es', femme: false), 'físico');
  });

  test('types et métiers de la liste fermée : traduits dans les 19 autres langues', () {
    final cles = {
      for (final l in File('traductions/cartes_types.txt').readAsLinesSync())
        if (l.startsWith('@ ')) l.substring(2),
    };
    expect(cles.length, greaterThan(140));
    for (final langue in textesTraduits.keys) {
      expect(cles.where((k) => (textesTraduits[langue]![k] ?? '').isEmpty), isEmpty, reason: langue);
    }
  });
}
