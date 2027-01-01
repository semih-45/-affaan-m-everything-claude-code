import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from couches import *
k=2320/1700; t0=time.time()
img=np.asarray(Image.open('le-big-states.png').convert('RGB')); H,W=img.shape[:2]
# flèches : tracés relevés sur l'image affichée en 1700 px
F=[[(1380,690),(1412,696),(1445,700),(1480,699)],[(402,922),(375,945),(340,968),(300,982),(255,990)],[(1306,1132),(1330,1103),(1362,1078),(1400,1058),(1440,1047)],[(452,1455),(425,1480),(390,1505),(350,1526),(310,1538)],[(1312,1645),(1345,1617),(1385,1599),(1430,1590),(1470,1588)],[(480,1867),(470,1900),(445,1940),(410,1975),(370,2000),(325,2018)]]
trou=np.zeros((H,W),np.uint8)
for f in F: cv2.polylines(trou,[np.round(np.array(f)*k).astype(np.int32)],False,1,int(20*k),cv2.LINE_AA)
img=reboucher(img,trou); Image.fromarray(img).save('le-big-states-sans-fleches.png'); print('fleches',f'{time.time()-t0:.0f}s',flush=True)
