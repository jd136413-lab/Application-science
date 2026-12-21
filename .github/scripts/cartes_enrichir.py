# Robot « enrichir les cartes » (21/12/2026, demande de Maxime : « fais en sorte qu'il y ait le plus d'images possible »).
#
# Gratuit, sans IA, sans compte. Reprend les cartes déjà publiées dans la Release « cartes » et les complète :
#   wikipedia → pour chaque carte sans photo qui a un article Wikipédia (anglais, sinon français), la photo LIBRE
#               en tête de l'article (API pageimages, pilicense=free), si elle est sur Wikimedia Commons ;
#               + les 118 éléments chimiques (cartes « Méga spéciale ») : nom, description, photo, articles.
#   inat      → pour chaque espèce sans photo, une photo libre (CC0, CC BY, CC BY-SA) parmi toutes les photos de
#               l'espèce sur iNaturalist (et pas seulement la photo principale), 30 espèces par requête, 1 par seconde.
#   publier   → réunit tout, met une nouvelle version dans index.json (l'appli retélécharge alors les morceaux),
#               écrit les statistiques.
# Utilisation (voir .github/workflows/cartes.yml, branche « cartes/enrichir… ») :
#   python cartes_enrichir.py wikipedia entree/ sortie/
#   python cartes_enrichir.py inat entree/ sortie/
#   python cartes_enrichir.py publier entree/ sortie/ publie/
import glob, gzip, json, os, sys, time, urllib.parse, urllib.request

UA = 'NovaSTEM-cartes/1.0 (https://github.com/jd136413-lab/Application-science ; robot gratuit, 1 requête à la fois)'
QLEVER = 'https://qlever.cs.uni-freiburg.de/api/wikidata'
LICENCES_LIBRES = {'cc0', 'cc-by', 'cc-by-sa'}   # l'appli a des pubs : pas de « NC »
DEBUT = time.time()


def journal(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def get(url, accept='application/json', essais=5):
    for e in range(essais):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept}), timeout=180).read()
        except Exception as x:
            journal('  erreur', type(x).__name__, str(x)[:160], '→ nouvel essai dans', 10 * (e + 1), 's')
            time.sleep(10 * (e + 1))
    return None


def morceaux(dossier):
    for f in sorted(glob.glob(f'{dossier}/*.json.gz')):
        yield f, json.load(gzip.open(f, 'rt', encoding='utf-8'))


# ------------------------------------------------------------------ photos en tête des articles Wikipédia

