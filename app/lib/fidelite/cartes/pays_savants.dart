// Pays des savants dans la langue de l'app, sans connexion : les pays d'aujourd'hui viennent de pays_noms.dart, les États
// disparus les plus fréquents sont écrits ici. Le reste est lu en ligne à l'ouverture de la carte (noms Wikidata).

import '../../pays_noms.dart';

/// Pays d'aujourd'hui dont le nom anglais des cartes n'est pas celui de pays_noms.dart.
const Map<String, String> _autresNoms = {
  'Kingdom of the Netherlands': 'NL', "People's Republic of China": 'CN', 'Kingdom of Denmark': 'DK', 'Turkey': 'TR',
  'Czech Republic': 'CZ', 'Republic of Ireland': 'IE', 'Palestine': 'PS', 'Myanmar': 'MM', 'Bosnia and Herzegovina': 'BA',
  'Ivory Coast': 'CI', 'Hong Kong': 'HK', 'The Gambia': 'GM', 'The Bahamas': 'BS', 'Trinidad and Tobago': 'TT',
  'Republic of the Congo': 'CG', 'Democratic Republic of the Congo': 'CD',
};

/// États disparus, dans l'ordre : es pt de it nl pl ru uk tr ar hi bn ur zh ja ko id vi.
const List<String> _langues = [
  'es', 'pt', 'de', 'it', 'nl', 'pl', 'ru', 'uk', 'tr', 'ar', 'hi', 'bn', 'ur', 'zh', 'ja', 'ko', 'id', 'vi', //
];
const Map<String, String> _disparus = {
  'Soviet Union':
      'Unión Soviética|União Soviética|Sowjetunion|Unione Sovietica|Sovjet-Unie|ZSRR|СССР|СРСР|Sovyetler Birliği|الاتحاد السوفيتي|सोवियत संघ|সোভিয়েত ইউনিয়ন|سوویت یونین|苏联|ソビエト連邦|소련|Uni Soviet|Liên Xô',
  'United Kingdom of Great Britain and Ireland':
      'Reino Unido de Gran Bretaña e Irlanda|Reino Unido da Grã-Bretanha e Irlanda|Vereinigtes Königreich Großbritannien und Irland|Regno Unito di Gran Bretagna e Irlanda|Verenigd Koninkrijk van Groot-Brittannië en Ierland|Zjednoczone Królestwo Wielkiej Brytanii i Irlandii|Соединённое Королевство Великобритании и Ирландии|Сполучене Королівство Великої Британії та Ірландії|Büyük Britanya ve İrlanda Birleşik Krallığı|المملكة المتحدة لبريطانيا العظمى وأيرلندا|ग्रेट ब्रिटेन और आयरलैंड का यूनाइटेड किंगडम|গ্রেট ব্রিটেন ও আয়ারল্যান্ডের যুক্তরাজ্য|مملکت متحدہ برطانیہ عظمی و آئرلینڈ|大不列颠及爱尔兰联合王国|グレートブリテン及びアイルランド連合王国|그레이트브리튼 아일랜드 연합왕국|Britania Raya dan Irlandia|Vương quốc Liên hiệp Anh và Ireland',
  'Russian Empire':
      'Imperio ruso|Império Russo|Russisches Kaiserreich|Impero russo|Keizerrijk Rusland|Imperium Rosyjskie|Российская империя|Російська імперія|Rus İmparatorluğu|الإمبراطورية الروسية|रूसी साम्राज्य|রুশ সাম্রাজ্য|سلطنت روس|俄罗斯帝国|ロシア帝国|러시아 제국|Kekaisaran Rusia|Đế quốc Nga',
  'Kingdom of Italy':
      'Reino de Italia|Reino da Itália|Königreich Italien|Regno d’Italia|Koninkrijk Italië|Królestwo Włoch|Королевство Италия|Королівство Італія|İtalya Krallığı|مملكة إيطاليا|इटली साम्राज्य|ইতালি রাজ্য|مملکت اطالیہ|意大利王国|イタリア王国|이탈리아 왕국|Kerajaan Italia|Vương quốc Ý',
  'Kingdom of Great Britain':
      'Reino de Gran Bretaña|Reino da Grã-Bretanha|Königreich Großbritannien|Regno di Gran Bretagna|Koninkrijk Groot-Brittannië|Królestwo Wielkiej Brytanii|Королевство Великобритания|Королівство Велика Британія|Büyük Britanya Krallığı|مملكة بريطانيا العظمى|ग्रेट ब्रिटेन राजशाही|গ্রেট ব্রিটেন রাজ্য|مملکت برطانیہ عظمی|大不列颠王国|グレートブリテン王国|그레이트브리튼 왕국|Kerajaan Britania Raya|Vương quốc Đại Anh',
  'German Reich':
      'Imperio alemán|Reich alemão|Deutsches Reich|Reich tedesco|Duitse Rijk|Rzesza Niemiecka|Германский рейх|Німецький рейх|Alman Reich’ı|الرايخ الألماني|जर्मन राइख|জার্মান রাইখ|جرمن رائخ|德意志国|ドイツ国|독일국|Reich Jerman|Đế chế Đức',
  'Kingdom of Prussia':
      'Reino de Prusia|Reino da Prússia|Königreich Preußen|Regno di Prussia|Koninkrijk Pruisen|Królestwo Prus|Королевство Пруссия|Королівство Пруссія|Prusya Krallığı|مملكة بروسيا|प्रशिया राजशाही|প্রুশিয়া রাজ্য|مملکت پروشیا|普鲁士王国|プロイセン王国|프로이센 왕국|Kerajaan Prusia|Vương quốc Phổ',
  'Empire of Japan':
      'Imperio del Japón|Império do Japão|Japanisches Kaiserreich|Impero giapponese|Japanse Keizerrijk|Cesarstwo Japonii|Японская империя|Японська імперія|Japon İmparatorluğu|إمبراطورية اليابان|जापानी साम्राज्य|জাপান সাম্রাজ্য|سلطنت جاپان|大日本帝国|大日本帝国|일본 제국|Kekaisaran Jepang|Đế quốc Nhật Bản',
  'British Raj':
      'Raj británico|Índia britânica|Britisch-Indien|India britannica|Brits-Indië|Indie Brytyjskie|Британская Индия|Британська Індія|Britanya Hindistanı|الراج البريطاني|ब्रिटिश राज|ব্রিটিশ রাজ|برطانوی راج|英属印度|イギリス領インド帝国|영국령 인도 제국|Kemaharajaan Britania|Ấn Độ thuộc Anh',
  'Czechoslovakia':
      'Checoslovaquia|Tchecoslováquia|Tschechoslowakei|Cecoslovacchia|Tsjecho-Slowakije|Czechosłowacja|Чехословакия|Чехословаччина|Çekoslovakya|تشيكوسلوفاكيا|चेकोस्लोवाकिया|চেকোস্লোভাকিয়া|چیکوسلوواکیہ|捷克斯洛伐克|チェコスロバキア|체코슬로바키아|Cekoslowakia|Tiệp Khắc',
  'Austrian Empire':
      'Imperio austríaco|Império Austríaco|Kaisertum Österreich|Impero austriaco|Keizerrijk Oostenrijk|Cesarstwo Austriackie|Австрийская империя|Австрійська імперія|Avusturya İmparatorluğu|الإمبراطورية النمساوية|ऑस्ट्रियाई साम्राज्य|অস্ট্রীয় সাম্রাজ্য|آسٹریائی سلطنت|奥地利帝国|オーストリア帝国|오스트리아 제국|Kekaisaran Austria|Đế quốc Áo',
  'Austria–Hungary':
      'Imperio austrohúngaro|Áustria-Hungria|Österreich-Ungarn|Austria-Ungheria|Oostenrijk-Hongarije|Austro-Węgry|Австро-Венгрия|Австро-Угорщина|Avusturya-Macaristan|النمسا والمجر|ऑस्ट्रिया-हंगरी|অস্ট্রিয়া-হাঙ্গেরি|آسٹریا-مجارستان|奥匈帝国|オーストリア＝ハンガリー帝国|오스트리아-헝가리|Austria-Hungaria|Đế quốc Áo-Hung',
  'German Empire':
      'Imperio alemán|Império Alemão|Deutsches Kaiserreich|Impero tedesco|Duitse Keizerrijk|Cesarstwo Niemieckie|Германская империя|Німецька імперія|Alman İmparatorluğu|الإمبراطورية الألمانية|जर्मन साम्राज्य|জার্মান সাম্রাজ্য|جرمن سلطنت|德意志帝国|ドイツ帝国|독일 제국|Kekaisaran Jerman|Đế quốc Đức',
  'Ottoman Empire':
      'Imperio otomano|Império Otomano|Osmanisches Reich|Impero ottomano|Ottomaanse Rijk|Imperium Osmańskie|Османская империя|Османська імперія|Osmanlı İmparatorluğu|الدولة العثمانية|उस्मानी साम्राज्य|উসমানীয় সাম্রাজ্য|سلطنت عثمانیہ|奥斯曼帝国|オスマン帝国|오스만 제국|Kesultanan Utsmaniyah|Đế quốc Ottoman',
  'East Germany':
      'Alemania Oriental|Alemanha Oriental|DDR|Germania Est|DDR|NRD|ГДР|НДР|Doğu Almanya|ألمانيا الشرقية|पूर्वी जर्मनी|পূর্ব জার্মানি|مشرقی جرمنی|东德|東ドイツ|동독|Jerman Timur|Đông Đức',
  'Dutch Republic':
      'Provincias Unidas|Países Baixos Unidos|Republik der Vereinigten Niederlande|Province Unite|Republiek der Verenigde Nederlanden|Republika Zjednoczonych Prowincji|Республика Соединённых провинций|Республіка Сполучених провінцій|Hollanda Cumhuriyeti|الجمهورية الهولندية|डच गणराज्य|ওলন্দাজ প্রজাতন্ত্র|ڈچ جمہوریہ|荷兰共和国|ネーデルラント連邦共和国|네덜란드 공화국|Republik Belanda|Cộng hòa Hà Lan',
  'Kingdom of England':
      'Reino de Inglaterra|Reino da Inglaterra|Königreich England|Regno d’Inghilterra|Koninkrijk Engeland|Królestwo Anglii|Королевство Англия|Королівство Англія|İngiltere Krallığı|مملكة إنجلترا|इंग्लैंड राजशाही|ইংল্যান্ড রাজ্য|مملکت انگلستان|英格兰王国|イングランド王国|잉글랜드 왕국|Kerajaan Inggris|Vương quốc Anh',
  'Kingdom of France':
      'Reino de Francia|Reino da França|Königreich Frankreich|Regno di Francia|Koninkrijk Frankrijk|Królestwo Francji|Королевство Франция|Королівство Франція|Fransa Krallığı|مملكة فرنسا|फ़्रांस राजशाही|ফ্রান্স রাজ্য|مملکت فرانس|法兰西王国|フランス王国|프랑스 왕국|Kerajaan Prancis|Vương quốc Pháp',
};

final Map<String, String> _codes = {
  for (final e in (nomsPays['en'] ?? const <String, String>{}).entries) e.value: e.key,
  ..._autresNoms,
};

/// Nom d'un pays (donné en anglais) dans [langue] ; null s'il n'est pas connu ici.
String? paysDansLangue(String anglais, String langue) {
  final code = _codes[anglais];
  if (code != null) return nomsPays[langue]?[code];
  final i = _langues.indexOf(langue);
  return i < 0 ? null : _disparus[anglais]?.split('|')[i];
}
