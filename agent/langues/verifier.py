"""verifier.py sorte codes dossier minutes : relit les traductions déposées et retire celles qui ne disent pas la même chose que
leur texte (le traducteur en met parfois une à la place d'une autre). Un petit modèle libre (bge-m3, licence MIT) donne à chaque
texte une « empreinte de sens », la même dans toutes les langues : une traduction doit ressembler à son texte anglais, et plus
qu'aux textes voisins. Quand une traduction est rangée au mauvais endroit, toute sa question ou toute sa fiche est refaite.

Les textes déjà contrôlés sont notés dans dossier/verifies/<xx>.json : ils ne sont lus qu'une fois. Ceux qui sont refusés y sont
notés aussi (« ! » et leur repère) : un texte n'est refait qu'une fois, car le traducteur repart de zéro et ne se trompe pas deux fois
de suite de place. deposer.sh range le résultat."""
import hashlib
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

# Réglé le 26/12 sur 34 430 traductions. Les mots seuls trompent le petit modèle (« stéthoscope » lui rappelle « thermomètre
# médical ») : il faut un écart net. Une phrase, elle, ressemble toujours bien à sa traduction.
MARGE_MOT, MARGE_PHRASE, PEU = 0.15, 0.03, 0.42


def empreinte(cle, traduction):
    """Change si le texte est retraduit : il sera alors contrôlé de nouveau."""
    return hashlib.md5(f"{cle}{traduction}".encode()).hexdigest()[:8]


def deplacee(sien, voisin, anglais):
    """[sien] : ressemblance avec son texte ; [voisin] : la plus forte avec un texte voisin."""
    phrase = len(anglais) > 30
    return voisin - sien > (MARGE_PHRASE if phrase else MARGE_MOT) or (phrase and sien < PEU)


def doublons(groupe, faits):
    """Deux textes différents du groupe, une seule traduction."""
    vus = {}
    for fr, en in groupe:
        x = faits.get(t.cle_texte(fr), "").lower()
        if x and vus.setdefault(x, (fr, en)) != (fr, en) and vus[x][0].lower() != fr.lower() and vus[x][1].lower() != en.lower():
            return True
    return False


def demarrer(modele, llama):
    t.PORT = 8098
    subprocess.Popen([llama, "-m", modele, "--embedding", "-t", str(os.cpu_count() or 4), "-c", "8192", "-b", "2048", "-ub", "2048", "-np", "4", "--port", str(t.PORT)],
                     stdout=open("srv2.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(300):
        if t.pret():
            return
        time.sleep(1)
    raise SystemExit("le modèle ne démarre pas")


def vecteurs(textes):
    import numpy as np
    r = []
    for i in range(0, len(textes), 64):
        d = t.appel("/v1/embeddings", {"input": textes[i:i + 64]})["data"]
        r += [x["embedding"] for x in sorted(d, key=lambda x: x["index"])]
    v = np.array(r, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def main():
    import numpy as np
    sorte, codes, dossier, minutes = sys.argv[1], sys.argv[2].split(","), sys.argv[3], float(sys.argv[4])
    fin = time.time() + minutes * 60
    groupes = [[(str(f).strip(), str(e).strip()) for f, e in g if f and e] for g in t.groupes(sorte)]
    os.makedirs(f"{dossier}/verifies", exist_ok=True)
    sens = {}  # texte anglais → empreinte de sens, calculée une fois pour toutes les langues

    def apprendre(textes):
        neufs = [e for e in dict.fromkeys(textes) if e not in sens]
        if neufs:
            sens.update(zip(neufs, vecteurs(neufs)))

    lance = False
    for code in codes:
        faits, rates = t.ouvrir(f"{dossier}/{code}.json")
        chemin = f"{dossier}/verifies/{code}.json"
        vus = set(json.load(open(chemin))) if os.path.exists(chemin) else set()
        a_voir = [i for i, g in enumerate(groupes)
                  if any((c := t.cle_texte(f)) in faits and empreinte(c, faits[c]) not in vus for f, _ in g)]
        if a_voir and not lance:
            demarrer(os.environ.get("MODELE_SENS", "sens.gguf"), os.environ.get("LLAMA", "./llama/llama-server"))
            lance = True
        faux = []
        for d in range(0, len(a_voir), 60):
            if time.time() > fin:
                break
            paquet = a_voir[d:d + 60]
            voisins = {i: [e for j in (i - 1, i, i + 1) if 0 <= j < len(groupes) for _, e in groupes[j]] for i in paquet}
            apprendre([e for v in voisins.values() for e in v])
            textes = [(i, f, e, t.cle_texte(f)) for i in paquet for f, e in groupes[i] if t.cle_texte(f) in faits]
            for (i, f, e, c), v in zip(textes, vecteurs([faits[x[3]] for x in textes])):
                autres = [float(sens[x] @ v) for x in dict.fromkeys(voisins[i]) if x.lower() != e.lower()]
                if "!" + c not in vus and deplacee(float(sens[e] @ v), max(autres, default=0), e):
                    faux.append((i, e, faits[c]))
                    vus.add("!" + c)
            for i in paquet:
                c = "!!" + t.cle_texte(groupes[i][0][0])
                if c not in vus and doublons(groupes[i], faits):
                    faux.append((i, "deux fois la même traduction", groupes[i][0][1]))
                    vus.add(c)
            vus |= {empreinte(c, faits[c]) for _, _, _, c in textes}
        # les contrôles de traduire.py, pour les textes traduits avant qu'ils soient plus sévères
        refuses = {c for g in groupes for f, e in g if (c := t.cle_texte(f)) in faits and t.douteux(f, e, faits[c], code)}
        retires = ({t.cle_texte(f) for i in {x[0] for x in faux} for f, _ in groupes[i]} | refuses) & set(faits)
        for c in retires:
            del faits[c]
        t.ecrire(f"{dossier}/{code}.json", faits, rates)
        json.dump(sorted(vus), open(chemin, "w"), separators=(",", ":"))
        print(f"{code} : {len(a_voir)} groupes relus, {len(faux)} traductions pas à leur place, {len(refuses)} refusées par les contrôles, {len(retires)} textes à refaire", flush=True)
        for _, e, x in faux[:6]:
            print("   -", e[:80], "→", x[:80])


if __name__ == "__main__":
    main()
