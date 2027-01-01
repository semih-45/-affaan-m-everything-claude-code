# Cordon-bleu entier : panure, jambon et fromage qui coule (le premier détourage ne gardait que la panure)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json; sys.path.insert(0,ICI+'/../photos')
from fabriquer import *
from relief import relief
n='cordon-bleu-tenders'; A=f'{DEPOT}/burtos-drone/assets/couches/{n}'; im=np.asarray(Image.open(f'{n}-sans-fleches.png').convert('RGB')); bb=json.load(open('couches/%s/cordon.json'%n)) if not os.path.exists('cordon-bb.json') else json.load(open('cordon-bb.json')); json.dump(bb,open('cordon-bb.json','w')); ox,oy=bb[0]-60,bb[1]-60; k=1564/1500
P=[(250,280),(240,350),(262,400),(290,470),(305,500),(315,545),(306,590),(303,630),(318,655),(350,655),(400,625),(440,606),(500,612),(530,608),(560,630),(555,665),(590,690),(640,712),(672,755),(712,780),(742,785),(770,800),(812,836),(850,848),(886,832),(887,780),(905,745),(918,722),(1000,640),(1015,600),(1010,540),(960,480),(700,380),(450,280),(330,245)]
m=(np.asarray(Image.open(f'masques/{n}-cordon.png'))>127).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); z=np.zeros_like(m); cv2.fillPoly(z,[np.array([[int(ox+x*k),int(oy+y*k)] for x,y in P],np.int32)],1); u=m|z; u=(cv2.GaussianBlur(u.astype(np.float32),(0,0),5)>.5).astype(np.uint8)|m; cs,_=cv2.findContours(u,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(u); cv2.drawContours(f,[max(cs,key=cv2.contourArea)],-1,1,-1)
M={'cordon':f.astype(np.float32)}; so=f'couches/{n}'; b=couche(n,'cordon',im,M,['cordon'],None,so,rayon=6); json.dump(b,open(f'{so}/cordon.json','w'))
x0,y0,x1,y1=json.load(open(f'{so}/tacos.json')); R=(x1-x0)/2; Pz=cv2.imread(f'prof-{n}.png',-1).astype(np.float32)/65535; Pz=cv2.resize(Pz,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
r=relief(n,'cordon',Pz,((x0+x1)/2,(y0+y1)/2),R,A,nx=60,marge=.16,echelle=.34); Image.open(f'{so}/cordon.png').save(f'{A}/cordon.webp',quality=92,method=4,alpha_quality=100); c=json.load(open(f'{A}/couches.json')); c['couches']=[r if q['nom']=='cordon' else q for q in c['couches']]; json.dump(c,open(f'{A}/couches.json','w')); print(r)
q=Image.open(f'{so}/cordon.png'); v=Image.new('RGB',q.size,(70,40,80)); v.paste(q,(0,0),q); v.thumbnail((1200,900)); v.save('vue-cordon2.jpg',quality=90)
