"""Contrôle de la voix off (10/12/2026) : Whisper réécoute chaque phrase générée et la compare au texte voulu.

python controle_voix.py --langue fr --liste phrases.json   (liste de {"wav": chemin, "texte": phrase})
→ écrit pour chaque phrase un score de 0 à 1 (1 = Whisper entend exactement le texte) dans le même fichier.

Lancé avec le Python de Whisper (/tmp/fw), séparé de celui de la voix (leurs dépendances se gênent).
Sert à repérer les « délires » du modèle de voix : mots inventés, phrase qui continue, mot mal prononcé.
"""
import argparse
import difflib
import json
import re
import subprocess
import unicodedata

import numpy as np
from faster_whisper import WhisperModel

def mots(t):
    t = t.replace("kazi", "quasi")                       # orthographe phonétique soufflée à la voix française
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return [m for m in re.sub(r"[^a-z0-9' ]", " ", t.replace("-", " ")).split() if m]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--langue", required=True)
    a.add_argument("--liste", required=True)
    x = a.parse_args()
    liste = json.load(open(x.liste, encoding="utf-8"))
    modele = WhisperModel("small.en" if x.langue == "en" else "small", device="cpu", compute_type="int8")
    for e in liste:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", e["wav"], "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        segs, _ = modele.transcribe(audio, language=x.langue, beam_size=5)
        entendu = " ".join(s.text for s in segs)
        a_, b_ = mots(e["texte"]), mots(entendu)
        e["entendu"] = entendu.strip()
        e["score"] = round(difflib.SequenceMatcher(None, a_, b_).ratio(), 3)
        print(f"{e['score']:.2f}  {e['texte'][:60]}  →  {e['entendu'][:70]}")
    json.dump(liste, open(x.liste, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
