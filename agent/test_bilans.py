"""Onglet « Passé » (28/12) : les résumés de ce qui s'est produit, sur une quarantaine de cas très différents. Gratuit, sans réseau."""
import json
import os
import re
import tempfile
from datetime import date

os.environ.setdefault("SUPABASE_URL", "https://x")
os.environ.setdefault("SUPABASE_SECRET_KEY", "essai")

import a_venir as av
import bilans as bl
import corriger_cartes as cc
import relais
import traduction_a_venir as ta

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")
lire = lambda f: open(os.path.join(APP, f), encoding="utf-8").read()
auj = date(2028, 1, 1)

# mêmes formes et mêmes dessins que l'appli
assert set(re.findall(r"^  '(\w+)': '<", lire("lib/passe/dessins.dart"), re.M)) == set(bl.DESSINS)
formes = re.search(r"static const formes = \{(.*?)\};", lire("lib/passe/bilan.dart"), re.S).group(1)
assert set(re.findall(r"'(\w+)'", formes)) == set(bl.FORMES)

# chaque cas varié passe les contrôles sans rien perdre, et ressort tel que l'appli le lit
cas = json.loads(lire("test/donnees/bilans_varies.json"))


def reponse(b: dict, **k) -> dict:
    tout = " | ".join(bl.textes(b)) + " " + " ".join(str(i.get("n", "")) for m in b["morceaux"] for i in m.get("items") or [])
    return {**{c: b.get(c, "") for c in ("titre", "etiquette", "ton", "date", "fin", "precision", "lieu", "dessin", "suite")},
            "resume": b["texte"], "morceaux": b["morceaux"], "verdict": "a_eu_lieu", "meme_que": -1, "revoir": "",
            "preuves": [{"fait": tout, "citation": "une citation copiée de la page", "nom": n, "url": f"https://www.{n}.org/x"} for n in ("a", "b", "c")], **k}


for c in cas:
    b, graves, al = bl.controler(reponse(c["bilan"]), {"title": c["cas"]}, auj)
    assert b and not graves, (c["cas"], graves)
    assert [m["forme"] for m in b["morceaux"]] == [m["forme"] for m in c["bilan"]["morceaux"]], (c["cas"], al)
    if c["cas"] != "très long":
        assert not al, (c["cas"], al)
    assert json.loads(json.dumps(b)) == b and len(b["sources"]) == 3
print(f"{len(cas)} événements très différents : pages acceptées telles quelles.")

# ce qui n'est pas prouvé ne passe pas
foot = next(c["bilan"] for c in cas if c["cas"] == "match de foot")
r = reponse(foot)
assert bl.controler({**r, "preuves": r["preuves"][:1]}, {}, auj)[1]                                  # un seul site
assert bl.controler({**r, "resume": "Vu par 987654 personnes."}, {}, auj)[1]                          # nombre inventé dans le résumé
assert bl.controler({**r, "date": "2029-01-01"}, {}, auj)[1]                                          # pas encore passé
b, graves, al = bl.controler({**r, "morceaux": r["morceaux"] + [{"forme": "chiffres", "items": [{"t": "but", "v": "777"}]}]}, {}, auj)
assert not graves and len(b["morceaux"]) == 3 and "777" in str(al)                                   # morceau retiré, pas la page
essai = lambda m: bl._morceau(m, [])
assert not essai({"forme": "parts", "unite": "%", "items": [{"t": "oui", "n": 60}, {"t": "non", "n": 20}]})   # 80 % n'est pas un tout
assert not essai({"forme": "jauge", "v": "12", "n": 12, "min": 0, "max": 10})
assert not essai({"forme": "barres", "items": [{"t": "a", "v": "50 km", "n": 5}, {"t": "b", "v": "10 km", "n": 10}]})  # dessin ≠ texte
assert essai({"forme": "barres", "items": [{"t": "a", "v": "900 000", "n": 0.9}, {"t": "b", "v": "1,2 million", "n": 1.2}]})
assert not essai({"forme": "courbe", "items": [{"t": "a", "n": 1}, {"t": "b", "n": 2}]})
assert bl.propre("2 700 foyers : 5 km en 12 345 678 s") == "2\u00a0700 foyers\u00a0: 5\u00a0km en 12\u00a0345\u00a0678\u00a0s"

