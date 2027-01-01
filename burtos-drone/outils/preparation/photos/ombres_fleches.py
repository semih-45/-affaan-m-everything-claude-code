# Efface l'ombre portée laissée par les flèches (bande plus large, décalée vers le bas) et reporte la correction sur les étages concernés
import sys; sys.path.insert(0,'.')
from couches import *; import json,glob
k=2320/1700; img=np.asarray(Image.open('le-big-states-sans-fleches.png').convert('RGB')); H,W=img.shape[:2]
F=[[(1380,690),(1412,696),(1445,700),(1480,699)],[(402,922),(378,940),(345,962),(300,980),(255,990)],[(1306,1132),(1330,1103),(1362,1078),(1400,1058),(1440,1047)],[(452,1455),(425,1480),(390,1505),(350,1526),(310,1538)],[(1312,1645),(1345,1617),(1385,1599),(1430,1590),(1470,1588)],[(480,1867),(470,1900),(447,1945),(410,1985),(370,2010),(325,2026)]]
m=np.zeros((H,W),np.uint8)
for f in F:
    q=np.round(np.array(f)*k).astype(np.int32)+np.array([7,13]); cv2.polylines(m,[q],False,1,46,cv2.LINE_AA); cv2.circle(m,tuple(int(v) for v in q[0]),30,1,-1)
# on ne touche que l'intérieur des étages : le fond jaune reste hors du calcul (remplacé par la couleur de l'étage)
tous=np.zeros((H,W),np.float32); rgb=img.astype(np.float32).copy()
for f in glob.glob('complets/le-big-states/*.png')+['couches/le-big-states/pain_haut.png']:
    x0,y0,x1,y1=json.load(open(f[:-3]+'json')); r=np.asarray(Image.open(f)); a=r[...,3]>200; z=tous[y0:y1,x0:x1]; n=a&(z<.5); rgb[y0:y1,x0:x1][n]=r[...,:3][n]; z[a]=1
w=tous[...,None].copy()
for s in (4,12,30): g=cv2.GaussianBlur(rgb*w,(0,0),s); k2=cv2.GaussianBlur(w,(0,0),s)[...,None]; f=(w[...,0]<.5)&(k2[...,0]>1e-3); rgb[f]=(g/np.maximum(k2,1e-5))[f]; w=np.maximum(w,f[...,None].astype(np.float32))
r=reboucher(rgb.clip(0,255).astype(np.uint8),m); fl=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None]; n=0
for f in glob.glob('complets/le-big-states/*.png')+glob.glob('couches/le-big-states/*.png'):
    x0,y0,x1,y1=json.load(open(f[:-3]+'json')); q=np.asarray(Image.open(f)).copy(); z=m[y0:y1,x0:x1]
    if (z*(q[...,3]>100)).sum()<200: continue
    b=fl[y0:y1,x0:x1]; q[...,:3]=(q[...,:3]*(1-b)+r[y0:y1,x0:x1]*b).clip(0,255).astype(np.uint8)
    c=cv2.morphologyEx(q[...,3],cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); d=cv2.dilate(z,np.ones((25,25)))
    if 'ring1' in f: q[...,3]=np.where(d>0,np.maximum(q[...,3],cv2.GaussianBlur(c,(0,0),1.5)),q[...,3])
    Image.fromarray(q,'RGBA').save(f); n+=1; print(f)
o=Image.new('RGB',(1560,520),(60,60,66))
for i,(f,z) in enumerate((('ring1',(0,250,500,550)),('pain_bas',(0,300,500,800)),('steak2',(0,0,400,400)))):
    q=Image.open(f'complets/le-big-states/{f}.png'); c=q.crop(z).resize((510,int(510*(z[3]-z[1])/(z[2]-z[0])))); o.paste(c,(i*520,0),c)
o.save('vue-omb.jpg',quality=92)
