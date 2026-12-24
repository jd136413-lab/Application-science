# Robot « enrichir les cartes » (21/12/2026, demande de Maxime : « fais en sorte qu'il y ait le plus d'images possible »).
#
# Gratuit, sans IA, sans compte. Reprend les cartes déjà publiées dans la Release « cartes » et les complète :
#   wikipedia → pour chaque carte sans photo qui a un article Wikipédia (anglais, sinon français), la photo LIBRE
#               en tête de l'article (API pageimages, pilicense=free), si elle est sur Wikimedia Commons ;
#               + les 118 éléments chimiques (cartes « Méga spéciale ») : nom, description, photo, articles.
#   inat      → pour chaque espèce sans photo, une photo libre (CC0, CC BY, CC BY-SA) parmi toutes les photos de
#               l'espèce sur iNaturalist (et pas seulement la photo principale), 30 espèces par requête, 1 par seconde.
#   infos     → (21/12, choix de Maxime des infos de chaque carte) va chercher sur Wikidata (QLever) : famille,
#               population estimée et liste rouge des espèces ; sexe, âge, pays, lieu de naissance et grands prix
#               des savants ; taille, distance et éclat des objets du ciel ; date et auteur des découvertes.
#   publier   → réunit tout, met une nouvelle version dans index.json (l'appli retélécharge alors les morceaux),
#               écrit les statistiques.
# Utilisation (voir .github/workflows/cartes.yml, branche « cartes/enrichir… ») :
#   python cartes_enrichir.py wikipedia entree/ sortie/
#   python cartes_enrichir.py inat entree/ sortie/
#   python cartes_enrichir.py infos entree/ sortie/
#   python cartes_enrichir.py publier entree/ sortie/ publie/
import glob, gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request

UA = 'NovaSTEM-cartes/1.0 (https://github.com/jd136413-lab/Application-science ; robot gratuit, 1 requête à la fois)'
QLEVER = 'https://qlever.dev/api/wikidata'      # nouvelle adresse de QLever (l'ancienne redirige)
LICENCES_LIBRES = {'cc0', 'cc-by', 'cc-by-sa'}   # l'appli a des pubs : pas de « NC »
DEBUT = time.time()


def journal(*a, sep=" "):
    print(time.strftime("%H:%M:%S"), *a, sep=sep, flush=True)


_dernier = [0.0]


def get(url, accept='application/json', essais=5):
    for e in range(essais):
        try:
            if 'wikipedia.org' in url:      # Wikipédia : jamais plus d'une demande par seconde, toutes langues confondues
                time.sleep(max(0, _dernier[0] + 1.0 - time.time()))
                _dernier[0] = time.time()
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept}), timeout=180).read()
        except Exception as x:
            attente = 10 * (e + 1)
            if isinstance(x, urllib.error.HTTPError) and x.code == 429:      # « trop de demandes » : on attend ce que le site demande
                r = x.headers.get('Retry-After') or ''
                attente = max(30 * (e + 1), int(r) if r.isdigit() else 0)
            journal('  erreur', type(x).__name__, str(x)[:160], '→ nouvel essai dans', attente, 's')
            time.sleep(attente)
    return None


def sans_images_passe_partout(images, limite=2):
    """Retire les images qui servent à plus de deux cartes (drapeaux, symboles, schémas d'illustration générale)."""
    n = {}
    for f in images.values(): n[f] = n.get(f, 0) + 1
    return {k: f for k, f in images.items() if n[f] <= limite}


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
            if p and p.get('pageimage') and '/wikipedia/commons/' in src and not p['pageimage'].lower().endswith(('.pdf', '.djvu', '.webm', '.ogv')):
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


# ------------------------------------------------------------------ infos des cartes (Wikidata par QLever)

