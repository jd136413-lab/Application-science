import 'dart:js_interop';
import 'dart:typed_data';

import 'package:archive/archive.dart' show GZipDecoder;

@JS('Blob')
extension type _Blob._(JSObject _) implements JSObject {
  external factory _Blob(JSArray<JSAny> morceaux);
  external _Flux stream();
}

extension type _Flux._(JSObject _) implements JSObject {
  external _Flux pipeThrough(JSObject transformation);
}

@JS('DecompressionStream')
extension type _Degonfleur._(JSObject _) implements JSObject {
  external factory _Degonfleur(String format);
}

@JS('Response')
extension type _Reponse._(JSObject _) implements JSObject {
  external factory _Reponse(JSObject corps);
  external JSPromise<JSArrayBuffer> arrayBuffer();
}

Future<List<int>> degonfler(List<int> gz) async {
  try {
    final flux = _Blob([Uint8List.fromList(gz).toJS as JSAny].toJS).stream().pipeThrough(_Degonfleur('gzip'));
    return (await _Reponse(flux).arrayBuffer().toDart).toDart.asUint8List();
  } catch (_) {
    return GZipDecoder().decodeBytes(gz); // navigateur ancien
  }
}
