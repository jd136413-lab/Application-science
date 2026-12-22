# Robot des cartes à collectionner NovaSTEM (21/12/2026, demande de Maxime : « crée le million de cartes gratuitement »).
#
# Gratuit : services publics (QLever / Wikidata, iNaturalist), lancé dans GitHub Actions (gratuit pour un dépôt public).
# Aucune IA, aucun compte. Le résumé de chaque carte n'est PAS stocké : l'appli lit le début de l'article Wikipédia dans la
# langue de la personne quand on ouvre la carte ; sinon elle écrit une phrase à partir des données (description Wikidata,
# année, découvreur, observations…).
#
# Étapes (une commande par étape, voir .github/workflows/cartes.yml) :
#   python cartes_robot.py wikidata  sortie/   → découvertes, savants, ciel, matière, et la table espèces ↔ Wikidata
#   python cartes_robot.py vivant    sortie/   → toutes les espèces d'iNaturalist (nom, photo libre, observations)
#   python cartes_robot.py assembler sortie/ publie/ → déduplique, choisit le million, raretés, morceaux de 2 000 cartes
# ESSAI=1 : petites quantités pour vérifier que tout marche.
import csv, gzip, io, re, json, math, os, sys, time, urllib.parse, urllib.request

ESSAI = os.environ.get('ESSAI') == '1'
UA = 'NovaSTEM-cartes/1.0 (https://github.com/jd136413-lab/Application-science ; robot gratuit, 1 requête à la fois)'
QLEVER = 'https://qlever.cs.uni-freiburg.de/api/wikidata'
QUOTAS = {'decouvertes': 50000, 'savants': 100000, 'vivant': 700000, 'ciel': 100000, 'matiere': 50000}
# 10 raretés, même courbe que WikiMasters (planche 152) : nombre de cartes sur 1 000 000, de Commune à Légendaire
RARETES = [754429, 104379, 60013, 36286, 20067, 14508, 6030, 2705, 999, 584]
LICENCES_LIBRES = {'cc0', 'cc-by', 'cc-by-sa'}   # l'appli a des pubs : pas de « NC » (pas d'utilisation commerciale)
MORCEAU = 2000

PREFIXES = '''PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX schema: <http://schema.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
'''
GRANDES = ' '.join(f'<https://{l}.wikipedia.org/>' for l in
                   'en fr de es it ja ru zh pt pl ar fa ko he uk tr id cs hu fi'.split())
# Célébrité = dans combien de ces 20 grandes Wikipédias la chose a un article (0 à 20)
CELEBRITE = '''
  OPTIONAL { { SELECT ?i (COUNT(?gw) AS ?g0) WHERE { ?gw schema:about ?i ; schema:isPartOf ?gs . VALUES ?gs { ''' + GRANDES + ''' } } GROUP BY ?i } }'''
# Ce que chaque carte Wikidata récupère en plus de son album
COMMUN_SEL = ('?i (SAMPLE(?lf) AS ?fr) (SAMPLE(?le) AS ?en) (SAMPLE(?df) AS ?dfr) (SAMPLE(?de) AS ?den) (SAMPLE(?im) AS ?img) '
              '(SAMPLE(?tf) AS ?wfr) (SAMPLE(?te) AS ?wen) (MAX(?s) AS ?n) (MAX(?g0) AS ?g)')
