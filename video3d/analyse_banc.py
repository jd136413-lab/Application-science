"""Mesure, pour chaque voix du banc d'essai, si elle respecte la ponctuation (11/12/2026).

Whisper horodate chaque mot ; on mesure le silence après les mots suivis d'une virgule, d'un deux-points ou d'un
point dans le texte prévu, le débit (mots par minute) et la fidélité au texte (mots oubliés ou inventés).
python analyse_banc.py --dossier sorties/banc  →  sorties/banc/rapport.md
"""
import argparse
import difflib
import glob
import os
import re
import subprocess

import numpy as np
from faster_whisper import WhisperModel

from banc_voix_fr import TEXTE


def norm(m):
    return re.sub(r"[^\w']", "", m.lower())


def analyser(modele, chemin):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", chemin, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype="<i2").astype("float32") / 32768
    segs, _ = modele.transcribe(audio, language="fr", word_timestamps=True)
    mots = [w for s in segs for w in s.words]
    prevus = TEXTE.split()
    signe_apres = {}                      # index du mot prévu → signe de ponctuation qui le suit
    for i, m in enumerate(prevus):
        if m[-1] in ",;:.!?":
            signe_apres[i] = m[-1]
        elif i + 1 < len(prevus) and prevus[i + 1] in (":", ";"):
            signe_apres[i] = prevus[i + 1]
    pv = [norm(m) for m in prevus if norm(m)]
    idx_prevus = [i for i, m in enumerate(prevus) if norm(m)]
    en = [norm(w.word) for w in mots]
    sm = difflib.SequenceMatcher(a=pv, b=en, autojunk=False)
    pauses = {",": [], ":": [], ".": [], "sans": []}
    for bloc in sm.get_matching_blocks():
        for k in range(bloc.size):
            ia, ib = bloc.a + k, bloc.b + k
            if ib + 1 >= len(mots):
                continue
            ecart = max(0.0, mots[ib + 1].start - mots[ib].end)
            s = signe_apres.get(idx_prevus[ia])
            pauses[{",": ",", ";": ":", ":": ":", ".": ".", "!": ".", "?": "."}.get(s, "sans")].append(ecart)
    duree = (mots[-1].end - mots[0].start) if mots else 0
    fidel = sm.ratio()
    moy = {k: (sum(v) / len(v) if v else float("nan")) for k, v in pauses.items()}
    return {"duree": duree, "mpm": 60 * len(mots) / duree if duree else 0, "fidelite": fidel, "pauses": moy,
            "entendu": " ".join(w.word.strip() for w in mots)}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", default="sorties/banc")
    x = a.parse_args()
    modele = WhisperModel("small", device="cpu", compute_type="int8")
    lignes = ["# Banc d'essai des voix françaises", "",
              "Pauses moyennes mesurées (secondes) après chaque signe du texte prévu. Un narrateur naturel fait "
              "environ 0,2-0,4 s après une virgule, 0,3-0,5 s après deux-points et 0,5-0,8 s après un point, "
              "et presque rien entre les autres mots.", "",
              "| Voix | Durée | Mots/min | Fidélité au texte | après « , » | après « : » | après « . » | entre mots |",
              "|---|---|---|---|---|---|---|---|"]
    details = []
    for f in sorted(glob.glob(os.path.join(x.dossier, "**", "*.wav"), recursive=True)):
        try:
            r = analyser(modele, f)
        except Exception as e:
            details.append(f"- {os.path.basename(f)} : analyse impossible ({e})")
            continue
        p = r["pauses"]
        nom = os.path.relpath(f, x.dossier)
        lignes.append(f"| {nom} | {r['duree']:.1f} s | {r['mpm']:.0f} | {r['fidelite']:.2f} | {p[',']:.2f} | {p[':']:.2f} | "
                      f"{p['.']:.2f} | {p['sans']:.2f} |")
        details.append(f"- **{nom}** entendu : {r['entendu']}")
    open(os.path.join(x.dossier, "rapport.md"), "w", encoding="utf-8").write(
        "\n".join(lignes + ["", "## Ce que Whisper a entendu", ""] + details) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
