# Robot « images des cartes » (21/12/2026, demande de Maxime : « le plus d'images possible dans les cartes »).
#
# Gratuit, sans IA, sans compte. Part des cartes publiées (Release « cartes ») et cherche une image pour toutes celles
# qui n'en ont pas, dans cet ordre :
#   inat      → photos libres (CC0, CC BY, CC BY-SA) de TOUTES les observations iNaturalist : fichiers ouverts du
#               programme « iNaturalist Open Data » (1 copie par mois), et non plus seulement les 12 photos de l'espèce.
#   wikimedia → Wikidata et Commons : fichiers dont la fiche dit qu'ils montrent la carte, photo en tête des articles
#               des autres langues, logos et schémas ; plan des molécules (dessinées par l'appli) ; position dans le
#               ciel (vraie photo du ciel à cet endroit) ; à défaut une image LIÉE (la personne qui a donné son nom à
#               l'astéroïde, l'auteur de la découverte, l'université du savant…), toujours annoncée comme telle.
#   gbif      → photos de musées et d'herbiers (GBIF), pour les espèces encore sans photo.
#   publier   → réunit tout ; à défaut, photo d'une espèce proche (même genre, sinon même famille), annoncée comme telle.
# Champs ajoutés aux cartes :
#   img, cr → vraie image et crédit (comme avant)
#   mol     → molécule à dessiner : "C,12,50;O,80,20|0-1;1=2" (atomes et positions 0-1000, liaisons - = #)
#   im2, cr2, li → image liée, son crédit, et le lien : [sorte, identifiant ou null, nom français, nom anglais]
import collections, glob, gzip, hashlib, json, os, re, subprocess, sys, time, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartes_enrichir import LABEL, get, images_wikipedia, journal, lire_qids, morceaux, nombre, q_de, qlever
import cartes_enrichir as ce

ESSAI = os.environ.get('ESSAI') == '1'
S3 = 'https://inaturalist-open-data.s3.amazonaws.com'
COMMONS = 'https://qlever.dev/api/wikimedia-commons'
LANGUES = ['de', 'es', 'it', 'ru', 'pl', 'pt', 'nl', 'sv', 'uk', 'cs', 'ja', 'zh', 'ar', 'fa', 'ca', 'fi', 'hu', 'no', 'tr', 'ko', 'he', 'fr']


def sans_image(entree, albums=None):
    """(album, carte) des cartes sans image ; en essai, seulement un morceau par rareté."""
    for chemin, cartes in morceaux(entree):
        album, _, k = os.path.basename(chemin).split('.')[0].split('-')
        if albums and album not in albums or album == 'elements': continue
        if ESSAI and k != '0': continue
        for c in cartes:
            if not c.get('img'): yield album, c


def ecrire(chemin, d):
    with open(chemin, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))


def verifier(adresses, n=40):
    """Ouvre quelques images au hasard : combien s'affichent vraiment ?"""
    import random, urllib.request
    ok, rates = 0, []
    choix = random.sample(adresses, min(n, len(adresses)))
    for u in choix:
        u = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(u[2:]) + '?width=640' if u.startswith('c:') else u
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': ce.UA}), timeout=60)
            corps = r.read()
            if r.headers.get('Content-Type', '').startswith('image/') and len(corps) > 1500: ok += 1
            else: rates.append(f'{r.headers.get("Content-Type")} {len(corps)} {u}')
        except Exception as x:
            rates.append(f'{x} {u}')
        time.sleep(.5)
    journal(f'images ouvertes pour vérifier : {ok} sur {len(choix)}')
    for r in rates[:6]: journal('   ratée', r[:260])


# ------------------------------------------------------------------ iNaturalist Open Data

