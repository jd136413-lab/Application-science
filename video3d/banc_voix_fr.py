"""Banc d'essai des voix françaises (11/12/2026).

Demande de Maxime : une voix française plus naturelle, gratuite, qui respecte les virgules et les pauses.
Chaque moteur lit le même texte (plein de virgules, de deux-points et de points), puis analyse.py mesure
les pauses réellement faites après chaque signe de ponctuation (Whisper, horodatage mot à mot).

python banc_voix_fr.py --moteur kyutai --sortie sorties/banc
Moteurs : edge, edge_virgules, kyutai, qwen3, chatterbox3, kokoro, gemini (si la clé GEMINI_API_KEY existe).
"""
import argparse
import asyncio
import os
import re
import subprocess
import sys
import wave

TEXTE = ("Dimanche soir, sous un ciel bien noir, jusqu'à cent étoiles filantes par heure. "
         "C'est la plus belle pluie d'étoiles filantes de l'année : les Géminides. "
         "Mais Mercure ne penche presque pas. Au fond de certains cratères, près des pôles, le Soleil ne se lève jamais. "
         "Dans cette ombre éternelle, il fait moins cent soixante-dix degrés.")

CONSIGNE = ("Voix masculine française, narrateur de documentaire scientifique pour les réseaux sociaux : chaleureuse, "
            "posée, naturelle et un peu enthousiaste, articulation nette, vraies pauses aux virgules et aux points.")

PAUSES = {",": 0.28, ";": 0.38, ":": 0.42, ".": 0.6, "!": 0.6, "?": 0.6}


def ecrire_wav(chemin, pcm, sr):
    import numpy as np
    pcm = np.clip(np.asarray(pcm, dtype="float32").reshape(-1), -1, 1)
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(sr))
        w.writeframes((pcm * 32767).astype("<i2").tobytes())


def morceaux_ponctuation(texte):
    """Découpe aux virgules, deux-points, points… en gardant le signe : [("Dimanche soir,", ","), …]."""
    out = []
    for m in re.finditer(r"[^,;:.!?]+[,;:.!?]?", texte):
        s = m.group(0).strip()
        if s:
            out.append((s, s[-1] if s[-1] in PAUSES else "."))
    return out


# ----------------------------------------------------------------------------- moteurs
def edge(sortie, voix="fr-FR-RemyMultilingualNeural", rate="-5%"):
    import edge_tts
    mp3 = "/tmp/" + os.path.basename(sortie) + ".mp3"
    asyncio.run(edge_tts.Communicate(TEXTE, voix, rate=rate).save(mp3))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "24000", sortie], check=True)


def edge_virgules(sortie, voix="fr-FR-RemyMultilingualNeural", rate="-5%"):
    """Edge, morceau par morceau, avec un vrai silence ajouté après chaque signe (Edge refuse le SSML)."""
    import edge_tts
    import numpy as np
    sr = 24000
    tout = []
    for k, (txt, signe) in enumerate(morceaux_ponctuation(TEXTE)):
        mp3 = f"/tmp/{os.path.basename(sortie)}.{k}.mp3"
        asyncio.run(edge_tts.Communicate(txt, voix, rate=rate).save(mp3))
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-af",
                              "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                              "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                              "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout
        tout += [np.frombuffer(pcm, dtype="float32"), np.zeros(int(sr * PAUSES[signe]), dtype="float32")]
    ecrire_wav(sortie, np.concatenate(tout), sr)


