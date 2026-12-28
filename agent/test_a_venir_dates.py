"""Dates de l'onglet « À venir » (28/12, demande de Maxime) : plus de « Reporté » à tort. Gratuit, sans réseau."""
from datetime import date

import a_venir as av

envois, ecrits = [], []
av.notifications.envoyer_changement = lambda e, nature, log: envois.append(nature)
av._modifier = lambda db, e, champs: (ecrits.append(champs), e.update(champs))
av._date_dans_blocs = lambda *a: None
rien = lambda *a: None


def essai(carte, nouveau, statut="prevu"):
    envois.clear()
    e = {"id": "1", "title": "Jeux vidéo : GTA 6", "precision": "jour", "statut": "prevu", **carte}
    av._changement(None, e, nouveau, statut, "", rien)
    return e, list(envois)


def jour(d, utc=None):
    return {"event_date": d, "precision": "jour", "event_utc": utc, "event_time": None}


# GTA 6 : l'heure (minuit à Paris) disparaît, la date « avance » d'un jour → pas un report
e, n = essai({"event_date": "2026-11-18", "event_utc": "2026-11-18T23:00:00+00:00"}, jour("2026-11-19"))
assert e["statut"] == "prevu" and "reporte" not in n and e["event_date"] == "2026-11-19", (e, n)
# même jour, autre heure → jamais « Reporté »
e, n = essai({"event_date": "2026-12-28", "event_utc": "2026-12-28T09:44:00+00:00"}, jour("2026-12-28", "2026-12-28T12:00:00+00:00"))
assert e["statut"] == "prevu" and n == ["precise"], (e, n)
# minuit passé de deux heures → pas un report
e, n = essai({"event_date": "2026-12-28", "event_utc": "2026-12-28T22:30:00+00:00"}, jour("2026-12-29", "2026-12-29T00:30:00+00:00"))
assert e["statut"] == "prevu" and n == ["precise"], (e, n)
# vrai report de cinq jours
e, n = essai({"event_date": "2026-12-23", "event_utc": "2026-12-23T09:44:00+00:00"}, jour("2026-12-28", "2026-12-28T09:44:00+00:00"))
assert e["statut"] == "reporte" and e["previous_date"] == "2026-12-23" and n == ["reporte"], (e, n)
# « en janvier » : fin du mois, sans alerte quand le rangement passe du 1er au 31
assert av._champs_quand(date(2027, 1, 1), "mois", None)["event_date"] == "2027-01-31"
assert av._champs_quand(date(2028, 2, 1), "mois", None)["event_date"] == "2028-02-29"
e, n = essai({"event_date": "2027-01-01", "precision": "mois"}, av._champs_quand(date(2027, 1, 1), "mois", None))
assert n == [], (e, n)

# nouvelle date : deux sites différents, sinon refusée
auj = date(2026, 12, 28)
rep = {"verdict": "change", "date": "2027-03-31", "precision": "avant", "heure": "", "fuseau": "", "raison": "",
       "sources": ["https://www.a.com/1", "https://a.com/2"]}
assert av._date_prouvee(rep, auj) is None
assert av._date_prouvee(dict(rep, sources=["https://a.com/1", "https://b.org/2"]), auj)["event_date"] == "2027-03-31"
assert av._date_prouvee(dict(rep, verdict="confirme", sources=["https://a.com", "https://b.org"]), auj) is None

# ordre : passé sans nouvelles, puis événement proche, puis vieille vérification ; le reste n'est pas redemandé
carte = lambda t, d, vu, **k: {"title": t, "event_date": d, "verifie_le": vu, "source_url": "https://x.fr", **k}
liste = [carte("loin", "2027-06-01", "2026-11-01"), carte("proche", "2027-01-06", "2026-12-20"),
         carte("passé", "2026-12-22", "2026-12-20"), carte("vu", "2027-01-06", "2026-12-28"),
         carte("arrivé", "2026-12-22", "2026-12-20", advance_id="z"), carte("ciel", "2027-01-03", "", type="ciel"),
         carte("passé vérifié", "2026-12-22", "2026-12-23")]
assert [x["title"] for x in av.a_verifier(liste, auj)] == ["passé", "proche", "loin"]


# relais : la question part avec « recherche_web », puis la réponse est appliquée
import relais
c = relais.ClientRelais()
carte1 = carte("Énergie : Akkuyu", "2026-12-01", "2026-11-16", id="1", precision="mois", statut="prevu")
av.verifier_dates(None, c, "m", [carte1], auj, {"in": 0, "out": 0}, rien)
q = list(c.questions.values())
assert len(q) == 1 and q[0]["recherche_web"], q
c = relais.ClientRelais({q[0]["cle"]: dict(rep, sources=["https://a.com/1", "https://b.org/2"])})
av.verifier_dates(None, c, "m", [carte1], auj, {"in": 0, "out": 0}, rien)
assert carte1["event_date"] == "2027-03-31" and carte1["precision"] == "avant" and not c.questions, carte1
print("Dates « À venir » : tout est bon.")
