# découpe la prise FR n° 1 et pose chaque morceau à sa place : voix_fr.wav + mots.json (temps vidéo)
import json,re,numpy as np,soundfile as sf
V='/home/claude/v/';x,sr=sf.read(V+'voix/prise1/fr.wav')
W=json.load(open(V+'voix/prise1/fr.mots.json'))
# [début, fin dans la prise, place dans la vidéo, texte affiché]
P=[(5.88,6.68,.12,"Dans cette pochette,"),(6.92,9.24,.98,"il y a peut-être un dragon. Un vrai !"),(9.62,10.30,3.36,"On l’ouvre ?"),
(10.66,11.32,5.50,"Un oiseau."),(11.83,12.75,6.88,"Une molécule."),(13.30,14.36,8.22,"Une galaxie."),(14.82,17.30,9.35,"Ici, toutes les cartes existent pour de vrai."),
(17.58,19.30,12.10,"Et la dernière..."),(20.12,21.50,14.62,"Le dragon bleu !"),(23.03,25.80,16.15,"3 centimètres, et il vole le venin de ses proies."),
(26.04,28.30,19.20,"Il y a un million de cartes à collectionner."),(28.37,29.33,21.95,"De la plus commune,"),(29.36,30.98,23.92,"à la Supernova."),
(31.32,34.10,26.35,"Une nouvelle pochette toutes les 6 heures, et c’est gratuit."),(34.25,36.25,29.0,"Cherche NovaSTEM sur Google Play."),(36.78,37.20,31.05,"Et toi,"),(37.54,38.45,31.48,"tu vas tomber sur quoi ?")]
D=32.6;y=np.zeros(int(D*sr)+sr)
M=[]
for a,b,t,txt in P:
    s=x[int(a*sr):int(b*sr)].copy();n=int(.012*sr);s[:n]*=np.linspace(0,1,n);n=int(.04*sr);s[-n:]*=np.linspace(1,0,n)
    i=int(t*sr);y[i:i+len(s)]+=s
    m=[]
    for w in W:
        if not(a-.45<=w['de']<b-.12) or (w['de']<a-.1 and w['a']<a+.2) or w['mot'] in '!?':continue
        if w['mot'][0] in "'-" and m: continue
        if m and m[-1]['mot'] in('l','c') : continue
        m.append(w)
    aff=[z for z in re.sub(r'\s+([!?])',chr(160)+r'\1',txt).split(' ')]
    if len(aff)!=len(m):print('!!',txt,len(aff),[w['mot'] for w in m])
    H={'Dans cette pochette,':[.12,.28,.46]}.get(txt)
    mm=[(d,round(max(0,w['de']-a)+t,3)) for d,w in zip(aff,m)]
    if H:mm=list(zip(aff,H))
    if 'gratuit' in txt:mm.append(('gratuit.',28.47))
    M.append(dict(t=t,f=round(t+b-a,3),texte=txt,mots=mm))
y=y[:int(D*sr)];rms=np.sqrt(np.mean(y[np.abs(y)>.01]**2));print('sr',sr,'rms',rms,'crête',abs(y).max())
sf.write(V+'voix/fr.wav',y,sr);json.dump(M,open(V+'voix/fr.json','w'),ensure_ascii=False,indent=0)
for m in M:print(m['t'],m['f'],m['texte'],m['mots'])
e=lambda t:20*np.log10(np.sqrt(np.mean(x[int((t-.02)*sr):int((t+.02)*sr)]**2))+1e-6)
print([ (round(t,2),round(e(t),1)) for t in np.arange(28.1,28.45,.04)]);print([ (round(t,2),round(e(t),1)) for t in np.arange(29.25,29.6,.03)])
