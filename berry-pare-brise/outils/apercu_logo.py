"""contrôle : redessine le logo à partir des tracés, sur fond bleu nuit"""
import json,numpy as np,cv2,sys,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','logo')+'/'; L=json.load(open(D+'logo.json')); K=3
im=np.full((L['hauteur']*K,L['largeur']*K,3),(60,30,12),np.uint8); col=cv2.resize(cv2.imread(D+'couleurs.png'),(im.shape[1],im.shape[0]))
def fill(polys): m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(np.array(p)*K*16).astype(np.int32) for p in polys],255,lineType=cv2.LINE_AA,shift=4); return m[...,None]/255.
for n,c in (('contour',np.zeros(3)),('bleu',None),('blanc',np.array([255,255,255]))):
    a=fill(L[n]); im=(im*(1-a)+(col if c is None else c)*a).astype(np.uint8)
cv2.imwrite(sys.argv[1],cv2.resize(im,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