def kyutai(sortie, voix=None):
    """Kyutai TTS 1.6B (laboratoire de Paris, anglais + français, poids CC-BY 4.0), sur processeur."""
    import numpy as np
    import torch
    from huggingface_hub import list_repo_files
    from moshi.models.loaders import CheckpointInfo
    from moshi.models.tts import DEFAULT_DSM_TTS_REPO, DEFAULT_DSM_TTS_VOICE_REPO, TTSModel
    info = CheckpointInfo.from_hf_repo(DEFAULT_DSM_TTS_REPO)
    tts = TTSModel.from_checkpoint_info(info, n_q=32, temp=0.6, device=torch.device("cpu"))
    if voix is None:                                # voix françaises du dépôt de voix de Kyutai
        fichiers = list_repo_files(DEFAULT_DSM_TTS_VOICE_REPO)
        fr = sorted({f.split(".wav")[0] + ".wav" for f in fichiers if ".wav" in f and ("/fr" in f or "french" in f.lower())})
        print("voix françaises trouvées :", len(fr), fr[:12])
        voix = fr[:3] or ["expresso/ex03-ex01_happy_001_channel1_334s.wav"]
    elif isinstance(voix, str):
        voix = [voix]
    for k, v in enumerate(voix):
        entrees = tts.prepare_script([TEXTE], padding_between=1)
        cond = tts.make_condition_attributes([tts.get_voice_path(v)], cfg_coef=2.0)
        with torch.no_grad():
            res = tts.generate([entrees], [cond])
            with tts.mimi.streaming(1):
                pcms = [np.clip(tts.mimi.decode(f[:, 1:, :]).cpu().numpy()[0, 0], -1, 1)
                        for f in res.frames[tts.delay_steps:]]
        nom = sortie if k == 0 else sortie.replace(".wav", f"-{k + 1}.wav")
        ecrire_wav(nom, np.concatenate(pcms, axis=-1), tts.mimi.sample_rate)
        open(nom + ".voix.txt", "w").write(v)


def qwen3(sortie):
    """Qwen3-TTS 1.7B VoiceDesign (Apache 2.0) : la voix est décrite en mots."""
    import torch
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    wavs, sr = m.generate_voice_design(text=TEXTE, language="French", instruct=CONSIGNE)
    ecrire_wav(sortie, wavs[0], sr)


def chatterbox3(sortie):
    """Chatterbox Multilingual (MIT), dernière version, en français."""
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    import numpy as np
    morceaux = []
    for ph in [p for p in re.split(r"(?<=[.!?])\s+", TEXTE) if p]:
        w = m.generate(ph, language_id="fr", cfg_weight=0.3, exaggeration=0.5)
        morceaux += [w.squeeze(0).numpy(), np.zeros(int(m.sr * 0.45), dtype="float32")]
    ecrire_wav(sortie, np.concatenate(morceaux), m.sr)


def kokoro(sortie):
    """Kokoro 82M (Apache 2.0), voix française ff_siwis."""
    import numpy as np
    from kokoro import KPipeline
    p = KPipeline(lang_code="f")
    ecrire_wav(sortie, np.concatenate([a for _, _, a in p(TEXTE, voice="ff_siwis", speed=1.0)]), 24000)


ANGLAIS = False
PROJET = ""
CONSIGNE_PROJET = ""                                # champ « consigne_voix » du script.json (22/12) : un ton propre à la vidéo


