"""Transforme traductions/interface.txt en lib/textes_traduits.dart.

Vérifie au passage que chaque texte a bien ses 19 traductions et que les {n}, {v}…
sont conservés.

Pluriels : les formes d'une traduction sont séparées par « || » (26/12/2026) :
- 2 formes, « un || plusieurs » : la plupart des langues (es {n} carta || {n} cartas) ;
- 3 formes, « 1 || 2 à 4 || 5 et plus » : pl, ru, uk (ru {n} карточка || {n} карточки || {n} карточек) ;
- 4 formes, « 1 || 2 || 3 à 10 || 11 et plus » : ar (les deux premières peuvent s'écrire sans {n}).
Sans « || », la même phrase sert pour tous les nombres. Le choix se fait dans lib/nombres.dart.
 Lancé par Claude (ou dans un Codespace) :
    python3 app/traductions/generer.py
"""
import re
from pathlib import Path

LANGUES = "en es pt de it nl pl ru uk tr ar hi bn ur zh ja ko id vi".split()
FORMES = {"pl": 3, "ru": 3, "uk": 3, "ar": 4}  # nombre de formes du pluriel (2 ailleurs)
ICI = Path(__file__).resolve().parent
SOURCE = ICI / "interface.txt"
CIBLE = ICI.parent / "lib" / "textes_traduits.dart"
CIBLE_ELEMENTS = CIBLE.parent / "fidelite" / "elements_traduits.dart"
CIBLE_UNITES = CIBLE.parent / "fidelite" / "jeux" / "unites_traduites.dart"


def lire():
    blocs = {}
    # interface.txt d'abord, puis les autres fichiers .txt du dossier, un par sujet
    # (ex. fidelite_jeux.txt, 18/12/2026) : chaque texte français n'existe qu'une fois en tout.
    for fichier in [SOURCE] + sorted(p for p in ICI.glob("*.txt") if p != SOURCE):
        lire_fichier(fichier, blocs)
    for cle, tr in blocs.items():
        manque = [c for c in LANGUES if c not in tr]
        if manque:
            raise SystemExit(f"« {cle} » : traductions manquantes {manque}")
        voulues = set(re.findall(r"\{\w+\}", cle))
        for c, t in tr.items():
            formes = t.split(" || ")
            if len(formes) not in (1, FORMES.get(c, 2)):
                raise SystemExit(f"« {cle} » : {len(formes)} formes en {c}, il en faut {FORMES.get(c, 2)}")
            for i, f in enumerate(formes):
                manque = voulues ^ set(re.findall(r"\{\w+\}", f))
                if manque and not (c == "ar" and len(formes) == 4 and i < 2 and len(manque) == 1):
                    raise SystemExit(f"« {cle} » : {', '.join(sorted(manque))} oublié ou en trop en {c}")
    return blocs


def lire_fichier(fichier, blocs):
    cle = None
    for n, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1):
        ligne = ligne.rstrip()
        if not ligne or ligne.startswith("#"):
            continue
        if ligne.startswith("@ "):
            cle = ligne[2:]
            if cle in blocs:
                raise SystemExit(f"{fichier.name} ligne {n} : texte en double « {cle} »")
            blocs[cle] = {}
            continue
        code, _, texte = ligne.partition(" ")
        if cle is None or code not in LANGUES or not texte:
            raise SystemExit(f"{fichier.name} ligne {n} illisible : {ligne!r}")
        blocs[cle][code] = texte


def dart(s: str) -> str:
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$") + "'"


def lire_elements(nom, separateur):
    """Une ligne par langue (« es:… ») avec les 118 éléments dans l'ordre du tableau périodique."""
    parLangue = {}
    for ligne in (ICI / nom).read_text(encoding="utf-8").splitlines():
        code, _, suite = ligne.partition(":")
        mots = [m.strip() for m in suite.split(separateur)]
        if len(mots) != 118 or not all(mots):
            raise SystemExit(f"{nom} : {len(mots)} éléments en {code}, il en faut 118")
        parLangue[code] = mots
    manque = [c for c in LANGUES if c != "en" and c not in parLangue]
    if manque:
        raise SystemExit(f"{nom} : langues manquantes {manque}")
    return parLangue


def ecrire_elements():
    lignes = [
        "// FICHIER GÉNÉRÉ par app/traductions/generer.py à partir de elements_noms.csv et",
        "// elements_usages.csv : ne pas modifier à la main.",
    ]
    for variable, fichier, separateur in (
        ("nomsElements", "elements_noms.csv", ","),
        ("usagesElements", "elements_usages.csv", "|"),
    ):
        lignes += ["", f"const Map<String, List<String>> {variable} = {{"]
        for code, mots in lire_elements(fichier, separateur).items():
            lignes.append(f"  '{code}': [")
            lignes += [f"    {dart(m)}," for m in mots]
            lignes.append("  ],")
        lignes.append("};")
    CIBLE_ELEMENTS.write_text("\n".join(lignes) + "\n", encoding="utf-8")


FORMES = {"pl": 3, "ru": 3, "uk": 3, "ar": 4}


def ecrire_unites():
    """Unités du Juste Chiffre : une ligne par unité, une colonne par langue (sans le français ni l'anglais)."""
    codes = "es pt de it nl pl ru uk tr ar hi bn ur zh ja ko id vi".split()
    par_langue = {c: [] for c in codes}
    for n, ligne in enumerate((ICI / "jeux_unites.csv").read_text(encoding="utf-8").splitlines(), 1):
        if not ligne.strip() or ligne.startswith("#"):
            continue
        fr, *mots = ligne.split()
        if len(mots) != len(codes):
            raise SystemExit(f"jeux_unites.csv ligne {n} : {len(mots)} langues, il en faut {len(codes)}")
        for code, mot in zip(codes, mots):
            formes = mot.count("||") + 1
            if formes not in (1, FORMES.get(code, 2)):
                raise SystemExit(f"jeux_unites.csv ligne {n} : {formes} formes en {code}")
            if mot != "=":
                par_langue[code].append((fr.replace("_", " "), mot.replace("||", " || ").replace("_", " ")))
    lignes = ["// FICHIER GÉNÉRÉ par app/traductions/generer.py à partir de jeux_unites.csv : ne pas modifier à la main.", "",
              "const Map<String, Map<String, String>> unitesJeux = {"]
    for code in codes:
        lignes.append(f"  '{code}': {{")
        lignes += [f"    {dart(fr)}: {dart(mot)}," for fr, mot in par_langue[code]]
        lignes.append("  },")
    CIBLE_UNITES.write_text("\n".join(lignes + ["};"]) + "\n", encoding="utf-8")


def main():
    ecrire_elements()
    ecrire_unites()
    blocs = lire()
    lignes = [
        "// FICHIER GÉNÉRÉ par app/traductions/generer.py à partir de",
        "// app/traductions/interface.txt : ne pas modifier à la main.",
        "",
        "const Map<String, Map<String, String>> textesTraduits = {",
    ]
    for code in LANGUES:
        lignes.append(f"  '{code}': {{")
        for cle, tr in blocs.items():
            lignes.append(f"    {dart(cle)}: {dart(tr[code])},")
        lignes.append("  },")
    lignes.append("};")
    CIBLE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{len(blocs)} textes × {len(LANGUES)} langues → {CIBLE.name}")


if __name__ == "__main__":
    main()
