import 'package:archive/archive.dart' show GZipDecoder;

Future<List<int>> degonfler(List<int> gz) async => GZipDecoder().decodeBytes(gz);
