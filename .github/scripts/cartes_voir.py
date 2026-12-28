# Robot « voir les images des cartes » (23/12/2026, demande de Maxime : « vérifier la cohérence de chaque image du million de
# cartes et la corriger ; pour les savants, être sûr à 100 % que c'est bien lui »).
#
# Gratuit : les machines de GitHub regardent chaque image avec deux petits modèles libres (aucun service payant) :
#   CLIP (OpenCLIP, MIT) dit ce que montre l'image : portrait, groupe, bâtiment, ville, carte, document, galaxie, insecte…
#   YuNet (OpenCV, MIT) compte les visages et mesure leur taille.
# Étapes :
#   chercher <cartes> <sortie>            → savants : preuves d'identité (fiche Wikidata, « montre : … », catégorie Commons, noms dans
#                                           toutes les langues) et autres photos possibles ; ciel : position des astres à photographier
#   voir <cartes> <sortie>                → regarde les images (SOURCE=commons|autres, PART, PARTS) ; reprend ce qui est déjà vu
#   publier <cartes> <sortie> <publie>    → décide (seulement ici : on peut changer une règle sans tout regarder à nouveau)
# Règle absolue de Maxime (23/12/2026, 17 h 59) : l'image EST le sujet de la carte (sa photo ou son dessin), jamais « un truc qui
# ressemble » ; sinon pas d'image. Règle d'un portrait : une PREUVE que c'est cette personne ET une image où l'on voit une seule personne. Dans le doute : pas
# de photo, l'appli dessine les initiales. Aucune « image liée » (université, ville, observatoire, auteur, espèce voisine).
import collections, difflib, glob, gzip, hashlib, io, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cartes_enrichir as ce
from cartes_enrichir import UA, get, journal, lire_qids, morceaux, q_de, qlever
from cartes_rangs import nom, refaire_morceaux
from cartes_robot import MORCEAU
from cartes_images import COMBIEN, COMMONS, GRAPHIQUE, MONTRE, ecrire, fichier, lire, par_lots, photos_du_ciel

ESSAI = os.environ.get('ESSAI') == '1'


def album_de(chemin):
    return os.path.basename(chemin).split('-')[0]


def cartes_de(entree, albums=None):
    """(album, carte) ; en essai, un morceau par rareté."""
    for chemin, cartes in morceaux(entree):
        a, _, k = os.path.basename(chemin).split('.')[0].split('-')
        if a == 'elements' or albums and a not in albums or ESSAI and k != '0': continue
        for c in cartes: yield a, c


# ------------------------------------------------------------------ noms et preuves d'identité

def plat(s):
    s = unicodedata.normalize('NFKD', s.casefold())
    return ''.join(x for x in s if not unicodedata.combining(x)).replace('ß', 'ss').replace('ø', 'o').replace('ł', 'l').replace('đ', 'd').replace('æ', 'ae')


VIDES = set('von van der den del della dello das dos des zur zum the and ibn bin ben abu abd bint saint sir lord dame prof professor doctor '
            'junior senior jean john johann johannes william charles henry george georg james robert thomas joseph peter paul david maria mary marie '
            'anna karl carl friedrich wilhelm heinrich hans franz michael richard edward pierre jacques louis francois giovanni giuseppe antonio '
            'jose juan francisco ivan alexander alexandre aleksandr nikolai vladimir sergei mikhail'.split())
MOT = re.compile(r'[^\W\d_]+')


def cles(nom):
    """Un nom → (mots de famille possibles, tous les mots). « Curie, Marie » et « Marie Curie » donnent la même chose."""
    if ',' in nom: nom = ' '.join(reversed([x.strip() for x in nom.split(',', 1)]))
    nom = re.sub(r'\([^)]*\)', ' ', nom)
    mots = MOT.findall(plat(nom))
    forts = [m for m in (mots[1:] or mots) if len(m) >= 3 and m not in VIDES]
    return forts, mots


def nomme(f, noms):
    """Le nom du fichier contient-il le nom de la personne, dans une langue ou une autre ? 2 : prénom et nom ; 1 : nom seul ; 0 : non."""
    t = plat(f.rsplit('.', 1)[0])
    mots, mieux = set(MOT.findall(t)), 0
    for n in noms:
        if any('\u3040' <= x <= '\u9fff' or '\uac00' <= x <= '\ud7af' for x in n):
            if len(n) >= 2 and unicodedata.normalize('NFKD', n) in unicodedata.normalize('NFKD', f): return 2
            continue
        forts, tous = cles(n)
        famille = {m for m in forts if m in mots or len(m) >= 6 and m in t}
        autres = {m for m in tous if len(m) >= 3 and m not in famille and (m in mots or len(m) >= 5 and m in t)}
        if famille and autres or len(famille) >= 2: return 2
        if famille: mieux = 1
    return mieux


class Autres:
    """Qui d'autre le nom d'un fichier peut-il désigner ? (« William Smith.jpg » n'est pas John Smith)"""
    def __init__(self, savants):
        prenoms = collections.Counter()
        self.gens = {}
        for q, c in savants.items():
            for n in {c.get('fr'), c.get('en')} - {None}:
                m = [x for x in MOT.findall(plat(re.sub(r'\([^)]*\)', ' ', n))) if len(x) >= 3]
                if len(m) >= 2:
                    prenoms[m[0]] += 1
                    self.gens.setdefault((m[0], m[-1]), set()).add(q)
        self.prenoms = {p for p, n in prenoms.items() if n >= 4}

    def __call__(self, f, q, noms):
        mots = [x for x in MOT.findall(plat(f.rsplit('.', 1)[0])) if len(x) >= 3]
        siens = {m for n in noms for m in MOT.findall(plat(n))}
        for a, b in zip(mots, mots[1:]):
            for paire in ((a, b), (b, a)):
                if paire in self.gens and q not in self.gens[paire] and not set(paire) <= siens: return True
        return any(m in self.prenoms and m not in siens for m in mots)


# ------------------------------------------------------------------ fiches des fichiers Commons : catégories (50 fichiers par demande)

def poster(url, champs, essais=5):
    corps = urllib.parse.urlencode(champs).encode()
    for e in range(essais):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(url, data=corps, headers={'User-Agent': UA}), timeout=120).read())
            if (r.get('error') or {}).get('code') != 'maxlag': return r
            time.sleep(6)
        except urllib.error.HTTPError as x:
            a = x.headers.get('Retry-After') or ''
            time.sleep(int(a) if a.isdigit() else 15 * (e + 1))
        except Exception:
            time.sleep(8 * (e + 1))
    return {}