PREFIXES = '''PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX psv: <http://www.wikidata.org/prop/statement/value/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
'''
LABEL = 'OPTIONAL {{ § rdfs:label §f . FILTER(LANG(§f) = "fr") }} OPTIONAL {{ § rdfs:label §e . FILTER(LANG(§e) = "en") }}'
REQUETES = {
    # vivant : famille (en remontant jusqu'à 4 niveaux : genre, tribu, sous-famille…), population, liste rouge
    'famille': 'SELECT ?i ?f ?fs ?ff ?fe WHERE {{ VALUES ?i {{ {ids} }} {{ ?i wdt:P171 ?f }} UNION {{ ?i wdt:P171/wdt:P171 ?f }} '
               'UNION {{ ?i wdt:P171/wdt:P171/wdt:P171 ?f }} UNION {{ ?i wdt:P171/wdt:P171/wdt:P171/wdt:P171 ?f }} '
               '?f wdt:P105 wd:Q35409 . OPTIONAL {{ ?f wdt:P225 ?fs }} ' + LABEL.replace('§', '?f') + ' }}',
    'population': 'SELECT ?i ?pop ?date WHERE {{ VALUES ?i {{ {ids} }} ?i p:P1082 ?st . ?st ps:P1082 ?pop . OPTIONAL {{ ?st pq:P585 ?date }} }}',
    'uicn': 'SELECT ?i ?sl WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P141 ?s . ?s rdfs:label ?sl . FILTER(LANG(?sl) = "en") }}',
    # savants
    'savant': 'SELECT ?i ?sx ?b ?m ?l ?lf ?le WHERE {{ VALUES ?i {{ {ids} }} OPTIONAL {{ ?i wdt:P21 ?sx }} OPTIONAL {{ ?i wdt:P569 ?b }} '
              'OPTIONAL {{ ?i wdt:P570 ?m }} OPTIONAL {{ ?i wdt:P19 ?l . ' + LABEL.replace('§', '?l') + ' }} }}',
    'pays': 'SELECT DISTINCT ?i ?c ?cf ?ce WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P27 ?c . ' + LABEL.replace('§', '?c') + ' }}',
    'prix': 'SELECT ?i ?pl ?date WHERE {{ VALUES ?i {{ {ids} }} ?i p:P166 ?st . ?st ps:P166 ?pr . ?pr rdfs:label ?pl . '
            'FILTER(LANG(?pl) = "en") OPTIONAL {{ ?st pq:P585 ?date }} }}',
    # ciel : diamètre, rayon, distance (avec l'unité), magnitude apparente
    'diametre': 'SELECT ?i ?a ?ul WHERE {{ VALUES ?i {{ {ids} }} ?i p:P2386 ?st . ?st psv:P2386 ?v . ?v wikibase:quantityAmount ?a ; '
                'wikibase:quantityUnit ?u . OPTIONAL {{ ?u rdfs:label ?ul . FILTER(LANG(?ul) = "en") }} }}',
    'rayon': 'SELECT ?i ?a ?ul WHERE {{ VALUES ?i {{ {ids} }} ?i p:P2120 ?st . ?st psv:P2120 ?v . ?v wikibase:quantityAmount ?a ; '
             'wikibase:quantityUnit ?u . OPTIONAL {{ ?u rdfs:label ?ul . FILTER(LANG(?ul) = "en") }} }}',
    'distance': 'SELECT ?i ?a ?ul WHERE {{ VALUES ?i {{ {ids} }} ?i p:P2583 ?st . ?st psv:P2583 ?v . ?v wikibase:quantityAmount ?a ; '
                'wikibase:quantityUnit ?u . OPTIONAL {{ ?u rdfs:label ?ul . FILTER(LANG(?ul) = "en") }} }}',
    'magnitude': 'SELECT ?i ?mag WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P1215 ?mag }}',
    # découvertes : autres dates (création, publication, moment) et auteur (créateur, développeur, auteur)
    'decouverte': 'SELECT ?i ?d ?xf ?xe WHERE {{ VALUES ?i {{ {ids} }} OPTIONAL {{ ?i wdt:P571|wdt:P577|wdt:P585 ?d }} '
                  'OPTIONAL {{ ?i wdt:P170|wdt:P178|wdt:P50|wdt:P61 ?x . ' + LABEL.replace('§', '?x') + ' }} }}',
}
QUELLES = {'vivant': ['famille', 'population', 'uicn'], 'savants': ['savant', 'pays', 'prix'],
           'ciel': ['diametre', 'rayon', 'distance', 'magnitude'], 'decouvertes': ['decouverte']}
