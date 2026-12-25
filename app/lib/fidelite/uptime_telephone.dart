// Le temps écoulé depuis l'allumage du téléphone, veille comprise. Changer l'heure ou la date n'y touche pas ; il ne
// repart de zéro qu'au redémarrage. Lu directement dans la bibliothèque du système (Android ou Linux).

import 'dart:ffi';
import 'dart:io';

final class _Instant extends Struct {
  @Long()
  external int secondes;
  @Long()
  external int nanos;
}

const int _horlogeDemarrage = 7; // CLOCK_BOOTTIME

final Duration? Function() _lire = _preparer();

Duration? Function() _preparer() {
  if (!Platform.isAndroid && !Platform.isLinux) return () => null;
  try {
    final c = Platform.isAndroid ? DynamicLibrary.open('libc.so') : DynamicLibrary.process();
    final lire = c.lookupFunction<Int Function(Int, Pointer<_Instant>), int Function(int, Pointer<_Instant>)>('clock_gettime');
    final reserver = c.lookupFunction<Pointer<_Instant> Function(Size), Pointer<_Instant> Function(int)>('malloc');
    final p = reserver(sizeOf<_Instant>()); // gardé tant que l'appli tourne
    if (p == nullptr) return () => null;
    return () => lire(_horlogeDemarrage, p) != 0 ? null : Duration(seconds: p.ref.secondes, microseconds: p.ref.nanos ~/ 1000);
  } catch (_) {
    return () => null;
  }
}

Duration? depuisDemarrage() => _lire();
