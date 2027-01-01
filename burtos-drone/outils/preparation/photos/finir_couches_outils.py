# Dernières retouches des étages complétés : dessus des steaks trop sombres, rondelles de piment cachées, encoche du pain, reste de fond sombre
import json, numpy as np, cv2, os
from PIL import Image
def lire(d,n,c): return np.asarray(Image.open(f'{d}/{n}/{c}.png')).copy(), json.load(open(f'{d}/{n}/{c}.json'))
def ecrire(n,c,r,b): Image.fromarray(r,'RGBA').save(f'complets/{n}/{c}.png'); json.dump([int(v) for v in b],open(f'complets/{n}/{c}.json','w'))
def origine(n,c,r,b):
    o,q=lire('couches',n,c); a=np.zeros(r.shape[:2],np.uint8); X0,Y0,X1,Y1=b; x0,y0,x1,y1=q; ya,xa,yb,xb=max(y0,Y0),max(x0,X0),min(y1,Y1),min(x1,X1); a[ya-Y0:yb-Y0,xa-X0:xb-X0]=o[ya-y0:yb-y0,xa-x0:xb-x0,3]; return a
