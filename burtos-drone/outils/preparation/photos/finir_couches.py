# Dernières retouches des étages complétés : dessus des steaks trop sombres, rondelles de piment cachées, encoche du pain, reste de fond sombre
import json, numpy as np, cv2, os
from PIL import Image
def lire(d,n,c): return np.asarray(Image.open(f'{d}/{n}/{c}.png')).copy(), json.load(open(f'{d}/{n}/{c}.json'))
def ecrire(n,c,r,b): Image.fromarray(r,'RGBA').save(f'complets/{n}/{c}.png'); json.dump([int(v) for v in b],open(f'complets/{n}/{c}.json','w'))
def origine(n,c,r,b):
    o,q=lire('couches',n,c); a=np.zeros(r.shape[:2],np.uint8); X0,Y0,X1,Y1=b; x0,y0,x1,y1=q; ya,xa,yb,xb=max(y0,Y0),max(x0,X0),min(y1,Y1),min(x1,X1); a[ya-Y0:yb-Y0,xa-X0:xb-X0]=o[ya-y0:yb-y0,xa-x0:xb-x0,3]; return a
# 2. rondelles de piment cachées par les autres : on reprend des rondelles entières de la même photo
def sans_jaune(r):
    h=cv2.cvtColor(r[...,:3],cv2.COLOR_RGB2HSV); m=((h[...,0]>20)&(h[...,0]<30)&(h[...,1]>215)&(h[...,2]>200)).astype(np.uint8); m=cv2.dilate(m,np.ones((15,15))); rgb=cv2.inpaint(r[...,:3],m,9,cv2.INPAINT_TELEA); f=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; r[...,:3]=(r[...,:3]*(1-f)+rgb*np.array([.72,.86,.55])*f).clip(0,255).astype(np.uint8); return r
for c in ('jal1','jal3','jal5'): r,b=lire('couches','le-spicy',c); ecrire('le-spicy',c,sans_jaune(r),b)
for c,src,mir,ech,x,y in (('jal2','jal5',0,.92,645,1014),('jal4','jal1',1,.88,1012,1043)):
    r,_=lire('complets','le-spicy',src); r=r[:,::-1] if mir else r; h,w=int(r.shape[0]*ech),int(r.shape[1]*ech); r=cv2.resize(r,(w,h),interpolation=cv2.INTER_AREA); ecrire('le-spicy',c,r,[x,y,x+w,y+h])
# 3. encoche sous le pain du Mac-10 : bord refermé et matière prolongée
r,b=lire('complets','le-mac-10','pain_haut'); a=(r[...,3]>128).astype(np.uint8); cs,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); z=np.zeros_like(a); cv2.fillConvexPoly(z,cv2.convexHull(np.concatenate(cs)),1); z=cv2.erode(z,np.ones((5,5))); t=z&(1-a); t[:int(.7*len(t))]=0
n_,lab,st,_=cv2.connectedComponentsWithStats(t,8); g=np.zeros_like(t)
for j in range(1,n_):
    if st[j,4]>400: g[lab==j]=1
from couches import reboucher
m=cv2.dilate(g,np.ones((25,25))); rgb=reboucher(r[...,:3],m,marge=150); f=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)[...,None]; r[...,:3]=(r[...,:3]*(1-f)+rgb*f).astype(np.uint8); r[...,3]=np.maximum(r[...,3],(cv2.GaussianBlur((g|a).astype(np.float32),(0,0),1.6)*255*(cv2.dilate(g,np.ones((9,9)))>0)).astype(np.uint8)); ecrire('le-mac-10','pain_haut',r,b); print('encoche',int(g.sum()))