KM = {'kilometre': 1, 'kilometer': 1, 'metre': 0.001, 'meter': 0.001, 'solar radius': 695700, 'Jupiter radius': 71492,
      'Earth radius': 6371, 'astronomical unit': 1.495978707e8, 'centimetre': 1e-5}
AL = {'light-year': 1, 'light year': 1, 'parsec': 3.26156, 'kiloparsec': 3261.56, 'megaparsec': 3.26156e6,
      'gigaparsec': 3.26156e9, 'astronomical unit': 1.58125e-5, 'kilometre': 1.057e-13, 'kilometer': 1.057e-13}
UICN = {'extinct species': 'EX', 'extinct': 'EX', 'extinct in the wild': 'EW', 'critically endangered': 'CR',
        'endangered': 'EN', 'endangered species': 'EN', 'vulnerable': 'VU', 'vulnerable species': 'VU'}
PRIX = {'nobel prize in physics': 'nobel-phy', 'nobel prize in chemistry': 'nobel-chi',
        'nobel prize in physiology or medicine': 'nobel-med', 'nobel memorial prize in economic sciences': 'nobel-eco',
        'fields medal': 'fields', 'turing award': 'turing', 'a. m. turing award': 'turing', 'abel prize': 'abel'}
FEMMES = {'Q6581072', 'Q1052281'}


