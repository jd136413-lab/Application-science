"""Voix off des vidéos 3D (anglais). Gratuit : modèles libres ou service gratuit, aucune clé.

  python voix.py essai  --sortie dossier            → un extrait par voix candidate (même texte)
  python voix.py lire   --moteur edge:en-US-AndrewMultilingualNeural --texte "…" --sortie f.wav

Moteurs :
  chatterbox[:exag]      modèle libre de Resemble AI (licence MIT), très naturel, sur processeur
  kokoro:<voix>          modèle libre Kokoro 82M (Apache 2.0), ex. am_michael, af_heart
  edge:<voix>            voix neuronales de Microsoft Edge (service gratuit, sans clé)
  pocket:<voix>          Pocket TTS de Kyutai (code MIT, poids CC BY 4.0), sur processeur, anglais et français

Réglages facultatifs après « @ », séparés par des virgules (11/12, voix jugée trop rapide et monotone) :
  edge:fr-FR-RemyMultilingualNeural@rate=-6%,pitch=-2Hz,pause=0.45
  chatterbox:0.7@cfg=0.3,pause=0.35,temp=0.8
  pocket:george@lang=french_24l,pause=0.45,temp=0.5
  tempo=0.95 (tous moteurs) : ralentit légèrement sans changer la hauteur de la voix
  pause = silence le plus long gardé entre deux phrases (secondes)
"""
import argparse
import asyncio
import os
import subprocess
import sys

# 11/12 : banc d'essai sur le vrai texte de la vidéo quasi-lune (4 premières phrases), en français et en anglais.
# (langue, nom du fichier, moteur, texte : « dit » = orthographe phonétique pour Edge, « texte » = orthographe normale)
CANDIDATS = [
    # 2e série (11/12) : débit ramené vers 175-195 mots/min (la 1re série mesurait 210-280 mots/min)
    ("fr", "fr-8-remy-lent", "edge:fr-FR-RemyMultilingualNeural@rate=-14%,pause=0.5", "dit"),
    ("fr", "fr-9-henri-lent", "edge:fr-FR-HenriNeural@rate=-12%,pause=0.5", "dit"),
    ("fr", "fr-10-kyutai-george-lent", "pocket:george@lang=french_24l,pause=0.5,tempo=0.8", "texte"),
    ("fr", "fr-11-kyutai-estelle-lent", "pocket:estelle@lang=french_24l,pause=0.5,tempo=0.78", "texte"),
    ("fr", "fr-12-kyutai-george-vivant", "pocket:george@lang=french_24l,pause=0.5,tempo=0.8,temp=0.7", "texte"),
    ("en", "en-7-chatterbox-expressif-lent", "chatterbox:0.7@cfg=0.25,pause=0.45,tempo=0.84", "dit"),
    ("en", "en-8-chatterbox-pose-lent", "chatterbox:0.5@cfg=0.3,pause=0.45,tempo=0.88", "dit"),
    ("en", "en-9-edge-andrew-lent", "edge:en-US-AndrewMultilingualNeural@rate=-12%,pause=0.5", "dit"),
    ("en", "en-10-edge-brian-lent", "edge:en-US-BrianMultilingualNeural@rate=-10%,pause=0.5", "dit"),
    ("en", "en-11-kyutai-marius-lent", "pocket:marius@lang=english,pause=0.5,tempo=0.8", "texte"),
]


def _texte_essai(langue: str, champ: str, n: int = 4) -> str:
    import json
    ici = os.path.dirname(os.path.abspath(__file__))
    sc = json.load(open(os.path.join(ici, "projets", f"asteroide-{langue}", "script.json"), encoding="utf-8"))
    return " ".join((p.get("dit", p["texte"]) if champ == "dit" else p["texte"]) for p in sc["plans"][:n])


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


def _options(param: str):
    """« george@lang=french_24l,pause=0.45 » → ("george", {"lang": "french_24l", "pause": "0.45"})."""
    base, _, reste = param.partition("@")
    o = {}
    for kv in filter(None, (x.strip() for x in reste.split(","))):
        k, _, v = kv.partition("=")
        o[k.strip()] = v.strip()
    return base, o


def _limiter_silences(entree: str, sortie: str, pause: float) -> None:
    """Silences entre phrases ramenés à « pause » secondes au plus (les respirations plus courtes restent)."""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", entree, "-af",
                    f"silenceremove=stop_periods=-1:stop_duration={pause}:stop_threshold=-45dB:stop_silence={pause}",
                    "-ar", "44100", "-ac", "1", sortie], check=True)


