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


def lire(moteur: str, texte: str, sortie: str, langue: str = "en") -> None:
    nom, _, param = moteur.partition(":")
    if nom == "edge":
        import edge_tts
        mp3 = sortie.rsplit(".", 1)[0] + ".mp3"
        asyncio.run(edge_tts.Communicate(texte, param or "en-US-AndrewMultilingualNeural", rate="+6%").save(mp3))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "44100", "-ac", "1", sortie], check=True)
    elif nom == "chatterbox":
        # phrase par phrase (Chatterbox coupe parfois la fin des textes longs), puis recollage
        import re
        import torch
        import torchaudio
        global _CB
        if "_CB" not in globals():
            if langue == "en":
                from chatterbox.tts import ChatterboxTTS
                _CB = ChatterboxTTS.from_pretrained(device="cpu")
            else:                        # 10/12 : modèle multilingue (français, etc.), même famille de voix
                from chatterbox.mtl_tts import ChatterboxMultilingualTTS
                _CB = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        torch.manual_seed(7)
        phrases = [p.strip() for p in re.split(r"(?<=[.!?…])\s+", texte) if p.strip()]
        morceaux = []
        for ph in phrases:
            if langue == "en":
                w = _CB.generate(ph, exaggeration=float(param or 0.55), cfg_weight=0.45)
            else:
                w = _CB.generate(ph, language_id=langue, exaggeration=float(param or 0.55), cfg_weight=0.45)
            morceaux += [w, torch.zeros(1, int(_CB.sr * (0.08 if ph.endswith("…") else 0.14)))]
        torchaudio.save(sortie, torch.cat(morceaux, dim=1), _CB.sr)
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
