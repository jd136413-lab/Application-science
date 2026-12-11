"""Pocket TTS (Kyutai) dans son propre environnement Python (11/12/2026).

Pocket TTS demande numpy ≥ 2, Chatterbox numpy < 2 : on ne peut pas les installer ensemble. voix.py appelle donc
ce petit script avec /tmp/pocket/bin/python (créé par le workflow) quand il existe.

  python voix_pocket.py --lang french_24l --voix estelle --texte-fichier t.txt --sortie brut.wav [--temp 0.5]
"""
import argparse
import wave

from pocket_tts import TTSModel

a = argparse.ArgumentParser()
a.add_argument("--lang", required=True)
a.add_argument("--voix", required=True)
a.add_argument("--texte-fichier", required=True)
a.add_argument("--sortie", required=True)
a.add_argument("--temp", type=float)
x = a.parse_args()

kw = {"temp": x.temp} if x.temp is not None else {}
tts = TTSModel.load_model(language=x.lang, **kw)
etat = tts.get_state_for_audio_prompt(x.voix)
audio = tts.generate_audio(etat, open(x.texte_fichier, encoding="utf-8").read())
with wave.open(x.sortie, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(tts.sample_rate)
    w.writeframes((audio.clamp(-1, 1).numpy() * 32767).astype("<i2").tobytes())
print(f"Pocket TTS : {audio.shape[-1] / tts.sample_rate:.1f} s ({x.lang}, voix {x.voix})")
