# Robot « vérifier les cartes » (22/12/2026, demande de Maxime : « vérifier tous les jeux et cartes, pas de mauvaise image,
# pas de mauvais texte, le maître mot est la cohérence »).
#
# Gratuit, sans IA, sans compte. Part des cartes publiées (Release « cartes ») et :
#   1. retire les intrus (règles de cartes_regles.py + listes relues à la main dans .github/cartes/) ;
#   2. donne à chaque carte un type ou un métier d'une liste FERMÉE, toujours écrite pareil (l'appli la traduit) ;
#   3. corrige les noms (majuscules, noms coupés, noms français des espèces) et complète les descriptions en français ;
#   4. retire les mauvaises images (signatures, tombes, logos, PDF, photo d'une autre espèce présentée comme la bonne) ;
#   5. remplace les cartes retirées par des fossiles et des espèces avec photo, pour rester à exactement 1 000 000 ;
#   6. refait les raretés avec la même règle (lectures Wikipédia) et les mêmes quantités, et réécrit les morceaux.
#   remplacants <cartes> <sortie>          → cherche les remplaçantes (Wikidata)
#   publier <cartes> <sortie> <publie>     → fait tout le reste ; écrit publie/../stats.md
import collections, glob, gzip, json, math, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartes_robot import MORCEAU, RARETES, celebrite, commons, journal, lire_qrank, nettoyer
from cartes_chimie import nom_chimie, nom_mineral
from cartes_regles import *
from cartes_traduire import description_francaise, nom_francais

ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cartes')


