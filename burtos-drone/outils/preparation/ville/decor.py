# Décor de la plongée : façades éclairées (photos redressées), rue, et affiche HD de l'écran dans lequel la caméra entre
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI); sys.path.insert(0,ICI+'/../photos')
from visuels import *
import os
Image.MAX_IMAGE_PIXELS=None
V=AT+'/ville/'; A=R+'burtos-drone/assets/ville/'; HD=AT+'/hd/'
def redresse(n,C,w,h):
    im=np.asarray(Image.open(V+f'brutf/{n:03d}.jpg').convert('RGB')); return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(C),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_AREA).astype(np.float32)/255
def teinte(a,chaud,force=.8,contraste=1.15,lum=1.,noir=.03):
    """la couleur d'origine (souvent verdâtre) est remplacée par une lumière de bureau chaude ou froide"""
    l=a@np.array([.3,.55,.15],np.float32); l=np.clip((l-noir)*contraste,0,1); c=np.array(chaud,np.float32); t=l[...,None]**np.array([.9,1.,1.15],np.float32)*c; return np.clip((a*(1-force)+t*force)*lum,0,1)
if 'facades' in sys.argv:
    k=4080/1600; b=redresse(62,[(36*k,298*k),(1470*k,318*k),(1500*k,1075*k),(6*k,1058*k)],2048,1100); k=4288/1600; c=redresse(71,[(892*k,195*k),(1372*k,322*k),(1372*k,935*k),(892*k,885*k)],1024,1024); d=redresse(71,[(385*k,310*k),(800*k,200*k),(800*k,885*k),(385*k,905*k)],1024,1024); a=redresse(0,[(0,0),(3854,0),(3854,2560),(0,2560)],2048,1360)
    L={'a':teinte(a,(1.35,1.02,.62),.85,1.5,1.1),'b':teinte(b,(1.12,1.06,1.0),.5,1.25,.95),'c':teinte(c,(1.25,1.0,.68),.35,1.2,1.05),'d':teinte(d,(1.25,.98,.62),.35,1.2,1.05),'e':teinte(a[:,::-1],(.72,.95,1.35),.8,1.35,.95)}
    V_=[]
    for n,x in L.items(): i=Image.fromarray((x*255).astype(np.uint8)); i.save(A+f'facade-{n}.jpg',quality=90); i.thumbnail((500,400)); V_.append(i); print(n,x.shape,round(float(x.mean()),3))
    # rue vue de dessus : 20 m x 80 m, 1024 x 4096 px
    w,h=1024,4096; r=np.random.default_rng(4); g=np.zeros((h,w),np.float32)
    for s,f in ((1,.5),(4,.8),(24,1.),(120,1.2)): z=cv2.resize(r.random((h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)-.5; g+=z*f*.16
    base=np.array([.052,.050,.062],np.float32)*(1+g[...,None]*1.2); px=w/20.
    def trait(x,y0,y1,l,c,a=1.):
        x0,x1=int((x-l/2)*px),int((x+l/2)*px); base[int(y0*h/80):int(y1*h/80),x0:x1]=base[int(y0*h/80):int(y1*h/80),x0:x1]*(1-a)+np.array(c,np.float32)*a*(1+g[int(y0*h/80):int(y1*h/80),x0:x1,None])
    for x in (4.2,15.8): trait(x,0,80,.16,(.52,.50,.46),.8)
    for x in (7.1,12.9):
        for y in np.arange(0,80,8): trait(x,y,y+3.2,.15,(.60,.58,.54),.85)
    for d_ in (-.16,.16): trait(10+d_,0,80,.12,(.62,.42,.06),.85)
    for i in range(7): trait(4.9+i*1.7,4,7.4,.75,(.58,.56,.53),.8)
    base[:,:int(3.4*px)]=base[:,:int(3.4*px)]*.5+np.array([.085,.075,.075],np.float32)*(1+g[:,:int(3.4*px),None]); base[:,int(16.6*px):]=base[:,int(16.6*px):]*.5+np.array([.085,.075,.075],np.float32)*(1+g[:,int(16.6*px):,None])
    lum=np.zeros((h,w,3),np.float32)
    for n_ in range(44):
        cx,cy,sx,sy,f=r.uniform(0,w),r.uniform(0,h),r.uniform(40,120),r.uniform(160,620),r.uniform(.2,1); yy,xx=np.mgrid[0:h:8,0:w:8]; co=np.array([(1,.62,.20),(1,.72,.35),(1,.18,.22),(.35,.62,1),(1,.35,.62)][r.integers(0,5)],np.float32)
        lum+=cv2.resize((np.exp(-((xx-cx)/sx)**2-((yy-cy)/sy)**2)*f).astype(np.float32),(w,h))[...,None]*co
    base=base*.62; base=base*(1+lum*5.5*(1+g[...,None]*2.5)); i=Image.fromarray((np.clip(base,0,1)**(1/2.2)*255).astype(np.uint8)); i.save(A+'rue.jpg',quality=90); i=i.crop((0,0,1024,1400)); i.thumbnail((500,400)); V_.append(i)
    o=Image.new('RGB',(1520,820)); 
    for k_,v in enumerate(V_): o.paste(v,((k_%3)*508,(k_//3)*408))
    o.save(V+'vue-decor.jpg',quality=88)
if 'ecran' in sys.argv:
    # burger entier en HD, recomposé avec ses couches détourées (de bas en haut)
    nom='le-big-states'; W,H=Image.open(HD+nom+'.png').size; t=Image.new('RGBA',(W,H),(0,0,0,0))
    for c in ('pain_bas','ring2','ring1','bacon','steak2','steak1','pain_haut'): D_='complets' if c=='pain_bas' else 'couches'; x0,y0,x1,y1=json.load(open(HD+f'{D_}/{nom}/{c}.json')); q=Image.open(HD+f'{D_}/{nom}/{c}.png').convert('RGBA'); t.alpha_composite(q,(x0,y0))
    b=t.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox(); print('boîte',b); t.crop(b).save(V+'big-states-hd.png')
    w,h=1800,3000; f=rayons(w,h,.5,.42); p=t.crop(b); p=p.resize((int(p.width*h*.66/p.height),int(h*.66)),Image.LANCZOS); poser(f,p,w*.5,h*.40)
    for i,x in enumerate(['LE BIG','STATES']): o=ajuste(x,w*.88,h*.115); poser(f,o,w*.5,h*(.86+(i-.5)*.125))
    f.save(A+'ecran.jpg',quality=92); v=f.copy(); v.thumbnail((700,1100)); v.save(V+'vue-ecran.jpg',quality=88); print('écran',f.size,'burger',p.size)
