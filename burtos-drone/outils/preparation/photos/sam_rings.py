import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from sam import *
k=2320/1700; im=Image.open('le-big-states-sans-fleches.png').convert('RGB'); f=lambda L:[(x*k,y*k) for x,y in L]
R=np.asarray(Image.open('masques/bigstates-rings.png')).astype(np.float32)/255
a,s1=masque(im,[v*k for v in (312,1185,1000,1572)],f([(500,1470),(900,1290),(400,1340),(700,1470),(850,1400),(640,1240)]),f([(620,1380),(1100,1480),(1300,1400),(740,1300),(900,1430),(560,1130)]))
b,s2=masque(im,[v*k for v in (720,1240,1405,1590)],f([(1100,1480),(1330,1400),(1290,1540),(1060,1320),(1200,1520),(745,1300),(940,1420)]),f([(900,1290),(700,1470),(1080,1400),(1200,1260),(860,1650),(850,1370)]))
a=np.minimum(a,R); b=np.minimum(b,R)*(1-(a>.5)); print(s1,s2,(a>.5).mean(),(b>.5).mean(),((R>.5)&(a<=.5)&(b<=.5)).mean())
Image.fromarray((a*255).astype(np.uint8)).save('masques/bigstates-ring1.png'); Image.fromarray((b*255).astype(np.uint8)).save('masques/bigstates-ring2.png')
o=np.asarray(im).astype(np.float32)*.6; o[a>.5]+=(120,0,0); o[b>.5]+=(0,0,140); Image.fromarray(o.clip(0,255).astype(np.uint8)).crop((380,1560,1960,2220)).save('masques/rings-vue.jpg')