def images_wikipedia(lang, titres):
    """titre → nom du fichier Commons (photo libre en tête de l'article), 50 titres par requête."""
    res, titres = {}, sorted(set(titres))
    for i in range(0, len(titres), 50):
        lot = titres[i:i + 50]
        url = f'https://{lang}.wikipedia.org/w/api.php?' + urllib.parse.urlencode({
            'action': 'query', 'prop': 'pageimages', 'piprop': 'original|name', 'pilicense': 'free', 'redirects': 1,
            'format': 'json', 'formatversion': 2, 'maxlag': 5, 'titles': '|'.join(lot)})
        brut = get(url)
        if not brut: continue
        q = json.loads(brut).get('query', {})
        vers = {}
        for n in q.get('normalized', []): vers[n['from']] = n['to']
        for r in q.get('redirects', []): vers[r['from']] = r['to']
        pages = {p.get('title'): p for p in q.get('pages', [])}
        for t in lot:
            cible = vers.get(vers.get(t, t), vers.get(t, t))
            p = pages.get(cible)
            src = ((p or {}).get('original') or {}).get('source', '')
            if p and p.get('pageimage') and '/wikipedia/commons/' in src:
                res[t] = p['pageimage'].replace('_', ' ')
        if (i // 50) % 200 == 0: journal(f'  {lang} : {i + len(lot)} / {len(titres)} titres, {len(res)} photos')
    return res


def etape_wikipedia(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    en, fr = [], []
    for _, cartes in morceaux(entree):
        for c in cartes:
            if c.get('img'): continue
            if c.get('we'): en.append(c['we'])
            elif c.get('wf'): fr.append(c['wf'])
    journal(f'cartes sans photo avec article : {len(en)} en anglais, {len(fr)} en français')
    trouve = {'en': images_wikipedia('en', en), 'fr': images_wikipedia('fr', fr)}
    with open(f'{sortie}/images_wikipedia.json', 'w', encoding='utf-8') as f:
        json.dump(trouve, f, ensure_ascii=False)
    journal(f'photos trouvées : {len(trouve["en"])} (anglais) + {len(trouve["fr"])} (français)')
    etape_elements(sortie)


# ------------------------------------------------------------------ les 118 éléments (cartes Méga spéciale)

ELEMENTS = '''PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX schema: <http://schema.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?i ?z (SAMPLE(?sy) AS ?sym) (SAMPLE(?lf) AS ?fr) (SAMPLE(?le) AS ?en) (SAMPLE(?df) AS ?dfr) (SAMPLE(?de) AS ?den)
  (SAMPLE(?im) AS ?img) (SAMPLE(?tf) AS ?wfr) (SAMPLE(?te) AS ?wen) (MAX(?s) AS ?n) WHERE {
  ?i wdt:P31 wd:Q11344 ; wdt:P1086 ?z ; wikibase:sitelinks ?s .
  OPTIONAL { ?i wdt:P246 ?sy }
  OPTIONAL { ?i rdfs:label ?lf . FILTER(LANG(?lf) = "fr") }
  OPTIONAL { ?i rdfs:label ?le . FILTER(LANG(?le) = "en") }
  OPTIONAL { ?i schema:description ?df . FILTER(LANG(?df) = "fr") }
  OPTIONAL { ?i schema:description ?de . FILTER(LANG(?de) = "en") }
  OPTIONAL { ?i wdt:P18 ?im }
  OPTIONAL { ?wf schema:about ?i ; schema:isPartOf <https://fr.wikipedia.org/> ; schema:name ?tf }
  OPTIONAL { ?we schema:about ?i ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?te }
} GROUP BY ?i ?z'''


def tsv_val(v):
    v = v.strip()
    if not v: return ''
    if v.startswith('<') and v.endswith('>'): return v[1:-1]
    if v.startswith('"'):
        return v[1:v.rfind('"')].replace('\\"', '"')
    return v


def etape_elements(sortie):
    brut = get(QLEVER + '?' + urllib.parse.urlencode({'query': ELEMENTS}), 'text/tab-separated-values')
    if not brut:
        journal('éléments : QLever ne répond pas, cartes des éléments non mises à jour')
        return
    lignes = brut.decode('utf-8').split('\n')
    tete = [h.lstrip('?') for h in lignes[0].split('\t')]
    par_z = {}
    for l in lignes[1:]:
        if not l.strip(): continue
        d = dict(zip(tete, map(tsv_val, l.split('\t'))))
        try:
            z = int(float(d['z']))
        except ValueError:
            continue
        if not 1 <= z <= 118: continue
        n = int(float(d.get('n') or 0))
        if z in par_z and par_z[z]['wk'] >= n: continue
        img = d.get('img', '')
        par_z[z] = {'q': d['i'].rsplit('/', 1)[-1], 'z': z, 'sym': d.get('sym') or None, 'fr': d.get('fr') or d.get('wfr') or None,
                    'en': d.get('en') or d.get('wen') or None, 'd': d.get('dfr') or None, 'de': d.get('den') or None,
                    'img': ('c:' + urllib.parse.unquote(img.split('Special:FilePath/')[1])) if 'Special:FilePath/' in img else None,
                    'wf': d.get('wfr') or None, 'we': d.get('wen') or None, 'wk': n, 'n': z}
    sans = [c['we'] for c in par_z.values() if not c['img'] and c['we']]
    for t, nom in images_wikipedia('en', sans).items():
        for c in par_z.values():
            if c['we'] == t: c['img'] = 'c:' + nom
    cartes = [{k: v for k, v in par_z[z].items() if v is not None} for z in sorted(par_z)]
    with open(f'{sortie}/elements.json', 'w', encoding='utf-8') as f:
        json.dump(cartes, f, ensure_ascii=False)
    journal(f'éléments : {len(cartes)} cartes, {sum(1 for c in cartes if c.get("img"))} avec photo')


# ------------------------------------------------------------------ toutes les photos iNaturalist d'une espèce

def etape_inat(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    especes = []
    for _, cartes in morceaux(entree):
        for c in cartes:
            if c['q'].startswith('inat:') and not c.get('img') and c.get('obs'):
                especes.append((c.get('obs') or 0, int(c['q'][5:])))
    especes.sort(reverse=True)                  # les plus observées d'abord (plus de chances d'avoir une photo libre)
    journal(f'espèces observées sans photo : {len(especes)}')
    fin = DEBUT + 320 * 60
    trouve, faits = {}, 0
    with open(f'{sortie}/images_inat.jsonl', 'w', encoding='utf-8') as f:
        for i in range(0, len(especes), 30):
            if time.time() > fin:
                journal('arrêt à l’heure limite (le reste attendra le prochain passage)')
                break
            ids = [str(e[1]) for e in especes[i:i + 30]]
            brut = get('https://api.inaturalist.org/v1/taxa/' + ','.join(ids))
            time.sleep(1.0)
            if not brut: continue
            for t in json.loads(brut).get('results', []):
                for tp in t.get('taxon_photos') or []:
                    ph = tp.get('photo') or {}
                    if (ph.get('license_code') or '').lower() in LICENCES_LIBRES and ph.get('medium_url'):
                        ligne = {'q': 'inat:%d' % t['id'], 'img': ph['medium_url'].replace('/medium.', '/large.'),
                                 'cr': (ph.get('attribution') or '')[:160]}
                        f.write(json.dumps(ligne, ensure_ascii=False) + '\n')
                        trouve[ligne['q']] = 1
                        break
            faits += len(ids)
            if (i // 30) % 300 == 0: journal(f'  {faits} / {len(especes)} espèces, {len(trouve)} photos libres trouvées')
    journal(f'iNaturalist : {faits} espèces regardées, {len(trouve)} photos libres trouvées')


# ------------------------------------------------------------------ publier

def etape_publier(entree, sortie, publie):
    os.makedirs(publie, exist_ok=True)
    wp = json.load(open(f'{sortie}/images_wikipedia.json', encoding='utf-8')) if os.path.exists(f'{sortie}/images_wikipedia.json') else {'en': {}, 'fr': {}}
    inat = {}
    if os.path.exists(f'{sortie}/images_inat.jsonl'):
        for l in open(f'{sortie}/images_inat.jsonl', encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                inat[d['q']] = d
    index = json.load(open(f'{entree}/index.json', encoding='utf-8'))
    avant, apres, total = {}, {}, {}
    for chemin, cartes in morceaux(entree):
        album = os.path.basename(chemin).split('-')[0]
        for c in cartes:
            total[album] = total.get(album, 0) + 1
            if c.get('img'):
                avant[album] = avant.get(album, 0) + 1
            else:
                if c['q'] in inat:
                    c['img'], c['cr'] = inat[c['q']]['img'], inat[c['q']]['cr']
                elif c.get('we') and c['we'] in wp['en']:
                    c['img'] = 'c:' + wp['en'][c['we']]
                elif c.get('wf') and c['wf'] in wp['fr']:
                    c['img'] = 'c:' + wp['fr'][c['wf']]
            if c.get('img'): apres[album] = apres.get(album, 0) + 1
        with gzip.open(f'{publie}/{os.path.basename(chemin)}', 'wt', encoding='utf-8') as f:
            json.dump(cartes, f, ensure_ascii=False, separators=(',', ':'))
    if os.path.exists(f'{sortie}/elements.json'):
        el = json.load(open(f'{sortie}/elements.json', encoding='utf-8'))
        with gzip.open(f'{publie}/elements-10-0.json.gz', 'wt', encoding='utf-8') as f:
            json.dump(el, f, ensure_ascii=False, separators=(',', ':'))
        index['albums']['elements'] = {'10': {'cartes': len(el), 'morceaux': 1}}
    index['version'] = time.strftime('%Y-%m-%d-%H%M')
    with open(f'{publie}/index.json', 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False)
    lignes = [f'Cartes NovaSTEM enrichies le {index["version"]} : photos en plus (Wikipédia, iNaturalist) et cartes des éléments.\n',
              '| Album | Cartes | Photo avant | Photo après |', '|---|---|---|---|']
    for a in total:
        lignes.append(f'| {a} | {total[a]:,} | {avant.get(a, 0) / total[a]:.0%} | {apres.get(a, 0) / total[a]:.0%} |'.replace(',', ' '))
    t, av, ap = sum(total.values()), sum(avant.values()), sum(apres.values())
    lignes.append(f'| **tout** | {t:,} | {av / t:.0%} | {ap / t:.0%} |'.replace(',', ' '))
    with open(f'{publie}/../stats.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lignes) + '\n')
    journal('\n'.join(lignes))


if __name__ == '__main__':
    e = sys.argv[1]
    if e == 'wikipedia': etape_wikipedia(sys.argv[2], sys.argv[3])
    elif e == 'inat': etape_inat(sys.argv[2], sys.argv[3])
    elif e == 'publier': etape_publier(sys.argv[2], sys.argv[3], sys.argv[4])
