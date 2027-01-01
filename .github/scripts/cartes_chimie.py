# Noms français des substances et des minéraux qui n'en ont qu'un en anglais (22/12/2026). Sans IA : les règles de la
# nomenclature (« methylbismuth dichloride » → « dichlorure de méthylbismuth », « sciadonic acid » → « acide
# sciadonique ») et de l'orthographe (accents, « -in » → « -ine »). Les codes (« LY392098 ») et la plupart des minéraux
# s'écrivent pareil dans les deux langues.
import re

ELEMENTS = dict(x.split('=') for x in '''hydrogen=hydrogène;helium=hélium;lithium=lithium;beryllium=béryllium;boron=bore;carbon=carbone;nitrogen=azote;oxygen=oxygène;fluorine=fluor;neon=néon;sodium=sodium;magnesium=magnésium;aluminium=aluminium;aluminum=aluminium;silicon=silicium;phosphorus=phosphore;sulfur=soufre;sulphur=soufre;chlorine=chlore;argon=argon;potassium=potassium;calcium=calcium;scandium=scandium;titanium=titane;vanadium=vanadium;chromium=chrome;manganese=manganèse;iron=fer;cobalt=cobalt;nickel=nickel;copper=cuivre;zinc=zinc;gallium=gallium;germanium=germanium;arsenic=arsenic;selenium=sélénium;bromine=brome;krypton=krypton;rubidium=rubidium;strontium=strontium;yttrium=yttrium;zirconium=zirconium;niobium=niobium;molybdenum=molybdène;technetium=technétium;ruthenium=ruthénium;rhodium=rhodium;palladium=palladium;silver=argent;cadmium=cadmium;indium=indium;tin=étain;antimony=antimoine;tellurium=tellure;iodine=iode;xenon=xénon;caesium=césium;cesium=césium;barium=baryum;lanthanum=lanthane;cerium=cérium;praseodymium=praséodyme;neodymium=néodyme;promethium=prométhium;samarium=samarium;europium=europium;gadolinium=gadolinium;terbium=terbium;dysprosium=dysprosium;holmium=holmium;erbium=erbium;thulium=thulium;ytterbium=ytterbium;lutetium=lutécium;hafnium=hafnium;tantalum=tantale;tungsten=tungstène;rhenium=rhénium;osmium=osmium;iridium=iridium;platinum=platine;gold=or;mercury=mercure;thallium=thallium;lead=plomb;bismuth=bismuth;polonium=polonium;astatine=astate;radon=radon;francium=francium;radium=radium;actinium=actinium;thorium=thorium;protactinium=protactinium;uranium=uranium;neptunium=neptunium;plutonium=plutonium;americium=américium;curium=curium;berkelium=berkélium;californium=californium;einsteinium=einsteinium;fermium=fermium;mendelevium=mendélévium;nobelium=nobélium;lawrencium=lawrencium;deuterium=deutérium;tritium=tritium;ammonium=ammonium'''.split(';'))

