import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cartes_enrichir as ce, cartes_images as ci
Q=ce.QLEVER
def t(n,q,url=Q,k=12):
    ce.QLEVER=url
    try: r=ce.qlever(q)
    finally: ce.QLEVER=Q
    print('==',n,len(r or []));[print('  ',str(x)[:300]) for x in (r or [])[:k]]
    return r
C=ci.COMMONS
t('predicats','SELECT ?m ?p ?o WHERE { ?m wdt:P180 wd:Q937 . ?m ?p ?o } LIMIT 25',C,25)
t('p180','SELECT (COUNT(*) AS ?n) WHERE { ?m wdt:P180 ?d }',C)
t('p180b','SELECT ?p (COUNT(*) AS ?n) WHERE { ?m ?p wd:Q937 } GROUP BY ?p LIMIT 20',C)
v='VALUES ?i { wd:Q937 wd:Q7186 wd:Q1035 }'
t('liee',ci.LIEE.format(ids='wd:Q937 wd:Q7186',chemin='wdt:P108'))
t('smiles',ci.SMILES.format(ids='wd:Q18216 wd:Q60235 wd:Q283'))
t('pos',ci.POSITION.format(ids='wd:Q2469 wd:Q3427 wd:Q13034 wd:Q12630'))
t('unites','SELECT ?u (COUNT(*) AS ?n) WHERE { ?i p:P6257/psv:P6257 ?a . ?a wikibase:quantityUnit ?u } GROUP BY ?u')
g=ci.photos_du_ciel({'Q2469','Q3427','Q13034','Q12630','Q5095088','Q1194554','Q4055','Q14390'},{})
for k,x in g.items(): print(k,x)
os.makedirs('images',exist_ok=True)
import urllib.request
for k,x in g.items():
    try: open(f'images/{k}.jpg','wb').write(urllib.request.urlopen(x[0],timeout=60).read())
    except Exception as e: print(k,e)