COMMUN_OPT = '''
  OPTIONAL { ?i rdfs:label ?lf . FILTER(LANG(?lf) = "fr") }
  OPTIONAL { ?i rdfs:label ?le . FILTER(LANG(?le) = "en") }
  OPTIONAL { ?i schema:description ?df . FILTER(LANG(?df) = "fr") }
  OPTIONAL { ?i schema:description ?de . FILTER(LANG(?de) = "en") }
  OPTIONAL { ?i wdt:P18 ?im }
  OPTIONAL { ?wf schema:about ?i ; schema:isPartOf <https://fr.wikipedia.org/> ; schema:name ?tf }
  OPTIONAL { ?we schema:about ?i ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?te }
''' + CELEBRITE + '''
'''
DECOUVREUR = 'OPTIONAL { ?i wdt:P61 ?x . ?x rdfs:label ?xl . FILTER(LANG(?xl) = "fr" || LANG(?xl) = "en") }'
ALBUMS_WD = {
    'decouvertes': ('(MIN(?d) AS ?date) (SAMPLE(?xl) AS ?par) (SAMPLE(?tl) AS ?type)', '''
  { ?i wdt:P575 ?d } UNION { ?i wdt:P61 ?x0 } UNION { ?i wdt:P31/wdt:P279* wd:Q65943 }
  ?i wikibase:sitelinks ?s . FILTER(?s >= 2)
  MINUS { ?i wdt:P31 wd:Q5 }
  MINUS { ?i wdt:P171 ?parent }
  MINUS { ?i wdt:P31 ?geo . VALUES ?geo { wd:Q5107 wd:Q6256 wd:Q3624078 wd:Q515 wd:Q82794 wd:Q35657 wd:Q1549591
    wd:Q7257 wd:Q968159 wd:Q2738074 wd:Q49773 wd:Q23691 wd:Q2188189 wd:Q7366 wd:Q31629 wd:Q349 wd:Q1792379
    wd:Q12737077 wd:Q4830453 wd:Q43229 wd:Q1307214 wd:Q17737 wd:Q12909644 } }
  OPTIONAL { ?i wdt:P575 ?d }
  ''' + DECOUVREUR + '''
  OPTIONAL { ?i wdt:P31 ?t . ?t rdfs:label ?tl . FILTER(LANG(?tl) = "fr") }'''),
    'savants': ('(MIN(?b) AS ?naissance) (MIN(?m) AS ?mort) (SAMPLE(?ol) AS ?metier)', '''
  ?i wdt:P31 wd:Q5 ; wdt:P106 ?o .
  { ?o wdt:P279* ?cl .
    VALUES ?cl { wd:Q169470 wd:Q593644 wd:Q864503 wd:Q170790 wd:Q11063 wd:Q520549 wd:Q39631 wd:Q81096 wd:Q205375
                 wd:Q82594 wd:Q18805 wd:Q2374149 wd:Q350979 wd:Q11900058 wd:Q105186 wd:Q2732142 wd:Q2310145 } }
  UNION { VALUES ?o { wd:Q901 wd:Q1650915 } }
  FILTER(?o NOT IN (wd:Q37226, wd:Q1622272, wd:Q3400985, wd:Q974144, wd:Q1231865, wd:Q16533, wd:Q82955))
  ?i wikibase:sitelinks ?s . FILTER(?s >= 2)
  OPTIONAL { ?i wdt:P569 ?b } OPTIONAL { ?i wdt:P570 ?m }
  OPTIONAL { ?o rdfs:label ?ol . FILTER(LANG(?ol) = "fr") }'''),
    'ciel': ('(MIN(?d) AS ?date) (SAMPLE(?xl) AS ?par) (SAMPLE(?tl) AS ?type) (SAMPLE(?col) AS ?constellation)', '''
  { ?i wdt:P31/wdt:P279* wd:Q6999 . ?i wikibase:sitelinks ?s . FILTER(?s >= 1) }
  UNION { ?i wdt:P31 wd:Q44559 . ?i wikibase:sitelinks ?s }
  OPTIONAL { ?i wdt:P575 ?d }
  ''' + DECOUVREUR + '''
  OPTIONAL { ?i wdt:P31 ?t . ?t rdfs:label ?tl . FILTER(LANG(?tl) = "fr") }
  OPTIONAL { ?i wdt:P59 ?co . ?co rdfs:label ?col . FILTER(LANG(?col) = "fr") }'''),
    'matiere': ('(MIN(?d) AS ?date) (SAMPLE(?xl) AS ?par) (SAMPLE(?fo) AS ?formule) (SAMPLE(?tl) AS ?type)', '''
  { ?i wdt:P31/wdt:P279* wd:Q7946 } UNION { ?i wdt:P31 wd:Q11173 } UNION { ?i wdt:P31 wd:Q11344 }
  UNION { ?i wdt:P31 wd:Q113145171 } UNION { ?i wdt:P31/wdt:P279* wd:Q12089225 } UNION { ?i wdt:P31 wd:Q12140 }
  ?i wikibase:sitelinks ?s . FILTER(?s >= 1)
  OPTIONAL { ?i wdt:P575 ?d }
  OPTIONAL { ?i wdt:P274 ?fo }
  ''' + DECOUVREUR + '''
  OPTIONAL { ?i wdt:P31 ?t . ?t rdfs:label ?tl . FILTER(LANG(?tl) = "fr") }'''),
}
ESPECES_WD = '''SELECT ?inat (SAMPLE(?i) AS ?qid) (MAX(?s) AS ?n) (MAX(?g0) AS ?g) (MIN(?y) AS ?annee) (SAMPLE(?al) AS ?auteur) (SAMPLE(?im) AS ?img) (SAMPLE(?tf) AS ?wfr) (SAMPLE(?te) AS ?wen) WHERE {
  ?i wdt:P3151 ?inat ; wikibase:sitelinks ?s .
  OPTIONAL { ?i wdt:P574 ?y }
  OPTIONAL { ?i wdt:P405 ?a . ?a rdfs:label ?al . FILTER(LANG(?al) = "en") }
  OPTIONAL { ?i wdt:P18 ?im }
  OPTIONAL { ?wf schema:about ?i ; schema:isPartOf <https://fr.wikipedia.org/> ; schema:name ?tf }
  OPTIONAL { ?we schema:about ?i ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?te }''' + CELEBRITE + '''
} GROUP BY ?inat'''