# anions en « -ide » : le nom français change ; ceux en « -ate » et « -ite » s'écrivent pareil, aux accents près
ANIONS = dict(x.split('=') for x in '''chloride=chlorure;fluoride=fluorure;bromide=bromure;iodide=iodure;astatide=astature;oxide=oxyde;sulfide=sulfure;sulphide=sulfure;hydride=hydrure;deuteride=deutérure;nitride=nitrure;carbide=carbure;phosphide=phosphure;selenide=séléniure;telluride=tellurure;polonide=poloniure;arsenide=arséniure;antimonide=antimoniure;bismuthide=bismuthure;boride=borure;silicide=siliciure;germanide=germaniure;stannide=stannure;aluminide=aluminure;gallide=galliure;cyanide=cyanure;isocyanide=isocyanure;peroxide=peroxyde;superoxide=superoxyde;hyperoxide=superoxyde;suboxide=sous-oxyde;hydroxide=hydroxyde;deuteroxide=deutéroxyde;azide=azoture;ozonide=ozonure;disulfide=disulfure;hydrosulfide=hydrosulfure;oxychloride=oxychlorure;oxyfluoride=oxyfluorure;oxybromide=oxybromure;oxyiodide=oxyiodure;oxysulfide=oxysulfure;oxyhydroxide=oxyhydroxyde;oxynitride=oxynitrure;hydrochloride=chlorhydrate;hydrobromide=bromhydrate;hydroiodide=iodhydrate;hydriodide=iodhydrate;hydrofluoride=fluorhydrate;acetylide=acétylure;fulleride=fullerure;auride=aurure;platinide=platinure;borohydride=borohydrure;borodeuteride=borodeutérure;methoxide=méthylate;ethoxide=éthylate;isopropoxide=isopropylate;propoxide=propylate;butoxide=butylate;tert-butoxide=tert-butylate;phenoxide=phénolate;amide=amidure;bifluoride=bifluorure;hydrogenselenide=hydrogénoséléniure;tetrahydroborate=tétrahydruroborate;nitrosyl=nitrosyle;pnictide=pnicture;chalcogenide=chalcogénure;halide=halogénure;tennesside=tennessure;ferricyanide=ferricyanure;ferrocyanide=ferrocyanure;selenocyanate=sélénocyanate;tungstenide=tungsténure;selenate=séléniate;arsenate=arséniate;tetroxide=tétraoxyde;tetraoxide=tétraoxyde;pentoxide=pentaoxyde;trioxide=trioxyde;monoxide=monoxyde;indide=indiure;thallide=thallure;plumbide=plombure;beryllide=béryllure;ruthenide=ruthéniure;metabisulfite=métabisulfite;nitrate=nitrate;hydrochlorate=chlorhydrate;mesylate=mésylate;besylate=bésylate;tosylate=tosylate;triflate=triflate;hydrate=hydrate;chelate=chélate;complex=complexe'''.split(';'))
PREFIXES = {'': '', 'mono': 'mono', 'hemi': 'hémi', 'sesqui': 'sesqui', 'di': 'di', 'bis': 'bis', 'tri': 'tri', 'tetra': 'tétra', 'tetr': 'tétr', 'penta': 'penta', 'pent': 'pent', 'docosa': 'docosa', 'icos': 'icos', 'heneicosa': 'hénicosa', 'hexa': 'hexa', 'hepta': 'hepta', 'hept': 'hept',
            'octa': 'octa', 'oct': 'oct', 'nona': 'nona', 'deca': 'déca', 'undeca': 'undéca', 'dodeca': 'dodéca', 'mon': 'mon', 'hex': 'hex', 'dec': 'déc', 'trideca': 'tridéca', 'octadeca': 'octadéca', 'icosa': 'icosa', 'hemihepta': 'hémihepta', 'hemipenta': 'hémipenta'}
_ANION = re.compile(r'^(' + '|'.join(sorted(PREFIXES, key=len, reverse=True)) + r')(' + '|'.join(sorted(ANIONS, key=len, reverse=True)) + r')$')

