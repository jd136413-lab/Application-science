"""Relais de la chaîne « Sonnet + Opus » (24/12) : les programmes de l'agent tournent SANS l'API Claude.

Vidéos, images, titres, traductions, onglet « À venir », contrôle du dimanche, propositions des lecteurs :
c'est exactement le code de l'agent. Seules deux choses sont remplacées pendant qu'il tourne :
  • Claude (ClientRelais) : la question est déposée dans le repo privé (relais/questions.json) ; la session
    Claude y répond (abonnement) et le workflow est relancé avec les réponses, jusqu'à ce qu'il n'en reste plus ;
  • la base et le web (Simulation) : les pages lues sont gardées, pour que chaque relance voie la même chose ;
    les écritures sont seulement NOTÉES. Elles ne partent vraiment que par appliquer(), à la fin.
Voir qualite/CHAINE.md.
"""

import base64
import gzip
import hashlib
import io
import json
import os
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace

import requests
from requests.structures import CaseInsensitiveDict

DOSSIER = "relais"
TAILLE_MAX = 3_000_000
_INSTANT = re.compile(r"(\d{4}-\d\d-\d\d)T\d\d:\d\d[\d:.]*(?:Z|[+-]\d\d:?\d\d)?")
_ORIGINE = _VRAIE = requests.sessions.Session.request


