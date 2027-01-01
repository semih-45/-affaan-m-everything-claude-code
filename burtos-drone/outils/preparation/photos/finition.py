# Finition des couches complétées : liserés gris-noir des bords, trous isolés, restes de fond jaune de l'affiche
import numpy as np, cv2, glob, os, sys
from PIL import Image
for b in ('le-big-states','le-spicy','le-montagnard','le-mac-10'):
    for f in sorted(glob.glob(f'complets/{b}/*.png')):
        n=os.path.basename(f)[:-4]; q=np.asarray(Image.open(f).convert('RGBA')).copy(); rgb=q[...,:3].astype(np.float32); a=q[...,3].astype(np.float32); H,W=a.shape; msg=[]
        # trous isolés (transparents, entourés d'aliment, petits) : rebouchés avec la matière autour
        v=(a<200).astype(np.uint8); nb,lab,st,_=cv2.connectedComponentsWithStats(v,connectivity=8); tr=np.zeros_like(v)
        for i in range(1,nb):
            x,y,w,h,s=st[i]
            if s<900 and x>3 and y>3 and x+w<W-3 and y+h<H-3: tr[lab==i]=1
        if tr.any():
            m=cv2.dilate(tr,np.ones((7,7),np.uint8)); q[...,:3]=cv2.inpaint(q[...,:3][...,::-1].copy(),m*255,5,cv2.INPAINT_TELEA)[...,::-1]; a[m>0]=255; msg.append(f'trous {int(tr.sum())}'); rgb=q[...,:3].astype(np.float32)
        # reste de fond jaune vif enfermé dans le bacon
        if n=='bacon':
            j=((rgb[...,0]>215)&(rgb[...,1]>165)&(rgb[...,2]<70)&(a>60)).astype(np.uint8); nb,lab,st,_=cv2.connectedComponentsWithStats(j,connectivity=8); k=np.zeros_like(j)
            for i in range(1,nb):
                if st[i][4]>150: k[lab==i]=1
            if k.any(): k=cv2.dilate(k,np.ones((9,9),np.uint8)).astype(np.float32); a=np.minimum(a,255*(1-cv2.GaussianBlur(k,(0,0),1.6))); msg.append(f'jaune {int(k.sum())}')
        # liseré gris-noir le long du bord (jamais sur la viande ni le bacon, naturellement sombres)
        if n not in ('bacon',) and not n.startswith('jal') and not n.startswith('steak'):
            l=rgb.mean(2); s=rgb.max(2)-rgb.min(2); noir=((l<52)&(s<34)&(a>20)).astype(np.uint8); dist=cv2.distanceTransform((a>128).astype(np.uint8),cv2.DIST_L2,5); nb,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(noir,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),connectivity=8); k=np.zeros_like(noir)
            for i in range(1,nb):
                c=lab==i; d=dist[c]
                if st[i][4]>40 and (d<3).mean()>.06 and np.percentile(d,90)<26: k[c]=1
            if k.any(): kd=cv2.dilate(k,np.ones((5,5),np.uint8)).astype(np.float32); a=np.minimum(a,255*(1-cv2.GaussianBlur(kd,(0,0),1.4))); msg.append(f'liseré {int(k.sum())}')
        # morceaux détachés minuscules
        v=(a>60).astype(np.uint8); nb,lab,st,_=cv2.connectedComponentsWithStats(v,connectivity=8); g=st[1:,4].max() if nb>1 else 0
        for i in range(1,nb):
            if st[i][4]<min(600,g*.01): a[lab==i]=0
        if msg: q[...,3]=np.clip(a,0,255).astype(np.uint8); Image.fromarray(q,'RGBA').save(f); print(b,n,' '.join(msg))