# mots entiers
MOTS = dict(x.split('=') for x in '''ester=ester;ether=éther;ketone=cétone;anhydride=anhydride;polymer=polymère;copolymer=copolymère;homopolymer=homopolymère;isomer=isomère;dimer=dimère;trimer=trimère;tetramer=tétramère;ion=ion;anion=anion;cation=cation;radical=radical;oil=huile;extract=extrait;protein=protéine;vaccine=vaccin;peptide=peptide;insulin=insuline;alpha=alpha;beta=bêta;gamma=gamma;delta=delta;epsilon=epsilon;zeta=zêta;eta=êta;theta=thêta;iota=iota;kappa=kappa;omega=oméga;human=humain;recombinant=recombinant;glycol=glycol;red=rouge;blue=bleu;green=vert;yellow=jaune;orange=orange;violet=violet;purple=violet;black=noir;white=blanc;brown=brun;pigment=pigment;solvent=solvant;water=eau;steel=acier;alloy=alliage;starch=amidon;gum=gomme;wax=cire;resin=résine;factor=facteur;toxin=toxine;venom=venin;starch=amidon;sugar=sucre;silica=silice;alumina=alumine;zirconia=zircone;glass=verre;caffeine=caféine;morphine=morphine;heroin=héroïne;cholesterol=cholestérol;testosterone=testostérone;estradiol=estradiol;estrone=estrone;glycerol=glycérol;glycerin=glycérine;ammonia=ammoniac;arsine=arsine;urea=urée;thiourea=thiourée;selenourea=sélénourée;methylurea=méthylurée;phenylurea=phénylurée;protoporphyrin=protoporphyrine;cobaltous=cobalteux;cobaltic=cobaltique;nickelous=nickeleux;manganous=manganeux;chromous=chromeux;chromic=chromique;cerous=céreux;ceric=cérique;thallous=thalleux;ferrous=ferreux;ferric=ferrique;cuprous=cuivreux;cupric=cuivrique;stannous=stanneux;stannic=stannique;mercuric=mercurique;mercurous=mercureux;plumbous=plombeux;sodium=sodium;vitamin=vitamine;lipid=lipide;steroid=stéroïde;mustard=moutarde;crown=couronne;alcohol=alcool;aldehyde=aldéhyde;dye=colorant;and=et;with=avec'''.split(';'))
_ADJ_FE = {'ferreux', 'ferrique', 'cuivreux', 'cuivrique', 'stanneux', 'stannique', 'mercurique', 'mercureux', 'plombeux', 'cobalteux', 'cobaltique', 'nickeleux', 'manganeux', 'chromeux', 'chromique', 'céreux', 'cérique', 'thalleux'}

# lettres → français, à l'intérieur d'un mot de chimie
_SUITES = [(r'sulph', 'sulf'), (r'deoxy', 'désoxy'), (r'oxy(?=$)', 'oxy'), (r'aluminum', 'aluminium'), (r'caesium|cesium', 'césium'), (r'choline', 'choline'), (r'quinone', 'quinone'),
           (r'stereo', 'stéréo'), (r'naphthal', 'naphtal'), (r'naphth', 'napht'), (r'phthal', 'phtal'), (r'phosphor', 'phosphor'), (r'^aether', 'éther'), (r'chole', 'cholé'), (r'coumar', 'coumar'),
           (r'estr(?=[aio])', 'estr'), (r'(?<=[a-z])aceous$', 'acé'), (r'xanthene', 'xanthène'), (r'thiourea$', 'thiourée'), (r'urea$', 'urée'), (r'boronate', 'boronate'), (r'steroid', 'stéroïd'), (r'heroin', 'héroïn'),
           (r'(?<=[aou])ic$', 'ïque'), (r'carbon$', 'carbone'), (r'silicon$', 'silicone'), (r'uracil$', 'uracile'), (r'selenate$', 'séléniate'), (r'arsenate$', 'arséniate'), (r'arsenate(?=$)', 'arséniate')]
_FINS = [(r'oin$', 'oïne'), (r'ein$', 'éine'), (r'(?<=[b-df-hj-np-tv-z])in$', 'ine'), (r'ain$', 'aïne'), (r'uin$', 'uine'), (r'(?<=[b-df-hj-np-tv-zou])id$', 'ide'), (r'oid$', 'oïde'), (r'yl$', 'yle'), (r'oyl$', 'oyle'), (r'(?<!t)hol$', 'hol'),
         (r'(?<!rs)(?<=[b-df-hj-np-tv-z])en$', 'ène'), (r'(?<=[lrt])an$', 'ane'), (r'(?<!se)(?<!fe)(?<=[a-z]{3}[tr])on$', 'one'), (r'chlor$', 'chlore'), (r'phos$', 'phos')]
_V = 'aeiouyéèêïœ'
GARDER = re.compile(r'^(?:[A-Z0-9][A-Z0-9αβγδ./+-]*|[a-z]|tert|sec|iso|cis|trans|meso|para|meta|ortho|syn|anti|exo|endo|scyllo|myo|rac|per|ent|epi|nor|bis|tris|seco|nido|closo|arachno|[ivx]+|von|mab)$')