def _sha(*x) -> str:
    return hashlib.sha1(json.dumps(x, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


# ------------------------------------------------------------- Claude remplacé par des questions

class SansReponse(Exception):
    """La session n'a pas encore répondu : l'agent traite déjà ce cas comme une panne de Claude."""


def _texte(systeme) -> str:
    return systeme if isinstance(systeme, str) else "\n".join(b.get("text", "") for b in systeme or [])


class ClientRelais:
    """Même usage que anthropic.Anthropic() pour messages.create(...)."""

    def __init__(self, reponses: dict | None = None):
        self.reponses = reponses or {}
        self.questions, self.consignes, self.images = {}, {}, {}
        self.reportees = self.bloquantes = 0
        self.apres_tout: set[str] = set()       # consignes posées seulement quand rien d'autre n'attend
        self.sans_liste: dict[str, str] = {}    # consigne → motif à retirer de la clé (liste qui change)
        self.verrou = threading.Lock()
        self.messages = SimpleNamespace(create=self.creer)

    def restantes(self) -> int:
        return len(self.questions) + self.reportees

    def creer(self, *, system="", messages=(), output_config=None, tools=None, **_):
        consigne = _texte(system)
        schema = ((output_config or {}).get("format") or {}).get("schema")
        contenu = messages[0]["content"]
        textes, images = [], []
        for b in [{"type": "text", "text": contenu}] if isinstance(contenu, str) else contenu:
            if b.get("type") == "image":
                images.append(b["source"])
                textes.append(f"[image {len(images) - 1}]")
            else:
                textes.append(b.get("text", ""))
        texte = "\n".join(textes)
        stable = _INSTANT.sub(r"\1", texte)
        if consigne in self.sans_liste:
            stable = re.sub(self.sans_liste[consigne], "", stable, flags=re.S)
        cle = _sha(consigne, schema, stable, [_sha(i["data"]) for i in images])[:10]
        rep = self.reponses.get(cle)
        manque = [k for k in (schema or {}).get("required", []) if not isinstance(rep, dict) or k not in rep]
        if rep is not None and not manque:
            t = rep if isinstance(rep, str) else json.dumps(rep, ensure_ascii=False)
            return SimpleNamespace(content=[SimpleNamespace(type="text", text=t)], stop_reason="end_turn",
                                   usage=SimpleNamespace(input_tokens=0, output_tokens=0, cache_read_input_tokens=0,
                                                         cache_creation_input_tokens=0, server_tool_use=None))
        with self.verrou:
            tardive = consigne in self.apres_tout
            if tardive and self.bloquantes:
                self.reportees += 1
                raise SansReponse(cle)
            c = "c" + _sha(consigne, schema)[:6]
            self.consignes[c] = {"consigne": consigne, "schema": schema}
            q = {"cle": cle, "consigne": c, "contenu": texte}
            if images:
                q["images"] = []
                for k, i in enumerate(images):
                    nom = f"{DOSSIER}/images/{cle}-{k}.{'png' if 'png' in i['media_type'] else 'jpg'}"
                    self.images[nom] = i["data"]
                    q["images"].append(nom)
            if tools:
                q["recherche_web"] = True
            if rep is not None:
                q["remarque"] = f"réponse incomplète, il manque : {', '.join(manque)}"
            self.questions[cle] = q
            self.bloquantes += not tardive
        raise SansReponse(cle)

    def deposer(self, depot) -> None:
        depot.vider(f"{DOSSIER}/images")
        for nom, data in self.images.items():
            os.makedirs(os.path.dirname(depot.chemin(nom)), exist_ok=True)
            with open(depot.chemin(nom), "wb") as f:
                f.write(base64.b64decode(data))
        depot.ecrire(f"{DOSSIER}/questions.json", {"consignes": self.consignes, "questions": list(self.questions.values())})


def appeler(client, demandes: dict, par_lot, attente, log) -> tuple[dict, float]:
    """Remplace redaction._appeler (lots et nouveaux essais inutiles ici)."""
    res = {}
    for cid, p in demandes.items():
        try:
            m = client.messages.create(**p)
            res[cid] = (m.content[0].text, m.usage, False, m.stop_reason)
        except SansReponse:
            res[cid] = ("", None, False, "question posée")
    return res, 0.0


# ------------------------------------------------------------- filtres de la base (PostgREST)

def _brut(v) -> str:
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def _teste(v, cond: str) -> bool:
    op, _, val = cond.partition(".")
    if op == "not":
        return not _teste(v, val)
    if op == "is":
        return v is None if val == "null" else v is (val == "true")
    if v is None:
        return False
    s = _brut(v)
    if op == "in":
        return s in val.strip("()").split(",")
    if op in ("like", "ilike"):
        return re.fullmatch(".*".join(map(re.escape, val.split("*"))), s, re.S | (re.I if op == "ilike" else 0)) is not None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        s, val = float(v), float(val)
    return {"eq": s == val, "neq": s != val, "gt": s > val, "gte": s >= val, "lt": s < val, "lte": s <= val}.get(op, True)


_HORS_FILTRE = {"select", "order", "limit", "offset", "on_conflict", "and"}


def correspond(ligne: dict, params: dict, connues_seulement: bool = False) -> bool:
    for k, cond in (params or {}).items():
        if k in _HORS_FILTRE:
            continue
        if k == "or":
            morceaux = [x.partition(".") for x in str(cond)[1:-1].split(",")]
            if not any(_teste(ligne.get(c), t) for c, _, t in morceaux):
                return False
        elif not (connues_seulement and k not in ligne) and not _teste(ligne.get(k), str(cond)):
            return False
    return True


# ------------------------------------------------------------- base et web

class _Brut(io.BytesIO):
    def read(self, n=-1, decode_content=None):
        return super().read(n)

    def read1(self, n=-1, decode_content=None):
        return super().read1(n)


def _reponse(statut: int, corps: bytes, url: str = "", entetes: dict | None = None, encodage: str | None = "utf-8"):
    r = requests.Response()
    r.status_code, r._content, r._content_consumed, r.url, r.encoding = statut, corps, True, url, encodage
    r.headers, r.raw = CaseInsensitiveDict(entetes or {"content-type": "application/json"}), _Brut(corps)
    return r


def _json(statut: int, objet, url: str = ""):
    return _reponse(statut, json.dumps(objet, ensure_ascii=False, default=str).encode(), url)


def _supabase() -> str:
    return os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/"


def comme_avant(instant: str) -> None:
    """Essai comparatif : la base est lue comme elle était à cet instant (sans ce que l'agent a ajouté depuis)."""
    if not instant:
        return
    datetime.fromisoformat(instant)
    global _ORIGINE
    vraie, base = _ORIGINE, _supabase()

    def request(session, method, url, **k):
        if method.upper() == "GET" and url in (base + "advances", base + "upcoming_events"):
            k["params"] = dict(k.get("params") or {}, **{"and": f'(created_at.lt."{instant}")'})
        return vraie(session, method, url, **k)
    _ORIGINE = requests.sessions.Session.request = request


def ajoute_depuis(instant: str, entetes: dict) -> dict:
    """Essai comparatif : ce que l'agent a publié depuis cet instant (texte actuel, donc après correction)."""
    res = {}
    for table in ("advances", "upcoming_events"):
        r = _VRAIE(requests.Session(), "GET", _supabase() + table, headers=entetes, timeout=30, params={
            "select": "*", "created_at": f"gte.{instant}", "order": "created_at.asc", "limit": "100"})
        r.raise_for_status()
        res[table] = r.json()
    return res


class Simulation:
    """Le temps d'un « with » : lectures gardées, écritures notées (et visibles par les lectures suivantes)."""

    def __init__(self, depot, famille_de):
        self.depot, self.famille_de, self.base = depot, famille_de, _supabase()
        self.ecritures, self.ajoutees, self.modifiees = [], {}, {}
        self.supprimees = set()
        self.verrou = threading.RLock()

    def __enter__(self):
        sim = self
        self._sleep, self._request = time.sleep, requests.sessions.Session.request
        time.sleep = lambda s: None                 # aucune vraie attente utile : pas d'appel à Claude
        requests.sessions.Session.request = lambda s, method, url, **k: sim.demande(s, method.upper(), url, k)
        return self

    def __exit__(self, *_):
        time.sleep, requests.sessions.Session.request = self._sleep, self._request

    # --- lectures

    def garder(self, nom: str, calcul):
        """Résultat gardé dans le repo privé (une seule fois par collecte)."""
        chemin = self.depot.chemin(DOSSIER, "lectures", nom + ".json.gz")
        if os.path.exists(chemin):
            with gzip.open(chemin, "rt", encoding="utf-8") as f:
                return json.load(f)
        res = calcul()
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with gzip.open(chemin, "wt", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        return res

    def lire(self, session, url: str, k: dict):
        params = k.get("params") or {}
        cle = _sha(url, _INSTANT.sub(r"\1", json.dumps(sorted(params.items()), default=str)), k.get("allow_redirects", True))

        def vrai():
            try:
                r = _ORIGINE(session, "GET", url, **dict(k, stream=True, timeout=k.get("timeout") or 30))
                corps = b""
                for bloc in r.iter_content(65536):
                    corps += bloc
                    if len(corps) >= TAILLE_MAX:
                        break
                r.close()
            except Exception as ex:
                return {"erreur": ex.__class__.__name__}
            if "youtube.com/shorts/" in url:
                corps = b""                         # seul le code de réponse sert (videos._duree)
            return {"statut": r.status_code, "url": r.url, "encodage": r.encoding,
                    "entetes": {n: r.headers[n] for n in ("content-type", "location") if n in r.headers},
                    "corps": base64.b64encode(corps).decode()}
        d = self.garder(cle, vrai)
        if "erreur" in d:
            raise requests.ConnectionError(d["erreur"])
        return _reponse(d["statut"], base64.b64decode(d["corps"]), d["url"], d["entetes"], d["encodage"])

    def lire_base(self, session, url: str, k: dict):
        r = self.lire(session, url, k)
        table, params = url[len(self.base):], k.get("params") or {}
        if r.status_code != 200 or not isinstance(r.json(), list):
            return r
        with self.verrou:
            res = []
            for l in r.json():
                i = l.get("id")
                if (table, i) in self.supprimees:
                    continue
                m = self.modifiees.get((table, i))
                if m and not correspond({**l, **m}, params, connues_seulement=True):
                    continue
                res.append({**l, **{c: v for c, v in (m or {}).items() if c in l}})
            select = str(params.get("select") or "*")
            if str(params.get("offset", "0")) == "0":
                # ligne modifiée pendant le passage, que la base ne renvoie pas pour ce filtre
                for (t, i), m in self.modifiees.items():
                    if t == table and "id" in select.split(",") and all(l.get("id") != i for l in r.json()):
                        d = self.lire(session, url, dict(k, params={"select": "*", "id": f"eq.{i}"})).json()
                        if d and correspond({**d[0], **m}, params):
                            res.append({c: {**d[0], **m}.get(c) for c in select.split(",")})
                neuves = [l for l in self.ajoutees.get(table, []) if (table, l["id"]) not in self.supprimees
                          and correspond(l, params)]
                res += [dict(l) if select == "*" else {c: l.get(c) for c in select.split(",")} for l in neuves]
                col, _, sens = str(params.get("order") or "").split(",")[0].partition(".")
                if neuves and col and all(col in l for l in res):
                    res.sort(key=lambda l: _brut(l[col] or ""), reverse=sens.startswith("desc"))
        return _json(200, res[:int(params["limit"])] if params.get("limit") else res, url)

    # --- écritures (notées)

    def ecrire_base(self, session, methode: str, url: str, k: dict):
        table, params, corps = url[len(self.base):], dict(k.get("params") or {}), k.get("json")
        prefer = (k.get("headers") or {}).get("Prefer", "")
        with self.verrou:
            note = {"methode": methode, "table": table, "params": params, "corps": json.loads(json.dumps(corps, default=str)),
                    "prefer": prefer}
            if methode == "POST":
                if table not in ("advances", "upcoming_events"):
                    self.ecritures.append(note)
                    return _json(201, [], url)
                # une fiche par lien ET par fil (un article « les deux » en donne deux), une carte par lien
                unique = {c: corps.get(c) for c in (("source_url", "feed") if table == "advances" else ("source_url",))}
                deja = [l for l in self.ajoutees.get(table, []) if all(l.get(c) == v for c, v in unique.items())] or \
                    self.lire(session, url, {"params": {"select": "id", **{c: f"eq.{v}" for c, v in unique.items()}},
                                             "headers": k.get("headers")}).json()
                if deja:
                    return _json(201, [], url) if "ignore-duplicates" in prefer else _json(409, {}, url)
                ligne = dict(note["corps"], id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{table} {json.dumps(unique)}")),
                             created_at=datetime.now(timezone.utc).isoformat())
                ligne.setdefault("traductions", {})
                ligne.setdefault("blocs", [])
                if table == "advances":
                    ligne.setdefault("en_attente", False)
                    ligne["family"] = self.famille_de(ligne.get("theme"))
                self.ajoutees.setdefault(table, []).append(ligne)
                self.ecritures.append(dict(note, id=ligne["id"]))
                return _json(201, [ligne], url)
            self.ecritures.append(note)
            i = str(params.get("id", ""))[3:]
            for l in self.ajoutees.get(table, []):
                if correspond(l, params):
                    if methode == "DELETE":
                        self.supprimees.add((table, l["id"]))
                    else:
                        l.update(note["corps"])
            if i and all(l["id"] != i for l in self.ajoutees.get(table, [])):
                if methode == "DELETE":
                    self.supprimees.add((table, i))
                else:
                    self.modifiees.setdefault((table, i), {}).update(note["corps"])
        return _reponse(204, b"", url)

    def demande(self, session, methode: str, url: str, k: dict):
        if url.startswith(self.base):
            return self.lire_base(session, url, k) if methode == "GET" else self.ecrire_base(session, methode, url, k)
        if methode != "GET":
            raise requests.ConnectionError("envoi interdit pendant la simulation")
        return self.lire(session, url, k)

    def noter_envoi(self, nom: str, *args) -> None:
        """Notification : envoyée seulement par appliquer()."""
        self.ecritures.append({"envoi": nom, "args": json.loads(json.dumps(args, default=str))})

    # --- vraies écritures, à la fin

    def appliquer(self, entetes: dict, envoyer) -> tuple[dict, int]:
        """Rejoue les écritures notées. Renvoie ({identifiant simulé: vrai ou None}, erreurs)."""
        ids, erreurs = {}, 0

        def vrais(objet):
            t = json.dumps(objet, ensure_ascii=False)
            if any(v is None and i in t for i, v in ids.items()):
                return None                         # la fiche ou la carte n'a pas pu être ajoutée
            for i, v in ids.items():
                t = t.replace(i, v or i)
            return json.loads(t)

        for e in self.ecritures:
            if "envoi" in e:
                args = [vrais(a) if not isinstance(a, list) else [x for x in map(vrais, a) if x] for a in e["args"]]
                if all(args):
                    envoyer(e["envoi"], args)
                continue
            d = vrais([e["params"], e["corps"]])
            if d is None:
                continue
            h = dict(entetes, Prefer="return=representation" + (",resolution=ignore-duplicates" if "ignore-duplicates" in e["prefer"]
                                                               else ",resolution=merge-duplicates" if "merge-duplicates" in e["prefer"] else ""))
            r = None
            for essai in range(2):
                try:
                    r = _ORIGINE(requests.Session(), e["methode"], self.base + e["table"], params=d[0], json=d[1],
                                 headers=h, timeout=30)
                    if r.status_code < 500:
                        break
                except requests.RequestException:
                    r = None
                time.sleep(3)
            ok = r is not None and r.status_code < 300
            if e.get("id"):
                ids[e["id"]] = r.json()[0]["id"] if ok and r.json() else None
            erreurs += not ok and not (r is not None and r.status_code == 409)
        return ids, erreurs


def installer(client: ClientRelais, sim: Simulation) -> None:
    """Branche le relais dans les programmes de l'agent (à faire avant d'importer un programme qui crée son client)."""
    import anthropic
    import a_venir
    import notifications
    import redaction
    import traduction_a_venir
    import videos

    anthropic.Anthropic = lambda *a, **k: client
    os.environ.setdefault("ANTHROPIC_API_KEY", "relais")        # seulement vérifiée présente ; aucun appel possible
    redaction._appeler = appeler
    notifications.envoyer = lambda fiches, log: (sim.noter_envoi("envoyer", fiches), (len(fiches), 0))[1]
    notifications.envoyer_arrive = lambda evt, fiche, log: (sim.noter_envoi("envoyer_arrive", evt, fiche), True)[1]
    notifications.envoyer_changement = lambda evt, nature, log: (sim.noter_envoi("envoyer_changement", evt, nature), True)[1]
    client.apres_tout |= {a_venir.CONSIGNE_DOUBLONS, a_venir.CONSIGNE_LIENS,
                          *(traduction_a_venir.CONSIGNE.format(langue=x) for x in traduction_a_venir.LANGUES.values())}
    client.sans_liste[a_venir.CONSIGNE] = r"Événements déjà dans l'onglet :.*?\n\n(?=Article \()"
    vraie_liste = videos.videos_chaines

    def videos_chaines(log=print):
        def calcul():
            return {"videos": vraie_liste(log), "durees": videos._DUREES}
        d = sim.garder("chaines-youtube", calcul)
        videos._DUREES.update(d["durees"])
        return d["videos"]
    sim_lire = sim.lire

    def lire(session, url, k):                      # pages YouTube des chaînes (1 Mo chacune) : non gardées
        if "youtube.com/@" in url or "youtube.com/channel/" in url or "youtube.com/feeds/" in url:
            return _ORIGINE(session, "GET", url, **k)
        return sim_lire(session, url, k)
    sim.lire, videos.videos_chaines = lire, videos_chaines
