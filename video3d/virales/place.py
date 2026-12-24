# place.py film vite pause : fabrique <film>.voix.json depuis des lignes « début approximatif | texte affiché »
import json,sys,subprocess,re
T={'terre':"""0|Si tu creuses un trou à travers la Terre et que tu sautes dedans, tu ressors de l'autre côté.
3.96|Sauf que depuis la France, l'autre côté, c'est l'océan. Et il se vide dans ton trou !
8.36|Donc tu pars d'Espagne. En face, c'est la Nouvelle-Zélande.
11.5|Mais la Terre tourne. Et le haut du trou tourne plus vite que le bas.
14.72|Donc tu t'écrases contre le mur.
16.42|Donc tu creuses d'un pôle à l'autre, pile dans l'axe.
18.94|Mais l'air te freine : 200 km/h, pas plus.
22.1|Et tu restes coincé au milieu.
23.9|Donc tu enlèves tout l'air.
25.42|Et là, tu fonces : 1 000, 10 000, 35 000 km/h !
29.29|Mais au centre, il fait plus de 5 000 degrés. Comme à la surface du Soleil.
33.04|Donc tu mets une combinaison qui n'existe pas.
35.4|Et au centre, surprise : tu ne pèses plus rien.
38.2|La Terre te tire de tous les côtés à la fois.
40.32|Mais avec ton élan, tu remontes.
42.15|38 minutes après ton saut, tu vois la sortie !
44.7|Sauf que le pôle Sud est perché sur la glace, à 2 800 mètres.
48.2|Il te manque 2 800 mètres... et tu retombes.
50.9|Donc tu refais tout, en partant du pôle Sud.
53.3|Et cette fois, tu jaillis du trou, 2 800 mètres au-dessus de la banquise !
57.2|Félicitations, tu as inventé la plus grande balançoire du monde.
60.55|Et maintenant, comment tu descends ?""",
'vide':"""0|Sa combinaison vient de lâcher.
2.24|Il lui reste 14 secondes.
4.1|1966, à la NASA.
6.35|Un ingénieur teste une combinaison spatiale dans une chambre vidée de son air.
10.4|Mais le tuyau qui la gonfle se détache.
12.75|Et toute la pression s'échappe.
14.55|Il va exploser, comme dans les films ?
16.5|Non. Sa peau est bien assez solide.
18.8|Il va geler ? Non plus.
20.83|Dans le vide, il n'y a pas d'air pour emporter sa chaleur.
23.56|Mais il y a pire.
25.4|D'habitude, l'air appuie sur toi.
27.39|Et c'est lui qui empêche l'eau de bouillir trop tôt.
29.95|En haut de l'Everest, elle bout déjà vers 70 degrés.
32.77|Et dans le vide, la chaleur de ton corps suffit.
35.54|Donc sur sa langue, sa salive se met à bouillir !
38.9|Et son sang ? Il tient : ses vaisseaux le gardent sous pression.
42.5|Mais ses poumons travaillent à l'envers : ils vident son sang de son oxygène.
46.93|Et son cerveau s'éteint.
48.69|14 secondes. Il s'effondre.
50.96|Donc ses collègues ouvrent les vannes à fond. L'air revient.
54.02|Et 87 secondes plus tard... il ouvre les yeux.
56.96|Il n'a rien. Juste mal à une oreille.
59.6|Il rentre même déjeuner chez lui.
61.37|Son dernier souvenir ? Sa salive qui pétillait sur sa langue.
65.45|Tout ça, pour un tuyau mal accroché.""",
'nyos':"""0|Ce lac a tué 1 746 personnes en une nuit.
3.7|Et personne ne s'est noyé.
5.42|1986, au Cameroun.
7.97|Sous le lac Nyos, un volcan laisse fuir du gaz carbonique.
11.19|Le même que dans ton soda.
12.51|Mais l'eau appuie si fort que le gaz reste coincé au fond. Invisible.
16.28|Donc il s'accumule, pendant des années.
18.29|Comme une bouteille géante qu'on secoue sans jamais l'ouvrir.
20.89|Et le 21 août, quelque chose l'ouvre. Peut-être un éboulement.
24.06|Une bulle remonte. Elle entraîne l'eau, qui fait d'autres bulles...
26.76|et le lac explose, à 100 mètres de haut !
29.72|Mais le pire ne se voit pas.
31.5|Ce gaz est plus lourd que l'air. Donc il ne s'envole pas :
33.95|il coule dans les vallées, comme une rivière.
36.11|50 mètres d'épaisseur, jusqu'à 25 kilomètres du lac.
39.65|Et il prend la place de l'air.
41.68|Attends, donc le lac est vide, maintenant ?
44.08|Non. Il se recharge.
45.83|Donc il faut le vider... sans le réveiller.
48.22|L'idée : un tuyau de 200 mètres.
50.47|On pompe un peu d'eau du fond, puis on coupe la pompe.
52.9|Et ça continue tout seul !
54.04|Le gaz pousse l'eau lui-même : un jet de 36 mètres, sans moteur.
57.9|Aujourd'hui, le lac Nyos est sous contrôle.
60.37|Mais il en existe un autre, bien plus grand : le lac Kivu.
63.88|Et 2 millions de personnes vivent autour."""}
f,v,p=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
o=subprocess.run(f"ffmpeg -hide_banner -nostats -i voix/{f}.wav -af silencedetect=n=-38dB:d=0.1 -f null -",shell=True,capture_output=True,text=True).stderr
S=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.-]+)",o),re.findall(r"silence_end: ([\d.]+)",o))]
L=[l.split('|') for l in T[f].split('\n')];P=[];t=0.0
B=[]
for h,x in L:
    h=float(h);s=min(S,key=lambda s:abs(s[1]-h));B.append(s if abs(s[1]-h)<.3 else (h-.02,h))
    if abs(s[1]-h)>=.3:print('pas de silence',h,x)
for i,(h,x) in enumerate(L):
    de=max(0,B[i][1]-.04);a=(B[i+1][0]+.10) if i+1<len(L) else S[-1][0]+.1
    P.append(dict(de=round(de,3),a=round(a,3),t=round(t,3),vite=v,texte=x));fin=t+(a-de)/v
    nx=(B[i+1][1]-B[i+1][0]) if i+1<len(L) else 0
    t=fin-.10+min(nx,p)-.04 if i+1<len(L) else fin
json.dump({'phrases':P},open(f'vi/{f}.voix.json','w'),ensure_ascii=False,indent=1);print(f,'fin',round(t,2))