# qui est résumé, dans quel ordre
j = date(2026, 12, 28)
carte = lambda i, d, **k: {"id": i, "title": i, "event_date": d, "statut": "prevu", "blocs": [], **k}
fait = lambda **k: [{"cle": "bilan", "titre": "T", "texte": "R", "ecrit_le": "2026-12-27", **k}]
liste = [carte("hier", "2026-12-27"), carte("demain", "2026-12-29"), carte("salon en cours", "2026-12-20", event_end="2026-12-29"),
         carte("ce mois-ci", "2026-12-31", precision="mois"), carte("fusée du jour", "2026-12-28", statut="lance"), carte("vieux", "2026-08-01"),
         carte("fait", "2026-12-20", blocs=fait()), carte("à revoir", "2026-12-10", blocs=fait(revoir="2026-12-28")),
         carte("pas encore à revoir", "2026-12-10", blocs=fait(revoir="2027-01-10")), carte("doublon", "2026-12-20", blocs=[{"cle": "bilan", "masque": True}]),
         carte("cherché hier", "2026-12-20", verifie_le="2026-12-27"), carte("cherché avant", "2026-12-19", verifie_le="2026-12-22"),
         carte("nouvelle date passée", "2026-12-28", statut="lance", blocs=fait(ecrit_le="2026-12-20"))]
assert [e["id"] for e in bl.a_ecrire(liste, j)] == ["fusée du jour", "hier", "cherché avant", "nouvelle date passée", "à revoir"]

# passage complet par le relais : question avec recherche web, relecture, écriture ; l'ancien résumé reste derrière
ecrits, muet = [], lambda *a: None
av._modifier = lambda db, e, champs: (ecrits.append(champs), e.update(champs))
av.notifications.envoyer_changement = muet
av._date_dans_blocs = muet


class Base:
    base, headers = "https://x/rest/v1/advances", {}


def jouer(cartes, repondre):
    """Rejoue le passage comme la chaîne : une réponse par question, jusqu'à ce qu'il n'y en ait plus."""
    rep, journal = {}, []
    for _ in range(4):
        ecrits.clear()
        copie = json.loads(json.dumps(cartes))
        bl.requests = type("R", (), {"get": staticmethod(lambda *a, **k: type("Q", (), {
            "status_code": 200, "raise_for_status": lambda s: None, "json": lambda s: copie})())})
        client = relais.ClientRelais(rep)
        bl.passage(Base, client, "m", journal.append, j)
        if not client.questions:
            return copie, journal
        for q in client.questions.values():
            assert bool(q.get("recherche_web")) != ("Page à vérifier" in q["contenu"])      # la recherche n'est faite qu'une fois
            rep[q["cle"]] = repondre("Page à vérifier" in q["contenu"], q["contenu"])
    raise AssertionError("questions sans fin")