class _SuitPost(urllib.request.HTTPRedirectHandler):
    """Python ne renvoie pas les données d'un POST quand un site a déménagé (codes 307 et 308) : on le fait ici."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if code in (307, 308) and req.data is not None:
            return urllib.request.Request(newurl, data=req.data, headers=dict(req.header_items()))
        return super().redirect_request(req, fp, code, msg, headers, newurl)

    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302


OUVREUR = urllib.request.build_opener(_SuitPost)


def qlever(requete):
    """Requête QLever envoyée en POST (les listes d'identifiants sont longues) ; lignes TSV → dictionnaires."""
    corps = urllib.parse.urlencode({'query': PREFIXES + requete}).encode()
    for e in range(4):
        try:
            r = OUVREUR.open(urllib.request.Request(QLEVER, data=corps, headers={
                'User-Agent': UA, 'Accept': 'text/tab-separated-values', 'Content-Type': 'application/x-www-form-urlencoded'}), timeout=900)
            lignes = r.read().decode('utf-8').split('\n')
            tete = [h.lstrip('?') for h in lignes[0].split('\t')]
            return [dict(zip(tete, map(tsv_val, l.split('\t')))) for l in lignes[1:] if l.strip()]
        except Exception as x:
            detail = x.read()[:300].decode('utf-8', 'replace') if isinstance(x, urllib.error.HTTPError) else ''
            journal('  QLever :', type(x).__name__, str(x)[:200], detail, '→ nouvel essai dans', 20 * (e + 1), 's')
            time.sleep(20 * (e + 1))
    return None


def q_de(iri):
    return iri.rsplit('/', 1)[-1] if iri else ''


def annee(v):
    """'1867-11-07T00:00:00Z' ou '-0500-01-01T…' → 1867 / -500 ; None si illisible."""
    try:
        neg = v.startswith('-')
        a = int(v.lstrip('-+').split('-', 1)[0])
        return -a if neg else a
    except (ValueError, AttributeError):
        return None


def age(b, m):
    """Âge exact à la mort, seulement si les deux dates sont précises (pas un « 1er janvier » qui cache une année seule)."""
    if not b or not m or b.startswith('-') or m.startswith('-') or '-01-01T' in b or '-01-01T' in m: return None
    try:
        yb, mb, db = (int(x) for x in b[:10].split('-'))
        ym, mm, dm = (int(x) for x in m[:10].split('-'))
    except ValueError:
        return None
    a = ym - yb - ((mm, dm) < (mb, db))
    return a if 0 <= a <= 120 else None


def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def lire_qids():
    """Numéro iNaturalist → identifiant Wikidata (les cartes publiées du vivant n'ont que le numéro iNaturalist)."""
    res = qlever('SELECT ?n ?i WHERE { ?i wdt:P3151 ?n }') or []
    qids = {}
    for l in res:
        q = q_de(l.get('i'))
        if q.startswith('Q') and l.get('n'):
            k = 'inat:' + l['n']
            if k not in qids or int(q[1:]) < int(qids[k][1:]): qids[k] = q      # doublon : la fiche la plus ancienne
    journal(f'espèces reliées à Wikidata : {len(qids)}')
    return qids


def etape_infos(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    qids = lire_qids()
    with open(f'{sortie}/qids.json', 'w', encoding='utf-8') as f:
        json.dump(qids, f)
    ids = {a: set() for a in QUELLES}
    for chemin, cartes in morceaux(entree):
        album = os.path.basename(chemin).split('-')[0]
        if album not in ids: continue
        for c in cartes:
            q = (c.get('qid') or qids.get(c['q'])) if album == 'vivant' else c['q']
            if q and q.startswith('Q'): ids[album].add(q)
    infos = {}            # Q… → {champ: valeur}

    def info(q):
        return infos.setdefault(q, {})

    for album, requetes in QUELLES.items():
        liste = sorted(ids[album])
        journal(f'{album} : {len(liste)} cartes à compléter')
        for nom in requetes:
            lignes_total, echecs = 0, 0
            for i in range(0, len(liste), 15000):
                lot = ' '.join('wd:' + q for q in liste[i:i + 15000])
                res = qlever(REQUETES[nom].format(ids=lot))
                if res is None:
                    echecs += 1
                    continue
                lignes_total += len(res)
                for l in res:
                    q = q_de(l.get('i'))
                    if not q: continue
                    d = info(q)
                    if nom == 'famille' and 'fam' not in d and l.get('f'):
                        d['fam'] = [q_de(l['f']), l.get('fs') or None, l.get('ff') or None, l.get('fe') or None]
                    elif nom == 'population':
                        pop, an = nombre(l.get('pop')), annee(l.get('date', ''))
                        if pop and pop > 0 and (an or 0) >= (d.get('popa') or 0):
                            d['pop'], d['popa'] = int(pop), an
                    elif nom == 'uicn':
                        u = UICN.get((l.get('sl') or '').lower())
                        if u: d['uicn'] = u
                    elif nom == 'savant':
                        if l.get('sx') and 'sx' not in d: d['sx'] = 'f' if q_de(l['sx']) in FEMMES else 'h'
                        if 'age' not in d:
                            a = age(l.get('b'), l.get('m'))
                            if a is not None: d['age'] = a
                        if l.get('l') and 'lieu' not in d and (l.get('lf') or l.get('le')):
                            d['lieu'] = [q_de(l['l']), l.get('lf') or None, l.get('le') or None]
                    elif nom == 'pays' and (l.get('cf') or l.get('ce')):
                        p = d.setdefault('pays', [])
                        if len(p) < 2 and all(x[0] != q_de(l['c']) for x in p):
                            p.append([q_de(l['c']), l.get('cf') or None, l.get('ce') or None])
                    elif nom == 'prix':
                        code = PRIX.get((l.get('pl') or '').lower())
                        if code:
                            pr = d.setdefault('prix', [])
                            if all(x[0] != code for x in pr): pr.append([code, annee(l.get('date', ''))])
                    elif nom in ('diametre', 'rayon'):
                        a, k = nombre(l.get('a')), KM.get(l.get('ul') or '')
                        if a and k and 'dia' not in d: d['dia'] = round(a * k * (2 if nom == 'rayon' else 1), 3)
                    elif nom == 'distance':
                        a, k = nombre(l.get('a')), AL.get(l.get('ul') or '')
                        if a and k and 'dist' not in d: d['dist'] = float('%.4g' % (a * k))
                    elif nom == 'magnitude':
                        m = nombre(l.get('mag'))
                        if m is not None and (d.get('mag') is None or m < d['mag']): d['mag'] = round(m, 2)
                    elif nom == 'decouverte':
                        an = annee(l.get('d', ''))
                        if an is not None and (d.get('y') is None or an < d['y']): d['y'] = an
                        x = l.get('xf') or l.get('xe')
                        if x and 'p' not in d: d['p'] = x
                time.sleep(2)
            journal(f'  {nom} : {lignes_total} lignes' + (f', {echecs} lots en échec' if echecs else ''))
    with open(f'{sortie}/infos.json', 'w', encoding='utf-8') as f:
        json.dump(infos, f, ensure_ascii=False)
    journal(f'infos : {len(infos)} cartes complétées')
    if len(infos) < 1000: raise SystemExit('Wikidata n’a presque rien donné : on ne publie pas.')


# ------------------------------------------------------------------ publier

def etape_publier(entree, sortie, publie):
    os.makedirs(publie, exist_ok=True)
    wp = json.load(open(f'{sortie}/images_wikipedia.json', encoding='utf-8')) if os.path.exists(f'{sortie}/images_wikipedia.json') else {'en': {}, 'fr': {}}
    wp = {l: sans_images_passe_partout(d) for l, d in wp.items()}
    inat = {}
    if os.path.exists(f'{sortie}/images_inat.jsonl'):
        for l in open(f'{sortie}/images_inat.jsonl', encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                inat[d['q']] = d
    infos = json.load(open(f'{sortie}/infos.json', encoding='utf-8')) if os.path.exists(f'{sortie}/infos.json') else {}
    qids = json.load(open(f'{sortie}/qids.json', encoding='utf-8')) if os.path.exists(f'{sortie}/qids.json') else {}
    champs = {}           # (album, champ) → nombre de cartes qui l'ont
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
            if album == 'vivant' and c['q'] in qids: c['qid'] = qids[c['q']]
            plus = infos.get(c.get('qid') if album == 'vivant' else c['q'])
            if plus:
                for k, v in plus.items():
                    if v is None or v == []: continue
                    if k in ('y', 'p') and c.get(k) is not None: continue   # découvertes : on ne remplace pas ce qu'on a
                    c[k] = v
            for k in ('fam', 'pop', 'uicn', 'sx', 'age', 'pays', 'lieu', 'prix', 'dia', 'dist', 'mag', 'y', 'p'):
                if c.get(k) is not None: champs[(album, k)] = champs.get((album, k), 0) + 1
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
    lignes = [f'Cartes NovaSTEM enrichies le {index["version"]} : photos en plus (Wikipédia, iNaturalist), cartes des éléments, infos (Wikidata).\n',
              '| Album | Cartes | Photo avant | Photo après |', '|---|---|---|---|']
    for a in total:
        lignes.append(f'| {a} | {total[a]:,} | {avant.get(a, 0) / total[a]:.0%} | {apres.get(a, 0) / total[a]:.0%} |'.replace(',', ' '))
    t, av, ap = sum(total.values()), sum(avant.values()), sum(apres.values())
    lignes.append(f'| **tout** | {t:,} | {av / t:.0%} | {ap / t:.0%} |'.replace(',', ' '))
    if infos:
        lignes += ['', '| Album | Info | Cartes qui l’ont |', '|---|---|---|']
        for (a, k), n in sorted(champs.items()):
            lignes.append(f'| {a} | {k} | {n / total[a]:.1%} ({n:,}) |'.replace(',', ' '))
            print(f'::notice title=Infos {a}::{k} = {n / total[a]:.1%} ({n})', flush=True)
    with open(f'{publie}/../stats.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lignes) + '\n')
    journal('\n'.join(lignes))


if __name__ == '__main__':
    e = sys.argv[1]
    if e == 'wikipedia': etape_wikipedia(sys.argv[2], sys.argv[3])
    elif e == 'inat': etape_inat(sys.argv[2], sys.argv[3])
    elif e == 'infos': etape_infos(sys.argv[2], sys.argv[3])
    elif e == 'publier': etape_publier(sys.argv[2], sys.argv[3], sys.argv[4])
