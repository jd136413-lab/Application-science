"""Étape 1 de la vidéo complète : voix off + calage mot à mot + découpage du rendu.

python preparer.py --projet tardigrade --voix edge:en-US-AndrewMultilingualNeural --sortie sorties
→ sorties/voix.wav, sorties/calage.json (plans, mots), sorties/morceaux.json (morceaux de rendu)
"""
import argparse
import json
import math
import os
import re
import unicodedata

IPS = 30
AVANT = 0.15          # silence au tout début (secondes)
QUEUE = 1.0           # le dernier plan dure encore un peu après le dernier mot
CARTON = 1.6          # carton de fin NovaSTEM (ajouté au montage, pas rendu en 3D)
MORCEAU_MAX = 40      # images par serveur de rendu (≈ 25 s par image → ≈ 17 min)
MARGE = 9             # images rendues en plus à la fin de chaque plan : le fondu vers le plan suivant


def norm(m):
    m = unicodedata.normalize("NFKD", m.lower()).encode("ascii", "ignore").decode()   # é → e (français)
    return re.sub(r"[^a-z0-9.]", "", m.replace("’", "'").replace("'", ""))


def aligner(attendus, entendus):
    """10/12 : alignement robuste (difflib). Les mots reconnus tels quels servent d'ancres ; entre deux ancres,
    les mots attendus sont répartis sur le temps des mots entendus, au prorata de leur longueur.
    (L'ancienne méthode « mot suivant » dérivait de plusieurs secondes en français.)"""
    import difflib
    a = [norm(m) for _, m in attendus]
    b = [norm(w) for w, _, _ in entendus]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    res = [None] * len(a)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            _, d, f = entendus[j + k]
            res[i + k] = (d, f, True)
    # trous : mots attendus non reconnus
    i = 0
    while i < len(a):
        if res[i] is not None:
            i += 1
            continue
        k = i
        while k < len(a) and res[k] is None:
            k += 1
        t0 = res[i - 1][1] if i > 0 else (entendus[0][1] if entendus else 0.0)
        t1 = res[k][0] if k < len(a) else (entendus[-1][2] if entendus else t0 + 0.4 * (k - i))
        if t1 <= t0:
            t1 = t0 + 0.25 * (k - i)
        poids = [max(2, len(a[q])) for q in range(i, k)]
        tot, cum = sum(poids), 0
        for q, w in zip(range(i, k), poids):
            d = t0 + (t1 - t0) * cum / tot
            cum += w
            res[q] = (d, t0 + (t1 - t0) * cum / tot, False)
        i = k
    return [{"plan": pl, "mot": m, "debut": round(d, 3), "fin": round(f, 3), "sur": sur}
            for (pl, m), (d, f, sur) in zip(attendus, res)]


