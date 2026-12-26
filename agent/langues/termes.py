"""Noms de référence (Wikidata, licence CC0) des réponses courtes des jeux, pour relire les traductions."""
import json, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, "agent/langues")
import traduire as t
def api(site, **p):
    u = f"https://{site}/w/api.php?" + urllib.parse.urlencode({**p, "format": "json", "formatversion": 2})
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "glossary-check/1.0"}), timeout=40))
        except Exception as e: print(repr(e)[:90]); time.sleep(5 * (i + 1))
    return {}
T = {}
for g in t.groupes("jeux"):
    for f, e in g:
        e = str(e).strip()
        if len(e) <= 34 and not re.match(r"^(About |Around )?[\d.,’‘]", e): T[e] = re.sub(r"^(The|A|An) ", "", e).strip("‘’“”")
titres = sorted({x[:1].upper() + x[1:] for x in T.values()} ); print(len(T), len(titres))
Q = {}
for i in range(0, len(titres), 50):
    q = api("en.wikipedia.org", action="query", titles="|".join(titres[i:i + 50]), redirects=1, prop="pageprops", ppprop="wikibase_item|disambiguation").get("query", {})
    suite = {}
    for x in q.get("normalized", []) + q.get("redirects", []): suite[x["from"]] = x["to"]
    pages = {p["title"]: p.get("pageprops", {}) for p in q.get("pages", [])}
    for a in titres[i:i + 50]:
        b = a
        for _ in range(3): b = suite.get(b, b)
        pp = pages.get(b, {})
        if "wikibase_item" in pp and "disambiguation" not in pp: Q[a] = pp["wikibase_item"]
    time.sleep(.3)
ids = sorted(set(Q.values())); N = {}; print(len(Q), len(ids))
L = "|".join([*t.LANGUES, "pt-br", "zh-cn", "zh-hans", "en"])
for i in range(0, len(ids), 50):
    for k, x in api("www.wikidata.org", action="wbgetentities", ids="|".join(ids[i:i + 50]), props="labels|aliases", languages=L).get("entities", {}).items():
        n = {l: [v["value"]] for l, v in x.get("labels", {}).items()}
        for l, v in x.get("aliases", {}).items(): n.setdefault(l, []).extend(y["value"] for y in v)
        N[k] = n
    time.sleep(.3)
json.dump({e: N.get(Q.get(x[:1].upper() + x[1:])) for e, x in T.items()}, open("termes.json", "w"), ensure_ascii=False)
