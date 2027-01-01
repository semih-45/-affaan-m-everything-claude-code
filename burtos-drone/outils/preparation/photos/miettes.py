# Vraies miettes et gouttes des affiches Montagnard et Mac-10 : on les détoure du fond jaune pour les faire voler en 3D
import numpy as np, cv2, json
from PIL import Image
P=[]
for nom,src in (('le-montagnard','le-montagnard.png'),('le-mac-10','le-mac-10.png')):
    im=np.asarray(Image.open(src).convert('RGB')); H,W=im.shape[:2]
    obj=np.zeros((H,W),np.uint8)
    import glob
    for f in glob.glob(f'masques/{nom}-*.png'): obj|=(np.asarray(Image.open(f))>60).astype(np.uint8)
    obj=cv2.dilate(obj,np.ones((31,31)))
    lab=cv2.cvtColor(im,cv2.COLOR_RGB2LAB).astype(np.float32); hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV)
    fond=cv2.medianBlur(im,0 or 91) if False else cv2.resize(cv2.medianBlur(cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA),41),(W,H),interpolation=cv2.INTER_CUBIC)
    fl=cv2.cvtColor(fond,cv2.COLOR_RGB2LAB).astype(np.float32); d=np.sqrt((((lab-fl)*np.array([1,1.2,1]))**2).sum(2))
    m=((d>38)&(obj==0)&(lab[...,0]<fl[...,0]-14)&(hsv[...,1]>70)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7)))
    n,l,st,c=cv2.connectedComponentsWithStats(m,8)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if 500<a<16000 and max(w,h)<190 and a/(w*h)>.42 and x>4 and y>4 and x+w<W-4 and y+h<H-4:
            q=(l[y-4:y+h+4,x-4:x+w+4]==i).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,9))); z=cv2.GaussianBlur(cv2.erode(q,np.ones((3,3))).astype(np.float32),(0,0),1.3)
            P.append((a,nom,np.dstack([im[y-4:y+h+4,x-4:x+w+4],(z*255).astype(np.uint8)])))
P.sort(key=lambda p:-p[0]); print(len(P),[p[0] for p in P][:40])
o=Image.new('RGB',(8*200,-(-len(P)//8)*200),(60,60,66))
for i,(a,nom,r) in enumerate(P): o.paste(Image.fromarray(r[...,:3]),((i%8)*200+4,(i//8)*200+4),Image.fromarray(r[...,3]))
o.save('miettes.jpg',quality=90); import pickle; pickle.dump(P,open('miettes.pkl','wb'))
