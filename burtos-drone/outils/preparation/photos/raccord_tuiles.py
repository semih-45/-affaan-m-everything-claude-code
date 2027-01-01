# L'agrandisseur travaille par carreaux et décale un peu la couleur de chacun : on ramène les couleurs (basses fréquences) à celles de l'affiche, carreau par carreau.
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, os, json, glob, shutil, numpy as np, cv2
from PIL import Image
A=DEPOT+'/burtos-3d/sources/affiches/'
B={'le-big-states':(140,300,720,1045),'le-mac-10':(140,300,710,1070),'le-spicy':(190,300,670,965),'le-montagnard':(140,300,710,1015),'poulet-merguez':(80,420,800,840),'steak-poulet':(50,400,860,860),'cordon-bleu-tenders':(80,390,810,870),'steak-tenders':(70,410,790,840)}
os.makedirs('avant-couleur',exist_ok=True)
for k in (sys.argv[1:] or B):
    if os.path.exists(f'avant-couleur/{k}.png'): print(k,'déjà fait'); continue
    shutil.copy(f'{k}.png',f'avant-couleur/{k}.png'); hd=np.asarray(Image.open(f'{k}.png').convert('RGB')).astype(np.float32); s=Image.open(A+k+'.png').convert('RGB').crop(B[k]); H,W=hd.shape[:2]
    ref=np.asarray(s.resize((W,H),Image.BICUBIC)).astype(np.float32); c=np.zeros_like(hd); T=224*4
    for y in range(0,H,T):
        for x in range(0,W,T):
            d=(ref-hd)[y:y+T,x:x+T]; c[y:y+T,x:x+T]=cv2.GaussianBlur(d,(0,0),11,borderType=cv2.BORDER_REFLECT)
    np.save(f'avant-couleur/{k}-corr.npy',c.astype(np.float16))
    def appliquer(f,x0=0,y0=0):
        r=np.asarray(Image.open(f)); q=r.copy(); h,w=r.shape[:2]; q[...,:3]=(r[...,:3].astype(np.float32)+c[y0:y0+h,x0:x0+w]).round().clip(0,255).astype(np.uint8); Image.fromarray(q,'RGBA' if r.shape[2]==4 else 'RGB').save(f)
    appliquer(f'{k}.png')
    if os.path.exists(f'{k}-sans-fleches.png'): shutil.copy(f'{k}-sans-fleches.png','avant-couleur/'); appliquer(f'{k}-sans-fleches.png')
    n=0
    for f in glob.glob(f'couches/{k}/*.png'):
        x0,y0,_,_=json.load(open(f[:-3]+'json')); os.makedirs(f'avant-couleur/couches/{k}',exist_ok=True); shutil.copy(f,f'avant-couleur/couches/{k}/'); appliquer(f,x0,y0); n+=1
    print(k,'correction moyenne',round(float(np.abs(c).mean()),2),'max',round(float(np.abs(c).max()),1),'couches',n,flush=True)
