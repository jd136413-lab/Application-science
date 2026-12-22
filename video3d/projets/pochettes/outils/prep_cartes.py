# choisit les cartes de la vidéo (vraies cartes de la Release), télécharge les photos, écrit lib/film_cartes.dart
import gzip,json,os,re,subprocess,random,concurrent.futures as cf
random.seed(11)
def lire(a,r,j=0):
    L=json.loads(gzip.open(f'cartes_toutes/{a}-{r}-{j}.json.gz').read())
    for c in L: c['r']=r;c['a']=a
    return L
T={(a,r):lire(a,r) for a in('vivant','ciel','matiere') for r in range(10)}
def ch(a,r,nom):
    for j in range(8):
        try: L=T[a,r] if j==0 else lire(a,r,j)
        except FileNotFoundError: break
        for c in L:
            if c.get('fr')==nom: return c
    raise KeyError((a,r,nom))
el=[c for c in json.loads(gzip.open('cartes_toutes/elements-10-0.json.gz').read())]
for c in el: c['r']=10;c['a']='elements'
OR=[c for c in el if c['z']==79][0]
hero=dict(
 paquet=[ch('vivant',0,'Barbican à poitrine rouge'),ch('matiere',3,'Malvidine'),ch('ciel',3,'Galaxie du Kraken'),ch('vivant',6,'Poisson mandarin'),ch('vivant',8,'Dragon bleu pélagique')],
 raretes=[ch('vivant',0,'Barbican à poitrine rouge'),ch('vivant',1,'Cabézon de Carabaya'),ch('vivant',2,'Crabe porte-oursins'),ch('vivant',3,'Tétra de Colombie'),ch('vivant',4,'Crabe d’Halloween'),ch('vivant',5,'Flamant des Andes'),ch('vivant',6,'Dendrobate fraise'),ch('vivant',7,'Quetzal resplendissant'),ch('vivant',8,'Dragon bleu pélagique'),ch('vivant',9,"Grand-duc d'Europe"),OR])
bons="Aves Mammalia Insecta Amphibia Reptilia Actinopterygii Arachnida Mollusca Plantae Fungi".split()
V=[c for r in (9,8,7,6,5,4) for c in T['vivant',r] if 'inat' in (c.get('img')or'') and c.get('fr') and c.get('en',c.get('we')) and c.get('g') in bons and re.search(r'photos/\d+',c['img']) and not c.get('ext')]
evite={'Humain','Vampire commun','Puce du chat','Varroa','Ver du cœur','Anophthalmus hitleri','Blatte orientale','Mygale à chaussette','Tégénaire des murs'}
V=[c for c in V if c['fr'] not in evite and c.get('g')!='Arachnida']
ani=[c for c in V if c['g'] not in('Plantae','Fungi')]; pl=[c for c in V if c['g'] in('Plantae','Fungi')]
mur=random.sample([c for c in ani if c['r']>=6],58)+random.sample([c for c in ani if c['r']<6],26)+random.sample(pl,14)
mur+=random.sample([c for c in T['matiere',5]+T['matiere',4]+T['matiere',8] if c.get('mol') and not c.get('img') and len(c.get('fr')or'x'*99)<14],14)
mur+=random.sample([c for r in(3,4,5) for c in T['ciel',r] if not c.get('img') and not c.get('im2') and c.get('fr') and c.get('t') in('Galaxie','Exoplanète','Comète','Étoile','Astéroïde','Supernova','Pulsar') and len(c['fr'])<20],16)
mur+=random.sample([c for c in el if c['z'] in(1,2,6,8,10,13,14,22,26,28,29,47,50,74,78,80,92,94)],16)
random.shuffle(mur); hero['mur']=mur; print(len(mur))
def nid(c):
    m=re.search(r'photos/(\d+)',c.get('img')or''); return m[1] if m else None
gros={nid(c) for c in hero['paquet']+hero['raretes']}-{None}
def tel(x):
    n,u,g=x; f=f'photos/{n}.jpg'
    if os.path.exists(f): return
    subprocess.run(['curl','-sL','-m','60',re.sub(r'/(original|large|medium|small|square)\.','/'+('original' if g else 'large')+'.',u),'-o',f])
    subprocess.run(['convert',f,'-auto-orient','-resize','1500x1500>' if g else '640x640>','-quality','92',f])
os.makedirs('photos',exist_ok=True)
todo={nid(c):(nid(c),c['img'],nid(c) in gros) for c in hero['paquet']+hero['raretes']+mur if nid(c)}
with cf.ThreadPoolExecutor(8) as e: list(e.map(tel,todo.values()))
def d(c): return {'a':c['a'],'r':c['r'],'d':{k:v for k,v in c.items() if k not in('a','r')}}
open('src/app/lib/film_cartes.dart','w').write("const String jsonCartes = r'''"+json.dumps({k:[d(c) for c in v] for k,v in hero.items()},ensure_ascii=False)+"''';\n")
json.dump(hero,open('hero.json','w'),ensure_ascii=False)