def journal(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def get(url, accept='application/json', essais=5, delai=70):
    for e in range(essais):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept}), timeout=delai * 10)
            return r.read()
        except Exception as x:
            detail = x.read()[:400].decode('utf-8', 'replace') if isinstance(x, urllib.error.HTTPError) else ''
            journal('  erreur', type(x).__name__, str(x)[:200], detail, '→ nouvel essai dans', 15 * (e + 1), 's')
            time.sleep(15 * (e + 1))
    raise SystemExit('Échec définitif : ' + url[:200])


def tsv_val(v):
    """Valeur d'une case TSV de QLever : <iri>, "texte"@fr, "12"^^<type>, ou nombre nu."""
    v = v.strip()
    if not v: return ''
    if v.startswith('<') and v.endswith('>'): return v[1:-1]
    if v.startswith('"'):
        fin = v.rfind('"')
        return v[1:fin].replace('\\"', '"').replace('\\n', ' ').replace('\\t', ' ')
    return v


def sparql(q, nom):
    t = time.time()
    url = QLEVER + '?' + urllib.parse.urlencode({'query': PREFIXES + q})
    brut = get(url, 'text/tab-separated-values', delai=120).decode('utf-8')
    lignes = brut.split('\n')
    tete = [h.lstrip('?') for h in lignes[0].split('\t')]
    res = [dict(zip(tete, map(tsv_val, l.split('\t')))) for l in lignes[1:] if l.strip()]
    journal(f'{nom} : {len(res)} lignes en {time.time() - t:.0f} s')
    return res


def an(v):
    """Année d'une date Wikidata (« 1928-01-01T00:00:00Z », « -3000-… ») → entier, ou None."""
    if not v: return None
    try:
        neg = v.startswith('-')
        y = int(v.lstrip('-+').split('-')[0])
        return -y if neg else y
    except ValueError:
        return None


def commons(img):
    if 'Special:FilePath/' in img:
        return 'c:' + urllib.parse.unquote(img.split('Special:FilePath/')[1])
    return ''


def etape_wikidata(sortie):
    os.makedirs(sortie, exist_ok=True)
    lim = ' LIMIT 3000' if ESSAI else ''
    for album, (sel, motif) in ALBUMS_WD.items():
        q = f'SELECT {COMMUN_SEL} {sel} WHERE {{ {motif}\n{COMMUN_OPT} }} GROUP BY ?i ORDER BY DESC(?n){lim}'
        lignes = sparql(q, album)
        with gzip.open(f'{sortie}/{album}.jsonl.gz', 'wt', encoding='utf-8') as f:
            for l in lignes:
                f.write(json.dumps(l, ensure_ascii=False) + '\n')
    lignes = sparql(ESPECES_WD + (' LIMIT 20000' if ESSAI else ''), 'espèces ↔ Wikidata')
    with gzip.open(f'{sortie}/especes_wd.jsonl.gz', 'wt', encoding='utf-8') as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + '\n')