def fiches_commons(fichiers, minutes=200):
    """fichier → catégories visibles, ou None si le fichier n'existe plus."""
    res, fin, fichiers = {}, time.time() + minutes * 60, list(dict.fromkeys(fichiers))
    for i in range(0, len(fichiers), 50):
        if time.time() > fin: journal(f'  fiches : arrêt à l’heure limite, {len(res)} lues'); break
        lot = fichiers[i:i + 50]
        champs = {'action': 'query', 'prop': 'categories', 'clshow': '!hidden', 'cllimit': 500, 'redirects': 1, 'format': 'json', 'formatversion': 2,
                  'maxlag': 5, 'titles': '|'.join('File:' + f for f in lot)}
        suite, cats, vers, absents = {}, collections.defaultdict(list), {}, set()
        for _ in range(12):
            q = poster('https://commons.wikimedia.org/w/api.php', {**champs, **suite})
            time.sleep(1)
            for x in q.get('query', {}).get('normalized', []) + q.get('query', {}).get('redirects', []): vers[x['from']] = x['to']
            for p in q.get('query', {}).get('pages', []):
                if p.get('missing'): absents.add(p['title'])
                cats[p['title']] += [c['title'].split(':', 1)[1] for c in p.get('categories', [])]
            suite = q.get('continue')
            if not suite: break
        for f in lot:
            t = 'File:' + f
            for _ in range(3): t = vers.get(t, t)
            if t in absents: res[f] = None
            elif t in cats: res[f] = cats[t][:40]
        if (i // 50) % 300 == 0: journal(f'  fiches Commons : {i + len(lot)} / {len(fichiers)}')
    return res


def serre(s):
    return re.sub(r'[\W_]+', '', plat(s))


SYNONYMES = 'SELECT DISTINCT ?i ?n WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P1420|wdt:P566|wdt:P694 ?s . ?s wdt:P225 ?n }}'
CHOISIE = 'SELECT ?i ?img WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P18 ?img }}'
CATEGORIE = 'SELECT ?i ?cat WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P373 ?cat }}'


def nom_present(album, noms, texte):
    """Un des noms de la carte est-il dans ce texte (nom de fichier ou de catégorie) ?"""
    if album == 'ciel':                                          # « NGC 0647 », « N647s » et « NGC647 » valent « NGC 647 »
        texte = re.sub(r'(?<![A-Za-z])N(?=\d{2,4}s?\b)', 'NGC ', texte)
        texte = re.sub(r'(?<=[A-Za-z _-])0+(?=\d)', '', texte)
    t = serre(texte)
    for n in noms:
        n = re.sub(r'\([^)]*\)', '', n) if len(re.sub(r'\([^)]*\)', '', n).strip()) >= 3 else n
        x = serre(n)
        if len(x) >= 3 and re.search(re.escape(x) + (r'(?!\d)' if x[-1].isdigit() else ''), t):
            if len(x) > 6 or re.search(r'(?<![^\W_])' + r'[\W_]*'.join(re.findall(r'[^\W\d_]+|\d+', plat(n))) + r'(?!\d)' + ('' if x[-1].isdigit() else r'(?![^\W_])'), plat(texte)): return True
    return False


def proche(a, b):
    """Même mot à une faute près (« madagascarensis » pour « madagascariensis »)"""
    return a == b or min(len(a), len(b)) >= 8 and difflib.SequenceMatcher(None, a, b).ratio() >= .92


def espece_du_fichier(sc, f):
    """'même', 'autre' ou None : l'espèce écrite dans le nom du fichier, si elle est du genre de la carte."""
    m = plat(sc).split()
    if len(m) < 2: return None
    for x in re.finditer(r'(?<![^\W_])([A-Z][a-z]+)[ _]+(?:cf\.? |aff\.? )?([a-zë-]{4,})', f):
        if proche(plat(x.group(1)), m[0]): return 'même' if proche(plat(x.group(2)), m[-1]) else 'autre'
    return None


COURANTS = set('theoreme theorem theorie theory principe principle methode method systeme system projection equation fonction function structure probleme problem '
               'experience experiment paradoxe paradox science sciences nombre number musee museum ancien ancient illustration diagram grotte statue'.split())


def preuves_des_autres(entree, sortie, portraits):
    """Ciel, matière, découvertes, vivant : l'image Commons montre-t-elle bien le sujet ? {q: 'ok' ou raison}"""
    l = {c['q']: (a, c) for a, c in cartes_de(entree, {'ciel', 'matiere', 'decouvertes', 'vivant'}) if (c.get('img') or '').startswith('c:')}
    qids = lire_qids()
    wd = {q: (c.get('qid') or qids.get(q) if a == 'vivant' else q) for q, (a, c) in l.items()}
    # inutile de lire la fiche d'un fichier qui porte déjà le nom scientifique complet
    def clair(a, c):
        sc = plat(c.get('sc') or '-').split()
        return a == 'vivant' and len(sc) > 1 and sc[0] in plat(c['img']) and sc[-1] in plat(c['img'])
    fiches = fiches_commons([c['img'][2:] for a, c in list(l.values())[::4 if ESSAI else 1] if not clair(a, c)] + portraits[::4 if ESSAI else 1])
    ecrire(f'{sortie}/cfiches.json', {f: v for f, v in fiches.items() if v is None or f in set(portraits)})
    noms = {q: [c[k] for k in (('sc', 'fr', 'en', 'wf', 'we') if a == 'vivant' else ('fr', 'en', 'wf', 'we')) if c.get(k)] for q, (a, c) in l.items()}
    rep = {}

    def juger(q, noms, choisie, categorie, montre):
        a, c = l[q]
        f = c['img'][2:]
        if fiches.get(f, []) is None: return 'fichier disparu'
        cats = fiches.get(f) or []
        if a == 'vivant':
            especes = {x for x in cats if re.match(r'^[A-Z][a-z]+ [a-z-]{3,}$', x)}
            if len(especes) >= 3 and not nom_present(a, noms, f): return 'planche de plusieurs espèces'
            sc = plat(c.get('sc') or '').split()
            if len(sc) > 1 and sc[0] in plat(f) and sc[-1] in plat(f): return 'ok'
        esp = espece_du_fichier(c.get('sc') or '', f) if a == 'vivant' else None
        if esp == 'même' or esp is None and nom_present(a, noms, f): return 'ok'
        fo = serre(''.join(str(unicodedata.digit(x, x)) for x in c.get('fo') or ''))       # « TiB2.png »
        if a == 'matiere' and len(fo) >= 3 and re.search(r'(?<![^\W_])' + re.escape(fo) + r'(?![^\W_])', plat(f)): return 'ok'
        if f in montre: return 'ok'
        if any(x == categorie or nom_present(a, noms, x) and len(serre(x)) < 60 for x in cats): return 'ok'
        if esp == 'autre': return 'une autre espèce'
        if f in choisie: return 'ok' if a == 'vivant' else 'choisie'       # choisie sur sa fiche Wikidata : à confirmer en la regardant
        # un mot important du nom est dans celui du fichier : à confirmer en la regardant
        if a == 'decouvertes' and {m for n in noms for m in MOT.findall(plat(n)) if len(m) >= 6 and m not in COURANTS} & {m for m in MOT.findall(plat(re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', f)))}: return 'choisie'
        return 'pas de preuve'
    for q in l: rep[q] = juger(q, noms[q], (), None, ())
    reste = [q for q, v in rep.items() if v not in ('ok', 'fichier disparu') and re.fullmatch(r'Q\d+', wd[q] or '')]
    journal(f'images Commons des autres catégories : {len(l)}, prouvées par leur nom ou leur catégorie : {sum(v == "ok" for v in rep.values())}, à creuser : {len(reste)}')
    vers = collections.defaultdict(list)
    for q in reste: vers[wd[q]].append(q)
    ids, plus, choisie, categorie, montre = sorted(vers), collections.defaultdict(set), collections.defaultdict(set), {}, collections.defaultdict(set)
    for req in (NOMS, SYNONYMES):
        for x in par_lots(req, ids, taille=8000):
            if x.get('n'): plus[q_de(x['i'])].add(x['n'])
    for x in par_lots(CHOISIE, ids): choisie[q_de(x['i'])].add(fichier(x.get('img') or ''))
    for x in par_lots(CATEGORIE, ids): categorie[q_de(x['i'])] = x['cat']
    wikidata, ce.QLEVER = ce.QLEVER, COMMONS
    try:
        for x in par_lots(MONTRE, ids): montre[q_de(x['i'])].add(fichier(x.get('u') or ''))
    finally:
        ce.QLEVER = wikidata
    for w, qs in vers.items():
        for q in qs: rep[q] = juger(q, noms[q] + sorted(plus[w]), choisie[w], categorie.get(w), montre[w])
    ecrire(f'{sortie}/cpreuves.json', rep)
    journal('preuves', collections.Counter((l[q][0], v) for q, v in rep.items()).most_common(40))


PHOTOS = 'SELECT ?i ?img ?cat WHERE {{ VALUES ?i {{ {ids} }} {{ ?i wdt:P18 ?img }} UNION {{ ?i wdt:P373 ?cat }} }}'
NOMS = ('PREFIX skos: <http://www.w3.org/2004/02/skos/core#> SELECT DISTINCT ?i ?n WHERE {{ VALUES ?i {{ {ids} }} '
        '{{ ?i rdfs:label ?n }} UNION {{ ?i skos:altLabel ?n }} }}')
IMAGE = ('jpg', 'jpeg', 'png', 'tif', 'tiff', 'webp', 'gif')


def etape_chercher(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    savants = {c['q']: c for _, c in cartes_de(entree, {'savants'})}
    ids = sorted(savants)
    photos, categorie = collections.defaultdict(list), {}
    for l in par_lots(PHOTOS, ids):
        q = q_de(l['i'])
        f = fichier(l.get('img') or '')
        if f and f.lower().endswith(IMAGE) and f not in photos[q]: photos[q].append(f)
        if l.get('cat'): categorie[q] = l['cat']
    journal(f'savants : {len(ids)}, avec une image choisie sur leur fiche : {sum(1 for v in photos.values() if v)}, avec une catégorie Commons : {len(categorie)}')
    if len(photos) < len(ids) * .2: raise SystemExit('Wikidata ne répond pas bien : on arrête.')
    noms = collections.defaultdict(set)
    for q, c in savants.items(): noms[q] |= {c[k] for k in ('fr', 'en', 'wf', 'we') if c.get(k)}
    for l in par_lots(NOMS, ids, taille=8000):
        if l.get('n') and len(l['n']) < 80: noms[q_de(l['i'])].add(l['n'])
    journal(f'noms dans toutes les langues : {sum(map(len, noms.values()))}')
    # fichiers dont la fiche Commons dit « montre : cette personne »
    montre, combien = collections.defaultdict(list), {}
    wikidata, ce.QLEVER = ce.QLEVER, COMMONS
    try:
        med = collections.defaultdict(list)
        for l in par_lots(MONTRE, ids):
            f = fichier(l.get('u') or '')
            if f and f.lower().endswith(IMAGE): med[l['m']].append((q_de(l['i']), f))
        ms = sorted(med)
        for i in range(0, len(ms), 15000):
            for l in qlever(COMBIEN.format(ids=' '.join(f'<{m}>' for m in ms[i:i + 15000]))) or []: combien[l['m']] = int(float(l['n'] or 1))
        for m, v in med.items():
            for q, f in v: montre[f].append([q, combien.get(m, len(v))])
    finally:
        ce.QLEVER = wikidata
    journal(f'fichiers qui « montrent » un savant : {len(montre)}')
    par_q = collections.defaultdict(list)
    for f, v in montre.items():
        for q, n in v:
            if n == 1: par_q[q].append(f)
    autres = Autres(savants)
    # catégorie Commons de la personne : pour ceux qui n'ont ni image sur leur fiche, ni fichier qui les montre
    cat = collections.defaultdict(list)
    cherche = [q for q in ids if q in categorie and not photos.get(q) and not par_q.get(q)]
    if ESSAI: cherche = cherche[:300]
    journal(f'catégories Commons à lire : {len(cherche)}')
    fin = time.time() + 90 * 60
    for k, q in enumerate(cherche):
        if time.time() > fin: journal('arrêt à l’heure limite'); break
        brut = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'list': 'categorymembers', 'cmtitle': 'Category:' + categorie[q],
                   'cmtype': 'file', 'cmlimit': 60, 'format': 'json', 'formatversion': 2, 'maxlag': 5}), essais=3)
        time.sleep(.6)
        for m in (json.loads(brut).get('query', {}).get('categorymembers', []) if brut else []):
            f = m['title'].split(':', 1)[1]
            if f.lower().endswith(IMAGE) and nomme(f, noms[q]) == 2 and len(cat[q]) < 8: cat[q].append(f)
        if k % 1000 == 0: journal(f'  {k} catégories lues, {sum(1 for v in cat.values() if v)} avec un fichier à son nom')
    res = {}
    for q, c in savants.items():
        l = []                                               # [fichier, preuves] : l'image actuelle d'abord, puis les autres possibles
        actuelle = c['img'][2:] if (c.get('img') or '').startswith('c:') else None
        for f in dict.fromkeys(([actuelle] if actuelle else []) + photos.get(q, [])[:4] + sorted(par_q.get(q, []), key=lambda f: -nomme(f, noms[q]))[:5] + cat.get(q, [])):
            qui = dict(montre.get(f, []))
            p = ('f' if f in photos.get(q, []) else '') + ['', 'n', 'N'][nomme(f, noms[q])] + ('a' if autres(f, q, noms[q]) else '') + ('m' if qui.get(q) == 1 else 'g' if q in qui else '') \
                + ('c' if f in cat.get(q, []) else '') + ('x' if qui and q not in qui else '')     # x : la fiche dit que c'est quelqu'un d'autre
            l.append([f, p])
        l = [x for x in l if preuve(x[1])] or l[:1]          # sans preuve, inutile de la regarder
        if l: res[q] = l[:3 if any('f' in p for _, p in l) else 6]
    voulus = [f for l in res.values() for f, _ in l]
    preuves_des_autres(entree, sortie, voulus)
    ecrire(f'{sortie}/candidats.json', res)
    journal(f'savants avec au moins une image à regarder : {len(res)}, images : {sum(map(len, res.values()))} ; preuves',
            collections.Counter(p for l in res.values() for _, p in l).most_common(25))
    # astres : vraie photo du ciel pour ceux qui n'auront plus d'image
    genre = {c['q']: (c.get('t') or '').lower() for _, c in cartes_de(entree, {'ciel'}) if not (c.get('img') or '').startswith('http')}
    try:
        ciel = photos_du_ciel(set(genre), genre)
    except Exception as x:
        ciel = {}
        journal('photos du ciel : échec', type(x).__name__, str(x)[:200])
    ecrire(f'{sortie}/ciel.json', ciel)
    journal(f'astres avec une vraie photo du ciel possible : {len(ciel)}')


# ------------------------------------------------------------------ regarder les images

# (groupe, phrases) ; on garde la probabilité de chaque groupe
CLASSES = [
    ('portrait', ['a portrait photograph of a man', 'a portrait photograph of a woman', 'an old black and white portrait photo of a man', 'an old black and white portrait photo of a woman',
                  'a photo of a scientist smiling', 'a person giving a talk at a conference', 'a photo of a person standing', 'a person working in a laboratory', 'a passport photo']),
    ('ancien', ['an engraved portrait of a man', 'an oil painting portrait of a man', 'an oil painting portrait of a woman', 'a drawing or lithograph portrait of a person', 'a medieval illustration of a scholar']),
    ('buste', ['a bust sculpture of a man', 'a statue of a person', 'a relief medallion with the profile of a person', 'a postage stamp with a portrait']),
    ('groupe', ['a group photo of many people', 'several people sitting around a table', 'a couple of people standing together', 'a class photo', 'a crowd of people']),
    ('batiment', ['a photo of a building', 'a university building', 'a church', 'a house', 'a museum or palace facade', 'the interior of a building']),
    ('observatoire', ['an astronomical observatory with a dome', 'a large telescope or radio antenna on the ground']),
    ('ville', ['an aerial view of a city', 'a street in a town', 'a city skyline', 'a postcard of a village']),
    ('paysage', ['a landscape with mountains', 'a photo of the sea and the coast', 'a field and trees landscape', 'a cave or cliff']),
    ('carte', ['a geographic map', 'a location map of a country', 'a species distribution map', 'a star chart of a constellation']),
    ('document', ['a page of a book with text', 'a handwritten letter', 'a signature', 'a book cover', 'a screenshot of text']),
    ('tombe', ['a grave with a tombstone', 'a commemorative plaque with text on a wall']),
    ('logo', ['a logo', 'a coat of arms', 'a flag', 'an icon']),
    ('schema', ['a scientific diagram', 'a chart with axes and curves', 'a mathematical figure', 'a chemical structure diagram', 'a crystal structure model']),
    ('machine', ['a car', 'a machine or engine', 'a ship', 'an airplane', 'a scientific instrument', 'an electronic device']),
    ('engin', ['a satellite in space', 'a spacecraft', 'a satellite model in a museum', 'a rocket launch']),
    ('astre', ['a photo of a galaxy', 'a photo of stars in the night sky', 'a nebula', 'a planet seen from space', 'an asteroid', 'a moon with craters', 'a comet', 'an artist impression of a planet', 'a telescope image of a faint point of light']),
    ('roche', ['a mineral specimen', 'a crystal', 'a rock', 'a meteorite', 'a powder in a dish', 'a gemstone', 'a microscope image of a mineral']),
    ('animal', ['a bird', 'a mammal', 'a reptile or frog', 'a fish', 'an insect', 'a butterfly or moth', 'a beetle', 'a spider', 'a snail or a sea shell', 'a crab or shrimp', 'a worm', 'a coral, jellyfish or sea anemone']),
    ('plante', ['a flower', 'a plant with leaves', 'a tree', 'grass', 'a fern or moss', 'an alga or seaweed', 'a fruit or seeds', 'a cactus']),
    ('champignon', ['a mushroom', 'a lichen on a rock', 'a fungus on wood']),
    ('specimen', ['a herbarium sheet with a dried plant', 'a pinned insect specimen with labels', 'a museum specimen in a jar', 'a fossil', 'a skull or bones', 'a microscope image of cells or micro-organisms', 'a scientific illustration of an animal or a plant']),
    ('objet', ['an ancient object in a museum', 'a painting', 'a food dish', 'a medicine box or pills', 'a bottle', 'a toy']),
]
G = [g for g, _ in CLASSES]


LARGEUR = os.environ.get('LARGEUR', '250')      # tailles déjà prêtes chez Wikimedia : 250, 330, 500 ; les autres sont lentes


def adresses(u):
    """Petite version de l'image (la grande ne sert à rien ici), puis adresse de secours."""
    if not u.startswith('c:'):
        return [re.sub(r'/(?:large|original|medium)\.(\w+)$', r'/small.\1', u)] if 'inaturalist' in u else [u]
    n = u[2:].replace(' ', '_')
    n = n[0].upper() + n[1:]
    h, e, bas = hashlib.md5(n.encode()).hexdigest(), urllib.parse.quote(n), n.lower()
    fin = f'{LARGEUR}px-{e}' + ('.png' if bas.endswith('.svg') else '.jpg' if bas.endswith('.webp') else '')
    if bas.endswith(('.tif', '.tiff')): fin = f'lossy-page1-{LARGEUR}px-{e}.jpg'
    return [f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{e}/{fin}', f'https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(u[2:])}?width={LARGEUR}']


_attendre = [0.0]
freins = collections.Counter()


def telecharger(u):
    """→ octets, ou None si l'image n'existe plus, ou 'occupé' (à refaire plus tard)."""
    for k, a in enumerate(adresses(u)):
        for e in range(4):
            time.sleep(max(0, _attendre[0] - time.time()))
            try:
                return urllib.request.urlopen(urllib.request.Request(a, headers={'User-Agent': UA}), timeout=60).read(20_000_000)
            except urllib.error.HTTPError as x:
                freins[x.code] += 1
                if x.code in (429, 503):                      # le site demande de ralentir : tout le monde attend
                    r = x.headers.get('Retry-After') or ''
                    _attendre[0] = max(_attendre[0], time.time() + (int(r) if r.isdigit() else 15 * (e + 1)))
                    continue
                if x.code in (400, 403, 404, 410): break
                time.sleep(2)
            except Exception as x:
                freins[type(x).__name__] += 1
                time.sleep(2 * (e + 1))
        else:
            return 'occupé'
    return None


def texte_de(album, c):
    return None if album == 'ciel' else ('The ' + (c.get('en') or c.get('fr') or '') + (', ' + c['de'] if c.get('de') else ''))[:220]


def a_regarder(entree, sortie, source):
    """{adresse: texte de la carte, ou None}, dans l'ordre d'importance."""
    l = {}
    def ajoute(u, texte=None):
        if u and source == ('commons' if u.startswith('c:') else 'gbif' if 'gbif' in u else 'inat') and 'hips2fits' not in u: l.setdefault(u, texte)
    if source == 'commons':
        # témoins : des universités et des villes qui étaient montrées à la place d'un savant ; aucune ne doit passer pour un portrait
        for _, c in cartes_de(entree, {'savants'}):
            if c.get('im2') and int(hashlib.md5(c['q'].encode()).hexdigest(), 16) % 200 == 0: ajoute(c['im2'])
        cand, savants = lire(f'{sortie}/candidats.json', {}), {c['q']: c for _, c in cartes_de(entree, {'savants'})}
        ordre = sorted(cand, key=lambda q: savants[q].get('n') or 0) if cand else []            # les plus connus d'abord
        sur = lambda q, f, p: savants[q].get('img') == 'c:' + f and re.search('[nNm]', p) and not set('agx') & set(p) and not PLUSIEURS.search(f)
        attente = [q for q in ordre if not any(sur(q, f, p) for f, p in cand[q])]
        for k in range(3):                                                                       # d'abord les savants qui n'ont pas encore de portrait sûr
            for q in attente:
                if len(cand[q]) > k: ajoute('c:' + cand[q][k][0])
        pr = lire(f'{sortie}/cpreuves.json', {})
        for a, c in cartes_de(entree, {'ciel', 'matiere', 'decouvertes'}):
            if pr.get(c['q']) == 'choisie': ajoute(c['img'], texte_de(a, c))
        for q in ordre: ajoute('c:' + cand[q][0][0])
    pr = lire(f'{sortie}/cpreuves.json', {})
    utile = lambda c: not (c.get('img') or '').startswith('c:') or pr.get(c['q']) in ('ok', 'choisie')      # déjà écartée : inutile de la regarder
    for a, c in cartes_de(entree, {'ciel', 'matiere', 'decouvertes'}):
        if utile(c): ajoute(c.get('img'), texte_de(a, c))
    for _, c in cartes_de(entree, {'vivant'}):
        if utile(c): ajoute(c.get('img'))
    return l


def etape_voir(entree, sortie, fini):
    import cv2, numpy as np, open_clip, torch
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 60_000_000
    os.makedirs(fini, exist_ok=True)
    source, part, parts = os.environ['SOURCE'], int(os.environ['PART']), int(os.environ['PARTS'])
    limite = time.time() + float(os.environ.get('MINUTES', '300')) * 60
    vues = {}
    for f in glob.glob(f'{sortie}/vues-*.json'): vues.update(json.load(open(f, encoding='utf-8')))
    tout = a_regarder(entree, sortie, source)
    textes = sorted({t for t in tout.values() if t}, key=lambda t: hashlib.md5(t.encode()).hexdigest())[:400]
    liste = [u for u in tout if u not in vues and (parts == 1 or int(hashlib.md5(u.encode()).hexdigest(), 16) % parts == part)]
    if ESSAI: liste = liste[::max(1, len(liste) // (400 if source == 'commons' else 800))]
    journal(f'{source} : {len(tout)} images, {len(vues)} déjà vues, à regarder ici : {len(liste)}')
    if not liste: return
    torch.set_num_threads(os.cpu_count())
    modele, _, prep = open_clip.create_model_and_transforms('ViT-B-32', pretrained='datacomp_xl_s13b_b90k')
    modele.eval()
    jetons = open_clip.get_tokenizer('ViT-B-32')

    def en_vecteurs(l):
        with torch.no_grad():
            v = torch.cat([modele.encode_text(jetons(l[i:i + 128])) for i in range(0, len(l), 128)])
        return v / v.norm(dim=-1, keepdim=True)
    phrases, de = [p for _, l in CLASSES for p in l], [k for k, (_, l) in enumerate(CLASSES) for _ in l]
    vp, vt = en_vecteurs(phrases), en_vecteurs(textes) if textes else None
    visages = cv2.FaceDetectorYN.create('yunet.onnx', '', (320, 320), .7, .3, 50)

    def ouvrir(u):
        b = telecharger(u)
        if b is None or b == 'occupé': return u, b, None, None
        try:
            im = Image.open(io.BytesIO(b))
            im.draft('RGB', (660, 660))
            im = ImageOps.exif_transpose(im)
            if im.mode in ('RGBA', 'LA', 'P', 'PA'):
                im = im.convert('RGBA'); fond = Image.new('RGBA', im.size, 'white'); fond.alpha_composite(im); im = fond
            im = im.convert('RGB')
            im.thumbnail((400, 400))
            return u, im, prep(im), None
        except Exception as x:
            return u, 'illisible', None, str(x)[:80]

    def mesurer(im):
        a = np.asarray(im)
        haut, large = a.shape[:2]
        visages.setInputSize((large, haut))
        _, r = visages.detect(cv2.cvtColor(a, cv2.COLOR_RGB2BGR))
        # part de l'image couverte par chaque visage, en millièmes, du plus grand au plus petit
        v = sorted((min(1000, round(1000 * max(0, x[2]) * max(0, x[3]) / (large * haut))) for x in (r if r is not None else [])), reverse=True)
        s = a.astype(np.int16)
        return v[:4], len(v), round(float((s.max(2) - s.min(2)).mean())), round(float(a.std()))      # couleur, contraste

    res, rates, occupes, t0, k = {}, collections.Counter(), [], time.time(), 0
    fils = int(os.environ.get('FILS', '8'))
    with ThreadPoolExecutor(fils) as pool:
        while k < len(liste) and time.time() < limite:
            lot = liste[k:k + 128]
            k += len(lot)
            ims = []
            for u, im, x, err in pool.map(ouvrir, lot):
                if x is None:
                    quoi = 'absente' if im is None else im
                    rates[quoi] += 1
                    if quoi != 'occupé': res[u] = quoi           # occupé : ni bonne ni mauvaise, à refaire
                    else: occupes.append(u)
                    continue
                ims.append((u, im, x))
            if not ims: continue
            with torch.no_grad():
                v = modele.encode_image(torch.stack([x for _, _, x in ims]))
            v = v / v.norm(dim=-1, keepdim=True)
            pr = (100 * v @ vp.T).softmax(-1).numpy()
            for i, (u, im, _) in enumerate(ims):
                g = [0.0] * len(G)
                for j, p in enumerate(pr[i]): g[de[j]] += float(p)
                d = {'g': [[a, round(100 * x)] for x, a in sorted(((x, n) for n, x in enumerate(g)), reverse=True)[:5] if x >= .02]}
                d['v'], d['nv'], d['c'], d['e'] = mesurer(im)
                if tout[u]:                                      # la description de la carte va-t-elle mieux à l'image que celle des autres ?
                    s = float((v[i:i + 1] @ en_vecteurs([tout[u]]).T)[0, 0])
                    d['t'] = round(float(((v[i:i + 1] @ vt.T)[0] < s).float().mean()), 2)
                res[u] = d
            if (k // 128) % 40 == 1:
                journal(f'  {k} / {len(liste)}, {k / (time.time() - t0):.1f} images par seconde, ratées {dict(rates)}, freins {dict(freins)}')
                ecrire(f'{fini}/vues-{source}-{part}-{os.environ.get("TOUR", "0")}-{os.environ.get("GITHUB_RUN_ID", "0")}.json', res)
    ecrire(f'{fini}/vues-{source}-{part}-{os.environ.get("TOUR", "0")}-{os.environ.get("GITHUB_RUN_ID", "0")}.json', res)
    journal(f'::notice title=Images regardées::{source} {part} : {len(res)} sur {len(liste)}, ratées {dict(rates)}, freins {dict(freins)}, {len(res) / (time.time() - t0):.1f} par seconde')


# ------------------------------------------------------------------ décider

def groupes(v):
    return collections.defaultdict(int, {G[a]: p for a, p in v['g']})


def seul(v):
    """Une seule personne au premier plan (les visages minuscules du fond ne comptent pas)."""
    l = v['v']
    return len(l) == 1 or len(l) > 1 and l[0] >= 4 * l[1]


def portrait(v, y2=None, y=None):
    """(bon ?, pourquoi pas)"""
    if not isinstance(v, dict): return False, v or 'pas vue'
    g = groupes(v)
    personne = g['portrait'] + g['ancien'] + g['buste']
    if v['nv'] >= 2 and not seul(v): return False, 'plusieurs personnes'
    if g['groupe'] >= 50 and not (v['v'] and v['v'][0] >= 60): return False, 'groupe'
    if not v['v'] and g['ancien'] + g['buste'] + g['portrait'] < 60: return False, 'personne'
    if v['v'] and personne + g['groupe'] < 35 and v['v'][0] < 40: return False, 'personne'
    # la photographie d'une personne n'existe que depuis 1839
    mort = y2 if y2 is not None else y + 90 if y is not None else None
    if mort is not None and mort < 1839 and g['portrait'] >= 85: return False, 'photo impossible à cette époque'
    return True, ''


def preuve(p):
    """L'image est-elle prouvée être cette personne ? m : la fiche du fichier dit qu'elle la montre, elle seule ; f : choisie sur sa
    fiche Wikidata ; N : prénom et nom dans le nom du fichier ; n : nom seul ; c : rangée dans sa catégorie ;
    x : la fiche du fichier dit que c'est quelqu'un d'autre ; a : le nom du fichier contient le nom d'une autre personne."""
    if 'm' in p: return True
    if 'x' in p: return False
    if 'N' in p: return True
    return ('f' in p or 'n' in p) and 'a' not in p


NEUTRES = set('portrait portraits portret portrat portraet retrato ritratto porträtt photo photos photograph photography foto fotografie fotografia picture image img dsc file scan '
              'cropped crop cut retouched restored edited edit version colorized colourised color colour bw black white headshot head shot profile official wikipedia wikimedia commons wiki '
              'professor prof dr doctor doctora docteur doktor sir lord lady dame phd msc bsc mrs mister miss ing engineer scientist physicist chemist botanist biologist zoologist '
              'mathematician astronomer physician surgeon geologist naturalist professeur chirurgien medecin wellcome lithograph engraving mezzotint stipple line oil painting drawing '
              'photogravure woodcut etching bust buste relief medaillon caricature circa about young old older student studio uniform portr bib eth the der die als von van'.split()) - {'von', 'van'}


def nom_seul(f, noms):
    """Le nom du fichier est-il le nom de la personne et rien d'autre (dates et mots neutres permis) ? « Anton Thraen 1890.jpg » oui ;
    « Charles Thackrah Building.jpg », « Fredrika Runeberg » pour Fredrik, « Jackie Coogan as Uncle Fester » non."""
    siens = {m for n in noms for m in MOT.findall(plat(n)) if len(m) >= 2}
    reste, vus = [m for m in MOT.findall(plat(f.rsplit('.', 1)[0])) if len(m) >= 3 and m not in NEUTRES], 0
    for m in reste:
        if m not in siens:                                       # « AntonThraen » : les noms collés
            for x in sorted(siens, key=len, reverse=True):
                if len(x) >= 3 and x in m: m = m.replace(x, '', 1); vus += 1
            if m: return False
        else: vus += 1
    return vus >= 2


def identite_sure(f, p, noms, actuelle):
    """Sûr que c'est elle ? Choisie sur sa fiche Wikidata, ou la fiche du fichier ne montre qu'elle, ou le fichier porte son nom et rien
    d'autre. Un nom de famille dans un nom de fichier ne prouve rien (l'orchidée « Moore51 », la machine « Church »)."""
    if 'f' in p: return actuelle or 'n' in p or 'N' in p or 'm' in p or not set('agx') & set(p)
    # 26/12/2026 : une photo nouvelle doit aussi porter son nom (un événement Land Rover de 2013 pour Maurice Wilks, mort en 1963)
    if 'm' in p and (actuelle or ('a' not in p and ('n' in p or 'N' in p))): return True
    return 'N' in p and nom_seul(f, noms)


CATEGORIES_NON = re.compile(r'group photo|group portraits|\bgraves?\b|tomb|cemeter|friedhof|signatures? of|autographs?|plaques?\b|streets? |streets in|buildings? |houses? in|churches|coats? of arms|\blogos?\b|letters|manuscripts|book covers|title pages|\bmaps? |diagrams|stolperstein', re.I)
PLUSIEURS = re.compile(r' (?:and|et|und|y|e|i|with|mit|avec|con) (?=[A-ZÉÀ])|&|, .*, | - [A-Z]\w+ [A-Z]\w+ - ')
GROUPE_NOM = re.compile(r'\b(?:team|group|groupe|gruppe|gruppenbild|participants|teilnehmer|conference|congress|meeting|delegates|staff|faculty|family|famille|familie|class of|committee|members|colleagues|students|laureates|wedding)\b', re.I)


def mauvais_nom(c, f, cats, vue=False):
    """Le nom du fichier ou ses catégories disent-ils que ce n'est pas un portrait ? (une image déjà regardée : seulement tombes et signatures)"""
    from cartes_verifier import image_ok
    nom = plat((c.get('fr') or '') + ' ' + (c.get('en') or ''))
    if not image_ok('savants', {**c, 'img': 'c:' + f}): return True
    if re.search(r'^tombe|\btombe(?:au)?\b|gravestone|headstone|^plaque|\bplaque\b|signature|autograph', f, re.I): return True
    if vue: return False
    m = GROUPE_NOM.search(f.replace('_', ' '))
    if m and m.group(0).lower() not in nom: return True
    return any(CATEGORIES_NON.search(x) for x in cats) and not any(re.search(r'portrait', x, re.I) for x in cats)


CIEL_NON = re.compile(r'\bIAU\.svg$|constellation ?map|location|\bmap\b|\borbits?\b|\borbital\b|orbita\b|size compar|color comparison|light ?curve|finder|chart|observatory|spectrum|diagram|logo|patch|insignia|\bvs?\. ', re.I)
LIEU_CARTE = re.compile(r'location ?map|relief ?map|locator|\bblank map\b|position ?map|\bin [A-Z]\w+\.svg$|districts?\.svg$', re.I)
PAS_ASTRE = ('portrait', 'ancien', 'buste', 'groupe', 'batiment', 'observatoire', 'ville', 'paysage', 'carte', 'document', 'tombe', 'logo', 'schema', 'animal', 'plante', 'champignon', 'objet')
PAS_VIVANT = ('portrait', 'ancien', 'buste', 'groupe', 'batiment', 'observatoire', 'ville', 'carte', 'document', 'tombe', 'logo', 'schema', 'machine', 'engin', 'astre')
PAS_MATIERE = ('portrait', 'ancien', 'buste', 'groupe', 'batiment', 'observatoire', 'ville', 'paysage', 'carte', 'tombe', 'logo', 'engin', 'astre', 'animal')
ENGINS = {'Satellite artificiel', 'Sonde spatiale', 'Télescope spatial', 'Station spatiale', 'Rover'}


def image_juste(album, c, vues, partages, preuves):
    """(bonne ?, pourquoi pas) pour le ciel, la matière, les découvertes et le vivant."""
    i = c['img']
    if 'hips2fits' in i: return True, ''                         # relevé du ciel pris à l'endroit exact de l'astre
    v = vues.get(i)
    if v == 'absente' or v == 'illisible': return False, v
    f = i[2:].replace('_', ' ') if i.startswith('c:') else ''
    if partages[i] > 1 and not nom_present(album, [c['sc']] if album == 'vivant' else [c[k] for k in ('fr', 'en', 'we', 'wf') if c.get(k)], f): return False, 'même image sur plusieurs cartes'
    t = c.get('t') or ''
    if album == 'ciel':
        if t not in ENGINS | {'Constellation', 'Astérisme'} and (CIEL_NON.search(f) or GRAPHIQUE.search(f)): return False, 'carte ou schéma'
    if album == 'decouvertes' and LIEU_CARTE.search(f): return False, 'carte de situation'
    pr = preuves.get(c['q'], 'pas de preuve') if f else 'ok'                 # photos iNaturalist et GBIF : espèce certifiée par le site
    if pr not in ('ok', 'choisie'): return False, pr
    # une photo jamais ouverte n'est pas montrée (choix de Maxime, 28/12/2026) ; elle revient toute seule si un passage arrive à l'ouvrir
    if not isinstance(v, dict): return False, 'pas vue' if pr == 'ok' else 'à regarder avant de la montrer'
    if pr == 'choisie' and album == 'decouvertes' and v.get('t', 0) < .70: return False, 'sans rapport avec le texte'
    g = groupes(v)
    if v['e'] <= 3: return False, 'image vide'
    if album == 'ciel':
        if t in ('Constellation', 'Astérisme'): return True, ''
        non = [x for x in PAS_ASTRE if not (t in ENGINS and x in ('batiment', 'observatoire', 'groupe', 'schema', 'objet', 'paysage')) and not (t in ('Météorite',) and x in ('paysage', 'objet', 'animal', 'champignon'))]
        s = sum(g[x] for x in non)
        if s >= 65: return False, max(non, key=lambda x: g[x])
        if t not in ENGINS and g['engin'] + g['machine'] >= 85: return False, 'engin'
    elif album == 'vivant':
        if sum(g[x] for x in PAS_VIVANT) >= 88: return False, max(PAS_VIVANT, key=lambda x: g[x])
    elif album == 'matiere':
        if sum(g[x] for x in PAS_MATIERE) >= 75: return False, max(PAS_MATIERE, key=lambda x: g[x])
    elif album == 'decouvertes':
        if g['logo'] >= 80 and t not in ('Informatique', 'Invention'): return False, 'logo'
        if g['tombe'] >= 80: return False, 'tombe'
        # le visage de l'auteur n'est pas la découverte (un théorème, une loi) ; un fossile ou une statue découverte, si
        if g['portrait'] + g['ancien'] + g['groupe'] >= 70 and v['v'] and v['v'][0] >= 15 and not nom_present(album, [c[k] for k in ('fr', 'en') if c.get(k)], f): return False, 'portrait de l’auteur'
        if v.get('t', 1) < .40: return False, 'sans rapport avec le texte'
    return True, ''


def etape_publier(entree, sortie, publie):
    os.makedirs(publie, exist_ok=True)
    vues = {}
    for f in sorted(glob.glob(f'{sortie}/vues-*.json')): vues.update(json.load(open(f, encoding='utf-8')))
    candidats, ciel = lire(f'{sortie}/candidats.json', {}), lire(f'{sortie}/ciel.json', {})
    preuves, fiches = lire(f'{sortie}/cpreuves.json', {}), lire(f'{sortie}/cfiches.json', {})
    tout = [(ch, album_de(ch), cs) for ch, cs in morceaux(entree) if not ESSAI or ch.endswith('-0.json.gz')]
    partages = collections.Counter(c['img'] for _, a, cs in tout if a != 'savants' for c in cs if c.get('img'))
    bilan, raisons, exemples = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.defaultdict(list)
    pris = {}                                                    # une image = un seul savant
    # 1. savants : toutes les paires (carte, image) sûres
    noms = collections.defaultdict(set)                          # leurs noms dans toutes les langues, quand seul le nom du fichier peut faire foi
    for l in par_lots(NOMS, sorted(q for q, l in candidats.items() if any(not set('fm') & set(p) for _, p in l)), taille=8000):
        if l.get('n') and len(l['n']) < 80: noms[q_de(l['i'])].add(l['n'])
    journal(f'noms dans toutes les langues : {len(noms)} savants')
    choix, pourquoi_q = {}, {}
    for _, album, cs in tout:
        if album != 'savants': continue
        for c in cs:
            pourquoi = 'aucune photo trouvée'
            bons = []
            for rang, (f, p) in enumerate(candidats.get(c['q'], [])):
                if not preuve(p): pourquoi = 'pas de preuve que c’est cette personne'; continue
                v = vues.get('c:' + f)
                if f in fiches and fiches[f] is None: pourquoi = 'fichier disparu'; continue
                actuelle = c.get('img') == 'c:' + f
                if mauvais_nom(c, f, fiches.get(f) or [], vue=isinstance(v, dict)): pourquoi = 'tombe, groupe, bâtiment…'; continue
                if not identite_sure(f, p, noms[c['q']] | {c[k] for k in ('fr', 'en', 'wf', 'we') if c.get(k)}, actuelle): pourquoi = 'pas de preuve que c’est cette personne'; continue
                if v is None and not (actuelle and ('n' in p or 'N' in p or 'm' in p) and not set('agx') & set(p) and not PLUSIEURS.search(f)): pourquoi = 'à regarder avant de la montrer'; continue
                ok, r = portrait(v, c.get('y2'), c.get('y')) if v is not None else (True, '')
                if not ok: pourquoi = r; continue
                if v is None: bilan['savants']['pas vue'] += 1
                g = groupes(v) if v else collections.defaultdict(int)
                bons.append((not actuelle, g['buste'] > 50, -('f' in p) - ('n' in p) - 1.5 * ('N' in p) - ('m' in p), rang, f, p))      # on ne change pas un bon portrait
            if bons: choix[c['q']] = [x[4:] for x in sorted(bons)]
            else: raisons['savants'][pourquoi] += 1; pourquoi_q[c['q']] = f'{pourquoi} {candidats.get(c["q"], [])[:2]}'
    for q, l in choix.items():
        for f, p in l[:1]: pris.setdefault(f, []).append((q, p))
    for f, l in pris.items():
        if len(l) < 2: continue
        surs = [q for q, p in l if 'N' in p] or [q for q, p in l if 'n' in p]                     # la même photo pour deux savants : seulement celui dont elle porte le nom
        for q, _ in l:
            if surs != [q]: choix.pop(q); raisons['savants']['même photo pour deux savants'] += 1
    # 2. toutes les cartes
    for _, album, cs in tout:
        for c in cs:
            b = bilan[album]
            b['cartes'] += 1
            if album == 'elements': b['bonne'] += 1; continue
            avant = c.get('img')
            if c.get('im2'): b['image liée avant'] += 1
            if avant: b['image avant'] += 1
            if album == 'savants':
                for k in ('im2', 'cr2', 'li'): c.pop(k, None)
                f = (choix.get(c['q']) or [[None]])[0][0]
                if avant and avant != (f and 'c:' + f):
                    b['changée' if f else 'retirée'] += 1
                    if len(exemples['savants ' + ('changée' if f else 'retirée')]) < 4000: exemples['savants ' + ('changée' if f else 'retirée')].append(f'{c.get("fr") or c.get("en")} : {avant} → {f} ({pourquoi_q.get(c["q"]) or (choix.get(c["q"]) or [["", "même photo pour deux savants"]])[0][1]})')
                if f and not avant: b['trouvée'] += 1; exemples['savants trouvée'].append(f'{c.get("fr") or c.get("en")} : {f} ({choix[c["q"]][0][1]})')
                if f:
                    if avant != 'c:' + f: c.pop('cr', None)
                    c['img'] = 'c:' + f
                    p = choix[c['q']][0][1]
                    b2 = 'gardée, prouvée par ' + ('sa fiche Wikidata' if 'f' in p else 'la fiche du fichier' if 'm' in p else 'son nom et sa catégorie' if 'c' in p else 'son nom seulement')
                    raisons['savants avec portrait'][b2] += 1
                    if not set('fm') & set(p) and avant == 'c:' + f: exemples['savants gardée sans fiche'].append(f'{c.get("fr")} ({c.get("d") or c.get("de")}, {c.get("y")}) : {f} ({p})')
                else: c.pop('img', None); c.pop('cr', None)
            else:
                if c.get('im2'):
                    for k in ('im2', 'cr2', 'li'): c.pop(k, None)
                    b['image liée retirée'] += 1
                if avant:
                    ok, r = image_juste(album, c, vues, partages, preuves)
                    if r == 'pas vue': b['pas vue'] += 1
                    if not ok:
                        b['retirée'] += 1; raisons[album][r] += 1
                        exemples[album + ' retirée'].append(f'{c.get("t") or c.get("g")} | {c.get("fr") or c.get("sc") or c.get("en")} : {avant} ({r})')
                        c.pop('img'); c.pop('cr', None)
                if album == 'ciel' and not c.get('img') and c['q'] in ciel: c['img'], c['cr'] = ciel[c['q']]; b['trouvée'] += 1
            b['bonne' if c.get('img') else 'molécule' if c.get('mol') else 'dessin'] += 1
    # témoins : universités et villes montrées avant à la place des savants
    tem = [(c['im2'], *portrait(vues.get(c['im2']))) for _, a, cs in ((ch, album_de(ch), cs) for ch, cs in morceaux(entree)) if a == 'savants' for c in cs if isinstance(vues.get(c.get('im2')), dict)]
    journal(f'témoins (villes, universités) : {len(tem)} regardés, pris à tort pour un portrait : {sum(ok for _, ok, _ in tem)}', [i for i, ok, _ in tem if ok][:40])
    a_voir = {'c:' + f for l in candidats.values() for f, p in l if preuve(p)}
    manque = sum(1 for u in a_voir if u not in vues)
    journal(f'images de savants à voir : {len(a_voir)}, pas encore vues : {manque}')
    index = json.load(open(f'{entree}/index.json', encoding='utf-8'))
    index['version'] = time.strftime('%Y-%m-%d-%H%M')
    if not ESSAI:                                                # 25/12/2026 : raretés relues à la main (legendaires.txt)
        tout, descendues, montees = refaire_morceaux(tout, index, MORCEAU)
        journal(f'raretés : {len(descendues)} cartes descendues :', ', '.join(map(nom, descendues)))
        journal(f'raretés : {len(montees)} cartes montées d’un cran :', ', '.join(f'{nom(c)} ({r + 1})' for c, r in montees))
    for ch, _, cs in tout:
        with gzip.open(f'{publie}/{os.path.basename(ch)}', 'wt', encoding='utf-8') as f: json.dump(cs, f, ensure_ascii=False, separators=(',', ':'))
    ecrire(f'{publie}/index.json', index)
    cols = ['cartes', 'image avant', 'image liée avant', 'retirée', 'changée', 'trouvée', 'image liée retirée', 'bonne', 'molécule', 'dessin', 'pas vue']
    lignes = [f'Cartes NovaSTEM, images vérifiées une par une le {index["version"]}.\n', '| Catégorie | ' + ' | '.join(cols) + ' |', '|---' * (len(cols) + 1) + '|']
    total = collections.Counter()
    for a, b in bilan.items(): total.update(b)
    for a, b in [*bilan.items(), ('total', total)]: lignes.append(f'| {a} | ' + ' | '.join(str(b[k]) for k in cols) + ' |')
    lignes += [''] + [f'{a} : ' + ', '.join(f'{r} {n}' for r, n in k.most_common(14)) for a, k in raisons.items()]
    open(f'{publie}/../stats.md', 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')
    journal('\n'.join(lignes))
    with open(f'{publie}/../exemples.txt', 'w', encoding='utf-8') as f:
        for k, l in exemples.items(): f.write(f'## {k} : {len(l)}\n' + '\n'.join(l) + '\n')
    import random
    for k, l in exemples.items(): journal(f'## {k} ({len(l)}) :', *random.Random(3).sample(l, min(230 if 'trouvée' in k or 'changée' in k else 120 if 'sans fiche' in k else 25, len(l))), sep='\n   ')
    if not ESSAI and (total['cartes'] < 1_000_000 or bilan['savants']['bonne'] < 25_000 or total['bonne'] < 400_000):
        raise SystemExit('bilan anormal : rien n’est publié')


def etape_restaurer(entree, avant):
    """Remet les images d'avant le robot sur les cartes publiées : une image retirée en attendant d'être regardée doit pouvoir revenir."""
    cles_image = ('img', 'cr', 'im2', 'cr2', 'li')
    vieilles = {(album_de(ch), c['q']): {k: c[k] for k in cles_image if c.get(k)} for ch, cs in morceaux(avant) for c in cs}
    n = 0
    for ch, cs in list(morceaux(entree)):
        if album_de(ch) == 'elements': continue
        for c in cs:
            v = vieilles.get((album_de(ch), c['q']))
            if v is None: continue
            n += v.get('img') != c.get('img')
            for k in cles_image: c.pop(k, None)
            c.update(v)
        with gzip.open(ch, 'wt', encoding='utf-8') as f: json.dump(cs, f, ensure_ascii=False, separators=(',', ':'))
    journal(f'images d’avant le robot remises pour être jugées à nouveau : {n}')


def etape_mesurer(entree):
    """À quelle vitesse Wikimedia donne-t-il ses images ? (quelques centaines d'images, pour régler le robot)"""
    global LARGEUR
    l = [c['img'] for _, c in cartes_de(entree, {'savants', 'vivant'}) if (c.get('img') or '').startswith('c:')][::23]
    for n, (LARGEUR, fils) in enumerate([('250', 2), ('330', 2), ('500', 2), ('250', 1), ('250', 6)]):
        freins.clear(); _attendre[0] = 0; t = time.time()
        with ThreadPoolExecutor(fils) as p: r = list(p.map(telecharger, l[n * 60:n * 60 + 60]))
        journal(f'largeur {LARGEUR}, {fils} à la fois : {60 / (time.time() - t):.1f} par seconde, manquées {sum(not isinstance(x, bytes) for x in r)}, freins {dict(freins)}')


if __name__ == '__main__':
    if sys.argv[1] == 'mesurer': etape_mesurer(sys.argv[2])
    if sys.argv[1] == 'restaurer': etape_restaurer(sys.argv[2], sys.argv[3])
    if sys.argv[1] == 'chercher': etape_chercher(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'voir': etape_voir(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == 'publier': etape_publier(sys.argv[2], sys.argv[3], sys.argv[4])
