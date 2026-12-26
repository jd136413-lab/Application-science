"""vers_appli.py dossier : met les questions traduites (branche traductions-jeux, relues) dans app/assets/jeux/langues/.
Les traductions corrigées à la main (corrections.json : texte français ou anglais → langue → traduction) passent avant celles du robot."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

corrections = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrections.json"), encoding="utf-8"))
a_la_main = {t.cle_texte(str(f)): corrections.get(str(f).strip()) or corrections.get(str(e).strip()) or {}
             for g in t.groupes("jeux") for f, e in g if f}
utiles = [t.cle_texte(str(f)) for g in t.groupes("jeux") for f, _ in g if f]
for code in t.LANGUES:
    faits, _ = t.ouvrir(f"{sys.argv[1]}/{code}.json")
    faits.update({c: x[code] for c, x in a_la_main.items() if code in x})
    propres = {c: faits[c] for c in dict.fromkeys(utiles) if c in faits}
    with open(f"{t.RACINE}/app/assets/jeux/langues/{code}.json", "w", encoding="utf-8") as f:
        json.dump({"textes": propres}, f, ensure_ascii=False, separators=(",", ":"))
    print(code, len(propres), "sur", len(set(utiles)))
