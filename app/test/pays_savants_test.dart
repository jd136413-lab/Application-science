import 'package:flutter_test/flutter_test.dart';
import 'package:novum/fidelite/cartes/pays_savants.dart';

void main() {
  const langues = ['es', 'pt', 'de', 'it', 'nl', 'pl', 'ru', 'uk', 'tr', 'ar', 'hi', 'bn', 'ur', 'zh', 'ja', 'ko', 'id', 'vi'];
  test('le pays des savants est connu dans toutes les langues, sans connexion', () {
    for (final l in langues) {
      for (final p in ['France', 'United States', 'Turkey', 'Kingdom of the Netherlands', 'Palestine', 'Soviet Union',
          'United Kingdom of Great Britain and Ireland', 'Austria–Hungary', 'Dutch Republic', 'Kingdom of France']) {
        expect(paysDansLangue(p, l), isNotNull, reason: '$p $l');
      }
    }
    expect(paysDansLangue('Soviet Union', 'vi'), 'Liên Xô');
    expect(paysDansLangue('Kingdom of Prussia', 'vi'), 'Vương quốc Phổ');
    expect(paysDansLangue('France', 'bn'), 'ফ্রান্স');
  });
}
