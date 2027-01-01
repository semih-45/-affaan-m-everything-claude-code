# Deuxième passage : restes de flèches et d'ombres sur les galettes (tracés épais)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from fleches_tacos import *
R={'poulet-merguez':[(34,[(912,215),(850,243),(760,256),(690,252)])],'steak-poulet':[(17,[(1728,46),(1700,75),(1678,100)]),(17,[(1606,178),(1611,216)])],
 'cordon-bleu-tenders':[(20,[(894,714),(880,760),(850,800),(812,845)]),(17,[(670,894),(692,882)])],'steak-tenders':[(27,[(1944,748),(1922,786),(1902,811),(1875,838),(1835,866),(1792,888)])]}
for nom in sys.argv[1:] or R:
    t=time.time(); k,ox,oy,_=T[nom]; img=np.asarray(Image.open(f'{nom}-sans-fleches.png').convert('RGB')); m=np.zeros(img.shape[:2],np.uint8)
    for e,f in R[nom]: cv2.polylines(m,[np.round(np.array([((x-ox)*k,(y-oy)*k) for x,y in courbe(f)])).astype(np.int32)],False,1,int(e*k))
    r,n=tuiles(img,m); Image.fromarray(r).save(f'{nom}-sans-fleches.png'); print(nom,n,f'{time.time()-t:.0f}s',flush=True)