def lire_cartes(dossier):
    """{album: [cartes]} ; les 118 éléments sont laissés de côté (recopiés tels quels à la fin)."""
    albums = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{dossier}/*.json.gz')):
        album = os.path.basename(f).split('-')[0]
        if album != 'elements': albums[album] += json.load(gzip.open(f, 'rt', encoding='utf-8'))
    return albums


# ------------------------------------------------------------------ corrections écrites à la main

NOMBRES = {'y', 'y2'}


def lire_corrections(fichier, section=None):
    """→ (noms retirés, {nom: {champ: valeur ou None}})."""
    retires, champs, ici = set(), {}, section is None
    for l in open(f'{ICI}/{fichier}', encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        if l[0] == '[': ici = l == f'[{section}]'; continue
        if not ici: continue
        if l[0] == '-':
            retires |= {x.strip() for x in l[1:].split(' ; ') if x.strip()}
            continue
        nom, _, reste = l.partition(' | ')
        for x in reste.split(' ; '):
            k, _, v = x.partition('=')
            k, v = k.strip(), v.strip()
            champs.setdefault(nom.strip(), {})[k] = None if not v else int(v) if k in NOMBRES else v
    return retires, champs


def corriger(cartes, fichier, section=None):
    """Applique les corrections à la main. Renvoie les cartes gardées, et les champs fixés (à ne plus toucher ensuite)."""
    retires, champs = lire_corrections(fichier, section)
    vus, gardees = set(), []
    for c in cartes:
        nom = c.get('fr') or c.get('en')
        if nom in retires: vus.add(nom); continue
        if nom in champs:
            vus.add(nom)
            for k, v in champs[nom].items():
                if v is None: c.pop(k, None)
                else: c[k] = v
            c['_fixe'] = set(champs[nom])
        gardees.append(c)
    perdus = (retires | set(champs)) - vus
    journal(f'{fichier} {section or ""} : {len(cartes) - len(gardees)} retirées, {len(champs)} corrigées ; introuvables {len(perdus)} : {sorted(perdus)[:12]}')
    return gardees


# ------------------------------------------------------------------ plus aucun nom anglais (demande de Maxime, 22/12/2026)

def table(fichier):
    """« nom anglais=nom français », un par ligne."""
    return dict(l.rstrip('\n').split('=', 1) for l in open(f'{ICI}/{fichier}', encoding='utf-8') if '=' in l and l[0] != '#')


def types_relus():
    """types.txt → ({nom français: type}, noms retirés)."""
    types, retires = {}, set()
    for l in open(f'{ICI}/types.txt', encoding='utf-8'):
        t, _, noms = l.strip().partition(' : ')
        if not noms or l[0] == '#': continue
        for n in noms.split(' ; '):
            if t == '-': retires.add(n.strip())
            else: types[n.strip()] = t
    return types, retires


def decouvertes_traduites():
    """decouvertes_fr.txt → {Q…: champs}."""
    r = {}
    for l in open(f'{ICI}/decouvertes_fr.txt', encoding='utf-8'):
        if l[0] == '#' or '|' not in l: continue
        q, nom, t, d, *reste = l.rstrip('\n').split('|')
        r['Q' + q] = {'fr': nom, 'd': d, **({'t': t} if t else {}), **dict(x.split('=', 1) for x in reste if '=' in x)}
    return r


_LIEU_OBS = {'Mount': 'mont', 'Mt.': 'mont'}


def decouvreur(p, a_la_main):
    """« Perth Observatory » → « observatoire de Perth ». Les personnes ne changent pas."""
    if p in a_la_main: return a_la_main[p]
    m = re.match(r'^(.+?)(?: Astronomical)? [Oo]bservatory$', p)
    if not m: return p
    nom = re.sub(r'^Mount ', 'mont ', m.group(1))
    if len(nom.split(' ')) == 2 and nom.split(' ')[0] in PRENOMS_OBS: return 'observatoire ' + nom
    if nom.startswith('mont '): return 'observatoire du ' + nom
    return 'observatoire ' + ('d’' if nom[0] in 'AEÉIOU' else 'de ') + nom


ANGLAIS = re.compile(r"\b(?:the|of|and|for|with|cave|caves|island|islands|rocks?|rocket|method|device|map|system|detection|algorithm|theory|effect|law|field|mine at|allocation|plot|quadrant)\b(?!’)", re.I)
PRENOMS_OBS = {'George', 'Félix', 'Geminiano', 'Virginio', 'John'}
AMAS_LATIN = {'UMA': 'de la Grande Ourse'}


def nom_ciel(en, a_la_main):
    """Nom français d'un astre dont l'anglais contient des mots ordinaires. None : rien à traduire."""
    if en in a_la_main: return a_la_main[en]
    n = re.sub(r'^NAME ', '', en)
    if n in a_la_main: return a_la_main[n]
    n = re.sub(r' \((?:star|satellite|meteorite|Meteorite|nebula|iron|stone|black hole)\)$', '', n)
    n = re.sub(r'\(Great comet\)', '(grande comète)', n)
    n = re.sub(r'\(Great southern comet\)', '(grande comète australe)', n)
    n = n.replace('(Great June comet)', '(grande comète de juin)').replace('(Southern comet)', '(comète australe)')
    m = re.match(r'^Great Comet of (\d+)( BC)?$', n)
    if m: return 'Grande comète de ' + m.group(1) + (' av. J.-C.' if m.group(2) else '')
    m = re.match(r'^(.+?)[ -](?:SUPERCL\w*|SUPERC|Supercluster)$', n)
    if m:
        c = CONSTELLATIONS.get(m.group(1).title() if m.group(1).isupper() else m.group(1))
        return 'Superamas ' + (c or m.group(1))
    for a, b in ((r'planetary system', 'Système planétaire de'), (r'(?:G|g)roup', 'Groupe de'), (r'Stream|stream', 'Courant de'), (r'(?:OB\d )?[Rr]egion', 'Région'), (r'Filament', 'Filament'), (r'(?:M|m)eteorite(?: fall)?', 'Météorite')):
        m = re.match('^(.+?)[ -]' + a + '$', n)
        if m: return b + ' ' + (n[:-7] if b == 'Région' else m.group(1))
    m = re.match(r'^Comet (.+)$', n)
    if m: return 'Comète ' + m.group(1)
    return n if n != en else None


def en_anglais(d):
    """Une description restée (en partie) en anglais : « galaxy », « Andalusian physician, and agricultural theorist »."""
    if not d: return False
    if d in ('galaxy', 'star', 'nebula'): return True
    x = re.sub(r'\([^)]*\)|«[^»]*»', '', d)
    return bool(re.search(r"\b(?:and|the|of|in|economist|researcher|earphone|physician|engineer)\b", x)) and not re.search(r"[éèêàç]|\b(?:de|du|des|la|le|les|en|au|et|dans|un|une)\b|\b[dl]['’]", x) or bool(re.search(r'\b(?:economist|earphone|physician|preacher|and the director)\b', x))


def nom_savant(n):
    """« Roger of Hereford » → « Roger de Hereford », « Jacob Bobart the Elder » → « Jacob Bobart l’Ancien »."""
    n = re.sub(r'^(?:Sir|Dr\.?) (?=\S+ \S)', '', n)
    n = re.sub(r', \d+(?:st|nd|rd|th|er) (?:Baronet|Bt\.)$| \(Physicist and Cosmologist\)$', '', n)
    n = re.sub(r' the [Ee]lder$', ' l’Ancien', n)
    n = re.sub(r' the [Yy]ounger$', ' le Jeune', n)
    n = n.replace(' and Duarte', ' y Duarte').replace(' ben Judah of ', ' ben Yehouda de ')
    n = {'Raud the Strong': 'Raud le Fort', 'Kirik the Novgorodian': 'Kirik de Novgorod', 'Lazar the Hilandarian': 'Lazar de Hilandar', 'Isol the Pisan': 'Isol de Pise', 'Adelle of the Saracens': 'Adelle la Sarrasine',
         'Syennesis of Cyprus': 'Syennésis de Chypre', 'Epimachus of Athens': 'Épimaque d’Athènes', 'Magnus of Nisibis': 'Magnus de Nisibe', 'Urso of Calabria': 'Urso de Calabre', 'John of London': 'Jean de Londres',
         'Gabriel of Sinjar': 'Gabriel de Sinjar', 'Nicholas of Lynn': 'Nicolas de Lynn', 'Abraham of Aragon': 'Abraham d’Aragon', 'Sarah of Würzburg': 'Sarah de Wurtzbourg'}.get(n, n)
    return re.sub(r'(?<=\w) of (?=([A-ZÀ-Ý]))', lambda m: ' d’' if m.group(1) in 'AEIOUÉ' else ' de ', n) if ' of the ' not in n else n


# ------------------------------------------------------------------ noms

def nettoyer_texte(s):
    s = re.sub(r'\s+', ' ', s.replace('\x92', '’').replace('´', '’').replace('‑', '-').replace('\u200e', '').replace('d’úuf', 'd’œuf').replace("D'úuf", 'd’œuf')).strip()
    return s.replace(' & ', ' et ')


COUPE = re.compile(r"(?:\s|^)(?:de|du|des|d|l|la|le|les|à|au|aux|et|en|[a-zà-ÿ])['’]?$|\bDe Th$", re.I)
PETITS = {'de', 'du', 'des', 'la', 'le', 'les', 'à', 'au', 'aux', 'et', 'en', 'd', 'l', 'sur', 'sous', 'ou', 'sans', 'avec', 'par'}
PROPRES = {'atlantique', 'pacifique', 'nord', 'sud', 'est', 'ouest', 'centre', 'arctique', 'antarctique', 'méditerranée', 'orient', 'major', 'hauts'}
MOT = re.compile(r"[^\W\d_]+")


def noms_especes(cartes):
    """Noms français des espèces : « Dauphin De L'Amazone » → « Dauphin de l’Amazone », « Lynx Roux » → « Lynx roux »."""
    a_la_main = dict(l.strip().split('=', 1) for l in open(f'{ICI}/especes.txt', encoding='utf-8') if '=' in l and l[0] != '#')
    bas, haut = collections.Counter(), collections.Counter()
    for c in cartes:
        for k, m in enumerate(MOT.findall(c.get('fr') or '')):
            if k: (bas if m[0].islower() else haut)[m.lower()] += 1
    coupes = changes = ajoutes = 0
    for c in cartes:
        if c.get('sc') in a_la_main: c['fr'] = a_la_main[c['sc']]; ajoutes += 1; continue
        n = c.get('fr')
        if not n:
            w = (c.get('wf') or '').split(' (')[0]            # le titre de l'article français, s'il est en français
            mots = MOT.findall(w.lower())
            if w and w != c.get('sc') and any(m in PETITS or (m in bas and len(m) > 3) for m in mots) and not re.match(r'^[A-Z][a-z]+ [a-z-]+$', w) \
                    and not re.match(r'complexe|genre ', w, re.I) and w.lower() != c['sc'].split(' ')[0].lower():
                c['fr'] = nettoyer_texte(w); ajoutes += 1
            continue
        if n != n.rstrip() or COUPE.search(n.strip()):       # nom coupé dans iNaturalist (« Opossum-musaraigne d »)
            c.pop('fr'); coupes += 1; continue
        n = nettoyer_texte(n)

        titre = bool(re.search(r"\b(?:De|Du|Des|D)\b", n[1:]))      # « Dauphin De L'Amazone » : tout est en majuscules

        def mot(m):
            x, p, devant = m.group(0), m.group(0).lower(), n[:m.start()].lower()
            if m.start() == 0 or not x[0].isupper() or devant.endswith('-') or devant in ("l'", 'l’', 'la ', 'le ', 'les '): return x
            if p in PETITS: return x if p in ('de', 'la', 'le') and re.search(r'\bde (?:la )?$', devant) else p
            if len(x) == 1 or p in PROPRES or re.search(r"(?:\bmer|\bcap|\bocéan|\brivière|\bîles?|\bile|\blac|\bmont|\bsaint|\bsainte|\bnouvelle)[ -]$", devant): return x
            if p in ('petites', 'grandes', 'petite', 'grande') and re.match(r' [A-ZÉ]', n[m.end():]) and re.search(r"\b(?:de la|des) $", devant): return x
            if re.search(r"\b(?:de |d['’])$", devant) and not titre and 'feuille' not in devant: return x   # « de Dent » : une personne
            return p if bas[p] > haut[p] else x
        n2 = MOT.sub(mot, n)
        if n2 != c['fr']: c['fr'] = n2; changes += 1
    journal(f'noms des espèces : {ajoutes} ajoutés, {coupes} noms coupés retirés, {changes} remis en forme')


# à défaut de phrase française : ce que c'est, tout simplement
DESCRIPTIONS_TYPES = collections.defaultdict(lambda: 'découverte', {'Théorème': 'théorème mathématique', 'Conjecture': 'conjecture mathématique', 'Paradoxe': 'paradoxe célèbre', 'Algorithme': 'méthode de calcul',
    'Informatique': 'notion d’informatique', 'Particule': 'particule', 'Fossile': 'fossile', 'Grotte': 'grotte', 'Site archéologique': 'site archéologique', 'Objet ancien': 'objet ancien', 'Île': 'île',
    'Volcan ou montagne': 'volcan ou montagne', 'Cratère': 'cratère', 'Gisement': 'gisement de matières premières', 'Lieu': 'lieu remarquable', 'Astronomie': 'notion d’astronomie', 'Maladie': 'maladie',
    'Médecine': 'notion de médecine', 'Biologie': 'notion de biologie', 'Chimie': 'notion de chimie', 'Unité de mesure': 'unité de mesure', 'Loi ou principe': 'loi ou principe scientifique', 'Expérience': 'expérience scientifique',
    'Théorie': 'théorie scientifique', 'Mathématiques': 'notion de mathématiques', 'Instrument de musique': 'instrument de musique', 'Écriture ou langue': 'écriture ou langue', 'Phénomène': 'phénomène naturel',
    'Invention': 'invention', 'Méthode': 'méthode ou technique', 'Idée': 'idée ou concept'})

# ------------------------------------------------------------------ ciel : descriptions

CONSTELLATIONS = {}
for _l in '''Andromeda d’Andromède;Antlia de la Machine pneumatique;Apus de l’Oiseau de paradis;Aquarius du Verseau;Aquila de l’Aigle;Ara de l’Autel;Aries du Bélier;Auriga du Cocher;Boötes du Bouvier;Bootes du Bouvier;Caelum du Burin;Camelopardalis de la Girafe;Cancer du Cancer;Canes_Venatici des Chiens de chasse;Canis_Major du Grand Chien;Canis_Minor du Petit Chien;Capricornus du Capricorne;Carina de la Carène;Cassiopeia de Cassiopée;Centaurus du Centaure;Cepheus de Céphée;Cetus de la Baleine;Chamaeleon du Caméléon;Circinus du Compas;Columba de la Colombe;Coma_Berenices de la Chevelure de Bérénice;Corona_Australis de la Couronne australe;Corona_Borealis de la Couronne boréale;Corvus du Corbeau;Crater de la Coupe;Crux de la Croix du Sud;Cygnus du Cygne;Delphinus du Dauphin;Dorado de la Dorade;Draco du Dragon;Equuleus du Petit Cheval;Eridanus de l’Éridan;Fornax du Fourneau;Gemini des Gémeaux;Grus de la Grue;Hercules d’Hercule;Horologium de l’Horloge;Hydra de l’Hydre;Hydrus de l’Hydre mâle;Indus de l’Indien;Lacerta du Lézard;Leo du Lion;Leo_Minor du Petit Lion;Lepus du Lièvre;Libra de la Balance;Lupus du Loup;Lynx du Lynx;Lyra de la Lyre;Mensa de la Table;Microscopium du Microscope;Monoceros de la Licorne;Musca de la Mouche;Norma de la Règle;Octans de l’Octant;Ophiuchus d’Ophiuchus;Orion d’Orion;Pavo du Paon;Pegasus de Pégase;Perseus de Persée;Phoenix du Phénix;Pictor du Peintre;Pisces des Poissons;Piscis_Austrinus du Poisson austral;Puppis de la Poupe;Pyxis de la Boussole;Reticulum du Réticule;Sagitta de la Flèche;Sagittarius du Sagittaire;Scorpius du Scorpion;Sculptor du Sculpteur;Scutum de l’Écu de Sobieski;Serpens du Serpent;Sextans du Sextant;Taurus du Taureau;Telescopium du Télescope;Triangulum du Triangle;Triangulum_Australe du Triangle austral;Tucana du Toucan;Ursa_Major de la Grande Ourse;Ursa_Minor de la Petite Ourse;Vela des Voiles;Virgo de la Vierge;Volans du Poisson volant;Vulpecula du Petit Renard'''.split(';'):
    _k, _v = _l.split(' ', 1)
    CONSTELLATIONS[_k.replace('_', ' ')] = _v
_PAR_NOM = {re.sub(r'^(?:de la |de l’|du |des |de |d’)', '', v): v for v in CONSTELLATIONS.values()}
_LATIN = re.compile(r'\b(' + '|'.join(sorted(CONSTELLATIONS, key=len, reverse=True)) + r')\b')
CIEL_ANGLAIS = [(r'peculiar star', 'étoile chimiquement particulière'), (r'rr lyrae', 'étoile variable de type RR Lyrae'), (r'mira variable', 'étoile variable de type Mira'),
                (r'algol variable|eclipsing binar', 'étoile binaire à éclipses'), (r'carbon star', 'étoile carbonée'), (r'wolf.rayet', 'étoile Wolf-Rayet'),
                (r'long.period variable', 'étoile variable à longue période'), (r'(?:double|binary) star|binary system', 'étoile double'), (r'triple star', 'étoile triple'),
                (r'variable star', 'étoile variable'), (r'exoplanet|extrasolar planet', 'planète d’une autre étoile'), (r'open cluster', 'amas ouvert d’étoiles'),
                (r'globular cluster', 'amas globulaire d’étoiles'), (r'star cluster', 'amas d’étoiles'), (r'planetary nebula', 'nébuleuse planétaire'), (r'brown dwarf', 'naine brune'),
                (r'spiral galaxy', 'galaxie spirale'), (r'elliptical galaxy', 'galaxie elliptique'), (r'lenticular galaxy', 'galaxie lenticulaire'), (r'galaxy cluster|cluster of galaxies', 'amas de galaxies'),
                (r'reconnaissance satellite|spy satellite', 'satellite espion'), (r'communications? satellite', 'satellite de télécommunications'), (r'weather satellite', 'satellite météo'),
                (r'navigation satellite', 'satellite de navigation'), (r'earth observation satellite', 'satellite d’observation de la Terre'), (r'moon of (saturn|jupiter|uranus|neptune)', None)]
CIEL_SIMPLE = {'Étoile': 'étoile', 'Galaxie': 'galaxie', 'Exoplanète': 'planète d’une autre étoile', 'Météorite': 'météorite', 'Comète': 'comète', 'Astéroïde': 'astéroïde', 'Quasar': 'quasar',
               'Objet transneptunien': 'petit corps glacé au-delà de Neptune', 'Supernova': 'supernova', 'Nova': 'nova', 'Pulsar': 'pulsar', 'Amas d’étoiles': 'amas d’étoiles', 'Nébuleuse': 'nébuleuse',
               'Amas de galaxies': 'amas de galaxies', 'Satellite artificiel': 'satellite artificiel', 'Sonde spatiale': 'sonde spatiale', 'Lune': 'lune', 'Sursaut gamma': 'sursaut gamma',
               'Naine brune': 'naine brune', 'Trou noir': 'trou noir', 'Télescope spatial': 'télescope spatial', 'Station spatiale': 'station spatiale', 'Astérisme': 'groupe d’étoiles',
               'Constellation': 'constellation', 'Anneau': 'anneau', 'Planète naine': 'planète naine', 'Rover': 'rover'}
LUNES = {'saturn': 'lune de Saturne', 'jupiter': 'lune de Jupiter', 'uranus': 'lune d’Uranus', 'neptune': 'lune de Neptune'}


def description_ciel(c):
    """Description française d'un astre qui n'en a pas, à partir de l'anglaise et de son type."""
    de = c.get('de') or ''
    base = None
    for m, f in CIEL_ANGLAIS:
        x = re.search(m, de, re.I)
        if x: base = f or LUNES[x.group(1).lower()]; break
    base = base or CIEL_SIMPLE.get(c.get('t'))
    if not base: return None
    lat = _LATIN.search(de.split('constellation', 1)[1]) if 'constellation' in de else None
    ou = CONSTELLATIONS[lat.group(1)] if lat else _PAR_NOM.get(c.get('co') or '')
    return base + (f' de la constellation {ou}' if ou else '')


# ------------------------------------------------------------------ matière : noms

ANIONS = '''oxide oxyde;dioxide dioxyde;trioxide trioxyde;peroxide peroxyde;hydroxide hydroxyde;chloride chlorure;dichloride dichlorure;trichloride trichlorure;tetrachloride tétrachlorure;pentachloride pentachlorure;fluoride fluorure;difluoride difluorure;trifluoride trifluorure;tetrafluoride tétrafluorure;pentafluoride pentafluorure;hexafluoride hexafluorure;bromide bromure;dibromide dibromure;tribromide tribromure;iodide iodure;diiodide diiodure;triiodide triiodure;sulfide sulfure;disulfide disulfure;selenide séléniure;telluride tellurure;nitride nitrure;phosphide phosphure;arsenide arséniure;antimonide antimoniure;carbide carbure;silicide siliciure;boride borure;hydride hydrure;cyanide cyanure;azide azoture;sulfate sulfate;sulfite sulfite;thiosulfate thiosulfate;persulfate persulfate;nitrate nitrate;nitrite nitrite;phosphate phosphate;pyrophosphate pyrophosphate;carbonate carbonate;bicarbonate bicarbonate;acetate acétate;oxalate oxalate;citrate citrate;tartrate tartrate;lactate lactate;benzoate benzoate;gluconate gluconate;stearate stéarate;oleate oléate;palmitate palmitate;butyrate butyrate;propionate propionate;formate formiate;succinate succinate;fumarate fumarate;malate malate;picolinate picolinate;orotate orotate;salicylate salicylate;chromate chromate;dichromate dichromate;tungstate tungstate;molybdate molybdate;titanate titanate;zirconate zirconate;niobate niobate;tantalate tantalate;vanadate vanadate;permanganate permanganate;perchlorate perchlorate;chlorate chlorate;hypochlorite hypochlorite;bromate bromate;iodate iodate;silicate silicate;borate borate;borohydride borohydrure;tetrafluoroborate tétrafluoroborate;hexafluorophosphate hexafluorophosphate;arsenate arséniate;arsenite arsénite;selenate séléniate;selenite sélénite;tellurate tellurate;aluminate aluminate;ferrocyanide ferrocyanure;thiocyanate thiocyanate;cyanate cyanate;amide amidure;methoxide méthanolate;ethoxide éthanolate;triflate triflate;tosylate tosylate'''
ANIONS = dict(x.split(' ') for x in ANIONS.split(';'))
METAUX = '''sodium sodium;potassium potassium;lithium lithium;rubidium rubidium;caesium césium;cesium césium;ammonium ammonium;calcium calcium;magnesium magnésium;barium baryum;strontium strontium;beryllium béryllium;aluminium aluminium;aluminum aluminium;zinc zinc;copper cuivre;iron fer;ferrous fer(II);ferric fer(III);nickel nickel;cobalt cobalt;manganese manganèse;chromium chrome;lead plomb;silver argent;gold or;mercury mercure;cadmium cadmium;tin étain;titanium titane;zirconium zirconium;hafnium hafnium;vanadium vanadium;niobium niobium;tantalum tantale;molybdenum molybdène;tungsten tungstène;rhenium rhénium;platinum platine;palladium palladium;rhodium rhodium;iridium iridium;ruthenium ruthénium;osmium osmium;uranium uranium;thorium thorium;plutonium plutonium;lanthanum lanthane;cerium cérium;praseodymium praséodyme;neodymium néodyme;samarium samarium;europium europium;gadolinium gadolinium;terbium terbium;dysprosium dysprosium;holmium holmium;erbium erbium;thulium thulium;ytterbium ytterbium;lutetium lutécium;yttrium yttrium;scandium scandium;gallium gallium;indium indium;thallium thallium;germanium germanium;silicon silicium;boron bore;arsenic arsenic;antimony antimoine;bismuth bismuth;selenium sélénium;tellurium tellure;phosphorus phosphore;sulfur soufre;hydrogen hydrogène;nitrogen azote;carbon carbone;neptunium neptunium;americium américium;radium radium;protactinium protactinium;disodium disodium;dipotassium dipotassium;methyl méthyle;ethyl éthyle;propyl propyle;isopropyl isopropyle;butyl butyle;benzyl benzyle;vinyl vinyle;phenyl phényle;allyl allyle;hexyl hexyle;octyl octyle;isobutyl isobutyle;isoamyl isoamyle;testosterone testostérone'''
METAUX = dict(x.split(' ') for x in METAUX.split(';'))
ACCENTS = [(r'(?i)phen(?=[yo])', 'phén'), (r'(?i)ethyl', 'éthyl'), (r'(?i)meth(?=[yoa])', 'méth'), (r'acetique', 'acétique'), (r'(?i)acet(?=[ayo])', 'acét'), (r'oique$', 'oïque'), (r'eique$', 'éique'),
           (r'naphthal?en?e?', 'naphtalène'), (r'naphthyl', 'naphtyl'), (r'naphtho', 'naphto'), (r'benzene', 'benzène'), (r'toluene', 'toluène'), (r'keto', 'céto'), (r'deca(?=[^r])', 'déca'), (r'hepta', 'hepta'),
           (r'(?i)tetra', 'tétra'), (r'(?i)penta', 'penta'), (r'pyridine', 'pyridine'), (r'periodique', 'périodique'), (r'selen', 'sélén'), (r'arsenique', 'arsénique'), (r'arsoni', 'arsoni'), (r'telluri', 'telluri'),
           (r'(?i)ethan(?=[eo])', 'éthan'), (r'(?i)ethoxy', 'éthoxy'), (r'terephthal', 'téréphtal'), (r'phthal', 'phtal'), (r'glycer', 'glycér'), (r'quinoline', 'quinoléine'), (r'indole', 'indole'), (r'thiophene', 'thiophène'), (r'ether', 'éther'), (r'(?<=[a-z])enoïque', 'énoïque'), (r'propene', 'propène'), (r'butene', 'butène'), (r'dehydro', 'déhydro'), (r'deoxy', 'désoxy'), (r'(?i)thec', 'théc')]
_SEL = re.compile(r'^(' + '|'.join(METAUX) + r')(\([IVX]+\))? (' + '|'.join(ANIONS) + r')( (?:mono|di|tri|tetra|penta|hexa|hepta|octa|deca)?hydrate)?$', re.I)
_HYDRATES = {'hydrate': 'hydraté', 'monohydrate': 'monohydraté', 'dihydrate': 'dihydraté', 'trihydrate': 'trihydraté', 'tetrahydrate': 'tétrahydraté', 'pentahydrate': 'pentahydraté', 'hexahydrate': 'hexahydraté', 'heptahydrate': 'heptahydraté', 'octahydrate': 'octahydraté', 'decahydrate': 'décahydraté'}


def nom_chimique(en):
    """« calcium chloride » → « chlorure de calcium », « lactic acid » → « acide lactique ». Sinon None."""
    m = _SEL.match(en)
    if m:
        metal = METAUX[m.group(1).lower()] + (m.group(2) or '')
        t = ANIONS[m.group(3).lower()] + (' d’' if metal[0] in 'aeéhiouy' else ' de ') + metal
        return t + (' ' + _HYDRATES[m.group(4).strip()] if m.group(4) else '')
    m = re.match(r'^(.*[a-z])(ic|ous) acid$', en)
    if m and ' ' not in m.group(1):
        t = m.group(1) + ('ique' if m.group(2) == 'ic' else 'eux')
        for a, b in ACCENTS: t = re.sub(a, b, t)
        return 'acide ' + (t[0].lower() + t[1:] if re.match(r'[A-Z][a-z]', t) else re.sub(r'(?<=-)[A-Z](?=[a-z]{3})', lambda x: x.group(0).lower(), t))
    return None


ECHANTILLON = re.compile(r'(?:[- ](?:MCG|AMGL|MGL|CMG|MG|AOD?|MNB|J Altmann|Jenisch)\b.*|\bsample\b.*|\(photo\))$')
_ELEMENTS = re.compile(r'^(?:éléments? chimiques?|élément synthétique|lithophile|atmophile|poudre combustible|métal actif|métal précieux|corps simple|gaz|solide inflammable|substance chimique|élément chimique hypothétique)$')

# ------------------------------------------------------------------ images

MAUVAIS_FORMAT = ('.pdf', '.djvu', '.xcf', '.ogv', '.webm', '.ogg', '.stl')
MAUVAISE_IMAGE = re.compile(r'(?<![a-zà-ÿ])(signature|firma|unterschrift|autograph\w*|autogramm|grave|gravestone|headstone|tombstone|tomb|grab|grabstein|grabmal|grabstätte|grabplatte|cemetery|friedhof|cimeti[eè]re|cimitero|logo|wappen|coat of arms|title page|titelblatt|frontispiece|book cover|gedenktafel|plaque|straßenschild|street sign|screenshot|birthplace|geburtshaus)(?![a-zà-ÿ])', re.I)

# noms de fichiers collés ou en d'autres langues : « TombeRaphaëlSalem », « Могила академика… », « GróbCzesławaJury »
TOMBES = re.compile(r'^tombe|\btombes? d|cmentarz|gr[oó]b(?:ie|owiec)?(?=[A-ZŁŚŻ ]|$)|friedhof|ehrengrab|cimeti[eè]re|могил|надгроб|кладбищ|graves?(?=[A-Z\d\-. ]|$)|(?<=[a-z])Grave|Plaque(?=[A-Z\d.])|(?<=[a-zA-Z])Plaque|Gedenktafel')
RUES = re.compile(r'stra(?:ß|ss)e|\bstr\. ?\d|\bstreet \d|\brue |\bbuilding\b|\bavenue\b', re.I)
# espèces : la carte de répartition, un cycle de vie ou des mesures ne montrent pas l'espèce
CARTES_ESPECES = re.compile(r'(?<![a-z])(maps?|distribution|distribuci[oó]n|distribui[cç][aã]o|mapa|karte|verbreitung\w*|areal|r[eé]partition|verspreiding|dimensions|botanical regions|life ?cycle|locator|distmap|departamento|taxon names|comic ?con|cosplay)(?![a-zà-ÿ])'
                            r'|(?<![a-z])(?:range|area)(?: ?\d*| \([^)]*\))\.\w+$|^c:(?:range |location|missing |guiam)|(?<=[a-z])dist[a-z]?\d|(?<=[a-z])map(?![a-zà-ÿ])', re.I)


def image_ok(album, c):
    i = c.get('img') or ''
    if not i.startswith('c:'): return True
    bas = i.lower()
    if bas.endswith(MAUVAIS_FORMAT) or re.match(r'c:missing [a-z]+\.png$', bas): return False
    if album == 'savants':
        if bas.endswith('.svg'): return False
        m = MAUVAISE_IMAGE.search(bas.replace('_', ' '))
        nom = plat((c.get('fr') or '') + ' ' + (c.get('en') or ''))
        if m and m.group(1) not in nom: return False
        if TOMBES.search(i[2:].replace('_', ' ')) and 'grave' not in nom: return False
        if RUES.search(bas) and not any(len(x) > 3 and x in plat(bas) for x in nom.split()): return False
    if album == 'vivant':
        # seuls dessins vectoriels gardés : ceux, soignés, du Database Center for Life Science (« 202312 Humpback whale.svg »)
        if bas.endswith('.svg') and not re.match(r'c:20\d{4} ', bas.replace('_', ' ')): return False
        if CARTES_ESPECES.search(bas.replace('_', ' ')): return False
    if album == 'matiere' and 'syringe' in bas: return False
    return True


def images_especes(cartes):
    """Une même photo sur plusieurs espèces : gardée seulement par l'espèce qu'elle montre ; les autres l'annoncent
    comme « espèce proche ». Les planches qui montrent plusieurs espèces à la fois sont gardées."""
    par_image = collections.defaultdict(list)
    for c in cartes:
        if c.get('img'): par_image[c['img']].append(c)
    n = 0
    for i, l in par_image.items():
        if len(l) < 2: continue
        nom = plat(i.replace('_', ' '))
        if re.search(r'\b(?:pl|plate|tab|taf|plaat|planche|fig|figs)\b|plate|plaat', nom): continue
        montree = [c for c in l if plat(c['sc'].split(' ')[-1]) in nom]
        if not montree and len(l) == 2: continue
        for c in l:
            if c in montree[:1]: continue
            v = montree[0] if montree else None
            genre = c['sc'].split(' ')[0]
            if v and v['sc'].split(' ')[0] != genre and genre.lower() not in nom: genre = v['sc'].split(' ')[0]
            c['im2'] = c.pop('img')
            if c.get('cr'): c['cr2'] = c.pop('cr')
            c['li'] = ['genre', None, (v.get('fr') or v['sc']) if v else genre, (v.get('en') or v['sc']) if v else genre]
            n += 1
    journal(f'espèces : {n} photos d’une autre espèce maintenant annoncées comme « espèce proche »')


def especes_proches(cartes):
    """Une espèce sans photo montre l'espèce la plus lue du même genre qui en a une, en le disant."""
    vedette = {}
    for c in cartes:
        if c.get('img'):
            k = (c.get('g'), c['sc'].split(' ')[0])
            if k not in vedette or (c.get('lu') or 0) > (vedette[k].get('lu') or 0): vedette[k] = c
    n = 0
    for c in cartes:
        v = vedette.get((c.get('g'), c['sc'].split(' ')[0]))
        if c.get('img') or c.get('im2') or not v: continue
        c['im2'], c['li'] = v['img'], ['genre', None, v.get('fr') or v['sc'], v.get('en') or v['sc']]
        if v.get('cr'): c['cr2'] = v['cr']
        n += 1
    journal(f'espèces : {n} photos d’espèces proches ajoutées')


# ------------------------------------------------------------------ remplaçantes : fossiles puis espèces avec photo

GROUPES = {'Aves': 'Q5113', 'Mammalia': 'Q7377', 'Reptilia': 'Q10811', 'Amphibia': 'Q10908', 'Actinopterygii': 'Q127282', 'Insecta': 'Q1390', 'Arachnida': 'Q1358',
           'Mollusca': 'Q25326', 'Plantae': 'Q756', 'Fungi': 'Q764', 'Animalia': 'Q729'}


def etape_remplacants(entree, sortie):
    from cartes_robot import sparql
    os.makedirs(sortie, exist_ok=True)
    pris = {c.get('sc') for c in lire_cartes(entree)['vivant']}
    vus, liste = set(), []
    for fossile, filtre in ((True, '?i wdt:P31 wd:Q23038290 .'), (False, '?i wdt:P105 wd:Q7432 . MINUS { ?i wdt:P3151 ?x } MINUS { ?i wdt:P31 wd:Q23038290 }')):
        lignes = list(sparql(f'''SELECT ?i (SAMPLE(?s) AS ?sc) (SAMPLE(?im) AS ?img) (SAMPLE(?lf) AS ?fr) (SAMPLE(?le) AS ?en) (SAMPLE(?df) AS ?dfr) (SAMPLE(?dd) AS ?den)
(SAMPLE(?tf) AS ?wfr) (SAMPLE(?te) AS ?wen) (MAX(?n0) AS ?n) (SAMPLE(?a) AS ?par) (MIN(?y) AS ?date) WHERE {{
{filtre} ?i wdt:P225 ?s ; wdt:P18 ?im ; wikibase:sitelinks ?n0 . FILTER(?n0 > {2 if fossile else 5})
OPTIONAL {{ ?i rdfs:label ?lf . FILTER(LANG(?lf) = "fr") }} OPTIONAL {{ ?i rdfs:label ?le . FILTER(LANG(?le) = "en") }}
OPTIONAL {{ ?i schema:description ?df . FILTER(LANG(?df) = "fr") }} OPTIONAL {{ ?i schema:description ?dd . FILTER(LANG(?dd) = "en") }}
OPTIONAL {{ ?f schema:about ?i ; schema:isPartOf <https://fr.wikipedia.org/> ; schema:name ?tf }}
OPTIONAL {{ ?e schema:about ?i ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?te }}
OPTIONAL {{ ?i p:P225 ?st . ?st pq:P574 ?y }} }} GROUP BY ?i''', 'fossiles' if fossile else 'espèces'))
        journal(f'  exemple : {lignes[:1]}')
        for l in lignes:
            q, sc = l.get('i', '').rsplit('/', 1)[-1], l.get('sc') or ''
            if q in vus or sc in pris or not sc or not l.get('img') or len(sc.split(' ')) > 2: continue
            vus.add(q)
            liste.append({'q': q, 'sc': sc, 'ext': fossile, 'img': commons(l['img']), 'fr': l.get('fr'), 'en': l.get('en'), 'd': l.get('dfr'), 'de': l.get('den'),
                          'wf': l.get('wfr'), 'we': l.get('wen'), 'gw': int(float(l.get('n') or 0)), 'y': int(l['date'][:4]) if re.match(r'\d{4}', l.get('date') or '') else None})
        journal(f'{"fossiles" if fossile else "espèces"} : {len(lignes)} avec photo, {len(liste)} nouvelles en tout')
    # à quel groupe appartient chacune (oiseaux, insectes, plantes…)
    g = {}
    for nom, racine in GROUPES.items():
        for l in sparql(f'SELECT DISTINCT ?i WHERE {{ ?i wdt:P18 ?im ; wdt:P225 ?s ; wdt:P171+ wd:{racine} . ?i wikibase:sitelinks ?n . FILTER(?n > 2) }}', nom):
            g.setdefault(l['i'].rsplit('/', 1)[-1], nom)
    for c in liste: c['g'] = g.get(c['q'])
    liste = [c for c in liste if c['g']]
    journal(f'remplaçantes classées dans un groupe : {len(liste)}', collections.Counter((c['g'], c['ext']) for c in liste).most_common(30))
    json.dump(liste, open(f'{sortie}/remplacants.json', 'w', encoding='utf-8'), ensure_ascii=False)


# ------------------------------------------------------------------ tout corriger et publier

def etape_publier(entree, sortie, publie):
    os.makedirs(publie, exist_ok=True)
    A = lire_cartes(entree)
    avant = {a: len(l) for a, l in A.items()}
    total = sum(avant.values())
    essai = total < 900000 or os.environ.get('ESSAI') == '1'
    bilan = collections.defaultdict(list)

    def garder(album, cartes, pourquoi):
        l = []
        for c in cartes:
            (bilan[album].append(c.get('fr') or c.get('en')) if pourquoi(c) else l.append(c))
        return l

    # découvertes
    relues, (types, hors_sujet), a_la_main = decouvertes_traduites(), types_relus(), table('decouvreurs_fr.txt')
    traduites = {}
    for l in open(f'{ICI}/descriptions.txt', encoding='utf-8'):
        if l[0] == 'Q': q, nom, d = l.strip().split(' | ', 2); traduites[q] = (nom, d)
    D = corriger(A['decouvertes'], 'decouvertes.txt')
    D = garder('decouvertes', D, lambda c: not c.get('_fixe') and c['q'] not in traduites and c['q'] not in relues and (INTRUS_TYPE.search(plat(c.get('t'))) or INTRUS_TEXTE.search(plat((c.get('d') or '') + ' | ' + (c.get('de') or '')))))
    D = garder('decouvertes', D, lambda c: traduites.get(c['q'], ('', ''))[1] == '-')
    familles = {(c.get(k) or '-').split(' ')[-1] for c in A['savants'] for k in ('fr', 'en')}
    for c in D:
        if 't' not in c.get('_fixe', ()): c['t'] = type_decouverte(c.get('t'), c.get('d'), c.get('de'), c.get('fr'), c.get('en'))
        if c['q'] in traduites: c['fr'], c['d'] = traduites[c['q']]
        if c['q'] in relues: c.update(relues[c['q']])
        if not c.get('fr'): c['fr'] = nom_francais(c.get('en') or '', familles)
        if c.get('fr') in types and 't' not in c.get('_fixe', ()):        # catégorie relue à la main
            if c.get('d') in DESCRIPTIONS_TYPES.values() or c.get('d') == 'découverte': c['d'] = None
            c['t'] = types[c['fr']]
        if not c.get('d') or en_anglais(c['d']): c['d'] = description_francaise(c.get('de')) or DESCRIPTIONS_TYPES[c['t']]
    # sans nom français : la carte serait en anglais, elle laisse la place à une espèce avec photo
    D = garder('decouvertes', D, lambda c: not c.get('fr') or c['fr'] in hors_sujet or ANGLAIS.search(c['fr']) and not c.get('wf') and c['q'] not in relues)
    # deux cartes du même nom : on garde la plus lue
    meilleure = {}
    for c in sorted(D, key=lambda c: (-(c.get('lu') or 0), c['q'])): meilleure.setdefault(c['fr'].lower().replace('’', "'"), c['q'])
    D = garder('decouvertes', D, lambda c: meilleure[c['fr'].lower().replace('’', "'")] != c['q'])

    # savants
    S = corriger(A['savants'], 'corrections.txt', 'savants')
    S = garder('savants', S, lambda c: not est_savant(c.get('d'), c.get('de'), c.get('y')))
    S = garder('savants', S, lambda c: (c.get('fr') or c.get('en')) in ('Author of Astronomia', 'Death of Ramin Pourandarjani'))
    for c in S:
        n = c.get('fr') or c.get('en')
        if n and nom_savant(n) != n: c['fr'] = nom_savant(n)
        liste, g = metiers(c.get('d'), c.get('de'), c.get('p'), c.get('sx'))
        if en_anglais(c.get('d')): c['d'] = None
        if not c.get('d') and c.get('de'): c['d'] = description_savant(c['de'], liste, g, c.get('y'), c.get('y2'))
        if 'p' not in c.get('_fixe', ()): c['p'] = ' et '.join(x[1 if g == 'f' else 0] for x in liste[:2])
        if g and not c.get('sx'): c['sx'] = g
    francais = {}                                             # un même découvreur s'écrit partout pareil
    for c in S:
        if c.get('en') and c.get('fr') and c['en'] != c['fr']: francais[c['en']] = None if c['en'] in francais else c['fr']
    francais.update({'Plato': 'Platon', 'Aristotle': 'Aristote', 'Archimedes': 'Archimède', 'Euclid': 'Euclide', 'Pythagoras': 'Pythagore', 'Ptolemy': 'Claude Ptolémée', 'Hippocrates': 'Hippocrate', 'Avicenna': 'Avicenne', 'Averroes': 'Averroès',
                     'Nicolaus Copernicus': 'Nicolas Copernic', 'Hipparchus': 'Hipparque', 'Eratosthenes': 'Ératosthène', 'Leonardo da Vinci': 'Léonard de Vinci', 'Socrates': 'Socrate', 'Epicurus': 'Épicure', 'Democritus': 'Démocrite',
                     'Galileo Galilei': 'Galilée', 'Christiaan Huygens': 'Christian Huygens', 'Giovanni Domenico Cassini': 'Jean-Dominique Cassini', 'Christopher Columbus': 'Christophe Colomb',
                     'John Frederick William Herschel': 'John Herschel', 'Near Earth Asteroid Tracking': 'Near-Earth Asteroid Tracking', 'Uppsala-ESO Survey of Asteroids and Comets': 'Uppsala–ESO Survey of Asteroids and Comets',
                     'Eleanor Francis Helin': 'Eleanor F. Helin', 'Pan-STARRS-1': 'Pan-STARRS', 'Pan-STARRS1': 'Pan-STARRS', 'Kepler Space Telescope': 'télescope spatial Kepler', 'Kepler': 'télescope spatial Kepler',
                     'Lewis A. Swift': 'Lewis Swift', 'Marc William Buie': 'Marc Buie', 'Wide-Field Infrared Survey Explorer': 'Wide-field Infrared Survey Explorer', 'Lyudmila Chernykh': 'Lioudmila Tchernykh',
                     'William Parsons, 3rd Earl of Rosse': 'William Parsons', 'Purple Mountain Observatory': 'observatoire de la montagne Pourpre', 'Kleť Observatory': 'observatoire Kleť', 'Ernst Wilhelm Tempel': 'Wilhelm Tempel',
                     'Lyudmila Zhuravlyova': 'Lioudmila Jouravliova', 'Lenka Šarounová': 'Lenka Kotková', 'Satoru Otomo': 'Satoru Ōtomo', 'Observatorio Astronómico de Mallorca': 'observatoire astronomique de Majorque',
                     'Lyudmila Karachkina': 'Lioudmila Karatchkina', "Astronomical Observatory of Farra d'Isonzo": "observatoire astronomique de Farra d'Isonzo", 'Lutz Dieter Schmadel': 'Lutz D. Schmadel', 'Eugene Merle Shoemaker': 'Eugene M. Shoemaker'})

    # ciel
    C = corriger(A['ciel'], 'corrections.txt', 'ciel')
    noms_ciel = table('ciel_fr.txt')
    C = garder('ciel', C, lambda c: not c.get('_fixe') and INTRUS_CIEL.search(plat(' | '.join([c.get('t') or '', c.get('d') or '', c.get('de') or '']))))
    for c in C:
        if 't' not in c.get('_fixe', ()): c['t'] = type_ciel(c.get('t'), c.get('d'), c.get('de'))
        if not c.get('d') or en_anglais(c['d']): c['d'] = description_ciel(c)
        c['d'] = (c.get('d') or '').replace('asteroïde', 'astéroïde').replace('atéroïde', 'astéroïde') or None
        if c.get('t') == 'Lune' and c['d']:  # un seul mot : « lune de Jupiter », pas « satellite naturel de Jupiter »
            c['d'] = re.sub(r"^satellite (?:naturel )?(?=d[e'’])", 'lune ', c['d'])
            c['d'] = re.sub(r'\bSaturn\b', 'Saturne', c['d'])
        n = c.get('fr') or ''
        if 'fr' not in c.get('_fixe', ()) and (not n or n.startswith('NAME ') or 'comet)' in n or n == c.get('en') and ' ' in n and n in noms_ciel): c['fr'] = nom_ciel(n or c.get('en') or '', noms_ciel)
        if (c.get('en') or '').startswith('NAME '): c['en'] = c['en'][5:]
        if not c.get('d'): c['d'] = {'Planète': 'planète'}.get(c['t'], 'objet dans l’espace')
    C = garder('ciel', C, lambda c: c.get('fr') == '-')
    for c in C + D + A['matiere']:
        if c.get('p') and 'p' not in c.get('_fixe', ()): c['p'] = decouvreur(francais.get(c['p']) or c['p'], a_la_main)

    # Terre et matière
    M = corriger(A['matiere'], 'corrections.txt', 'matiere')
    M = garder('matiere', M, lambda c: _ELEMENTS.match(c.get('t') or '') or re.match(r'un(?:un|bi|tri|quad|pent|hex|sept|oct|enn|nil)+ium$', plat(c.get('fr') or c.get('en')))
               or (re.search(r'^(?:element chimique|chemical element)', plat(c.get('d') or c.get('de'))) and not re.search(r'natif|native', plat((c.get('fr') or '') + (c.get('en') or '')))) or ECHANTILLON.search(c.get('en') or '') or ECHANTILLON.search(c.get('fr') or '')
               or plat(c.get('fr')) in DROGUES or plat(c.get('en')) in DROGUES or DROGUE_CHIMIQUE.search(plat((c.get('en') or '') + ' | ' + (c.get('fr') or '')))
               or INTRUS_MATIERE.search(plat(' | '.join([c.get('t') or '', c.get('d') or '', c.get('de') or '']))))
    matieres = table('matieres.txt')
    for c in M:
        if 't' not in c.get('_fixe', ()): c['t'] = type_matiere(c.get('t'), c.get('d'), c.get('de'), c.get('fo'))
        en = c.get('en')
        if en and 'fr' not in c.get('_fixe', ()) and (not c.get('fr') or c['fr'].lower() == en.lower() and not c.get('wf') or en in matieres):
            c['fr'] = matieres.get(en) or (nom_mineral(en) if c['t'] == 'Minéral' else None) or nom_chimie(en) or c.get('fr')
        if not c.get('d'): c['d'] = {'Pierre précieuse': 'pierre précieuse', 'Minéral': 'minéral', 'Médicament': 'médicament', 'Protéine': 'protéine', 'Composé chimique': 'composé chimique'}[c['t']]

    # vivant
    V = A['vivant']
    noms_especes(V)

    # images
    mauvaises = collections.Counter()
    for album, l in (('decouvertes', D), ('savants', S), ('ciel', C), ('matiere', M), ('vivant', V)):
        for c in l:
            if not image_ok(album, c): c.pop('img'); c.pop('cr', None); mauvaises[album] += 1
            if album == 'vivant' and c.get('im2') and not image_ok(album, {**c, 'img': c['im2']}):  # espèce proche montrée par une carte
                for k in ('im2', 'cr2', 'li'): c.pop(k, None)
    journal('mauvaises images retirées :', dict(mauvaises))
    images_especes(V)
    especes_proches(V)

    albums = {'decouvertes': D, 'savants': S, 'ciel': C, 'matiere': M, 'vivant': V}
    manque = total - sum(len(l) for l in albums.values())
    # remplaçantes : les plus lues d'abord
    f = f'{sortie}/remplacants.json'
    dispo = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    pris = {c.get('sc') for c in V} | {c['q'] for l in albums.values() for c in l}
    dispo = [c for c in dispo if c['sc'] not in pris and c['q'] not in pris and image_ok('vivant', c)]
    lectures = lire_qrank({c['q'] for c in dispo}) if dispo else {}
    for c in dispo:
        if lectures.get(c['q']): c['lu'] = lectures[c['q']]
        if c.get('fr') == c['sc']: c['fr'] = None
        if c.get('en') == c['sc']: c['en'] = None
        if (c.get('wf') or '').split(' (')[0] not in ('', c['sc']) and not c.get('fr'): c['fr'] = c['wf'].split(' (')[0]
    dispo.sort(key=lambda c: (not c['ext'], -(c.get('lu') or 0), c['q']))
    nouvelles = dispo[:manque]
    V += nouvelles
    journal(f'cartes retirées : {manque} ; remplaçantes : {len(nouvelles)} sur {len(dispo)} ; ex. {[c.get("fr") or c["sc"] for c in nouvelles[:15]]}')
    if len(nouvelles) < manque and not essai: raise SystemExit('pas assez de remplaçantes : rien n’est publié')

    # raretés : même règle qu'à la fabrication (lectures par an, sur tout le million)
    for l in albums.values():
        for c in l: c['score'] = celebrite(c, {c.get('qid') or c['q']: c['lu']} if c.get('lu') else {'-': 0})
    tous = sorted((c for l in albums.values() for c in l), key=lambda c: (-c['score'], c['q']))
    n_tous, bornes, cumul = len(tous), [], 0
    for r in range(9, -1, -1):
        cumul += RARETES[r] / 1e6 * n_tous
        bornes.append((r, round(cumul)))
    k = 0
    for rang, c in enumerate(tous):
        while rang >= bornes[k][1] and k < 9: k += 1
        c['r'] = bornes[k][0]
    ancien = json.load(open(f'{entree}/index.json', encoding='utf-8'))
    index = {**ancien, 'version': time.strftime('%Y-%m-%d-%H%M'), 'total': n_tous, 'raretes': RARETES, 'albums': {a: v for a, v in ancien['albums'].items() if a == 'elements'}}
    lignes = [f'Cartes NovaSTEM, vérifiées le {index["version"]} : {n_tous} cartes.\n', '| Album | Cartes | Vraie image | Image liée ou molécule | Retirées | Raretés, de Commune à Légendaire |', '|---|---|---|---|---|---|']
    for album in ('decouvertes', 'savants', 'vivant', 'ciel', 'matiere'):
        cartes = sorted(albums[album], key=lambda c: (-c['score'], c['q']))
        par_rarete = collections.defaultdict(list)
        for rang, c in enumerate(cartes):
            c['n'] = rang + 1
            par_rarete[c['r']].append(nettoyer({a: b for a, b in c.items() if a not in ('score', '_fixe', 'r')} | {'r': c['r']}))
        index['albums'][album] = {}
        for r, l in par_rarete.items():
            parts = [l[i:i + MORCEAU] for i in range(0, len(l), MORCEAU)]
            index['albums'][album][str(r)] = {'cartes': len(l), 'morceaux': len(parts)}
            for i, part in enumerate(parts):
                with gzip.open(f'{publie}/{album}-{r}-{i}.json.gz', 'wt', encoding='utf-8') as f: json.dump(part, f, ensure_ascii=False, separators=(',', ':'))
        im, li = sum(1 for c in cartes if c.get('img')), sum(1 for c in cartes if not c.get('img') and (c.get('im2') or c.get('mol')))
        lignes.append(f'| {album} | {len(cartes)} | {im / len(cartes):.1%} | {li / len(cartes):.1%} | {len(bilan[album])} | {" / ".join(str(len(par_rarete[r])) for r in range(10))} |')
    for f in glob.glob(f'{entree}/elements-*.json.gz'): open(f'{publie}/{os.path.basename(f)}', 'wb').write(open(f, 'rb').read())
    json.dump(index, open(f'{publie}/index.json', 'w', encoding='utf-8'), ensure_ascii=False)
    open(f'{publie}/../stats.md', 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')
    journal('\n'.join(lignes))
    for a, l in bilan.items(): journal(f'  retirées {a} :', ' ; '.join(map(str, l[:40])))


if __name__ == '__main__':
    if sys.argv[1] == 'remplacants': etape_remplacants(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'publier': etape_publier(sys.argv[2], sys.argv[3], sys.argv[4])
