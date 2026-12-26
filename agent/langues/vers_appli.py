"""vers_appli.py dossier : met les questions traduites (branche traductions-jeux, relues) dans app/assets/jeux/langues/."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

utiles = [t.cle_texte(str(f)) for g in t.groupes("jeux") for f, _ in g if f]
for code in t.LANGUES:
    faits, _ = t.ouvrir(f"{sys.argv[1]}/{code}.json")
    propres = {c: faits[c] for c in dict.fromkeys(utiles) if c in faits}
    with open(f"{t.RACINE}/app/assets/jeux/langues/{code}.json", "w", encoding="utf-8") as f:
        json.dump({"textes": propres}, f, ensure_ascii=False, separators=(",", ":"))
    print(code, len(propres), "sur", len(set(utiles)))
