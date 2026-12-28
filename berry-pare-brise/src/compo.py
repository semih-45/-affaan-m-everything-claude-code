"""assemble : images 3D (EXR linéaires) + halo + étalonnage + textes -> vidéo
   python compo.py dossier_exr sortie.mp4 largeur [--pas 2] [--de 0 --a 960] [--son mix.wav] [--image N sortie.png] [--crf 16]"""
import os,sys,math,subprocess,argparse,tempfile; os.environ.setdefault('OMP_NUM_THREADS','1'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np,OpenEXR; import habillage as hb; cv2.setNumThreads(1); p=hb.p; IPS=30
def lire(f):
    with OpenEXR.File(f) as e:
        c=e.channels(); k=[n for n in c if n.split('.')[-1] in('RGB','RGBA')]
        return np.asarray(c[k[0]].pixels)[...,:3].astype(np.float32) if k else np.stack([np.asarray(c[n].pixels) for n in 'RGB'],-1).astype(np.float32)
COUPS=[(1.,.6),(2.,.6),(4.,1.6),(5.,.5),(5.5,.7),(9.,.6),(10.,1.),(11.,1.),(12.,1.),(13.,1.),(14.,.8),(16.,.9),(16.5,.7),(17.,.7),(17.5,.7),(18.,1.2),(18.5,1.2),(19.,1.2),(19.5,1.2),(20.,.8),(22.,1.),(24.,1.),(26.,.9),(28.,.4),(30.,.9)]
ECLAIRS=[(4.,1.6,24.),(8.,1.1,22.),(18.,.60,26.),(22.,.55,26.),(26.,.8,22.),(30.,.30,14.)]                    # lumière : (temps, force, vitesse de chute)
choc=lambda t,k:max([a*math.exp(-k*(t-b)) for b,a in COUPS if t>=b-1e-4] or [0.])
courbe=lambda x:np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def flou(x,s):
    """flou gaussien large, calculé en petit"""
    r=max(1,int(s/3)); h,w=x.shape[:2]; y=cv2.resize(x,(max(2,w//r),max(2,h//r)),interpolation=cv2.INTER_AREA) if r>1 else x; y=cv2.GaussianBlur(y,(0,0),s/r); return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR) if r>1 else y
def etalonne(x,t,W):
    """halo, courbe filmique (sans virer au cyan), vignettage, aberration, grain ; x = linéaire RVB"""
    H=W*16//9
    if x.shape[1]!=W: x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC if x.shape[1]<W else cv2.INTER_AREA)
    x=np.maximum(x,0); k=choc(t,10.); z=1+.030*k
    if z>1.0005: x=cv2.warpAffine(x,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=x.max(2,keepdims=True); s=x*np.clip((m-.75)/np.maximum(m,1e-6),0,1); s=np.minimum(s,9.); b=.34*flou(s,W/150)+.20*flou(s,W/48)+.11*flou(s,W/17)+.05*flou(s,W/7)
    ha=x*np.clip((m-3.)/np.maximum(m,1e-6),0,1); ha=np.minimum(ha,6.); q=cv2.resize(ha,(W//8,H//8),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),sigmaX=W/8/7,sigmaY=.8); tr=cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)*np.float32([.25,.55,1.])*.10       # traînée horizontale bleutée
    x=x+b+tr+.018*flou(x,W/9); ec=sum(a*math.exp(-v*(t-b_)) for b_,a,v in ECLAIRS if t>=b_-1e-4); x=x*(1.08+.55*ec)+np.float32([.34,.50,.66])*(.36*ec*ec)
    m=np.maximum(x.max(2,keepdims=True),1e-6); mc=courbe(m); a=x/m*mc; w=np.clip((m-1.1)/6.,0,1)**.8; a=a+(mc-a)*w*.85; y=.58*a+.42*courbe(x)
    ca=.0010+.0050*choc(t,9.)+.004*ec*.5; r=cv2.warpAffine(y[...,0],np.float32([[1+ca,0,-ca*W/2],[0,1+ca,-ca*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE); bl=cv2.warpAffine(y[...,2],np.float32([[1-ca,0,ca*W/2],[0,1-ca,ca*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE); y=np.dstack([r,y[...,1],bl]); y=np.clip(y*VIG(W),0,1)**(1/2.2)
    y=y+.030*np.sin((y-.5)*math.pi)*(1-abs(2*y-1))                                                     # léger contraste
    return y
_v={}
def VIG(W):
    if W not in _v: H=W*16//9; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx-W/2)/(W/2)*.72,(yy-H/2)/(H/2)*.80); _v[W]=(1-.36*np.clip(r-.35,0,1)**1.6)[...,None].astype(np.float32)
    return _v[W]
def image(i,dos,W,textes=True):
    t=i/IPS; f=f'{dos}/{i:05d}.exr'
    if os.path.exists(f): y=etalonne(lire(f),t,W)
    elif os.path.exists(f[:-3]+'npy'): y=etalonne(np.load(f[:-3]+'npy').astype(np.float32),t,W)
    else: y=np.full((W*16//9,W,3),.02,np.float32)
    if textes: A=hb.dessine(t,W).astype(np.float32)/255.; y=y*(1-A[...,3:])+A[...,:3]
    g=np.random.default_rng(i).normal(0,1,(y.shape[0]//2,y.shape[1]//2)).astype(np.float32); g=cv2.resize(g,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LINEAR); y=y+(g*.0085)[...,None]*(1-.6*y.max(2,keepdims=True)); return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def _un(a): return image(*a).tobytes()
def piste(son,t0,t1,dos):
    """son en AAC par fdkaac (l'encodeur de ffmpeg claque sur les bruits secs)"""
    w,m=dos+'/s.wav',dos+'/s.m4a'; subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{t0}','-t',f'{t1-t0}','-i',son,'-ar','48000','-ac','2','-c:a','pcm_s24le',w],check=True); subprocess.run(['fdkaac','-S','-b','256000','-o',m,w],check=True); return m
if __name__=='__main__':
    q=argparse.ArgumentParser(); q.add_argument('dos'); q.add_argument('sortie'); q.add_argument('W',type=int); q.add_argument('--pas',type=int,default=1); q.add_argument('--de',type=int,default=0); q.add_argument('--a',type=int,default=960); q.add_argument('--son'); q.add_argument('--image'); q.add_argument('--crf',type=int,default=16); q.add_argument('--proc',type=int,default=4); q.add_argument('--preset',default='medium'); q.add_argument('--debit',help='débit maximal, ex. 18M'); q.add_argument('--sans-texte',action='store_true'); a=q.parse_args(); H=a.W*16//9
    if a.image:
        L=[image(int(i),a.dos,a.W,not a.sans_texte)[...,::-1] for i in a.image.split(',')]; cv2.imwrite(a.sortie,np.hstack(L),[cv2.IMWRITE_JPEG_QUALITY,92]); sys.exit()
    from multiprocessing import Pool; I=list(range(a.de,a.a,a.pas)); T=tempfile.TemporaryDirectory(); cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.W}x{H}','-r',f'{IPS/a.pas:g}','-i','-']+(['-i',piste(a.son,a.de/IPS,a.a/IPS,T.name),'-map','0:v','-map','1:a','-c:a','copy'] if a.son else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset',a.preset,'-crf',str(a.crf)]+(['-maxrate',a.debit,'-bufsize',f'{2*int(a.debit[:-1])}M'] if a.debit else [])+(['-refs','4','-level','4.2'] if a.W<=1080 else [])+['-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',a.sortie]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(a.proc) as P_:
        for b in P_.imap(_un,[(i,a.dos,a.W,not a.sans_texte) for i in I],chunksize=2): pr.stdin.write(b)
    pr.stdin.close(); sys.exit(pr.wait())