def flux(nom, awk):
    """Lit un gros fichier ouvert d'iNaturalist au fil de l'eau (rien sur le disque), filtré par awk."""
    lim = ' | head -c 3000000000' if ESSAI else ''
    cmd = f"curl -sSf --retry 5 {S3}/{nom}.csv.gz | gzip -dc 2>/dev/null{lim} | mawk -F'\\t' -v OFS='\\t' {awk}"
    p = subprocess.Popen(['bash', '-c', cmd], stdout=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', bufsize=1 << 20)
    yield from p.stdout
    p.wait()


def etape_inat(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    voulues = {int(c['q'][5:]) for _, c in sans_image(entree, {'vivant'}) if c['q'].startswith('inat:')}
    toutes = {int(c['q'][5:]) for ch, cs in morceaux(entree) if os.path.basename(ch).startswith('vivant') for c in cs if c['q'].startswith('inat:')}
    # taxons : une sous-espèce ou une variété compte pour son espèce ; genre et famille de chaque carte
    vers, familles, genres, noms = {}, {}, {}, {}
    for l in flux('taxa', "'NR>1'"):
        t, asc, _, rang, nom = l.rstrip('\n').split('\t')[:5]
        t = int(t)
        if rang in ('family', 'genus'): noms[t] = (rang, nom)
        chaine = [int(x) for x in asc.split('/') if x]
        for x in [t] + chaine[::-1]:
            if x in voulues: vers[t] = x; break
        if t in toutes: familles[t] = chaine
    parente = {}
    for t, chaine in familles.items():
        f = g = None
        for x in chaine:
            if x in noms:
                if noms[x][0] == 'family': f = noms[x][1]
                else: g = noms[x][1]
        parente['inat:%d' % t] = [g, f]
    ecrire(f'{sortie}/parente.json', parente)
    journal(f'espèces sans photo : {len(voulues)}, taxons à suivre : {len(vers)}, espèces situées : {len(parente)}')
    with open('taxons.txt', 'w') as f: f.write('\n'.join(map(str, vers)) + '\n')
    # observations de ces taxons : identifiant (64 bits suffisent) → espèce, qualité (0 = confirmée)
    obs = {}
    for l in flux('observations', """'BEGIN{while((getline x < "taxons.txt")>0) v[x]=1} ($6 in v){print substr($1,1,18),$6,$7}'"""):
        u, t, q = l.rstrip('\n').split('\t')
        obs[int(u.replace('-', ''), 16)] = vers[int(t)] * 4 + (0 if q == 'research' else 1 if q == 'needs_id' else 2)
        if len(obs) % 5_000_000 == 0: journal(f'  {len(obs)} observations gardées')
    journal(f'observations de ces espèces : {len(obs)}')
    # meilleure photo libre de chaque espèce : observation confirmée, première photo, format proche d'une carte
    meilleure = {}
    n = 0
    for l in flux('photos', """'$6=="CC0"||$6=="CC-BY"||$6=="CC-BY-SA"{print substr($3,1,18),$2,$4,$5,$6,$7,$8,$9}'"""):
        n += 1
        if n % 20_000_000 == 0: journal(f'  {n} photos libres lues, {len(meilleure)} espèces trouvées')
        u, ph, auteur, ext, lic, w, h, pos = l.rstrip('\n').split('\t')
        o = obs.get(int(u.replace('-', ''), 16))
        if o is None: continue
        try:
            w, h, pos = int(w or 0), int(h or 0), int(pos or 0)
        except ValueError:
            continue
        if min(w, h) < 200: continue
        note = ((o & 3) * 10 + min(pos, 5) * 2 + (0 if w / h < 1.6 else 1), -min(w * h, 4_000_000))
        t = o >> 2
        if t not in meilleure or note < meilleure[t][0]: meilleure[t] = (note, ph, auteur, ext, lic)
    del obs
    auteurs = {m[2] for m in meilleure.values()}
    qui = {}
    for l in flux('observers', "'NR>1'"):
        x = l.rstrip('\n').split('\t')
        if x[0] in auteurs: qui[x[0]] = (x[2] if len(x) > 2 and x[2] else x[1])[:80]
    res = {}
    for t, (_, ph, a, ext, lic) in meilleure.items():
        nom, l2 = qui.get(a, 'iNaturalist'), lic.replace('CC-BY', 'CC BY')
        res['inat:%d' % t] = [f'{S3}/photos/{ph}/large.{ext}', f'{nom}, no rights reserved (CC0)' if lic == 'CC0' else f'© {nom}, some rights reserved ({l2})']
    ecrire(f'{sortie}/im_inat.json', res)
    journal(f'iNaturalist Open Data : {n} photos libres lues, une photo pour {len(res)} espèces sur {len(voulues)}')


# ------------------------------------------------------------------ Wikidata et Commons

# images directes de la carte autres que P18 : objet, variante, logo, schéma, vue aérienne, collage
AUTRES = 'SELECT ?i ?img WHERE {{ VALUES ?i {{ {ids} }} ?i wdt:P2716|wdt:P5555|wdt:P8592|wdt:P154|wdt:P6655|wdt:P3451 ?img }}'
# images liées : sorte → (albums, chemin)
# 23/12/2026, règle absolue de Maxime : l'image est le SUJET de la carte, jamais une image liée → liste vidée ('LIEES = LIEES_AVANT' pour revenir)
LIEES = []
LIEES_AVANT = [('nom', ('ciel', 'decouvertes', 'matiere'), 'wdt:P138'), ('auteur', ('decouvertes', 'matiere'), 'wdt:P61|wdt:P50|wdt:P170|wdt:P178'),
         ('travail', ('savants',), 'wdt:P108'), ('etudes', ('savants',), 'wdt:P69'), ('naissance', ('savants',), 'wdt:P19'),
         ('partie', ('ciel', 'decouvertes', 'matiere'), 'wdt:P361|wdt:P1269|wdt:P179'), ('sorte', ('decouvertes', 'matiere'), 'wdt:P279'),
         ('trouve', ('ciel', 'matiere'), 'wdt:P189|wdt:P65')]
LIEE = 'SELECT ?i ?x ?img ?xf ?xe WHERE {{ VALUES ?i {{ {ids} }} ?i {chemin} ?x . ?x wdt:P18 ?img . ' + LABEL.replace('§', '?x') + ' }}'
SMILES = 'SELECT ?i ?sm ?iso WHERE {{ VALUES ?i {{ {ids} }} OPTIONAL {{ ?i wdt:P233 ?sm }} OPTIONAL {{ ?i wdt:P2017 ?iso }} }}'
POSITION = ('SELECT ?i ?ra ?u ?de WHERE {{ VALUES ?i {{ {ids} }} ?i p:P6257/psv:P6257 ?a . ?a wikibase:quantityAmount ?ra ; wikibase:quantityUnit ?u . '
            '?i wdt:P6258 ?de }}')
TITRES = ('PREFIX schema: <http://schema.org/> SELECT ?i ?l ?t WHERE {{ VALUES ?i {{ {ids} }} ?w schema:about ?i ; schema:isPartOf ?l ; schema:name ?t . '
          'VALUES ?l {{ ' + ' '.join(f'<https://{l}.wikipedia.org/>' for l in LANGUES) + ' }} }}')
MONTRE = ('PREFIX schema: <http://schema.org/> SELECT ?i ?m ?u WHERE {{ VALUES ?i {{ {ids} }} ?m wdt:P180 ?i ; schema:contentUrl ?u . }}')
COMBIEN = 'SELECT ?m (COUNT(?d) AS ?n) WHERE {{ VALUES ?m {{ {ids} }} ?m wdt:P180 ?d }} GROUP BY ?m'


def par_lots(requete, ids, taille=15000, prefixe='wd:', **plus):
    ids = list(ids)
    for i in range(0, len(ids), taille):
        yield from qlever(requete.format(ids=' '.join(prefixe + x for x in ids[i:i + taille]), **plus)) or []
        time.sleep(1.5)


# courbes et schémas d'orbite (surtout pour les astéroïdes) : illisibles sur une carte, le dessin de l'appli est plus beau
GRAPHIQUE = re.compile(r'\borbit\b.*\.(png|gif|svg)$|light ?curve|general view\.png|орбит.*\.(png|gif|svg)$|find orb|cygni profile', re.I)


def fichier(u):
    """Adresse d'un fichier Commons (Special:FilePath ou upload.wikimedia.org) → nom du fichier."""
    u = u.split('?')[0]
    if 'Special:FilePath/' in u: n = u.split('Special:FilePath/')[1]
    elif '/wikipedia/commons/' in u: n = u.rsplit('/', 1)[-1]
    else: return None
    n = urllib.parse.unquote(n).replace('_', ' ')
    if GRAPHIQUE.search(n): return None
    return n if n.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'svg', 'gif', 'webp', 'tif', 'tiff') else None


def molecule(sm):
    """SMILES → dessin compact « C,12,50;O,80,20|0-1;1=2 » (positions 0-1000, axe vertical vers le bas), ou None."""
    from rdkit import Chem
    from rdkit.Chem import rdDepictor
    m = Chem.MolFromSmiles(sm)
    if m is None or not 1 <= m.GetNumAtoms() <= 110: return None
    if m.GetNumAtoms() <= 7: m = Chem.AddHs(m)            # petites molécules : on montre aussi les hydrogènes
    Chem.Kekulize(m, clearAromaticFlags=True)
    rdDepictor.SetPreferCoordGen(True)
    rdDepictor.Compute2DCoords(m)
    pts = [m.GetConformer().GetAtomPosition(i) for i in range(m.GetNumAtoms())]
    xs, ys = [p.x for p in pts], [-p.y for p in pts]
    if max(xs) - min(xs) > max(ys) - min(ys):             # la carte est plus haute que large
        xs, ys = ys, [-x for x in xs]
    # même échelle des deux côtés ; la vraie longueur d'une liaison se retrouve dans l'appli
    e = max(max(xs) - min(xs), max(ys) - min(ys)) or 1
    k = 1000 / e
    ox, oy = (1000 - (max(xs) - min(xs)) * k) / 2, (1000 - (max(ys) - min(ys)) * k) / 2
    atomes = ';'.join(f'{a.GetSymbol()},{round((x - min(xs)) * k + ox)},{round((y - min(ys)) * k + oy)}' for a, x, y in zip(m.GetAtoms(), xs, ys))
    signe = {1: '-', 2: '=', 3: '#'}
    liaisons = ';'.join(f'{b.GetBeginAtomIdx()}{signe.get(int(b.GetBondTypeAsDouble()), "-")}{b.GetEndAtomIdx()}' for b in m.GetBonds())
    return atomes + '|' + liaisons


def etape_wikimedia(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    qids = lire_qids()
    ids, genre, deja = collections.defaultdict(set), {}, set()
    faits = lire(f'{sortie}/images_wikipedia.json', {'en': {}, 'fr': {}})      # photos déjà trouvées par « enrichir »
    faits = {l: ce.sans_images_passe_partout(d) for l, d in faits.items()}
    for album, c in sans_image(entree):
        q = qids.get(c['q']) if album == 'vivant' else c['q']
        if q and re.fullmatch(r'Q\d+', q):
            if c.get('we') in faits['en'] or c.get('wf') in faits['fr']: deja.add(q)
            ids[album].add(q)
            if album == 'ciel': genre[q] = (c.get('t') or '').lower()
    journal('cartes sans image, avec identifiant Wikidata : ' + ', '.join(f'{a} {len(v)}' for a, v in ids.items()))
    if not qids: raise SystemExit('Wikidata ne répond pas : on arrête.')
    matiere = {c['q'] for ch, cs in morceaux(entree) if os.path.basename(ch).startswith('matiere') for c in cs}      # molécules : toutes
    for a in ids: ids[a] -= deja
    journal(f'déjà trouvées par le robot « enrichir » : {len(deja)}')
    images = {}
    # 1. autres images de la fiche Wikidata
    for a in ids:
        for l in par_lots(AUTRES, sorted(ids[a])):
            f = fichier(l.get('img') or '')
            if f: images.setdefault(q_de(l['i']), 'c:' + f)
    journal(f'autres images Wikidata : {len(images)}')
    # 2. fichiers Commons dont la fiche dit « montre : … »
    try:
        wikidata, ce.QLEVER = ce.QLEVER, COMMONS
        cand = collections.defaultdict(list)
        for a in ids:
            for l in par_lots(MONTRE, sorted(ids[a] - images.keys())):
                f = fichier(l.get('u') or '')
                if f and len(cand[q_de(l['i'])]) < 8: cand[q_de(l['i'])].append((l['m'], f))
            journal(f'  Commons « montre » {a} : {len(cand)} cartes en tout')
        fichiers = sorted({m for v in cand.values() for m, _ in v})
        nb = {}
        for i in range(0, len(fichiers), 15000):
            for l in qlever(COMBIEN.format(ids=' '.join(f'<{m}>' for m in fichiers[i:i + 15000]))) or []:
                nb[l['m']] = int(nombre(l['n']) or 1)
        for q, v in cand.items():
            v = [(nb.get(m, 1), not f.lower().endswith(('jpg', 'jpeg')), k, f) for k, (m, f) in enumerate(v)]
            if min(v)[0] <= (1 if q in ids['savants'] else 3): images[q] = 'c:' + min(v)[3]
    finally:
        ce.QLEVER = wikidata
    journal(f'+ fichiers Commons qui montrent la carte : {len(images)}')
    # 3. photo en tête des articles des autres langues
    titres = collections.defaultdict(dict)
    bouge = ('astéro', 'géocroiseur', 'cubewano', 'transnept', 'planète mineure')      # leurs articles n'ont pas de photo
    for a in ids:
        cherche = {q for q in ids[a] - images.keys() if not any(m in genre.get(q, '') for m in bouge)}
        for l in par_lots(TITRES, sorted(cherche), taille=8000):
            titres[l['l'].split('//')[1].split('.')[0]][l['t']] = q_de(l['i'])
    journal('articles à regarder : ' + ', '.join(f'{k} {len(v)}' for k, v in titres.items()))
    wiki = {}
    fin = time.time() + 210 * 60
    for lang in LANGUES:                                 # une langue après l'autre, une demande par seconde
        reste = [t for t, q in titres.get(lang, {}).items() if q not in wiki]
        if ESSAI: reste = reste[:500]
        if not reste or time.time() > fin: continue
        r = images_wikipedia(lang, reste)
        for t, f in r.items(): wiki[titres[lang][t]] = 'c:' + f
        journal(f'  articles {lang} : {len(reste)} regardés, {len(r)} photos')
    for q, f in ce.sans_images_passe_partout(wiki).items(): images.setdefault(q, f)
    journal(f'+ articles des autres langues : {len(images)}')
    # 4. molécules à dessiner
    mol, sm = {}, {}
    for l in par_lots(SMILES, sorted(q for q in matiere | ids['decouvertes'] if re.fullmatch(r'Q\d+', q))):
        s = l.get('iso') or l.get('sm')
        if s: sm.setdefault(q_de(l['i']), s)
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    for q, s in sm.items():
        try:
            d = molecule(s.replace('\\\\', '\\'))
        except Exception:
            d = None
        if d: mol[q] = d
    journal(f'molécules : {len(sm)} formules développées, {len(mol)} dessins')
    # 5. vraie photo du ciel à l'endroit de l'objet (relevés libres : Legacy Surveys et SDSS en CC BY, 2MASS domaine public)
    ciel = {}
    try:
        ciel = photos_du_ciel(ids['ciel'] - images.keys(), genre)
    except Exception as x:
        journal('photos du ciel : échec', type(x).__name__, str(x)[:200])
    # 6. images liées
    liees = {}
    for sorte, albums, chemin in LIEES:
        n = 0
        for a in albums:
            reste = [q for q in sorted(ids[a]) if q not in images and q not in mol and q not in ciel and q not in liees]
            for l in par_lots(LIEE, reste, chemin=chemin):
                q, f = q_de(l['i']), fichier(l.get('img') or '')
                if f and q not in liees and (l.get('xf') or l.get('xe')):
                    liees[q] = ['c:' + f, [sorte, q_de(l['x']), l.get('xf') or None, l.get('xe') or None]]
                    n += 1
        journal(f'  images liées « {sorte} » : {n}')
    if ESSAI: ecrire(f'{sortie}/im_wiki.json', {'images': images, 'mol': mol, 'ciel': ciel, 'liees': liees, 'qids': {}})
    for d in (list(images.values()), [v[0] for v in ciel.values()], [v[0] for v in liees.values()]): verifier(d, 15)
    ecrire(f'{sortie}/im_wiki.json', {'images': images, 'mol': mol, 'ciel': ciel, 'liees': liees, 'qids': {k: v for k, v in qids.items() if v in ids['vivant']}})
    journal(f'Wikimedia : {len(images)} images, {len(mol)} molécules, {len(ciel)} photos du ciel, {len(liees)} images liées')
    if ESSAI:
        for nom, d in (('images', images), ('mol', mol), ('ciel', ciel), ('liees', liees)):
            for k in list(d)[:12]: journal('   ', nom, k, str(d[k])[:200])


RELEVES = [('CDS/P/DESI-Legacy-Surveys/DR10/color', 'Legacy Surveys / D. Lang (Perimeter Institute), CC BY 4.0'),
           ('CDS/P/SDSS9/color', 'Sloan Digital Sky Survey, CC BY 4.0'),
           ('CDS/P/2MASS/color', '2MASS / UMass / IPAC-Caltech / NASA / NSF')]


def photos_du_ciel(ids, genre):
    from astropy import units as u
    from astropy.coordinates import Latitude, Longitude
    from mocpy import MOC
    pos = {}
    unites = collections.Counter()
    for l in par_lots(POSITION, sorted(ids)):
        q, ra, de, un = q_de(l['i']), nombre(l.get('ra')), nombre(l.get('de')), q_de(l.get('u'))
        unites[un] += 1
        # on exclut ce qui bouge dans le ciel (astéroïdes, comètes, satellites) : leur position change
        if ra is None or de is None or q in pos or any(m in genre.get(q, '') for m in ('astéro', 'comèt', 'satellite', 'cubewano', 'géocroiseur', 'transnept', 'planète mineure')): continue
        if un == 'Q28390' and 0 <= ra <= 360 and -90 <= de <= 90: pos[q] = (ra, de)
    journal(f'positions dans le ciel : {len(pos)} ; unités {dict(unites)}')
    if not pos: return {}
    qs = list(pos)
    lon, lat = Longitude([pos[q][0] for q in qs] * u.deg), Latitude([pos[q][1] for q in qs] * u.deg)
    couvre = {}
    for hips, _ in RELEVES[:2]:
        for essai in ('https://alasky.cds.unistra.fr/MocServer/query?' + urllib.parse.urlencode({'ID': hips, 'get': 'moc', 'order': 9, 'fmt': 'json'}),
                      'https://alasky.cds.unistra.fr/MocServer/query?' + urllib.parse.urlencode({'ID': hips, 'get': 'moc', 'fmt': 'fits'}),
                      f'https://alasky.cds.unistra.fr/{hips.replace("CDS/P/", "")}/Moc.fits'):
            brut = get(essai, '*/*', essais=1)
            if not brut or brut[:1] != b'{' and brut[:6] != b'SIMPLE': continue
            try:
                if brut[:1] == b'{':                              # 23/12/2026 : les cartes de couverture ont changé de format
                    j = json.loads(brut)
                    carte = MOC.from_json({k: v for k, v in (j.get('s') or j).items() if k.isdigit()})
                else:
                    open('moc.fits', 'wb').write(brut)
                    carte = MOC.from_fits('moc.fits')
                couvre[hips] = carte.contains_lonlat(lon, lat)
            except Exception as x:
                journal(f'  carte de couverture illisible ({essai[:70]}) :', str(x)[:120])
                continue
            journal(f'  {hips} couvre {int(couvre[hips].sum())} objets')
            break
    res = {}
    for k, q in enumerate(qs):
        g = genre.get(q, '')
        etoile = any(m in g for m in ('étoile', 'naine', 'binaire', 'exoplan', 'source', 'supergéante', 'pulsar'))
        champ = .06 if 'galaxie' in g and 'groupe' not in g and 'amas' not in g else .35 if any(m in g for m in ('amas', 'groupe', 'région', 'nébul', 'association')) else .12
        # étoiles brillantes : le relevé Legacy les sature, on prend SDSS puis 2MASS
        ordre = [RELEVES[1], RELEVES[2]] if etoile else RELEVES
        for hips, cr in ordre:
            if hips == RELEVES[2][0] or (hips in couvre and couvre[hips][k]):
                res[q] = ['https://alasky.cds.unistra.fr/hips-image-services/hips2fits?' + urllib.parse.urlencode({
                    'hips': hips, 'ra': round(pos[q][0], 5), 'dec': round(pos[q][1], 5), 'fov': champ, 'width': 480, 'height': 640,
                    'projection': 'TAN', 'format': 'jpg'}), cr + ' (via CDS hips2fits)']
                break
    return res


# ------------------------------------------------------------------ GBIF (musées, herbiers)

REGNES = {'Plantae': '6', 'Fungi': '5', 'Chromista': '4', 'Protozoa': '7'}
LIBRE = re.compile(r'(creativecommons\.org/(licenses/by(-sa)?/|publicdomain/)|^cc[ _-]?(0|by|by[ _-]sa)([ _-]\d.*)?$|^public domain)', re.I)


def etape_gbif(entree, sortie):
    os.makedirs(sortie, exist_ok=True)
    deja = set(json.load(open(f'{sortie}/im_inat.json', encoding='utf-8')))
    voulues = {}
    for _, c in sans_image(entree, {'vivant'}):
        if c['q'] not in deja and c.get('sc'): voulues[(REGNES.get(c.get('g'), '1'), c['sc'])] = c['q']
    journal(f'espèces encore sans photo : {len(voulues)}')
    # noms → numéros GBIF (liste de référence complète, lue au fil de l'eau)
    cles, etat = {}, {}
    cmd = 'curl -sSfL --retry 5 https://hosted-datasets.gbif.org/datasets/backbone/current/simple.txt.gz | gzip -dc'
    p = subprocess.Popen(['bash', '-c', cmd], stdout=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', bufsize=1 << 20)
    for i, l in enumerate(p.stdout):
        x = l.rstrip('\n').split('\t')
        if i == 0: journal('  exemple GBIF', x[:20])
        if len(x) < 20 or x[5] != 'SPECIES': continue
        k = (x[10], x[19])
        if k in voulues and (k not in cles or (etat[k] != 'ACCEPTED' and x[4] == 'ACCEPTED')):
            cles[k], etat[k] = x[0], x[4]
    journal(f'espèces retrouvées dans GBIF : {len(cles)}')
    par_cle = {v: voulues[k] for k, v in cles.items()}
    res, fin, nreq = {}, time.time() + (3 * 60 if ESSAI else 320 * 60), 0

    def chercher(lot):
        """Photos libres des espèces du lot (300 réponses par page) ; coupe le lot en deux si des espèces ont été noyées."""
        nonlocal nreq
        if not lot or time.time() > fin: return
        nreq += 1
        brut = get('https://api.gbif.org/v1/occurrence/search?' + urllib.parse.urlencode(
            [('mediaType', 'StillImage'), ('limit', 300)] + [('license', x) for x in ('CC0_1_0', 'CC_BY_4_0')] + [('taxonKey', k) for k in lot]), essais=4)
        time.sleep(.25)
        if not brut: return
        r = json.loads(brut)
        if nreq == 1: journal('  exemple', brut[:1500].decode('utf-8', 'replace'))
        dedans = set(lot)
        vus = {}
        for o in r.get('results', []):
            k = next((str(o.get(c)) for c in ('taxonKey', 'acceptedTaxonKey', 'speciesKey') if str(o.get(c)) in dedans), None)
            if not k: continue
            for m in o.get('media') or []:
                u = m.get('identifier') or ''
                if m.get('type') != 'StillImage' or not u.startswith('http') or not LIBRE.search((m.get('license') or '').strip()): continue
                vivant = o.get('basisOfRecord') in ('HUMAN_OBSERVATION', 'LIVING_SPECIMEN', 'MACHINE_OBSERVATION')
                if k in vus and (vus[k][0] or not vivant): continue
                adresse = u if 'inaturalist' in u else 'https://api.gbif.org/v1/image/cache/600x/occurrence/%s/media/%s' % (o['key'], hashlib.md5(u.encode()).hexdigest())
                qui = m.get('rightsHolder') or m.get('creator') or o.get('rightsHolder') or o.get('institutionCode') or 'GBIF'
                lic = 'CC0' if 'publicdomain' in m['license'] or 'cc0' in m['license'].lower() else 'CC BY-SA' if 'sa' in m['license'].lower().split('org/')[-1] else 'CC BY'
                vus[k] = (vivant, [adresse.replace('/original.', '/large.'), f'{str(qui)[:90]} ({lic}), GBIF', 0 if vivant else 1])
        for k, (_, v) in vus.items(): res[par_cle[k]] = v
        reste = [k for k in lot if k not in vus]
        if reste and r.get('count', 0) > 300 and len(lot) > 1:
            chercher(reste[:len(reste) // 2]); chercher(reste[len(reste) // 2:])

    part, parts = int(os.environ.get('PART', 0)), int(os.environ.get('PARTS', 1))      # plusieurs machines : une part chacune
    lots = sorted(par_cle, key=int)[part::parts]
    for i in range(0, len(lots), 60):
        chercher(lots[i:i + 60])
        if (i // 60) % 100 == 0: journal(f'  {i + 60} / {len(lots)} espèces, {nreq} requêtes, {len(res)} photos')
        if time.time() > fin:
            journal('arrêt à l’heure limite')
            break
    ecrire(f'{sortie}/im_gbif_{part}.json', res)
    verifier([v[0] for v in res.values()])
    journal(f'GBIF : {len(res)} photos ({sum(v[2] for v in res.values())} spécimens de musée ou d’herbier), {nreq} requêtes')


# ------------------------------------------------------------------ publier

def lire(chemin, defaut):
    return json.load(open(chemin, encoding='utf-8')) if os.path.exists(chemin) else defaut


def etape_publier(entree, sortie, publie):
    os.makedirs(publie, exist_ok=True)
    inat, parente = lire(f'{sortie}/im_inat.json', {}), lire(f'{sortie}/parente.json', {})
    gbif = {k: v for f in glob.glob(f'{sortie}/im_gbif_*.json') for k, v in lire(f, {}).items()}
    wiki = lire(f'{sortie}/im_wiki.json', {})
    images, mol, ciel, liees, qids = (wiki.get(k, {}) for k in ('images', 'mol', 'ciel', 'liees', 'qids'))
    index = json.load(open(f'{entree}/index.json', encoding='utf-8'))
    compte = collections.defaultdict(collections.Counter)
    tout = []
    for chemin, cartes in morceaux(entree):
        album = os.path.basename(chemin).split('-')[0]
        for c in cartes:
            compte[album]['cartes'] += 1
            if parente and (c.get('li') or [''])[0] in ('genre', 'famille'):      # espèces proches : recalculées plus bas
                for k in ('im2', 'cr2', 'li'): c.pop(k, None)
            if album == 'matiere' and mol.get(c['q']) and (c.get('img') or '').lower().endswith(('.svg', '.png', '.gif')):
                c.pop('img')                    # schéma en noir et blanc : la molécule dessinée par l'appli est bien plus belle
                c.pop('cr', None)
            if album == 'ciel' and GRAPHIQUE.search(c.get('img') or ''): c.pop('img')
            if c.get('img'):
                compte[album]['avant'] += 1
                for k in ('mol', 'im2', 'cr2', 'li'): c.pop(k, None)
                continue
            q = c.get('qid') or qids.get(c['q']) if album == 'vivant' else c['q']
            if c['q'] in inat: c['img'], c['cr'] = inat[c['q']]
            elif q in images: c['img'] = images[q]
            elif c['q'] in gbif: c['img'], c['cr'] = gbif[c['q']][:2]
            elif q in mol: c['mol'] = mol[q]
            elif q in ciel: c['img'], c['cr'] = ciel[q]
            if c.get('img'):
                for k in ('mol', 'im2', 'cr2', 'li'): c.pop(k, None)
        tout.append((chemin, album, cartes))
    # espèces proches : la plus lue du même genre qui a une vraie photo, sinon de la même famille
    vedette = {}
    for _, album, cartes in tout:
        if album != 'vivant': continue
        for c in cartes:
            if not c.get('img'): continue
            g, f = parente.get(c['q'], [None, None])
            for cle in ((c.get('g'), 'genre', g or (c.get('sc') or '').split(' ')[0]), (c.get('g'), 'famille', f)):
                if cle[2] and (cle not in vedette or (c.get('lu') or 0) > (vedette[cle].get('lu') or 0)): vedette[cle] = c
    for chemin, album, cartes in tout:
        for c in cartes:
            if False and parente and album == 'vivant' and not c.get('img'):      # espèce voisine : plus jamais (23/12/2026)
                g, f = parente.get(c['q'], [None, None])
                for sorte, nom in (('genre', g or (c.get('sc') or '').split(' ')[0]), ('famille', f)):
                    v = vedette.get((c.get('g'), sorte, nom)) if nom else None
                    if v:
                        c['im2'], c['li'] = v['img'], [sorte, None, v.get('fr') or v.get('sc'), v.get('en') or v.get('sc')]
                        if v.get('cr'): c['cr2'] = v['cr']
                        break
            compte[album]['image' if c.get('img') else 'molecule' if c.get('mol') else 'liee' if c.get('im2') else 'rien'] += 1
        with gzip.open(f'{publie}/{os.path.basename(chemin)}', 'wt', encoding='utf-8') as f:
            json.dump(cartes, f, ensure_ascii=False, separators=(',', ':'))
    index['version'] = time.strftime('%Y-%m-%d-%H%M')
    ecrire(f'{publie}/index.json', index)
    lignes = [f'Cartes NovaSTEM, images complétées le {index["version"]}.\n',
              '| Album | Cartes | Vraie image avant | Vraie image | Molécule dessinée | Image liée | Sans image (dessin de l’appli) |', '|---|---|---|---|---|---|---|']
    total = collections.Counter()
    for a, k in compte.items(): total.update(k)
    for a, k in [*compte.items(), ('**tout**', total)]:
        n = k['cartes']
        lignes.append(f'| {a} | {n} | ' + ' | '.join(f'{k[x]} ({k[x] / n:.1%})' for x in ('avant', 'image', 'molecule', 'liee', 'rien')) + ' |')
        print(f'::notice title=Images {a}::avant {k["avant"]}, vraie image {k["image"]}, molécule {k["molecule"]}, liée {k["liee"]}, rien {k["rien"]}, sur {n}', flush=True)
    with open(f'{publie}/../stats.md', 'w', encoding='utf-8') as f: f.write('\n'.join(lignes) + '\n')
    journal('\n'.join(lignes))


if __name__ == '__main__':
    e = sys.argv[1]
    if e == 'inat': etape_inat(sys.argv[2], sys.argv[3])
    elif e == 'wikimedia': etape_wikimedia(sys.argv[2], sys.argv[3])
    elif e == 'gbif': etape_gbif(sys.argv[2], sys.argv[3])
    elif e == 'publier': etape_publier(sys.argv[2], sys.argv[3], sys.argv[4])
