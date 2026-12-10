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


def _controler(liste, langue):
    """Scores de Whisper pour chaque fichier (1.0 partout si Whisper n'est pas installé à côté)."""
    import json
    py = "/tmp/fw/bin/python"
    if not os.path.exists(py):
        return {}
    f = os.path.join(os.path.dirname(liste[0]["wav"]), "controle.json")
    json.dump([{"wav": e["wav"], "texte": e["texte"]} for e in liste], open(f, "w", encoding="utf-8"), ensure_ascii=False)
    ici = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([py, os.path.join(ici, "controle_voix.py"), "--langue", langue, "--liste", f])
    if r.returncode:
        return {}
    return {e["wav"]: e["score"] for e in json.load(open(f, encoding="utf-8"))}


def lire(moteur: str, texte: str, sortie: str, langue: str = "en") -> None:
    nom, _, param = moteur.partition(":")
    if nom == "edge":
        import edge_tts
        mp3 = sortie.rsplit(".", 1)[0] + ".mp3"
        asyncio.run(edge_tts.Communicate(texte, param or "en-US-AndrewMultilingualNeural", rate="+6%").save(mp3))
        # 10/12 : les silences entre phrases d'Edge (≈ 1 s) sont ramenés à 0,3 s, rythme des vidéos courtes
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af",
                        "silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-45dB:stop_silence=0.3",
                        "-ar", "44100", "-ac", "1", sortie], check=True)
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
        phrases = [p.strip() for p in re.split(r"(?<=[.!?…])\s+", texte) if p.strip()]

        def generer(ph, graine):
            torch.manual_seed(graine)
            if langue == "en":
                return _CB.generate(ph, exaggeration=float(param or 0.55), cfg_weight=0.45)
            return _CB.generate(ph, language_id=langue, exaggeration=float(param or 0.55), cfg_weight=0.45)

        # 10/12 : chaque phrase est réécoutée par Whisper (controle_voix.py) ; une phrase où le modèle « délire »
        # (mots inventés, phrase qui continue, mot mal dit) ou trop longue est regénérée avec une autre graine.
        dossier = os.path.dirname(os.path.abspath(sortie))
        meilleures = {}                                   # i -> (score, onde)
        for tour in range(5):
            a_faire = [i for i in range(len(phrases)) if meilleures.get(i, (0,))[0] < 0.88]
            if not a_faire:
                break
            liste = []
            for i in a_faire:
                w = generer(phrases[i], 7 + 31 * tour)
                f = os.path.join(dossier, f"phrase_{i:02d}_{tour}.wav")
                torchaudio.save(f, w, _CB.sr)
                liste.append({"i": i, "wav": f, "texte": phrases[i], "duree": w.shape[1] / _CB.sr, "onde": None})
            scores = _controler(liste, langue)
            for e, w_i in zip(liste, a_faire):
                trop_long = e["duree"] > len(phrases[w_i]) / 11 + 1.2
                sc = scores.get(e["wav"], 1.0) - (0.5 if trop_long else 0)
                print(f"  phrase {w_i + 1}, essai {tour + 1} : score {sc:.2f} ({e['duree']:.1f} s)")
                if w_i not in meilleures or sc > meilleures[w_i][0]:
                    meilleures[w_i] = (sc, e["wav"])
        morceaux = []
        for i, ph in enumerate(phrases):
            w, sr = torchaudio.load(meilleures[i][1])
            morceaux += [w, torch.zeros(1, int(sr * (0.08 if ph.endswith("…") else 0.14)))]
        print("Voix : scores retenus", [round(meilleures[i][0], 2) for i in range(len(phrases))])
        torchaudio.save(sortie, torch.cat(morceaux, dim=1), sr)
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
