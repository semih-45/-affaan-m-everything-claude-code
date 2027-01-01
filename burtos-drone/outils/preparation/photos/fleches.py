# Efface les flèches blanches : on suit un tracé approximatif, puis on prend les pixels blancs reliés à la flèche
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from couches import *
def masque_fleches(img,traces,k,bande=34,dil=13):
    H,W=img.shape[:2]; hsv=cv2.cvtColor(img,cv2.COLOR_RGB2HSV).astype(np.float32); z=np.zeros((H,W),np.uint8); ame=z.copy()
    for f in traces:
        q=[np.round(np.array(f)*k).astype(np.int32)]; cv2.polylines(z,q,False,1,int(2*bande*k)); cv2.polylines(ame,q,False,1,int(13*k),cv2.LINE_AA)
    loc=cv2.GaussianBlur(hsv[...,2],(0,0),18*k)                                     # plus clair que son voisinage
    blanc=((hsv[...,1]<95)&(hsv[...,2]>150)&(hsv[...,2]>loc+18)&(z>0)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(blanc,8); garde=np.zeros_like(blanc)
    for i in range(1,n):
        if st[i,4]>60 and (ame[lab==i]>0).mean()>.05: garde[lab==i]=1
    return cv2.dilate(garde,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*dil+1,2*dil+1)))
if __name__=='__main__':
    k=2320/1700; img=np.asarray(Image.open('le-big-states.png').convert('RGB'))
    F=[[(1380,690),(1412,696),(1445,700),(1480,699)],[(402,922),(378,940),(345,962),(300,980),(255,990)],[(1306,1132),(1330,1103),(1362,1078),(1400,1058),(1440,1047)],[(452,1455),(425,1480),(390,1505),(350,1526),(310,1538)],[(1312,1645),(1345,1617),(1385,1599),(1430,1590),(1470,1588)],[(480,1867),(470,1900),(447,1945),(410,1985),(370,2010),(325,2026)]]
    m=masque_fleches(img,F,k); r=reboucher(img,m); Image.fromarray(r).save('le-big-states-sans-fleches.png')
    B=[(1200,600,1500,800),(240,830,540,1030),(1150,1000,1500,1200),(300,1380,600,1580),(1180,1520,1500,1720),(300,1800,600,2050)]; p=Image.new('RGB',(1500,900))
    for i,b in enumerate(B): p.paste(Image.fromarray(r).crop(tuple(int(v*k) for v in b)).resize((496,446)),((i%3)*500,(i//3)*450))
    p.save('fleches.jpg',quality=90)
