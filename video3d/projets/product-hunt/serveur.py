import json,gzip,re,os,sys
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qsl
S='/home/claude/novastem-suivi/sauvegardes/2026-12-27/'
T={t:json.load(gzip.open(S+t+'.json.gz')) for t in ('advances','upcoming_events')}
CAP=sys.argv[2] if len(sys.argv)>2 else ''
if CAP: T={k:[l for l in v if str(l.get('created_at') or '')[:19]<=CAP and str(l.get('published_at') or '')[:19]<=CAP] for k,v in T.items()}
for l in T['advances']:
    if 'inaturalist' not in (l.get('image_url') or ''): l['image_url']=None
R='/tmp/essai/publie'
def val(l,c):
    m=re.match(r"(\w+)((?:->>?\w+)*)$",c); v=l.get(m[1])
    for op,k in re.findall(r'(->>?)(\w+)',m[2]):
        v=(v[int(k)] if isinstance(v,list) and k.isdigit() and int(k)<len(v) else (v or {}).get(k) if not isinstance(v,list) else None)
        if op=='->>' and isinstance(v,(dict,list)): v=json.dumps(v,ensure_ascii=False)
    return v
def cond(l,c,e):
    neg=False
    op,_,x=e.partition('.')
    v=val(l,c); s='' if v is None else str(v)
    if op=='eq': return s==x
    if op=='neq': return s!=x
    if op=='gte': return s>=x
    if op=='in': return s in x.strip('()').split(',')
    if op=='ilike': return re.search('.*'.join(map(re.escape,x.strip('*').split('*'))),s,re.I) is not None
    raise ValueError(op)
def split(s):
    o,d,c=[],0,''
    for ch in s:
        if ch==',' and d==0: o.append(c); c=''; continue
        d+=(ch=='(')-(ch==')'); c+=ch
    return o+[c]
def logique(l,s):
    m=re.match(r'^(or|and)\((.*)\)$',s)
    if m: return (any if m[1]=='or' else all)(logique(l,x) for x in split(m[2]))
    m=re.match(r'^(\w+(?:->>?\w+)*)\.(.*)$',s); return cond(l,m[1],m[2])
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=R,**k)
    def log_message(s,*a): pass
    def do_POST(s): s.rfile.read(int(s.headers.get('content-length',0))); s.send_response(201); s.end_headers()
    def do_GET(s):
        u=urlparse(s.path)
        if not u.path.startswith('/rest/v1/'): return super().do_GET()
        q=dict(parse_qsl(u.query)); L=T[u.path.split('/')[-1]]
        for k,v in q.items():
            if k in('select','order','limit','offset'): continue
            L=[l for l in L if (logique(l,'and'+v) if k=='and' else cond(l,k,v))]
        for o in reversed((q.get('order')or'').split(',')):
            if o: c,_,d=o.partition('.'); L=sorted(L,key=lambda l:(val(l,c) is not None,val(l,c)),reverse=d=='desc')
        L=L[int(q.get('offset',0)):][:int(q.get('limit',1000))]
        if q.get('select','*')!='*':
            cs=[(c.split(':')+[c])[:2] if ':' in c else (c,c) for c in q['select'].split(',')]
            L=[{a:val(l,c) for a,c in cs} for l in L]
        b=json.dumps(L).encode(); s.send_response(200); s.send_header('content-type','application/json'); s.end_headers(); s.wfile.write(b)
ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8123),H).serve_forever()