def _accents(m):
    """Le « e » anglais devient « é » en fin de syllabe (« selegiline » → « sélégiline »), « è » avant un « e » muet."""
    r, n = [], len(m)
    for i, c in enumerate(m):
        if c != 'e' or i == n - 1: r.append(c); continue
        s = m[i + 1:]
        # « per- », et le « e » muet au milieu d'un nom : « hexanediol », « benzènesulfonate »
        if i == 1 and m.startswith(('perox', 'perac', 'period', 'perami')): r.append(c); continue
        if m[max(0, i - 2):i] in ('an', 'en', 'yn', 'in', 'on') and i > 3 and re.match(r'(?:di|tri|tetr|sulf|nitr|thi(?!a)|carb|bor|phos|sel|car|acet|malon|glyc|prop|but|hex|tellur|imin|amin)', s): r.append(c); continue
        if s[0] in 'ao': r.append('é')
        elif s[0] == 'i': r.append('é' if s[1:3] in ('n', 'ne', 'c', 'cq', 'qu', 'na', 'no') else c)
        elif s[0] in _V: r.append(c)
        elif re.match(r'(?:[bcdfgkptv][lr]|[cpt]h[lr]?|ph[lr]?|qu|[b-df-hj-np-tvz])e(?:$|s$|di|tri|tetr|sulf|nitr|thi|carb|bor|phos|sel|car|acet|malon|glyc|prop|but|hex|imin|amin)', s): r.append('è')
        elif re.match(r'(?:[bcdfgkptv][lr]|[cpt]h[lr]?|qu|[b-df-hj-np-tvz])[' + _V + ']', s): r.append('é')
        else: r.append(c)
    return ''.join(r)


_METAUX = re.compile(r'^(.*(?:yl|mono|di|tri|tetra|penta|hexa|hepta|octa|nona|deca|undeca|dodeca|icosa|ammine|amine|cyano|carbonyl|oxo|chloro|fluoro|bromo|iodo|xeno|nitrato))(' + '|'.join(
    k for k in sorted(ELEMENTS, key=len, reverse=True) if k != ELEMENTS[k] and k not in ('lead',)) + r'|lead)$')


def mot_chimie(m, fin=True, mineral=False):
    """Un seul mot de chimie, sans espace ni tiret ; [fin] : c'est la fin du nom d'une molécule."""
    bas = m.lower()
    if bas in ELEMENTS: return ELEMENTS[bas]
    if bas in MOTS and fin: return MOTS[bas]
    if GARDER.match(m) or re.search(r'\d', m) or re.search(r'[a-z][A-Z]|[A-Z]{2}', m): return m
    x = bas
    if mineral:
        x = re.sub(r'(?<=[aou])ite$', 'ïte', x)
        x = _accents(x)
        for a, b in (('^ferri', 'ferri'), ('^hemi', 'hémi'), ('^meta', 'méta'), ('^tetra', 'tétra'), ('^helio', 'hélio'), ('^pseudo', 'pseudo'), ('^magnesio', 'magnésio'), ('^hydroxyl', 'hydroxyl'), ('^selen', 'sélén'), ('^tellur', 'tellur'), ('^para', 'para')):
            x = re.sub(a, b, x)
        return x
    k = _METAUX.match(x)                    # « diphenylmercury » → « diphénylmercure », « diplatinum » → « diplatine »
    if k and x not in ('sulfuryl',): return (mot_chimie(k.group(1), False) if len(k.group(1)) > 3 else k.group(1)) + ELEMENTS[k.group(2)]
    for a, b in _SUITES: x = re.sub(a, b, x)
    if fin:
        for a, b in _FINS:
            y = re.sub(a, b, x)
            if y != x and not re.search(r'(?:mab|kin|stim|cept)$', x): x = y; break
    return _accents(x)


def _bloc(s, fin=True):
    """Un morceau sans espace, avec ses chiffres, tirets et parenthèses : « 2-(ethylamino)ethanol »."""
    morceaux = re.split(r"([^\W\d_]+)", s)
    lettres = [i for i in range(1, len(morceaux), 2)]
    for i in lettres:
        suite = ''.join(morceaux[i + 1:])
        # fin d'un nom : rien après, ou un numéro, ou une espace ; dans « (methyl)benzene », « methyl » n'est pas la fin
        der = not re.search(r'[^\W\d_]{2}', suite) and not re.match(r'\)(?=\w)', suite)
        m = morceaux[i]
        if m.lower() in ('beta', 'zeta', 'eta', 'theta', 'omega'): morceaux[i] = {'beta': 'bêta', 'zeta': 'zêta', 'eta': 'êta', 'theta': 'thêta', 'omega': 'oméga'}[m.lower()]; continue
        if m.lower() in ('one', 'ol', 'al', 'amine', 'amide', 'diol', 'dione', 'triol', 'yl', 'thiol', 'oic') and i > 1: morceaux[i] = {'yl': 'yle', 'oic': 'oïque'}.get(m.lower(), m.lower()) if der else m.lower(); continue
        morceaux[i] = mot_chimie(m, der and fin)
    return ''.join(morceaux)


