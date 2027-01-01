# Dans les parties créées, le modèle laisse parfois un coin de fond sombre : on le rend transparent
import sys, json, numpy as np, cv2
from PIL import Image
for arg in sys.argv[1:]:
    nom,_,cl=arg.partition(':')
    for c in cl.split(','):
        r=np.asarray(Image.open(f'complets/{nom}/{c}.png')).copy(); X0,Y0,X1,Y1=json.load(open(f'complets/{nom}/{c}.json')); o=np.asarray(Image.open(f'couches/{nom}/{c}.png'))[...,3]; x0,y0,x1,y1=json.load(open(f'couches/{nom}/{c}.json'))
        a0=np.zeros(r.shape[:2],np.uint8); ya,xa=max(y0,Y0),max(x0,X0); yb,xb=min(y1,Y1),min(x1,X1); a0[ya-Y0:yb-Y0,xa-X0:xb-X0]=o[ya-y0:yb-y0,xa-x0:xb-x0]
        neuf=(r[...,3]>20)&(a0<128); l=cv2.GaussianBlur(r[...,:3].astype(np.float32).max(2),(0,0),3); n=(neuf&(l<46)).astype(np.uint8); n=cv2.morphologyEx(n,cv2.MORPH_OPEN,np.ones((7,7))); n=cv2.dilate(n,np.ones((7,7)))&neuf.astype(np.uint8)
        k,lab,st,_=cv2.connectedComponentsWithStats(((r[...,3]>128)&(n==0)).astype(np.uint8),8)
        for j in range(1,k):
            if st[j,4]<3000: n[lab==j]=1
        g=1-cv2.GaussianBlur(cv2.dilate(n,np.ones((3,3))).astype(np.float32),(0,0),1.8); r[...,3]=(np.minimum(r[...,3]/255.,np.where(neuf,g,1))*255).astype(np.uint8); Image.fromarray(r,'RGBA').save(f'complets/{nom}/{c}.png'); print(nom,c,int(n.sum()))
