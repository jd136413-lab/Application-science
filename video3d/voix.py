"""Voix off des vidéos 3D (anglais). Gratuit : modèles libres ou service gratuit, aucune clé.

  python voix.py essai  --sortie dossier            → un extrait par voix candidate (même texte)
  python voix.py lire   --moteur edge:en-US-AndrewMultilingualNeural --texte "…" --sortie f.wav

Moteurs :
  chatterbox[:exag]      modèle libre de Resemble AI (licence MIT), très naturel, sur processeur
  kokoro:<voix>          modèle libre Kokoro 82M (Apache 2.0), ex. am_michael, af_heart
  edge:<voix>            voix neuronales de Microsoft Edge (service gratuit, sans clé)
"""
import argparse
import asyncio
import os
import subprocess
import sys

ECHANTILLON = ("This tiny animal can turn its own cells into glass… and come back to life years later. "
               "Meet the tardigrade. Half a millimeter long, eight stubby legs, and almost impossible to kill.")

CANDIDATS = [
    ("1-chatterbox", "chatterbox:0.55"),
    ("2-edge-andrew", "edge:en-US-AndrewMultilingualNeural"),
    ("3-edge-brian", "edge:en-US-BrianMultilingualNeural"),
    ("4-kokoro-michael", "kokoro:am_michael"),
]


def lire(moteur: str, texte: str, sortie: str) -> None:
    nom, _, param = moteur.partition(":")
    if nom == "edge":
        import edge_tts
        mp3 = sortie.rsplit(".", 1)[0] + ".mp3"
        asyncio.run(edge_tts.Communicate(texte, param or "en-US-AndrewMultilingualNeural", rate="+6%").save(mp3))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "44100", "-ac", "1", sortie], check=True)
    elif nom == "chatterbox":
        import torchaudio
        from chatterbox.tts import ChatterboxTTS
        m = ChatterboxTTS.from_pretrained(device="cpu")
        wav = m.generate(texte, exaggeration=float(param or 0.55), cfg_weight=0.45)
        torchaudio.save(sortie, wav, m.sr)
    elif nom == "kokoro":
        import soundfile as sf
        from kokoro_onnx import Kokoro
        k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
        s, sr = k.create(texte, voice=param or "am_michael", speed=1.05, lang="en-us")
        sf.write(sortie, s, sr)
    else:
        raise SystemExit(f"moteur inconnu : {moteur}")
    # niveau sonore homogène (−16 LUFS, standard des réseaux)
    tmp = sortie + ".norm.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sortie, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "44100", tmp], check=True)
    os.replace(tmp, sortie)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=["essai", "lire"])
    a.add_argument("--sortie", required=True)
    a.add_argument("--moteur")
    a.add_argument("--texte")
    x = a.parse_args()
    if x.action == "lire":
        lire(x.moteur, x.texte, x.sortie)
        return
    os.makedirs(x.sortie, exist_ok=True)
    for nom, moteur in CANDIDATS:
        f = os.path.join(x.sortie, f"{nom}.wav")
        try:
            lire(moteur, ECHANTILLON, f)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-b:a", "160k", f[:-4] + ".mp3"], check=True)
            os.remove(f)
            print(f"✔ {nom}")
        except Exception as ex:                          # une voix en panne n'arrête pas les autres
            print(f"✖ {nom} : {ex.__class__.__name__} {str(ex)[:200]}", file=sys.stderr)


if __name__ == "__main__":
    main()