def _de(x):
    return ("d’" if re.match(r"[^\w]*(?:[aeiouyéèêhAEIOUÉÈ])", x) and not re.match(r'(?:huit|halo)', x, re.I) else 'de ') + x


def _anion(mot):
    m = _ANION.match(mot.lower())
    if m: return PREFIXES[m.group(1)] + ANIONS[m.group(2)]
    m = re.match(r'^((?:hydrogen|dihydrogen|bi)?)([a-z-]*(?:ate|ite))$', mot.lower())
    if m and len(mot) > 5:
        return {'': '', 'hydrogen': 'hydrogéno', 'dihydrogen': 'dihydrogéno', 'bi': 'bi'}[m.group(1)] + mot_chimie(m.group(2))
    m = re.match(r'^(.+?)(' + '|'.join(x for x in ANIONS if len(x) > 4 and x != 'amide') + r')$', mot.lower())
    if m and re.match(r'^[a-z-]+$', m.group(1)): return _accents(m.group(1)) + ANIONS[m.group(2)]
    return None


_CHARGE = re.compile(r'^(.*?)(\((?:[IVX,/]+|\d[+-]?|[+-])\))?$')


def _cation(mot):
    base, charge = _CHARGE.match(mot).groups()
    return _bloc(base) + (charge or '')


def nom_mineral(en):
    """Les noms officiels des minéraux sont les mêmes partout ; le français ajoute un tréma et quelques accents."""
    if not re.match(r"^[^\s]+ite(?:-\([^)]*\)|-[A-Z0-9]\w*)?$", en): return None
    m = re.match(r'^(.*?ite)(.*)$', en)
    return '-'.join(mot_chimie(x, mineral=True) for x in m.group(1).split('-')) + m.group(2)


COULEURS = {'red': 'rouge', 'blue': 'bleu', 'green': 'vert', 'yellow': 'jaune', 'orange': 'orange', 'violet': 'violet', 'black': 'noir', 'brown': 'brun', 'white': 'blanc', 'purple': 'pourpre', 'scarlet': 'écarlate'}
FAMILLES = {'acid': 'acide', 'basic': 'basique', 'direct': 'direct', 'food': 'alimentaire', 'reactive': 'réactif', 'disperse': 'dispersé', 'vat': 'de cuve', 'solvent': 'solvant', 'mordant': 'à mordant'}
PIERRES = {'diamond': 'diamant', 'diamonds': 'diamants', 'ruby': 'rubis', 'sapphire': 'saphir', 'emerald': 'émeraude', 'pearl': 'perle', 'spinel': 'spinelle', 'opal': 'opale', 'topaz': 'topaze'}
_C = '(' + '|'.join(COULEURS) + ')'


