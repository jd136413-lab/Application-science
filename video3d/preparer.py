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
    queue, carton = (2.2, 0.0) if sc.get("fin") == "bandeau" else (QUEUE, CARTON)
    if x.etape == "voix":
        from voix import lire
        # « dit » (facultatif) = ce que la voix prononce si ça diffère du sous-titre (ex. nombres en toutes lettres)
        texte = " ".join(p.get("dit", p["texte"]) for p in sc["plans"])
        brute = os.path.join(x.sortie, "voix_brute.wav")
        lire(x.voix, texte, brute, langue)
        # petit silence au début
        os.system(f'ffmpeg -y -v error -i "{brute}" -af "adelay={int(AVANT * 1000)}:all=1" "{voix}"')
        return

    # calage : Whisper donne l'heure de chaque mot prononcé
    from faster_whisper import WhisperModel
    modele = WhisperModel("small.en" if langue == "en" else "small", device="cpu", compute_type="int8")
    segs, _ = modele.transcribe(voix, word_timestamps=True, language=langue)
    entendus = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]

    # mots attendus, plan par plan, alignés sur les mots entendus (ordre conservé)
    attendus = []
    for p in sc["plans"]:
        for m in p["texte"].replace("…", " ").split():
            if norm(m):
                attendus.append((p["id"], m))
    mots, j = [], 0
    for (plan, m) in attendus:
        cible = norm(m)
        k = j
        while k < min(len(entendus), j + 4) and norm(entendus[k][0]) != cible:
            k += 1
        if k < len(entendus) and k < j + 4 and norm(entendus[k][0]) == cible:
            j = k
        if j < len(entendus):
            _, d, f = entendus[j]
            mots.append({"plan": plan, "mot": m, "debut": round(d, 3), "fin": round(f, 3)})
            j += 1
        else:                                   # sécurité : mot non entendu → collé au précédent
            d = mots[-1]["fin"] if mots else 0
            mots.append({"plan": plan, "mot": m, "debut": d, "fin": d + 0.2})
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
        n = max(12, round((f - d) * IPS))
        plans.append({"id": pid, "debut_s": round(d, 3), "images": n})
    # recalage exact : chaque plan commence à la somme des images précédentes
    t = 0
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