def etape_vivant(sortie):
    """Toutes les espèces d'iNaturalist, 200 par page, en suivant les numéros (id_above), 1 requête par seconde."""
    os.makedirs(sortie, exist_ok=True)
    dernier, n, pages, gardees = 0, 0, 0, 0
    max_pages = 15 if ESSAI else 100000
    fin = time.time() + 325 * 60          # la tâche GitHub est coupée à 350 min : on s'arrête avant et on garde tout
    with gzip.open(f'{sortie}/vivant.jsonl.gz', 'wt', encoding='utf-8') as f:
        while pages < max_pages and time.time() < fin:
            url = ('https://api.inaturalist.org/v1/taxa?' + urllib.parse.urlencode(
                {'rank': 'species', 'is_active': 'true', 'per_page': 200, 'order_by': 'id', 'order': 'asc', 'id_above': dernier, 'locale': 'fr'}))
            d = json.loads(get(url))
            res = d.get('results', [])
            if not res: break
            if res[0]['id'] <= dernier: raise SystemExit('iNaturalist ne suit pas id_above : arrêt (à corriger)')
            for t in res:
                ph = t.get('default_photo') or {}
                lic = (ph.get('license_code') or '').lower()
                obs = t.get('observations_count') or 0
                c = {'inat': t['id'], 'sc': t.get('name'), 'fr': t.get('preferred_common_name') or '', 'obs': obs,
                     'g': t.get('iconic_taxon_name') or '', 'ext': bool(t.get('extinct'))}
                wu = t.get('wikipedia_url') or ''
                if 'en.wikipedia.org/wiki/' in wu: c['we'] = urllib.parse.unquote(wu.split('/wiki/', 1)[1]).replace('_', ' ')
                if ph and lic in LICENCES_LIBRES and ph.get('medium_url'):
                    c['img'] = ph['medium_url'].replace('/medium.', '/large.')
                    c['cr'] = (ph.get('attribution') or '')[:160]
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
                gardees += 1
            dernier = res[-1]['id']
            n += len(res)
            pages += 1
            if pages % 100 == 0: journal(f'iNaturalist : {n} espèces lues, {gardees} gardées (dernier n° {dernier})')
            time.sleep(1.0)
    journal(f'iNaturalist terminé : {n} espèces lues, {gardees} gardées' + ('' if pages >= max_pages or time.time() < fin else ' (arrêt à l’heure limite)'))


def lire(chemin):
    if not os.path.exists(chemin): return []
    with gzip.open(chemin, 'rt', encoding='utf-8') as f:
        return [json.loads(l) for l in f]


def nettoyer(c):
    return {k: v for k, v in c.items() if v not in ('', None, [], {}, False)}


QRANK = 'https://qrank.toolforge.org/download/qrank.csv.gz'


def lire_qrank(voulus):
    """QRank (domaine public) : nombre de lectures de pages Wikipédia/Wikimedia sur un an, pour chaque élément Wikidata.
    C'est la mesure de célébrité : beaucoup lu = célèbre = rare. Renvoie {Q-id: lectures} pour les Q-id voulus."""
    t = time.time()
    try:
        brut = get(QRANK, 'application/gzip', delai=60)
    except SystemExit:
        journal('QRank indisponible : on garde la célébrité « grandes Wikipédias »')
        return {}
    res = {}
    for ligne in io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(brut)), encoding='utf-8'):
        q, _, v = ligne.strip().partition(',')
        if q in voulus:
            try: res[q] = int(v)
            except ValueError: pass
    journal(f'QRank : {len(res)} cartes trouvées sur {len(voulus)} en {time.time() - t:.0f} s')
    return res


