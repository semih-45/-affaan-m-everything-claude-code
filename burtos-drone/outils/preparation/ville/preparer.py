# Prépare les photos de la ville : enseignes de marques effacées (LaMa), cartes de profondeur
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from couches import *
from fleches_tacos import tuiles
Image.MAX_IMAGE_PIXELS=None
V=AT+'/ville/'
def rects(H,W,L):
    m=np.zeros((H,W),np.uint8)
    for r in L:
        if len(r)==4 and not isinstance(r[0],tuple): x0,y0,x1,y1=[int(v) for v in r]; m[y0:y1,x0:x1]=1
        else: cv2.fillPoly(m,[np.round(np.array(r)).astype(np.int32)],1)
    return m
def lumineux(img,m,s=70):
    """dans les rectangles donnés, garde seulement ce qui brille (les lettres) et son halo"""
    g=img.max(2); return cv2.dilate(((g>s)&(m>0)).astype(np.uint8),np.ones((21,21)))
if 'skyline' in sys.argv:
    img=np.asarray(Image.open(V+'brut/000.jpg').convert('RGB')); k=5869/1500; m=rects(*img.shape[:2],[[v*k for v in r] for r in [(1176,450,1216,502),(1280,455,1348,506)]]); m=lumineux(img,m)
    r,n=tuiles(img,m); Image.fromarray(r).save(V+'skyline.png'); print('skyline',n)
if 'vide' in sys.argv:
    img=np.asarray(Image.open(V+'brut/020.jpg').convert('RGB')); k=4.047; m=rects(*img.shape[:2],[[(v[0]-1008)*k,v[1]*k,(v[2]-1008)*k,v[3]*k] for v in [(1142,236,1214,304)]]); m=lumineux(img,m,90)
    r,n=tuiles(img,m); Image.fromarray(r).save(V+'vide.png'); print('vide',n)