def main():
    """Deux temps, lancés dans deux environnements Python séparés (leurs dépendances se gênent) :
    --etape voix  (moteur de voix)  puis  --etape caler  (Whisper)."""
    a = argparse.ArgumentParser()
    a.add_argument("--projet", required=True)
    a.add_argument("--voix")
    a.add_argument("--sortie", required=True)
    a.add_argument("--etape", choices=["voix", "caler"], required=True)
    a.add_argument("--morceau", type=int, default=MORCEAU_MAX, help="images par serveur de rendu")
    x = a.parse_args()
    sc = json.load(open(f"projets/{x.projet}/script.json", encoding="utf-8"))
    os.makedirs(x.sortie, exist_ok=True)
    voix = os.path.join(x.sortie, "voix.wav")
    langue = sc.get("langue", "en")
    # 10/12 : « fin: bandeau » = pas de carton fixe ; le dernier plan dure 2 s de plus pour le bandeau NovaSTEM
    # 11/12 : « queue » réglable dans script.json (3 s pour l'animation « cherche NovaSTEM sur Google Play »)
    queue, carton = (float(sc.get("queue", 2.2)), 0.0) if sc.get("fin") == "bandeau" else (QUEUE, CARTON)
    # 17/12 : « fin: boucle » = ni carton ni bandeau, la dernière image rejoint la première (vidéo revue en boucle)
    if sc.get("fin") == "boucle":
        queue, carton = float(sc.get("queue", 0.4)), 0.0
    if x.etape == "voix":
        from voix import lire
        # « dit » (facultatif) = ce que la voix prononce si ça diffère du sous-titre (ex. nombres en toutes lettres)
        texte = " ".join(p.get("dit", p["texte"]) for p in sc["plans"])
        brute = os.path.join(x.sortie, "voix_brute.wav")
        lire(x.voix, texte, brute, langue)
        # petit silence au début
        os.system(f'ffmpeg -y -v error -i "{brute}" -af "adelay={int(AVANT * 1000)}:all=1" "{voix}"')
        return

    # calage : Whisper donne l'heure de chaque mot prononcé (le texte lu lui est soufflé pour mieux reconnaître les mots)
    from faster_whisper import WhisperModel
    modele = WhisperModel("small.en" if langue == "en" else "small", device="cpu", compute_type="int8")
    # seulement le vocabulaire rare (noms propres, mots composés) : le texte entier fait sauter des phrases à Whisper
    vocab = {m.strip(".,;:!?«»") for p in sc["plans"] for m in p["texte"].split()
             if "-" in m or (m[:1].isupper() and m not in ("Une", "Un", "Le", "La", "Il", "Et", "Ou", "Alors", "Fin", "C'est"))}
    souffle = ", ".join(sorted(vocab)) + "."
    import subprocess
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", voix, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout                # décodage sûr, quelle que soit la version d'av
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = modele.transcribe(audio, word_timestamps=True, language=langue, initial_prompt=souffle)
    brut = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    entendus = []
    for w, d, f in brut:                    # recolle « C' » + « est », « quasi » + « -lune » (mots coupés par Whisper)
        if entendus and (entendus[-1][0].endswith(("'", "’")) or w.startswith(("-", "'", "’"))):
            entendus[-1] = (entendus[-1][0] + w, entendus[-1][1], f)
        else:
            entendus.append((w, d, f))
    entendus = [e for e in entendus if norm(e[0])]

    # mots attendus (ceux des sous-titres), plan par plan
    attendus = []
    for p in sc["plans"]:
        for m in p["texte"].replace("…", " ").split():
            if norm(m):
                attendus.append((p["id"], m))
            elif attendus and attendus[-1][0] == p["id"] and any(ch in m for ch in "%°?!:;»"):
                # 13/12 : « 7 % », « -3 °C », « grelottes ? » : le signe reste collé au mot d'avant (espace insécable)
                attendus[-1] = (p["id"], attendus[-1][1] + "\u00a0" + m)
    mots = aligner(attendus, entendus)
    ok = sum(1 for m in mots if m.get("sur"))
    print(f"Calage : {ok}/{len(mots)} mots reconnus tels quels, les autres placés entre eux")
    # bornes des plans : du premier mot du plan au premier mot du suivant
    ids = [p["id"] for p in sc["plans"]]
    debuts = {}
    for m in mots:
        debuts.setdefault(m["plan"], m["debut"])
    duree_voix = max(m["fin"] for m in mots)
    plans = []
    for i, pid in enumerate(ids):
        d = 0.0 if i == 0 else debuts[pid] - 0.08
        f = (debuts[ids[i + 1]] - 0.08) if i + 1 < len(ids) else duree_voix + queue
        if i + 1 == len(ids) and sc.get("duree_totale"):
            # 17/12 : durée totale imposée (ex. pendules : 20 s pile pour que la boucle tombe juste)
            f = max(f, float(sc["duree_totale"]))
        n = max(12, round((f - d) * IPS))
        plans.append({"id": pid, "debut_s": round(d, 3), "images": n})
    # recalage exact : chaque plan commence à la somme des images précédentes
    t = 0
    if sc.get("duree_totale"):           # le total tombe pile sur la durée voulue (en images)
        plans[-1]["images"] += max(0, round(float(sc["duree_totale"]) * IPS) - sum(p["images"] for p in plans))
    for p in plans:
        p["debut_image"] = t
        p["rendu"] = p["images"] + MARGE
        t += p["images"]
    calage = {"ips": IPS, "plans": plans, "mots": mots, "total_images": t, "carton_s": carton, "marge": MARGE,
              "voix_s": round(duree_voix, 2)}
    json.dump(calage, open(os.path.join(x.sortie, "calage.json"), "w"), ensure_ascii=False, indent=1)
    morceaux = []
    for p in plans:
        nb = math.ceil(p["rendu"] / x.morceau)
        taille = math.ceil(p["rendu"] / nb)
        for k in range(nb):
            deb = 1 + k * taille
            fin = min(p["rendu"], (k + 1) * taille)
            morceaux.append({"plan": p["id"], "images": p["rendu"], "debut": deb, "fin": fin})
    json.dump(morceaux, open(os.path.join(x.sortie, "morceaux.json"), "w"))
    print(f"Voix {duree_voix:.1f} s, {t} images, {len(morceaux)} morceaux de rendu")
    for p in plans:
        print(f"  {p['id']:>4} : {p['images']} images")


if __name__ == "__main__":
    main()
