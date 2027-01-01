"""assemble : images 3D (EXR linéaires) + traversée du verre + halo + étalonnage -> vidéo
   python compo.py dossier_exr sortie.mp4 largeur [--pas 2] [--de 60 --a 1080] [--son mix.wav] [--image N sortie.png] [--crf 16]"""
import os,sys,math,subprocess,argparse,tempfile; os.environ.setdefault('OMP_NUM_THREADS','1'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np,OpenEXR,calage as ca; cv2.setNumThreads(1); p=lambda t,a,b:min(1.,max(0.,(t-a)/(b-a))); IPS=30
def lire(f):
    with OpenEXR.File(f) as e:
        c=e.channels(); k=[n for n in c if n.split('.')[-1] in('RGB','RGBA')]
        return np.asarray(c[k[0]].pixels)[...,:3].astype(np.float32) if k else np.stack([np.asarray(c[n].pixels) for n in 'RGB'],-1).astype(np.float32)
COUPS=[(ca.FISSURES[0][0],.7),(ca.FISSURES[1][0],.3),(ca.FISSURES[2][0],.45),(ca.FISSURES[3][0],.6),(ca.ECLATE,.8),(ca.ANNONCE[2],.6),(10.,1.),(11.,1.),(12.,1.),(13.,1.),(14.,.8),(16.,.8),(16.5,.7),(17.,.7),(17.5,.9),(18.,1.2),(18.5,1.2),(19.,1.2),(19.5,1.2),(20.,.8),(22.,1.),(24.,1.),(26.,.6),(27.,.9),(29.,.9),(26.+ca.FIN,.9),(28.+ca.FIN,.4),(30.+ca.FIN,.9)]
TRAVERSE=ca.TRAVERSE; ECLAIRS=[(TRAVERSE,.95,20.),(18.,.50,26.),(20.,.40,24.),(27.,.14,22.),(29.,.14,22.),(30.+ca.FIN,.30,14.)]                    # lumière : (temps, force, vitesse de chute)
choc=lambda t,k:max([a*math.exp(-k*(t-b)) for b,a in COUPS if t>=b-1e-4] or [0.])
courbe=lambda x:np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def flou(x,s):
    """flou gaussien large, calculé en petit"""
    r=max(1,int(s/3)); h,w=x.shape[:2]; y=cv2.resize(x,(max(2,w//r),max(2,h//r)),interpolation=cv2.INTER_AREA) if r>1 else x; y=cv2.GaussianBlur(y,(0,0),s/r); return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR) if r>1 else y
A_IN=np.float32([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]); A_OUT=np.float32([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]]); LUM=np.float32([.2126,.7152,.0722])
CONTRASTE,SATURATION,EXPO=1.16,1.22,1.0
def filmique(x):
    """rendu « pellicule » AgX (hautes lumières douces, bleus propres), un peu plus contrasté et saturé"""
    v=cv2.transform(np.maximum(x,1e-7),A_IN); v=(np.log2(np.maximum(v,1e-10))+12.47393)/16.5; v=np.clip(v,0,1); v2=v*v; v4=v2*v2; y=15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232
    y=np.power(np.maximum(y,0),CONTRASTE); l=(y@LUM)[...,None]; y=l+(y-l)*SATURATION; return np.clip(cv2.transform(y,A_OUT),0,1)
def traversee(x,t):
    """la caméra passe à travers le verre : l'image se déforme en onde, avec une fine dispersion des couleurs"""
    u=t-TRAVERSE
    if not -.12<u<.36: return x
    H,W=x.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); a,b=(xx-W/2)/(H/2),(yy-H/2)/(H/2); r=np.sqrt(a*a+b*b)+1e-5
    if u<0: k=p(u,-.12,0.)**2; d=.085*k*r*r
    else: rho=.10+4.6*u; w=.17+.55*u; q=(r-rho)/w; d=.075*math.exp(-6.5*u)*np.exp(-q*q)*np.sin(2.3*q)+.045*math.exp(-16*u)*r*r
    C=[]
    for i,f in enumerate((.80,1.,1.22)): m=1-d*f/r; C.append(cv2.remap(x[...,i],(W/2+a*m*H/2).astype(np.float32),(H/2+b*m*H/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    return np.dstack(C)
def etalonne(x,t,W):
    """halo discret, courbe pellicule, vignettage, aberration ; x = linéaire RVB"""
    H=W*16//9
    if x.shape[1]!=W: x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC if x.shape[1]<W else cv2.INTER_AREA)
    x=traversee(np.maximum(x,0),t); k=choc(t,10.); z=1+.022*k
    if z>1.0005: x=cv2.warpAffine(x,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=x.max(2,keepdims=True); s=x*np.clip((m-1.2)/np.maximum(m,1e-6),0,1); s=np.minimum(s,8.); b=.10*flou(s,W/190)+.055*flou(s,W/60)+.035*flou(s,W/20)+.018*flou(s,W/8)
    x=x+b+.012*flou(np.minimum(x,4.),W/10); ec=sum(a*math.exp(-v*(t-b_)) for b_,a,v in ECLAIRS if t>=b_-1e-4); x=x*(EXPO+.5*ec)+np.float32([.05,.26,1.])*(.28*ec*ec)
    y=filmique(x)
    ca=.0006+.0036*choc(t,9.)+.003*ec*.5; r=cv2.warpAffine(y[...,0],np.float32([[1+ca,0,-ca*W/2],[0,1+ca,-ca*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE); bl=cv2.warpAffine(y[...,2],np.float32([[1-ca,0,ca*W/2],[0,1-ca,ca*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE); return np.clip(np.dstack([r,y[...,1],bl])*VIG(W)**(1/2.2),0,1)
_v={}
def VIG(W):
    if W not in _v: H=W*16//9; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx-W/2)/(W/2)*.72,(yy-H/2)/(H/2)*.80); _v[W]=(1-.36*np.clip(r-.35,0,1)**1.6)[...,None].astype(np.float32)
    return _v[W]
def image(i,dos,W):
    t=i/IPS; f=f'{dos}/{i:05d}.exr'
    if os.path.exists(f): y=etalonne(lire(f),t,W)
    elif os.path.exists(f[:-3]+'npy'): y=etalonne(np.load(f[:-3]+'npy').astype(np.float32),t,W)
    else: y=np.full((W*16//9,W,3),.02,np.float32)
    g=np.random.default_rng(i).normal(0,1,(y.shape[0]//2,y.shape[1]//2)).astype(np.float32); g=cv2.resize(g,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LINEAR); y=y+(g*.0085)[...,None]*(1-.6*y.max(2,keepdims=True)); return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def _un(a): return image(*a).tobytes()
def piste(son,t0,t1,dos):
    """son en AAC par fdkaac (l'encodeur de ffmpeg claque sur les bruits secs)"""
    w,m=dos+'/s.wav',dos+'/s.m4a'; subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{t0}','-t',f'{t1-t0}','-i',son,'-ar','48000','-ac','2','-c:a','pcm_s24le',w],check=True); subprocess.run(['fdkaac','-S','-b','256000','-o',m,w],check=True); return m
if __name__=='__main__':
    q=argparse.ArgumentParser(); q.add_argument('dos'); q.add_argument('sortie'); q.add_argument('W',type=int); q.add_argument('--pas',type=int,default=1); q.add_argument('--de',type=int,default=round(ca.DEBUT*IPS)); q.add_argument('--a',type=int,default=round(ca.DUREE*IPS)); q.add_argument('--son'); q.add_argument('--image'); q.add_argument('--crf',type=int,default=16); q.add_argument('--proc',type=int,default=4); q.add_argument('--preset',default='medium'); q.add_argument('--debit',help='débit maximal, ex. 18M'); a=q.parse_args(); H=a.W*16//9
    if a.image:
        L=[image(int(i),a.dos,a.W)[...,::-1] for i in a.image.split(',')]; cv2.imwrite(a.sortie,np.hstack(L),[cv2.IMWRITE_JPEG_QUALITY,92]); sys.exit()
    from multiprocessing import Pool; I=list(range(a.de,a.a,a.pas)); T=tempfile.TemporaryDirectory(); cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.W}x{H}','-r',f'{IPS/a.pas:g}','-i','-']+(['-i',piste(a.son,a.de/IPS,a.a/IPS,T.name),'-map','0:v','-map','1:a','-c:a','copy'] if a.son else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset',a.preset,'-crf',str(a.crf)]+(['-maxrate',a.debit,'-bufsize',f'{2*int(a.debit[:-1])}M'] if a.debit else [])+(['-refs','4','-level','4.2'] if a.W<=1080 else [])+['-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',a.sortie]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(a.proc) as P_:
        for b in P_.imap(_un,[(i,a.dos,a.W) for i in I],chunksize=2): pr.stdin.write(b)
    pr.stdin.close(); sys.exit(pr.wait())
