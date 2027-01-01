# Relief de chaque couche : grille de profondeurs (en rayons de burger) tirée de la carte de profondeur de la photo
import sys, json, os, numpy as np, cv2
from PIL import Image
def relief(nom,cle,prof,axe,R,so,nx=120,marge=.14,echelle=.27,plat=None,arr=None):
    D='complets' if os.path.exists(f'complets/{nom}/{cle}.png') else 'couches'; x0,y0,x1,y1=json.load(open(f'{D}/{nom}/{cle}.json')); a=np.asarray(Image.open(f'{D}/{nom}/{cle}.png'))[...,3].astype(np.float32)/255
    H,W=prof.shape; d=prof[y0:y1,x0:x1]; s=8; w,h=max(2,(x1-x0)//s),max(2,(y1-y0)//s)
    d=cv2.resize(d,(w,h),interpolation=cv2.INTER_AREA); m=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    vis=(cv2.erode((m>.9).astype(np.uint8),np.ones((3,3)))>0)
    hid=np.zeros_like(vis)
    if arr is not None:                                             # zone prolongée (cachée sur la photo) : profondeur extrapolée
        mm=cv2.resize(arr[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_AREA); hid=vis&(mm<.5); vis&=~hid
    # remplissage progressif du relief hors de la partie visible
    z=np.where(vis,d,0).astype(np.float32); p=vis.astype(np.float32); zz=z.copy(); pp=p.copy()
    for sg in (1.5,4,10,26,70):
        g=cv2.GaussianBlur(z*p,(0,0),sg); q=cv2.GaussianBlur(p,(0,0),sg); f=(pp<.5)&(q>1e-3); zz[f]=(g/np.maximum(q,1e-6))[f]; pp[f]=1
    zz[pp<.5]=zz[pp>=.5].mean(); zz=cv2.GaussianBlur(zz,(0,0),1.0)
    ref=np.median(zz[vis]); 
    bord=[]                                                         # profondeur aux extrémités gauche / droite = axe du burger (z = 0)
    for j in range(h):
        k=np.flatnonzero(vis[j]); 
        if len(k)>w*.5: bord+=[zz[j,k[0]],zz[j,k[-1]]]
    z0=np.median(bord) if bord else ref; Z=(zz-z0)/echelle
    ny=max(24,int(nx*h/w)); gx=np.linspace(-marge,1+marge,nx+1); gy=np.linspace(-marge*w/h,1+marge*w/h,ny+1)
    G=cv2.remap(Z.astype(np.float32),*[v.astype(np.float32) for v in np.meshgrid(np.clip(gx,0,1)*(w-1),np.clip(gy,0,1)*(h-1))],cv2.INTER_LINEAR)
    G=np.clip(G,-1.15,1.25); G.astype(np.float32).tofile(f'{so}/{cle}.bin')
    return dict(nom=cle,x=[(x0-axe[0])/R,(x1-axe[0])/R],y=[(axe[1]-y1)/R,(axe[1]-y0)/R],px=[x1-x0,y1-y0],nx=nx,ny=ny,marge=[marge,marge*w/h],z=[float(G.min()),float(G.max())],axe=float(z0))
if __name__=='__main__':
    nom,prof,pre,so=sys.argv[1:5]; cles=sys.argv[5].split(','); ax,ay,R=[float(v) for v in sys.argv[6].split(',')]
    os.makedirs(so,exist_ok=True); im=Image.open(f'{nom}.png'); P=cv2.imread(prof,-1).astype(np.float32)/65535; P=cv2.resize(P,im.size,interpolation=cv2.INTER_CUBIC); L=[]
    for c in cles:
        M=np.asarray(Image.open(f'masques/{pre}{c}.png')).astype(np.float32)/255
        r=relief(nom,c,P,(ax,ay),R,so,arr=M); L.append(r); D='complets' if os.path.exists(f'complets/{nom}/{c}.png') else 'couches'; q=Image.open(f'{D}/{nom}/{c}.png'); q.save(f'{so}/{c}.webp',quality=92,method=4,alpha_quality=100); print(c,r['px'],[round(v,2) for v in r['z']],round(r['axe'],3),os.path.getsize(f'{so}/{c}.webp')//1024,'Ko')
    json.dump(dict(id=nom,couches=L),open(f'{so}/couches.json','w'))
