"""Onglet « À venir » pour le plus grand nombre (01/01/2027, demande de Maxime). Gratuit, sans réseau."""
import json
from datetime import date

import a_venir as av

journal, modifs, inseres = [], [], []
log = journal.append
av.notifications.envoyer_changement = lambda e, nature, log: journal.append(f"alerte {nature}")
av._modifier = lambda db, e, champs: (modifs.append(champs), e.update(champs))
av._inserer = lambda db, ligne: (inseres.append(ligne), dict(ligne, id=str(len(inseres))))[1]
av._date_dans_blocs = lambda *a: None


class Reponse:
    status_code = 200

    def __init__(self, lignes):
        self.lignes = lignes

    def raise_for_status(self):
        pass

    def json(self):
        return self.lignes


class Base:
    base, headers = "https://x.supabase.co/rest/v1/advances", {}


def quota(n, url="https://x.fr/{}"):
    av.requests.get = lambda *a, **k: Reponse([{"family": f"f{i % 6}", "feed": "science" if i % 2 else "tech", "source_url": url.format(i)}
                                               for i in range(n)])
    return av.Quota(Base, log)


# semaine pleine : ★★★ ne suffit plus, public 3 et ★★★★ passent ; au-delà de 14, seulement ★★★★
assert quota(8).accepte("health", "science", 3, 2) and not quota(8).accepte("health", "science", 2, 3)
assert not quota(8).accepte("health", "science", 4, 2) and not quota(3).accepte("health", "science", 2, 2)
assert quota(14).accepte("health", "science", 3, 3) and not quota(14).accepte("health", "science", 4, 2)
# domaine à 25 %
espace = [{"family": "space", "type": "ciel"}] * 5 + [{"family": "health", "type": "decision"}] * 5
assert not av.place_libre(espace, "space", 3, 2) and av.place_libre(espace, "space", 2, 3) and av.place_libre(espace, "life", 2, 2)
# fusées : seuls les lancements et les essais comptent, pas le ciel
fusees = [{"family": "aerospace", "type": "lancement"}] * 9 + [{"family": "space", "type": "essai"}]
assert av.trop_de_fusees(fusees, "lancement", "space") and not av.trop_de_fusees(fusees[1:], "lancement", "space")
assert not av.trop_de_fusees(fusees, "ciel", "space") and not av.trop_de_fusees(espace * 3, "lancement", "space")

# le fichier lui-même : complet, adresses uniques, dates vérifiées sur un autre site que la source
liste = av._lire_calendrier()
assert len({e["source_url"] for e in liste}) == len(liste)
# les cartes choisies à la main ne prennent pas la place des autres dans la semaine
adresses = [e["source_url"] for e in liste]
av.requests.get = lambda *a, **k: Reponse([{"family": "space", "feed": "science", "source_url": u} for u in adresses])
assert av.Quota(Base, log).semaine == 0
hote = lambda u: u.split("/")[2].removeprefix("www.")
for e in liste:
    assert e["type"] in av.TYPES + av.TYPES_ANCIENS and e["precision"] in ("jour", "mois", "avant"), e["title"]
    assert all(x["k"] in av.ICONES for x in e.get("pratique", [])), e["title"]
    assert bool(e.get("visible_regions")) if e["type"] == "ciel" else bool(e.get("lieu")), e["title"]
    assert set(e.get("visible_regions") or []) <= set(av.REGIONS) | {"FR", "ES"} or e["type"] == "ciel", e["title"]
    date.fromisoformat(e["event_date"])
    if "_verif" in e:
        assert av._deux_sites([e["source_url"], *e["_verif"]]), e["title"]
        assert len(e["title"].split(" : ", 1)[1].split()) <= 10, e["title"]

# ajout étalé (« _des ») et clés « _ » jamais envoyées à la base
futurs = []
av.calendrier(Base, [], futurs, date(2027, 1, 2), log)
premiers = {e["title"] for e in inseres}
assert any("pleine Lune" in t for t in premiers) and not any("Pokémon" in t for t in premiers), premiers
assert all(not k.startswith("_") for e in inseres for k in e)
n = len(inseres)
av.calendrier(Base, list(futurs), futurs, date(2027, 1, 5), log)
assert any("Pokémon" in e["title"] for e in inseres[n:]) and len({e["source_url"] for e in inseres}) == len(inseres)

# une date prouvée par la chaîne n'est plus écrasée par le fichier, et personne n'est alerté à chaque passage
plato = next(e for e in futurs if "Plato" in e["prevu"])
plato.update(event_date="2027-04-20", precision="jour", verifie_le="2027-02-10T08:00:00+00:00")
journal.clear()
av.calendrier(Base, [plato], [], date(2027, 2, 11), log)
assert plato["event_date"] == "2027-04-20" and not any(l.startswith("alerte") for l in journal), journal
# sauf si le fichier a été corrigé après (« _date_du »)
vrai = json.loads(json.dumps(av._lire_calendrier()))
for e in vrai:
    if e["source_url"] == plato["source_url"]:
        e.update(_date_du="2027-02-12", event_date="2027-05-02", precision="jour")
av._lire_calendrier = lambda: vrai
av.calendrier(Base, [plato], [], date(2027, 2, 12), log)
assert plato["event_date"] == "2027-05-02" and "alerte reporte" in journal, journal

# les deux questions demandent à qui l'événement parle
for schema in (av.SCHEMA, av.SCHEMA_LANCEMENTS["properties"]["lancements"]["items"]):
    assert {"public", "accroche"} <= set(schema["required"]) <= set(schema["properties"])
print("À venir pour le plus grand nombre : tout est bon")
