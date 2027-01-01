# Dernières retouches : pointe blanche au bout du pli (cordon-bleu), ombre de flèche (steak-poulet)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from fleches_tacos import *
k,ox,oy,_=T['cordon-bleu-tenders']; f='cordon-bleu-tenders-sans-fleches.png'; img=np.asarray(Image.open(f).convert('RGB')); m=np.zeros(img.shape[:2],np.uint8)
P=np.array([(262,790),(385,790),(412,935),(372,1004),(300,1014),(276,992),(300,925),(262,892)])-np.array([0,760])+np.array([int(760*k),int((700-658)*k)]); cv2.fillPoly(m,[P.astype(np.int32)],1); r,n=tuiles(img,m); Image.fromarray(r).save(f); a=Image.fromarray(r).crop((int(760*k),int(42*k),int(960*k),int(302*k)))
k,ox,oy,_=T['steak-poulet']; f='steak-poulet-sans-fleches.png'; img=np.asarray(Image.open(f).convert('RGB')); m=np.zeros(img.shape[:2],np.uint8)
cv2.polylines(m,[np.round(np.array([((x-ox)*k,(y-oy)*k) for x,y in courbe([(1742,42),(1712,62),(1690,82),(1664,108)])])).astype(np.int32)],False,1,int(25*k)); r,n=tuiles(img,m); Image.fromarray(r).save(f); b=Image.fromarray(r).crop((int((1560-1000)*k),int(30*k),int((1960-1000)*k),int(260*k)))
b.thumbnail((950,750)); o=Image.new('RGB',(1600,780)); o.paste(a,(0,0)); o.paste(b,(620,0)); o.save('vue-galettes.jpg',quality=88); print('ok')
