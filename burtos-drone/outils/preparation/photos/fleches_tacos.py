# Efface les flèches blanches (et leur ombre) des 4 tacos, par petites tuiles pour garder la finesse de la photo
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos')
from couches import *
from fleches import masque_fleches
T={'poulet-merguez':(2.88,0,0,[[(118,112),(140,140),(200,190),(300,222)],[(516,48),(470,110),(458,205)],[(918,204),(850,250),(760,268),(652,256)],[(128,446),(150,420),(210,390),(268,378)],[(540,530),(520,500),(515,474)]]),
 'steak-poulet':(3.24,1000,0,[[(1168,130),(1200,165),(1288,212)],[(1700,85),(1670,120),(1612,228)],[(1842,388),(1830,370),(1770,345),(1690,345)],[(1168,468),(1190,450),(1268,425)],[(1752,488),(1715,460),(1648,436)]]),
 'cordon-bleu-tenders':(2.92,0,658,[[(130,845),(165,862),(206,874)],[(892,738),(880,780),(820,850),(740,895),(651,911)],[(938,1048),(930,1030),(880,985),(797,970)],[(118,1152),(140,1143),(174,1129)],[(600,1287),(580,1280),(533,1240)]]),
 'steak-tenders':(2.88,1000,658,[[(1112,812),(1160,860),(1252,894)],[(1502,686),(1480,740),(1474,808)],[(1945,780),(1890,855),(1800,905),(1642,927)],[(1130,1110),(1190,1085),(1248,1078)],[(1752,1104),(1730,1097),(1662,1092)]])}
def courbe(P,n=10):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for u in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(o+[P[-1]])
def tuiles(img,m,pas=300,marge=106):
    H,W=m.shape; n=0; img=img.copy(); reste=m.copy()
    ys,xs=np.nonzero(m); 
    for y in range(ys.min()//pas*pas,ys.max()+1,pas):
        for x in range(xs.min()//pas*pas,xs.max()+1,pas):
            z=reste[y:y+pas,x:x+pas]
            if z.sum()<30: continue
            x0,y0=max(0,min(W-512,x-marge)),max(0,min(H-512,y-marge)); c=img[y0:y0+512,x0:x0+512]; mm=(reste[y0:y0+512,x0:x0+512]>0).astype(np.float32)
            r=lama().run(None,{'image':c.transpose(2,0,1)[None].astype(np.float32)/255,'mask':mm[None,None]})[0][0].transpose(1,2,0).clip(0,255)
            R=14; d=np.zeros((512,512),np.float32); d[max(0,y-y0-R):y-y0+pas+R,max(0,x-x0-R):x-x0+pas+R]=1; d=cv2.GaussianBlur(cv2.dilate(d*mm,np.ones((5,5))),(0,0),1.6)[...,None]; img[y0:y0+512,x0:x0+512]=(c*(1-d)+r*d).astype(np.uint8); reste[y:y+pas,x:x+pas]=0; n+=1
    return img,n
if __name__=='__main__':
    for nom in sys.argv[1:] or T:
        t=time.time(); k,ox,oy,F=T[nom]; img=np.asarray(Image.open(f'{nom}.png').convert('RGB')); H,W=img.shape[:2]; F=[[((x-ox)/.55,(y-oy)/.55) for x,y in courbe(f)] for f in F]
        # seule la partie posée sur le tacos compte (le fond jaune est retiré ensuite)
        pr=np.asarray(Image.open(f'{DEPOT}/burtos-3d/assets/produits/{nom}.png').convert('RGBA'))[...,3]
        m=masque_fleches(img,F,k*.55,bande=26,dil=11); m0=m.copy()
        for dx,dy in ((5,9),(9,18),(12,27)): m=np.maximum(m,cv2.warpAffine(m0,np.float32([[1,0,dx],[0,1,dy]]),(W,H)))
        r,n=tuiles(img,m); Image.fromarray(r).save(f'{nom}-sans-fleches.png'); cv2.imwrite(f'{nom}-fleches.png',m*255); print(nom,(W,H),pr.shape,n,'tuiles',f'{time.time()-t:.0f}s',flush=True)