def lire(moteur: str, texte: str, sortie: str, langue: str = "en") -> None:
    nom, _, param = moteur.partition(":")
    param, o = _options(param)
    if nom == "edge":
        import edge_tts
        mp3 = sortie.rsplit(".", 1)[0] + ".mp3"
        asyncio.run(edge_tts.Communicate(texte, param or "en-US-AndrewMultilingualNeural", rate=o.get("rate", "+6%"),
                                         pitch=o.get("pitch", "+0Hz")).save(mp3))
        # 10/12 : les silences entre phrases d'Edge (≈ 1 s) sont ramenés à 0,3 s ; réglable (« pause ») depuis le 11/12
        _limiter_silences(mp3, sortie, float(o.get("pause", 0.3)))
    elif nom == "fichier":
        # 11/12 : voix déjà enregistrée (ex. Gemini TTS, palier gratuit limité : on ne la regénère pas).
        # fichier:<adresse https ou chemin>@pause=0.9 ; les silences plus longs que « pause » sont raccourcis.
        src = param if "://" in param else os.path.join(os.path.dirname(os.path.abspath(__file__)), param)
        if "://" in src:
            import urllib.request
            tmp = sortie + ".src.wav"
            urllib.request.urlretrieve(src, tmp)
            src = tmp
        _limiter_silences(src, sortie, float(o.get("pause", 0.9)))
    elif nom == "pocket":
        # 11/12 : Pocket TTS (Kyutai, laboratoire français) : tout le texte d'un coup, intonation suivie d'une phrase
        # à l'autre. Voix prédéfinies (sans clonage) : george, paul, michael, charles, marius, javert, estelle…
        # Lancé dans son propre environnement (voix_pocket.py) : ses bibliothèques ne s'entendent pas avec Chatterbox.
        lang = o.get("lang", "french_24l" if langue == "fr" else "english")
        ici = os.path.dirname(os.path.abspath(__file__))
        py = "/tmp/pocket/bin/python" if os.path.exists("/tmp/pocket/bin/python") else sys.executable
        f_texte, brut = sortie + ".txt", sortie + ".brut.wav"
        open(f_texte, "w", encoding="utf-8").write(texte)
        subprocess.run([py, os.path.join(ici, "voix_pocket.py"), "--lang", lang,
                        "--voix", param or ("estelle" if langue == "fr" else "george"),
                        "--texte-fichier", f_texte, "--sortie", brut] + (["--temp", o["temp"]] if "temp" in o else []),
                       check=True)
        _limiter_silences(brut, sortie, float(o.get("pause", 0.45)))
        os.remove(brut)
        os.remove(f_texte)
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

        exag, cfg = float(param or 0.55), float(o.get("cfg", 0.45))
        extra = {"temperature": float(o["temp"])} if "temp" in o else {}

        def generer(ph, graine):
            torch.manual_seed(graine)
            if langue == "en":
                return _CB.generate(ph, exaggeration=exag, cfg_weight=cfg, **extra)
            return _CB.generate(ph, language_id=langue, exaggeration=exag, cfg_weight=cfg, **extra)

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
            pause = float(o.get("pause", 0.14))                 # 11/12 : réglable (0,14 s donnait un débit pressé)
            morceaux += [w, torch.zeros(1, int(sr * (pause * 0.6 if ph.endswith("…") else pause)))]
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
    # niveau sonore homogène (−16 LUFS, standard des réseaux) ; « tempo » ralentit sans changer la hauteur
    tmp = sortie + ".norm.wav"
    filtre = (f"atempo={float(o['tempo'])}," if "tempo" in o else "") + "loudnorm=I=-16:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sortie, "-af", filtre, "-ar", "44100", tmp], check=True)
    os.replace(tmp, sortie)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=["essai", "lire"])
    a.add_argument("--sortie", required=True)
    a.add_argument("--moteur")
    a.add_argument("--texte")
    a.add_argument("--langue", default="")
    x = a.parse_args()
    if x.action == "lire":
        lire(x.moteur, x.texte, x.sortie, x.langue or "en")
        return
    os.makedirs(x.sortie, exist_ok=True)
    for langue, nom, moteur, champ in CANDIDATS:
        if x.langue and langue != x.langue:
            continue
        f = os.path.join(x.sortie, f"{nom}.wav")
        try:
            lire(moteur, _texte_essai(langue, champ), f, langue)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-b:a", "160k", f[:-4] + ".mp3"], check=True)
            os.remove(f)
            print(f"✔ {nom}")
        except Exception as ex:                          # une voix en panne n'arrête pas les autres
            print(f"✖ {nom} : {ex.__class__.__name__} {str(ex)[:300]}", file=sys.stderr)

if __name__ == "__main__":
    main()