vega = next(c["bilan"] for c in cas if c["cas"] == "lancement réussi")
une = [carte("vega", "2026-12-27", blocs=[{"cle": "chapo", "texte": "Ce qui est prévu."}])]
c, _ = jouer(une, lambda relu, q: {"accord": True, "problemes": [], "corrections": {}} if relu else reponse(vega, date="2026-12-27"))
assert [b["cle"] for b in c[0]["blocs"]] == ["bilan", "chapo"] and c[0]["blocs"][0]["titre"].startswith("Vega-C")
textes = ta.textes(c[0])
assert "Réussi" in textes and "Ce qui est prévu." in textes and all(t in textes for t in bl.textes(c[0]["blocs"][0]))
# rien de sûr : rien n'est écrit ; repoussé : la date change, pas de page ; même événement : une seule carte
c, _ = jouer(une, lambda relu, q: reponse(vega, verdict="inconnu"))
assert not bl.dans_blocs(c[0]["blocs"]) and c[0]["verifie_le"]
c, _ = jouer(une, lambda relu, q: reponse(vega, verdict="change_de_date", date="2027-03-31", precision="avant"))
assert c[0]["event_date"] == "2027-03-31" and not bl.dans_blocs(c[0]["blocs"])
deux = [carte("ouverture", "2026-12-20"), carte("clôture", "2026-12-27")]
c, _ = jouer(deux, lambda relu, q: {"accord": True, "problemes": [], "corrections": {}} if relu else reponse(vega, date="2026-12-27", meme_que=0 if "Rendez-vous : ouverture" in q else -1))
assert bl.dans_blocs(c[0]["blocs"]).get("masque") and bl.dans_blocs(c[1]["blocs"])["titre"]

# les corrections du suivi qualité n'abîment pas un bilan, et savent le corriger
b = bl.controler(reponse(vega), {}, auj)[0]
assert cc.nettoyer([b], "x")[0] == [b]
blocs = [json.loads(json.dumps(b))]
assert cc._remplacer_blocs(blocs, "Décollage", "Départ") == 1 and blocs[0]["morceaux"][0]["items"][0]["t"] == "Départ"

# les nombres précédés d'un mot à majuscule sont bien vérifiés ; les noms collés (UX2, Shenzhou-23) ne sont pas des nombres
assert bl.nombres("Les 22 pays") == ["22"] and bl.nombres("Les 43,2 milliards") == ["43.2"] and bl.nombres("UX2, Shenzhou-23") == []
assert bl.nombres("0,815 et 3,228 kilometers, 216 800 yuans, 92,934") == ["0.815", "3228", "216800", "92934"]
faux = json.loads(json.dumps(reponse(vega)))
faux["morceaux"] = [{"forme": "texte", "d": "Les 4321 satellites volent."}]
assert not bl.controler(faux, {}, auj)[0].get("morceaux")

# relecture : elle ne renvoie que ce qu'elle change, ne refait pas la recherche, et peut refuser la page
def relire(**k):
    return jouer(une, lambda relu, q: {"accord": True, "problemes": [], "corrections": {}, **k} if relu else reponse(vega, date="2026-12-27"))[0][0]


b = bl.dans_blocs(relire(corrections={"titre": "Vega-C a réussi son vol"})["blocs"])
assert b["titre"] == "Vega-C a réussi son vol" and len(b["morceaux"]) == len(vega["morceaux"]) and len(b["sources"]) == 3
assert not bl.dans_blocs(relire(accord=False)["blocs"])

# l'essai d'une page avant de la rendre donne le même avis que la publication
client = relais.ClientRelais({})
bl.requests = type("R", (), {"get": staticmethod(lambda *a, **k: type("Q", (), {
    "status_code": 200, "raise_for_status": lambda s: None, "json": lambda s: json.loads(json.dumps(une))})())})
bl.passage(Base, client, "m", lambda x: None, j)
with tempfile.TemporaryDirectory() as d:
    (qs, rs), cle = (os.path.join(d, "q.json"), os.path.join(d, "r.json")), next(iter(client.questions))
    json.dump({"consignes": client.consignes, "questions": list(client.questions.values())}, open(qs, "w"))
    for rep, attendu in ((reponse(vega, date="2026-12-27"), 0), (reponse(vega, date="2026-12-27", titre="Vega-C a lancé 4321 satellites"), 1), (reponse(vega, verdict="inconnu"), 0)):
        json.dump({cle: rep}, open(rs, "w"))
        assert bl._essayer(qs, rs) == attendu
for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(bl.__file__)), "..", "qualite", "exemples_passe.json"))):
    b, graves, al = bl.controler(x, {}, date(2026, 12, 28))
    assert b and not graves and not al, (graves, al)
print("Onglet « Passé » : tout est bon.")