def _tournures(s):
    """Les expressions toutes faites : pierres célèbres, colorants numérotés, sels, bases libres, réactifs…"""
    m = re.match(r'^(?:The )?(.+?) (' + '|'.join(PIERRES) + ')$', s, re.I)
    if m and m.group(1)[0].isupper():
        n = m.group(1)
        k = re.match(r"^(.+?)[’']s$", n)
        if k: return PIERRES[m.group(2).lower()].capitalize() + ' ' + _de(k.group(1))
        k = re.match(r'^(.*?) ?(Blue|Red|Pink|Yellow|White|Green)$', n)
        if k and k.group(1): return (PIERRES[m.group(2).lower()] + ' ' + {'Pink': 'rose'}.get(k.group(2), COULEURS.get(k.group(2).lower()))).capitalize() + ' ' + k.group(1)
        return PIERRES[m.group(2).lower()].capitalize() + ' ' + n
    m = re.match(r'^(C\.?I\.? )?(' + '|'.join(FAMILLES) + ') ' + _C + r' (\d.*)$', s, re.I)
    if m:
        t = (m.group(1) or '') + COULEURS[m.group(3).lower()] + ' ' + FAMILLES[m.group(2).lower()] + ' ' + m.group(4)
        return re.sub(r', (\w+) salt$', lambda k: ', sel de ' + mot_chimie(k.group(1)), t)
    m = re.match(r'^pigment ' + _C + r' (\d.*)$', s, re.I)
    if m: return 'pigment ' + COULEURS[m.group(1).lower()] + ' ' + m.group(2)
    m = re.match(r'^(\S+) ' + _C + r'( [A-Z0-9]{1,3})?$', s, re.I)
    if m and re.search(r'(?:ol|yl|yne|ine|ene|eosin|cresol|phthalein)$', m.group(1)): return COULEURS[m.group(2).lower()] + ' ' + _de(_bloc(m.group(1))) + (m.group(3) or '')
    m = re.match(r'^(.+) free (base|acid)$', s, re.I)
    if m: return (nom_chimie(m.group(1)) or m.group(1)) + (' (base libre)' if m.group(2) == 'base' else ' (acide libre)')
    m = re.match(r'^compound (.+)$', s, re.I)
    if m: return 'composé ' + m.group(1)
    m = re.match(r"^(.+?)(?:['’]s?)? (reagent|catalyst|salt|base|acid)$", s, re.I)
    if m and m.group(1)[0].isupper() and re.search(r"['’]s? ", s) or m and m.group(2).lower() in ('reagent', 'catalyst') and ' ' not in m.group(1):
        return {'reagent': 'réactif', 'catalyst': 'catalyseur', 'salt': 'sel', 'base': 'base', 'acid': 'acide'}[m.group(2).lower()] + ' ' + _de(m.group(1))
    m = re.match(r"^(\S+) (agonist|antagonist|inhibitor|inhibitors|activator)(?: (\S+))?$", s, re.I)
    if m:
        f = {'agonist': 'agoniste', 'antagonist': 'antagoniste', 'inhibitor': 'inhibiteur', 'inhibitors': 'inhibiteurs', 'activator': 'activateur'}[m.group(2).lower()]
        return f + ' ' + _de(m.group(1)) + (' ' + m.group(3) if m.group(3) else '')
    # « …ic acid, barium salt (1:1) », « … disodium salt »
    m = re.match(r'^(.*?acid.*?|.+?),? ((?:mono|di|tri|tetra|penta|hexa)?(?:' + '|'.join(ELEMENTS) + r'|tetraethylammonium)(?:\([^)]*\))?)( hydrogen)? salt ?(hydrate)?(\(\d:\d\))?$', s, re.I)
    if m and len(m.group(1)) > 3 and "'s" not in m.group(1):
        t = nom_chimie(m.group(1))
        return t and t + ', sel ' + _de(_cation(m.group(2))) + (' hydraté' if m.group(4) else '') + (' ' + m.group(5) if m.group(5) else '')
    m = re.match(r'^basic (.+)$', s, re.I)
    if m:
        t = nom_chimie(m.group(1))
        if t and ' ' in t: a, b = t.split(' ', 1); return a + ' basique ' + b
    m = re.match(r'^(cyclic|topical|conjugated|native|amorphous|protonated|recombinant|crystalline|deuterated) (.+)$', s, re.I)
    if m:
        t = nom_chimie(m.group(2))
        if t: return t + ' ' + {'cyclic': 'cyclique', 'topical': 'en crème', 'conjugated': 'conjugué', 'native': 'natif', 'amorphous': 'amorphe', 'protonated': 'protoné', 'recombinant': 'recombinant', 'crystalline': 'cristallin', 'deuterated': 'deutéré'}[m.group(1).lower()]
    m = re.match(r"^([A-Z][\w-]+)['’]s ([a-z]\w+)$", s)
    if m: return _bloc(m.group(2)) + ' ' + _de(m.group(1))
    m = re.match(r'^([a-z]{4,}ic) ([a-z]\S+)$', s, re.I)      # « stearic monoethanolamide »
    if m and not _anion(m.group(2)) and m.group(2).lower() not in ('anhydride', 'acid'): return _bloc(m.group(2)) + ' ' + nom_chimie(m.group(1) + ' acid')[6:]
    m = re.match(r'^([^,]+(?:ide|ate|ine|ene|ane|one|ol)), (\S+-)$', s)      # noms à l'envers : « benzoyl chloride, 4-bromo- »
    if m: return (nom_chimie(m.group(1)) or m.group(1)) + ', ' + _bloc(m.group(2), fin=False)
    if re.match(r'^(?:[A-Z][a-z]{0,2}|[A-Z]+[a-z]?)[ -]?[A-Z]*\d[\w./-]*$', s) or re.match(r'^\S*[α-ω]\S*$', s) and len(s) < 6: return s      # un code
    # la formule entre parenthèses : « Cerium nitride (CeN) »
    m = re.match(r'^(.+ide) (\((?:[A-Z][a-z]?\d*)+\)|\([\d/]+\))$', s)
    if m:
        t = nom_chimie(m.group(1))
        return t and t + ' ' + m.group(2)
    return None