def celebrite(c, lectures):
    """Score de célébrité commun à tous les albums (plus grand = plus célèbre = plus rare)."""
    if lectures:
        lu = lectures.get(c.get('qid') or c['q'], 0)
        # une espèce sans lectures connues : une observation iNaturalist compte comme une lecture
        if c['q'].startswith('inat:'): lu = max(lu, c.get('obs') or 0)
        return math.log10(lu + 1) * 1000 + c.get('gw', 0)
    s = c.get('gw', 0) * 1000 + min(c.get('wk', 0), 999)
    if c['q'].startswith('inat:') and not c.get('gw'): s += math.log10((c.get('obs') or 0) + 1) * 60
    return s


# Intrus à écarter, repérés par la description Wikidata (anglais ou français) : les lectures Wikipédia font remonter des
# gens célèbres pour autre chose que la science (présidents, acteurs, patrons, papes…) et des drogues.
INTRUS = {
    'savants': ['president', 'prime minister', 'politician', 'chancellor', 'general secretary', 'head of state', 'leader of',
                'emperor', 'king of', 'queen of', 'monarch', 'prince', 'princess', 'pope', 'saint', 'cardinal', 'bishop',
                'actor', 'actress', 'comedian', 'singer', 'musician', 'rapper', 'filmmaker', 'film director', 'footballer',
                'revolutionary', 'terrorist', 'militant', 'ss officer', 'nazi', 'war criminal', 'criminel de guerre', 'dictator', 'murderer', 'criminal',
                'président', 'homme politique', 'femme politique', 'acteur', 'actrice', 'chanteur', 'chanteuse', 'pape',
                'terroriste'],
    'matiere': ['opioid', 'psychedelic', 'hallucinogen', 'stimulant', 'recreational', 'narcotic', 'entheogen', 'lysergic',
                'psychoactive', 'street drug', 'designer drug', 'opioïde', 'stupéfiant', 'psychotrope', 'conspiracy'],
}
# Un savant doit être décrit comme tel (description Wikidata, anglais ou français)
SCIENCE = ['physic', 'chemi', 'biolog', 'mathemati', 'astronom', 'scien', 'engineer', 'inventor', 'naturalist', 'botan',
           'zoolog', 'geolog', 'explorer', 'astronaut', 'cosmonaut', 'research', 'psycholog', 'psychiatr', 'neuro',
           'philosoph', 'polymath', 'navigator', 'surgeon', 'pharmac', 'statistic', 'meteorolog', 'geograph', 'anthropolog',
           'archaeolog', 'paleontolog', 'palaeontolog', 'oceanograph', 'entomolog', 'ornitholog', 'ecolog', 'genetic',
           'virolog', 'immunolog', 'epidemiolog', 'medical', 'aviator', 'aviation pioneer', 'mountaineer', 'computer',
           'programmer', 'cryptograph', 'cartograph', 'nurse', 'veterinar', 'agronom', 'horticultur', 'mycolog',
           'physicien', 'chimiste', 'biologiste', 'mathématicien', 'astronome', 'scientifique', 'ingénieur', 'inventeur',
           'médecin', 'naturaliste', 'botaniste', 'zoologiste', 'géologue', 'explorat', 'astronaute', 'cosmonaute',
           'informaticien', 'chercheu', 'psychologue', 'psychiatre', 'neurolog', 'navigat', 'chirurgien', 'pharmacien',
           'géograph', 'archéolog', 'paléontolog', 'océanograph', 'entomolog', 'ornitholog', 'écolog', 'généticien',
           'aviat', 'alpiniste', 'infirmi', 'vétérinaire', 'agronome']


def intrus(album, c):
    texte = ' '.join([(c.get('de') or ''), (c.get('d') or '')]).lower()
    if album == 'savants' and not any(m in texte for m in SCIENCE): return True
    return any(re.search(r'\b' + re.escape(m) + r'\b', texte) for m in INTRUS.get(album, []))


