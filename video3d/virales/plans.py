import json,sys,re
f,N=sys.argv[1],int(sys.argv[2]);s=open(f'vi/{f}.py').read();i=s.index('COUPES = dict(');j=s.index('))',i)+2;C=eval(s[i+9:j])
L=[];K=list(C.items())
for q,(k,(a,b)) in enumerate(K):
    d=round(a*30);e=round(b*30) if q<len(K)-1 else N
    L.append(dict(scene=k,debut=d,n=e-d,duree=round((e-d)/30,3),poids=1))
json.dump(dict(film=f,images=N,res=70,ech=12,plans=L),open(f'vi/{f}.json','w'),indent=1);print(sum(p['n'] for p in L),N)