_RESTES = {'oxide': 'oxyde', 'chloride': 'chlorure', 'fluoride': 'fluorure', 'bromide': 'bromure', 'iodide': 'iodure', 'acid': 'acide', 'with': 'avec', 'and': 'et', 'of': 'de', 'cyclic': 'cyclique', 'ferric': 'ferrique'}
_RESTES_RE = re.compile(r'(?<![a-zà-ÿ])(' + '|'.join(_RESTES) + r')(?![a-zà-ÿ])')


def nom_chimie(en):
    """Nom français d'une substance. None : à traduire à la main (mot anglais ordinaire)."""
    m = re.match(r'^(.+) ion$', en)
    if m and ' ' not in m.group(1): return 'ion ' + (_anion(m.group(1)) or _nom_chimie(m.group(1)) or m.group(1))
    t = _nom_chimie(en)
    return t and _RESTES_RE.sub(lambda m: _RESTES[m.group(1)], t)


def _nom_chimie(en):
    """Nom français d'une substance. None : à traduire à la main (mot anglais ordinaire)."""
    s = re.sub(r'\s+', ' ', en.strip()).replace('( ', '(').replace('′', "'")
    t = _tournures(s)
    if t: return t
    if ' / ' in s: return ' / '.join(nom_chimie(x) or x for x in s.split(' / '))
    # « … acid » et ses dérivés
    m = re.match(r'^(.*?)\b([^\s]*?)(ic|ous) acid(?:( .*|,.*))?$', s, re.I)
    if m and m.group(2):
        avant, tige, genre, suite = m.groups()
        tige = tige[:-1] + 'o' if False else tige
        adj = _bloc(tige + 'a', fin=False)[:-1] if not re.search(r'\d$', tige) else tige
        adj += ('ïque' if re.search(r'[aou]$', adj) else 'ique') if genre.lower() == 'ic' else 'eux'
        adj = adj.replace('sulfurique', 'sulfurique')
        a = 'acide ' + ((_bloc(avant.strip()) + ' ') if avant.strip() else '') + adj
        if not suite: return a
        if suite[0] == ',': return a + ', ' + _bloc(suite[1:].strip())
        suite = suite.strip()
        su = suite.split(' ')
        if len(su) == 1 and _anion(su[0]): return _anion(su[0]) + ' de l’' + a
        reste = {'ester': 'ester de l’' + a, 'amide': 'amide de l’' + a, 'anhydride': 'anhydride de l’' + a, 'hydrazide': 'hydrazide de l’' + a}.get(suite.lower())
        if reste: return reste
        n = re.match(r'^(.+) ester$', suite)
        if n: return 'ester ' + ' '.join(_bloc(x) for x in n.group(1).split(' ')) + ' de l’' + a
        return a + ' ' + ' '.join(_bloc(x) for x in su)
    mots = s.split(' ')
    dernier = mots[-1]
    if len(mots) == 1: return _bloc(s)
    if dernier.lower() == 'anhydride' and mots[-2].endswith('ic'):
        return 'anhydride ' + ' et '.join(nom_chimie(x + ' acid')[6:] for x in mots[:-1] if x != 'and')
    # « butyl glycidyl ether », « cetyl alcohol », « diamyl ketone »
    if dernier.lower() in ('ether', 'thioether', 'diether') and all(re.search(r'yl$', x) for x in mots[:-1]):
        noms = [_bloc(x) for x in mots[:-1]]
        return MOTS.get(dernier.lower(), _bloc(dernier)) + ' ' + ' et '.join(_de(x) for x in noms)
    if dernier.lower() == 'alcohol' and len(mots) == 2 and mots[0].endswith('yl'): return 'alcool ' + _bloc(mots[0], fin=False) + 'ique'
    if dernier.lower() in ('ketone', 'sulfone', 'sulfoxide', 'peroxide', 'disulfide') and all(x.endswith('yl') for x in mots[:-1]) and dernier.lower() in ('ketone', 'sulfone', 'sulfoxide'):
        f = {'ketone': 'cétone', 'sulfone': 'sulfone', 'sulfoxide': 'sulfoxyde'}[dernier.lower()]
        return f + ' ' + ' et '.join(_de(_bloc(x)) for x in mots[:-1])
    # hydrates et chlorhydrates à la fin : « … hydrochloride monohydrate »
    m = re.match(r'^(.+) ((?:mono|hemi|sesqui|di|tri|tetra|penta|hexa|hepta|octa|nona|deca|dodeca|hemihepta|hemipenta)?hydrate|anhydrous|hydrated)$', s, re.I)
    if m:
        t = nom_chimie(m.group(1))
        f = m.group(2).lower()
        return t and t + ' ' + ('anhydre' if f == 'anhydrous' else 'hydraté' if f == 'hydrated' else (_anion(f) or 'hydrate')[:-1] + 'é')
    # sels : « sodium hydrogen carbonate », « potassium tetracyanoplatinate », « thorium diselenide »
    charge = re.match(r'^(.+?)(\([^)]*\))$', dernier)
    a = _anion(charge.group(1)) if charge else _anion(dernier)
    if a:
        reste = mots[:-1]
        if charge: a += charge.group(2)
        if len(reste) > 1 and reste[-1].lower() in ('hydrogen', 'dihydrogen', 'monohydrogen'): a = {'hydrogen': 'hydrogéno', 'dihydrogen': 'dihydrogéno', 'monohydrogen': 'monohydrogéno'}[reste.pop().lower()] + a
        if len(reste) > 1 and reste[-1].lower() in ('oxide', 'hydroxide', 'fluoride', 'chloride', 'bromide', 'iodide', 'sulfide', 'nitride', 'nitrate', 'sulfate', 'phosphate', 'carbonate') and _anion(reste[-1]):
            a = _anion(reste.pop()) + '-' + a
        if len(reste) == 1 and reste[0].lower() in MOTS and MOTS[reste[0].lower()] in _ADJ_FE: return a + ' ' + MOTS[reste[0].lower()]
        if any(re.search(r'(?:ate|ide|ite)$', x) and x.lower() not in ('amide',) for x in reste[:-1]): return None
        noms = [_cation(x) for x in reste]
        # une seule molécule en plusieurs mots (« vitamin K chloride ») : on ne met « et » qu'entre métaux ou radicaux
        lies = all(re.sub(r'\(.*', '', x).lower() in ELEMENTS or x.endswith(('yl', 'ium')) for x in reste)
        return a + ' ' + (' et '.join(_de(x) for x in noms) if lies else _de(' '.join(noms)))
    # « methyl 3,4-dihydroxybenzoate », « glyceryl 1,3-diacetate »
    if re.search(r'(?:ate|ite|ide)$', dernier) and all(re.search(r'yl$', x) for x in mots[:-1]):
        return _bloc(dernier) + ' ' + ' et '.join(_de(_bloc(x)) for x in mots[:-1])
    r = [MOTS.get(x.lower()) or _bloc(x) for x in mots]
    return ' '.join(r)