def etape_assembler(sortie, publie):
    os.makedirs(publie, exist_ok=True)
    vus, albums, restes = set(), {}, {}
    # 1. Albums Wikidata, dans l'ordre de priorité (une chose n'est que dans un album)
    for album in ['matiere', 'ciel', 'savants', 'decouvertes']:
        cartes = []
        for l in lire(f'{sortie}/{album}.jsonl.gz'):
            q = l.get('i', '').rsplit('/', 1)[-1]
            # le nom manque parfois pour les plus célèbres (Marie Curie) : le titre de l'article Wikipédia le remplace
            if not l.get('fr') and l.get('wfr'): l['fr'] = l['wfr']
            if not l.get('en') and l.get('wen'): l['en'] = l['wen']
            nom = l.get('fr') or l.get('en')
            if not q or q in vus or not nom or nom == q: continue
            if intrus(album, {'de': l.get('den'), 'd': l.get('dfr')}): continue
            vus.add(q)
            c = {'q': q, 'fr': l.get('fr'), 'en': l.get('en'), 'd': l.get('dfr'), 'de': l.get('den'), 'img': commons(l.get('img', '')),
                 'wf': l.get('wfr'), 'we': l.get('wen'), 'gw': int(float(l.get('g') or 0)), 'wk': int(float(l.get('n') or 0))}
            c['score'] = c['gw'] * 1000 + min(c['wk'], 999)
            if album == 'savants':
                c['y'], c['y2'], c['p'] = an(l.get('naissance')), an(l.get('mort')), l.get('metier')
            else:
                c['y'], c['p'], c['t'] = an(l.get('date')), l.get('par'), l.get('type')
                if album == 'ciel': c['co'] = l.get('constellation')
                if album == 'matiere': c['fo'] = l.get('formule')
            cartes.append(c)
        cartes.sort(key=lambda c: (-c['score'], c['q']))
        albums[album] = cartes[:QUOTAS[album]]
        restes[album] = cartes[QUOTAS[album]:]
        journal(f'{album} : {len(cartes)} candidates, {len(albums[album])} gardées')
    # 2. Le vivant : iNaturalist + Wikidata (année, auteur, image, articles)
    wd = {}
    for l in lire(f'{sortie}/especes_wd.jsonl.gz'):
        k = l.get('inat', '')
        if k: wd[k] = l
    especes = []
    for e in lire(f'{sortie}/vivant.jsonl.gz'):
        w = wd.get(str(e['inat']), {})
        img, cr = e.get('img', ''), e.get('cr', '')
        if not img and w.get('img'): img, cr = commons(w['img']), ''
        s = int(float(w.get('n') or 0))
        c = {'q': 'inat:%d' % e['inat'], 'fr': e.get('fr'), 'sc': e.get('sc'), 'img': img, 'cr': cr, 'wf': w.get('wfr'), 'we': w.get('wen') or e.get('we'),
             'y': an(w.get('annee')), 'p': w.get('auteur'), 'g': e.get('g'), 'obs': e.get('obs'), 'ext': e.get('ext'),
             'gw': int(float(w.get('g') or 0)), 'wk': s, 'qid': (w.get('qid') or '').rsplit('/', 1)[-1]}
        # une espèce très observée sans lien Wikidata garde quand même de la célébrité (≈ 0,3 grande Wikipédia pour 200 000 observations)
        c['score'] = c['gw'] * 1000 + min(s, 999) * 0.5 + math.log10((e.get('obs') or 0) + 1) * 60
        especes.append(c)
    # le plus d'images possible : d'abord les espèces avec une photo libre, puis par célébrité ;
    # les espèces jamais observées et sans photo ne servent qu'en dernier, pour compléter le million
    especes.sort(key=lambda c: (not c['img'], -c['score']))
    obscures = [c for c in especes if not c['img'] and not c.get('obs')]
    especes = [c for c in especes if c['img'] or c.get('obs')]
    reste = 1000000 - sum(len(v) for v in albums.values())
    albums['vivant'] = especes[:max(0, reste)] if not ESSAI else especes[:5000]
    journal(f'vivant : {len(especes)} candidates, {len(albums["vivant"])} gardées')
    manque = 0 if ESSAI else 1000000 - sum(len(v) for v in albums.values())
    for album in ['savants', 'decouvertes', 'ciel', 'matiere']:
        if manque <= 0: break
        ajout = restes.get(album, [])[:manque]
        albums[album] += ajout
        manque -= len(ajout)
        if ajout: journal(f'{album} : {len(ajout)} cartes en plus pour arriver au million')
    if manque > 0:
        albums['vivant'] += obscures[:manque]
        journal(f'vivant : {len(obscures[:manque])} espèces rarement vues en plus pour arriver au million')
    # célébrité réelle : lectures Wikipédia sur un an (QRank)
    lectures = {} if ESSAI else lire_qrank({c.get('qid') or c['q'] for v in albums.values() for c in v})
    for v in albums.values():
        for c in v:
            c['score'] = celebrite(c, lectures)
            lu = lectures.get(c.get('qid') or c['q'])
            if lu: c['lu'] = lu                         # lectures par an, affichable sur la carte
    # 3. Raretés : dans chaque album, les plus célèbres sont les plus rares, avec la courbe des 10 raretés
    total = sum(len(v) for v in albums.values())
    index = {'version': time.strftime('%Y-%m-%d'), 'total': total, 'raretes': RARETES, 'albums': {}}
    stats = []
    tous = sorted((c for v in albums.values() for c in v), key=lambda c: (-c['score'], c['q']))
    bornes, cumul = [], 0
    for r in range(9, -1, -1):                          # du plus rare au plus commun, même courbe sur tout le million
        cumul += RARETES[r] / 1e6 * total
        bornes.append((r, round(cumul)))
    r_i = 0
    for rang, c in enumerate(tous):
        while rang >= bornes[r_i][1] and r_i < 9: r_i += 1
        c['r'] = bornes[r_i][0]
    for album, cartes in albums.items():
        cartes.sort(key=lambda c: (-c['score'], c['q']))
        n = len(cartes)
        morceaux = {}
        for rang, c in enumerate(cartes):
            c['n'] = rang + 1                             # numéro de la carte dans l'album (1 = la plus célèbre)
            morceaux.setdefault(c['r'], []).append(c)
        index['albums'][album] = {}
        for r, liste in morceaux.items():
            parts = [liste[i:i + MORCEAU] for i in range(0, len(liste), MORCEAU)]
            index['albums'][album][str(r)] = {'cartes': len(liste), 'morceaux': len(parts)}
            for k, part in enumerate(parts):
                with gzip.open(f'{publie}/{album}-{r}-{k}.json.gz', 'wt', encoding='utf-8') as f:
                    json.dump([nettoyer({kk: vv for kk, vv in c.items() if kk not in ('score', 'qid')}) for c in part], f, ensure_ascii=False, separators=(',', ':'))
        avec_img = sum(1 for c in cartes if c.get('img'))
        avec_wiki = sum(1 for c in cartes if c.get('wf') or c.get('we'))
        stats.append(f'| {album} | {n:,} | {avec_img / max(n, 1):.0%} | {avec_wiki / max(n, 1):.0%} |'.replace(',', ' '))
        stats.append('|  | raretés (Commune → Légendaire) : ' + ' / '.join(str(len(morceaux.get(r, []))) for r in range(10)) + ' | | |')
        exemples = ', '.join(f"{c.get('fr') or c.get('sc') or c.get('en')} ({c['r']})" for c in cartes[:5])
        stats.append(f'|  | plus célèbres : {exemples} | | |')
    with open(f'{publie}/index.json', 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False)
    with open(f'{publie}/../stats.md', 'w', encoding='utf-8') as f:
        f.write(f'Cartes NovaSTEM du {index["version"]} : **{total:,} cartes**\n\n'.replace(',', ' ')
                + '| Album | Cartes | Avec photo | Avec article Wikipédia |\n|---|---|---|---|\n' + '\n'.join(stats) + '\n')
    journal(open(f'{publie}/../stats.md', encoding='utf-8').read())


if __name__ == '__main__':
    etape = sys.argv[1]
    if etape == 'wikidata': etape_wikidata(sys.argv[2])
    elif etape == 'vivant': etape_vivant(sys.argv[2])
    elif etape == 'assembler': etape_assembler(sys.argv[2], sys.argv[3])
