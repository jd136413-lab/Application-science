# voix anglaise (prise 3) : morceaux légèrement accélérés, posés dans la vidéo anglaise (une mesure de plus que la française)
import json,subprocess,numpy as np,soundfile as sf
V='/home/claude/v/';x,sr=sf.read(V+'voix/prise3/en.wav');W=json.load(open(V+'voix/prise3/en.mots.json'))
# clé, début, fin, vitesse, place, mots affichés [mot, heure dans la prise]
P=[('h',.24,1.0,1.15,.05,[('There',.26),('might',.60)]),('h',1.15,4.58,1.15,.71,[('be',1.17),('A DRAGON',1.50),('in',2.28),('this',2.52),('pack.',2.80)]),
('o',4.89,6.30,1.12,3.72,[]),
('s',6.59,6.79,1,5.33,[('A',6.6)]),('s',7.33,7.80,1,5.56,[('bird.',7.36)]),
('s',8.41,9.50,1.05,6.80,[('A',8.42),('molecule.',8.60)]),('s',10.02,10.27,1,8.12,[('A',10.03)]),('s',10.50,11.68,1.05,8.36,[('galaxy.',10.54)]),
('s',11.85,14.72,1.10,9.50,[('Every',11.88),('single',12.28),('card',12.80),('here',13.24),('is',13.54),('real.',13.94)]),
('s',15.07,16.15,1,12.40,[('And',15.09),('the',15.25),('last',15.40),('one...',15.72)]),
('s',16.83,18.90,1.08,14.55,[('The',16.86),('blue',17.10),('dragon!',17.98)]),
('s',19.40,23.63,1.0,16.42,[('Barely',19.43),('over',19.70),('an',20.0),('inch',20.38),('long,',20.66),('and',21.0),('it',21.38),('steals',21.5),('venom',22.04),('from',22.5),('its',22.76),('prey.',22.88)]),
('s',23.99,26.96,1.08,20.95,[('There',24.02),('are',24.18),('one',24.40),('million',24.82),('cards',25.58),('to',26.04),('collect.',26.28)]),
('s',27.15,28.25,1,23.75,[('From',27.18),('the',27.30),('most',27.42),('common,',27.70)]),('s',28.40,29.83,1,25.94,[('to',28.43),('Supernova.',28.60)]),
('s',30.09,33.30,1.10,28.12,[('A',30.12),('new',30.22),('pack',30.42),('every',31.0),('6',31.30),('hours,',31.64),('and',32.1),('it’s',32.28),('free.',32.48)]),
('s',33.51,35.72,1.15,30.92,[('Search',33.54),('NovaSTEM',33.74),('on',34.58),('Google',34.78),('Play.',35.08)]),
('f',36.24,36.80,1.12,32.86,[('So,',36.28)]),('f',36.97,38.14,1.12,33.36,[('what',37.0),('will',37.16),('YOU GET?',37.32)])]
D=34.4;y=np.zeros(int(D*sr)+2*sr);S=[]
for c,a,b,v,t,m in P:
    s=x[int(a*sr):int(b*sr)].copy();n=int(.012*sr);s[:n]*=np.linspace(0,1,n);n=int(.03*sr);s[-n:]*=np.linspace(1,0,n)
    if v!=1:
        sf.write('/tmp/s.wav',s,sr);subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/s.wav','-af',f'rubberband=tempo={v}:pitchq=quality','/tmp/o.wav'],check=True);s,q=sf.read('/tmp/o.wav');assert q==sr
    i=int(t*sr);y[i:i+len(s)]+=s;f=t+(b-a)/v;w=[(d,round(t+(h-a)/v,3)) for d,h in m]
    if c=='s' and S and S[-1]['cle']=='s' and S[-1]['mots'][-1][0] in('A',): S[-1]['mots']+=w;S[-1]['f']=round(f,3)
    elif c in 'hf' and S and S[-1]['cle']==c: S[-1]['mots']+=w;S[-1]['f']=round(f,3)
    else: S.append(dict(cle=c,t=round(t,3),f=round(f,3),mots=w))
sf.write(V+'voix/en.wav',y[:int(D*sr)],sr);json.dump(S,open(V+'voix/en.json','w'),ensure_ascii=False,indent=0)
for k,s in enumerate(S):print(k,s['cle'],s['t'],s['f'],s['mots'])
