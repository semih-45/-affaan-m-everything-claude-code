"""mixage : musique + bruitages + voix (la musique s'efface sous la voix), niveau final réglé en LUFS
   python mixage.py musique.wav bruitages.wav voix.wav|- sortie.wav [lufs] [dossier_pistes] [creux]
   dossier_pistes = pistes séparées de musique.py : sa grosse caisse et ses impacts viennent renforcer les coupes ; creux = part des bruitages retirée pendant que la voix parle (0.55 ; plus haut : voix plus nette)"""
import glob,os,sys,numpy as np,soundfile as sf; import musique as m,calage as ca; from musique import SR,filtre,limiteur,sat; from scipy.signal import sosfilt,resample_poly
D=ca.DUREE; N=int(SR*D); DEBUT=ca.DEBUT      # début du film
def lit(f):
    x,sr=sf.read(f,always_2d=True); x=x if sr==SR else resample_poly(x,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr),axis=0); x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]; return np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
def lufs(x):
    """niveau intégré (ITU-R BS.1770)"""
    k1=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585]]); k2=np.array([[1.,-2.,1.,1.,-1.99004745483398,.99007225036621]]); y=sosfilt(k2,sosfilt(k1,x,axis=0),axis=0); b=int(.4*SR); h=int(.1*SR); P=np.array([(y[i:i+b]**2).mean(0).sum() for i in range(0,len(y)-b,h)]); L=-.691+10*np.log10(np.maximum(P,1e-12)); k=L>-70; g=-.691+10*np.log10(P[k].mean())-10; k&=L>g; return -.691+10*np.log10(P[k].mean())
def enveloppe(x,att=.012,rel=.22):
    e=np.sqrt(np.convolve((x**2).mean(1),np.ones(960)/960,'same'))[::48]; y=np.empty_like(e); v=0.; a,r=np.exp(-1/(att*1000)),np.exp(-1/(rel*1000))
    for i,q in enumerate(e): v=q+(v-q)*(a if q>v else r); y[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(y))*48,y)
def renforts(dossier,kick=.32,fx=.55):
    P={os.path.basename(f)[:-4]:lit(f) for f in glob.glob(dossier+'/*.wav')}; return (P['kick']*kick+P['fx']*fx)/10**((lufs(sum(P.values()))+16)/20)
def mixe(mu,br,vo=None,cible=-11.5,niv=(1.,.62,1.),ren=None,avance=.12,creux=.55):
    """musique et bruitages baissent « avance » secondes avant chaque mot : l'attaque de la phrase reste nette"""
    mu=mu/max(1e-9,10**((lufs(mu)+16)/20))*niv[0]; mu=mu if ren is None else mu+ren; br=sat(br*.9,1.1)*niv[1]
    if vo is not None:
        k=np.abs(vo).max(1)>1e-4; vo=vo/max(1e-9,10**((lufs(vo)+14.5)/20))*niv[2]; e=np.clip(enveloppe(vo)/.10,0,1); q=int(avance*SR); e=np.maximum(e,np.concatenate([e[q:],np.zeros(q)])); e=np.convolve(e,np.ones(960)/960,'same'); mu=mu*(1-.50*e)[:,None]; md=filtre(mu,[900,4200],'band'); mu=mu-md*(.38*e)[:,None]; br=br*(1-creux*e)[:,None]
    x=mu+br+(vo if vo is not None else 0); x=filtre(x,28,'high'); a,q=int(DEBUT*SR),int(.004*SR); x[:a]=0; x[a:a+q]*=np.linspace(0,1,q)[:,None]
    for _ in range(3): x=x*10**((cible-lufs(limiteur(x)))/20)
    x=limiteur(x,.80); f=np.ones(N); q=int(.35*SR); f[-q:]=np.linspace(1,0,q)**1.5; return x*f[:,None]
if __name__=='__main__':
    a=sys.argv; x=mixe(lit(a[1]),lit(a[2]),None if a[3]=='-' else lit(a[3]),float(a[5]) if len(a)>5 else -11.5,ren=renforts(a[6]) if len(a)>6 else None,creux=float(a[7]) if len(a)>7 else .55); sf.write(a[4],x.astype(np.float32),SR,subtype='PCM_24'); print('LUFS',round(lufs(x),1),'crête',round(float(np.abs(x).max()),3))
