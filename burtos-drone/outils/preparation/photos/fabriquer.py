# Fabrique les couches d'un burger : image RGBA détourée + prolongement caché sous la couche du dessus
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json; sys.path.insert(0,ICI+'/../photos')
from couches import *
def prolonger(img,a,dessus,haut,ombre=.45):
    """prolonge une couche vers le haut, là où la couche du dessus la cachait : texture en miroir, assombrie vers le fond
       haut(x) -> y du bord arrière supposé (ou None) ; dessus : masque de ce qui cachait"""
    H,W=a.shape; img=img.astype(np.float32).copy(); a=a.copy(); vis=a>.5
    for x in range(W):
        h=haut(x)
        if h is None: continue
        ys=np.flatnonzero(vis[:,x]); 
        if not len(ys): continue
        yt=ys[0]; h=int(round(h))
        if h>=yt or not dessus[max(0,yt-14):yt+2,x].any(): continue      # bord déjà visible : on n'y touche pas
        n=yt-h+6; src=np.clip(yt+5+np.abs(((np.arange(n)+0)%(2*90))-0),0,H-1); src=np.minimum(src,ys[-1])
        y=np.arange(yt+5,yt+5-n,-1); ok=y>=0; f=1-(1-ombre)*(np.arange(n)/max(n,1))[:,None]**.8
        img[y[ok],x]=img[src[ok],x]*f[ok]; a[y[ok],x]=1
    return img.clip(0,255).astype(np.uint8),a
def ellipse(cx,cy,rx,ry):
    def f(x):
        u=(x-cx)/rx
        return None if abs(u)>=1 else cy-ry*np.sqrt(1-u*u)
    return f
def couche(nom,cle,img,masques,ordre,cap,sortie,rayon=9):
    t=time.time(); i=ordre.index(cle); m=masques[cle]; 
    # un seul morceau principal : on retire les miettes de masque
    b=(m>.5).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(b,8)
    for j in range(1,n):
        if st[j,4]<.02*b.sum(): m=np.where(lab==j,0,m)
    inv=(m<=.5).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(inv,8)          # petits trous (graines, reflets)
    for j in range(1,n):
        if st[j,4]<2500: m=np.where(lab==j,1,m)
    a,nt=affiner(img,m,rayon); fg=couleur(img,a); dessus=np.zeros_like(b)
    for o in ordre[:i]: dessus|=(masques[o]>.5).astype(np.uint8)
    if cap: fg,a=prolonger(fg,a,cv2.dilate(dessus,np.ones((15,15))),cap)
    a=np.where(a<.02,0,a); ys,xs=np.nonzero(a>0); y0,y1,x0,x1=max(0,ys.min()-6),min(a.shape[0],ys.max()+7),max(0,xs.min()-6),min(a.shape[1],xs.max()+7)
    # sous l'alpha nul, on étale la couleur du bord (évite un liseré au filtrage des textures)
    r=np.dstack([fg,(a*255).round().astype(np.uint8)])[y0:y1,x0:x1]; r=etaler(r)
    Image.fromarray(r,'RGBA').save(f'{sortie}/{cle}.png'); print(nom,cle,r.shape[1],'x',r.shape[0],'tuiles',nt,f'{time.time()-t:.0f}s',flush=True)
    return [int(x0),int(y0),int(x1),int(y1)]
def etaler(r,pas=5):
    c=r[...,:3].astype(np.float32); w=(r[...,3:]>40).astype(np.float32); base=c*w; 
    for s in (2,6,18,54):
        k=(0,0); cb=cv2.GaussianBlur(base,k,s); wb=cv2.GaussianBlur(w,k,s)
        if wb.ndim==2: wb=wb[...,None]
        q=cb/np.maximum(wb,1e-5); f=(w[...,0]<.5)&(wb[...,0]>1e-3); c[f]=q[f]; base=np.where(f[...,None],q,base); w=np.maximum(w,f[...,None].astype(np.float32))
    return np.dstack([c.clip(0,255).astype(np.uint8),r[...,3]])
B={'le-big-states':dict(ordre=['pain_haut','steak1','steak2','bacon','ring1','ring2','pain_bas'],pre='bigstates-',src='le-big-states-sans-fleches.png'),
 'le-spicy':dict(ordre=['pain_haut','sauce','jal3','jal1','jal5','jal2','jal4','bacon','steak1','steak2','pain_bas'],pre='le-spicy-',src='le-spicy.png',plein=['pain_haut','jal1','jal2','jal3','jal4','jal5']),
 'le-montagnard':dict(ordre=['pain_haut','sauce','galette','steak1','steak2','pain_bas'],pre='le-montagnard-',src='le-montagnard.png',plein=['pain_haut']),
 'le-mac-10':dict(ordre=['sauce','goutte1','goutte2','pain_haut','poulet','steak1','steak2','pain_bas'],pre='le-mac-10-',src='le-mac-10.png',plein=['pain_haut'])}
if __name__=='__main__':
    for arg in sys.argv[1:]:
        nom,_,cles=arg.partition(':'); d=B[nom]; cles=cles.split(',') if cles else d['ordre']; so=f'couches/{nom}'; os.makedirs(so,exist_ok=True)
        img=np.asarray(Image.open(d['src']).convert('RGB')); M={c:np.asarray(Image.open(f"masques/{d['pre']}{c}.png")).astype(np.float32)/255 for c in d['ordre'] if os.path.exists(f"masques/{d['pre']}{c}.png")}
        for c in cles:
            if c in d.get('plein',[]):                     # objet sans trou : on bouche tout l'intérieur (lettres gravées, graines)
                b=(M[c]>.5).astype(np.uint8); cs,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); z=np.zeros_like(b); cv2.drawContours(z,[max(cs,key=cv2.contourArea)],-1,1,-1); M[c]=np.maximum(M[c]*z,z.astype(np.float32)*(cv2.erode(z,np.ones((3,3)))>0))
            bb=couche(nom,c,img,M,[k for k in d['ordre'] if k in M],None,so); json.dump(bb,open(f'{so}/{c}.json','w'))