def gemini(sortie, voix=("Charon", "Orus", "Puck", "Kore")):
    """Gemini TTS (Google AI Studio, palier gratuit, clé GEMINI_API_KEY) : une requête par voix pour tout le texte.
    Charon, Orus, Puck : voix masculines ; Kore : voix féminine."""
    from google import genai
    from google.genai import types
    cle = os.environ.get("GEMINI_API_KEY")
    if not cle:
        print("pas de clé GEMINI_API_KEY : Gemini ignoré")
        return
    c = genai.Client(api_key=cle, http_options=types.HttpOptions(api_version="v1beta"))
    consigne = ("Lis ce texte en français comme un narrateur de documentaire scientifique pour les réseaux sociaux : "
                "posé, naturel, chaleureux, un peu enthousiaste, en marquant bien les pauses aux virgules et aux points : ")
    if ANGLAIS:                                     # projets « -en » (12/12 : Puck aussi en anglais)
        consigne = ("Read this text in English like a science documentary narrator for social media: calm, natural, "
                    "warm, a little enthusiastic, with clear pauses at commas and full stops: ")
    consigne = CONSIGNE_PROJET or consigne
    modeles = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
    for k, v in enumerate(voix):
        for modele in list(modeles):
            try:
                r = c.models.generate_content(
                    model=modele, contents=consigne + TEXTE,
                    config=types.GenerateContentConfig(response_modalities=["AUDIO"], speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=v)))))
                pcm = r.candidates[0].content.parts[0].inline_data.data
                nom = sortie.replace(".wav", f"-{v.lower()}.wav")
                with wave.open(nom, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(24000)
                    w.writeframes(pcm)
                print("Gemini", v, ":", modele)
                break
            except Exception as e:                  # modèle absent du palier gratuit : on essaie le suivant
                print(modele, v, "indisponible :", str(e)[:300])
                if "404" in str(e) or "not found" in str(e).lower():
                    modeles.remove(modele)


MOTEURS = {"edge": edge, "edge_virgules": edge_virgules, "kyutai": kyutai, "qwen3": qwen3,
           "chatterbox3": chatterbox3, "kokoro": kokoro, "gemini": gemini, "horaires": lambda s: horaires(os.path.dirname(s))}


def horaires(sortie):
    """Pas de nouvelle voix : seulement l'heure des mots des prises déjà gardées dans projets/<projet>/voix/."""
    import glob
    ici = os.path.dirname(os.path.abspath(__file__))
    for f in sorted(glob.glob(os.path.join(ici, "projets", PROJET, "voix", "*.mp3"))):
        wav = os.path.join(sortie, os.path.basename(f).replace(".mp3", ".wav"))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, wav], check=True)


def mots(wav, langue):
    """L'heure exacte de chaque mot (Whisper), dans un .mots.json à côté de la voix : pour caler sous-titres et images."""
    import json
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faster-whisper"], check=True)
        from faster_whisper import WhisperModel
        import numpy as np                          # décodé par ffmpeg : PyAV récent fait échouer faster-whisper (01/01/2027)
        son = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                                           capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
        seg, _ = WhisperModel("small", compute_type="int8").transcribe(son, language=langue, word_timestamps=True, condition_on_previous_text=False)
        json.dump([{"mot": m.word.strip(), "de": round(m.start, 3), "a": round(m.end, 3)} for g in seg for m in g.words],
                  open(wav.replace(".wav", ".mots.json"), "w"), ensure_ascii=False, indent=0)
    except Exception as e:                          # la voix reste utilisable sans les horaires
        print("horaires des mots indisponibles :", str(e)[:300])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--moteur", required=True, choices=sorted(MOTEURS))
    a.add_argument("--sortie", default="sorties/banc")
    a.add_argument("--projet", default="", help="lire le texte final d'une vidéo (projets/<projet>/script.json)")
    x = a.parse_args()
    if x.projet:                                    # texte exact de la vidéo (champ « dit » s'il existe)
        global TEXTE, ANGLAIS, CONSIGNE_PROJET, PROJET
        PROJET = x.projet
        ANGLAIS = x.projet.endswith("-en")
        import json
        sc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "projets", x.projet, "script.json")))
        CONSIGNE_PROJET = sc.get("consigne_voix", "")
        TEXTE = " ".join(p.get("dit", p["texte"]) for p in sc["plans"])
        os.makedirs(x.sortie, exist_ok=True)
        open(os.path.join(x.sortie, "texte.txt"), "w", encoding="utf-8").write(TEXTE)
    os.makedirs(x.sortie, exist_ok=True)
    if x.moteur == "gemini" and os.environ.get("VOIX_GEMINI"):      # ex. « Puck » : une seule demande
        gemini(os.path.join(x.sortie, "gemini.wav"), tuple(v.strip() for v in os.environ["VOIX_GEMINI"].split(",")))
    else:
        MOTEURS[x.moteur](os.path.join(x.sortie, f"{x.moteur}.wav"))
    if x.projet:
        for f in sorted(os.listdir(x.sortie)):
            if f.endswith(".wav"):
                mots(os.path.join(x.sortie, f), "en" if ANGLAIS else "fr")


if __name__ == "__main__":
    sys.exit(main())
