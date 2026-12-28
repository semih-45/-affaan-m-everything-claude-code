"""musique originale calée sur les images : 120 battements/minute, chute à 4 s, accents sur chaque vitrage et chaque chiffre
   python musique.py sortie.wav [dossier_pistes]"""
import sys,os,numpy as np,soundfile as sf; from scipy.signal import sosfilt,butter,fftconvolve,sosfiltfilt
SR=48000; DUR=33.5; N=int(SR*DUR); g=np.random.default_rng(7); B=.5; pi=np.pi
def note(n):                                                   # 'D3', 'Bb2', 'F#4'
    d=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[n[0]]; r=n[1:]; 
    if r[0]=='b': d-=1; r=r[1:]
    elif r[0]=='#': d+=1; r=r[1:]
    return 440*2**((d+12*(int(r)+1)-69)/12)
def filtre(x,fc,typ='low',o=2): return sosfilt(butter(o,np.clip(np.array(fc)/(SR/2),1e-4,.999),typ,output='sos'),x,axis=0)
def scie(f,n,ph=0.,det=0.):
    """dent de scie à bande limitée (PolyBLEP) ; f = fréquence fixe ou tableau"""
    f=np.broadcast_to(np.asarray(f,float)*2**(det/1200),(n,)); dt=f/SR; p=(ph+np.cumsum(dt))%1.; y=2*p-1; a=p<dt; b=p>1-dt; t=p[a]/dt[a]; y[a]-=2*t-t*t-1; t=(p[b]-1)/dt[b]; y[b]-=t*t+2*t+1; return y
def env(n,a,d,s=0.,r=.01,tenu=None):
    """attaque, chute exponentielle vers s, relâche"""
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4))*(s+(1-s)*np.exp(-np.maximum(0,t-a)/d)); h=n/SR-r if tenu is None else tenu; return e*np.clip(1-(t-h)/r,0,1)
def pose(b,x,t,v=1.):
    i=int(round(t*SR)); 
    if i>=len(b) or i+len(x)<=0: return
    k=max(0,-i); m=min(len(x)-k,len(b)-max(i,0)); b[max(i,0):max(i,0)+m]+=v*(x[k:k+m] if x.ndim==b.ndim else np.stack([x[k:k+m]]*2,1))
def balaye(x,f0,f1,typ='low',o=2,bloc=256,courbe=1.):
    """filtre dont la coupure glisse de f0 à f1"""
    y=np.zeros_like(x); nb=len(x)//bloc+1; zi=None
    for i in range(nb):
        s=x[i*bloc:(i+1)*bloc]
        if not len(s): break
        k=(i/max(1,nb-1))**courbe; fc=f0*(f1/f0)**k; w=np.clip(fc/(SR/2),1e-4,.98) if typ in('low','high') else np.clip(np.array([fc*.72,fc*1.38])/(SR/2),1e-4,.98); q=butter(o,w,typ,output='sos'); zi=np.zeros((q.shape[0],2)+x.shape[1:]) if zi is None else zi; y[i*bloc:(i+1)*bloc],zi=sosfilt(q,s,axis=0,zi=zi)
    return y
def reverb(dur=2.2,pre=.012,brillance=7500,basse=220,gr=1):
    n=int(SR*dur); t=np.arange(n)/SR; r=np.random.default_rng(gr).normal(size=(n,2))*np.exp(-6.2*t/dur)[:,None]; r=filtre(filtre(r,brillance),basse,'high'); r=np.concatenate([np.zeros((int(pre*SR),2)),r]); return r/np.sqrt((r**2).sum(0).mean())
RV_L,RV_C=reverb(2.6,.018,6500,240,1),reverb(.9,.006,8500,350,2)
def ajoute_rv(x,ir,q): return x+q*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
sat=lambda x,d=1.5:np.tanh(x*d)/np.tanh(d)
# ------------------------------------------------------------------ instruments
def kick(v=1.,long=.19,bas=61.):
    n=int(SR*.55); t=np.arange(n)/SR; f=bas+118*np.exp(-t/.030)+420*np.exp(-t/.0045); y=np.sin(2*pi*np.cumsum(f)/SR)*np.exp(-t/long)*np.minimum(1,t/.0008); y=sat(y*1.35,1.9); c=filtre(g.normal(size=n),[1800,9000],'band')*np.exp(-t/.0045)*.55; return v*(y+c)
def clap(v=1.):
    n=int(SR*.45); t=np.arange(n)/SR; e=sum(np.exp(-np.maximum(0,t-d)/.0055)*(t>=d) for d in(0,.011,.022))*.55+np.exp(-np.maximum(0,t-.030)/.095)*(t>=.030); x=np.stack([filtre(g.normal(size=n),[850,7200],'band') for _ in(0,1)],1)*e[:,None]; b=np.sin(2*pi*np.cumsum(190+80*np.exp(-t/.02))/SR)*np.exp(-t/.07)*.5; return v*(x*.8+b[:,None])
def hat(v=1.,d=.035,ouvert=False):
    n=int(SR*(.32 if ouvert else .11)); t=np.arange(n)/SR; m=sum(np.sign(np.sin(2*pi*f*t+g.random()*6)) for f in(3130,4270,5390,6710,7790,9410))/6; x=np.stack([filtre(.6*g.normal(size=n)+.7*m,7600,'high',3) for _ in(0,1)],1); return v*x*np.exp(-t/(.11 if ouvert else d))[:,None]
def nappe(nn,d,cut=(900,7000),det=16,v=1.,att=.004,rel=.10,voix=7,hp=170,oct_=True):
    """accord « supersaw » large"""
    n=int(SR*(d+rel)); y=np.zeros((n,2))
    for k,a in enumerate(nn):
        f=note(a)
        for c in(0,1):
            for j in range(voix): u=(j-(voix-1)/2)/((voix-1)/2); y[:,c]+=scie(f,n,g.random(),u*det+g.normal(0,1.2))*(1-.35*abs(u))
    y/=np.sqrt(len(nn)*voix)*1.6; y=balaye(y,cut[1],cut[0],'low',2,512,.55); y=filtre(y,hp,'high'); return v*y*env(n,att,d*1.6,.55,rel,d)[:,None]
def pince(a,d=.22,v=1.,cut=5200):
    n=int(SR*(d+.05)); f=note(a); x=.6*scie(f,n,g.random(),4)+.6*scie(f,n,g.random(),-5)+.35*np.sign(np.sin(2*pi*f/2*np.arange(n)/SR)); x=balaye(x,cut,420,'low',2,128,.45); return v*x*env(n,.002,d*.42,0,.03)
def basse(a,d,v=1.,cut=1100,cri=.8):
    n=int(SR*d); f=note(a); t=np.arange(n)/SR; x=scie(f,n,0,-7)+scie(f,n,.3,8)+.7*scie(f*2,n,.1,3); x=balaye(x,cut*(1+cri),cut*.38,'low',2,128,.5); s=np.sin(2*pi*f*t)*(.50 if f>45 else .42)+.75*np.sin(4*pi*f*t); return v*sat(.62*x+.62*s,1.9)*env(n,.003,d*1.4,.55,.012)
def meneur(a,d,v=1.,glisse=None):
    n=int(SR*(d+.12)); f=note(a); t=np.arange(n)/SR; F=f*2**((.10*np.sin(2*pi*5.4*t)*np.clip((t-.14)/.2,0,1))/12); 
    if glisse: F=F*(note(glisse)/f)**np.exp(-t/.028)
    x=np.stack([sum(scie(F,n,g.random(),q) for q in dd) for dd in((-9,0,11),(-12,3,8))],1)/2.2+.5*np.sin(2*pi*np.cumsum(F)/SR)[:,None]; return v*balaye(x,8200,3600,'low',2,256,.5)*env(n,.004,d*1.5,.6,.10,d)[:,None]
def montee(d,f0=300,f1=9000,v=1.,ton=True):
    n=int(SR*d); k=np.linspace(0,1,n); x=np.stack([balaye(g.normal(size=n),f0,f1,'band',2,512) for _ in(0,1)],1)*(k**2.1)[:,None]
    if ton: q=scie(note('D3')*2**(k*2.),n,0,5)+scie(note('D3')*2**(k*2.),n,.4,-6); x+=.16*(balaye(q,500,7000)*(k**1.6))[:,None]
    return v*x
def inverse(d=1.,v=1.): n=int(SR*d); t=np.arange(n)/SR; x=np.stack([filtre(g.normal(size=n),[1500,12000],'band') for _ in(0,1)],1)*np.exp(-t/(d*.24))[:,None]; return v*x[::-1]
def chute(d=1.6,f0=120,f1=44,v=1.): n=int(SR*d); k=np.linspace(0,1,n); f=f1+(f0-f1)*np.exp(-k*4.2); return v*sat(np.sin(2*pi*np.cumsum(f)/SR)*1.4,1.5)*np.exp(-k*2.6)*np.minimum(1,np.arange(n)/(.004*SR))
def coup(v=1.):
    """grand impact : grave + métal + souffle"""
    n=int(SR*1.9); t=np.arange(n)/SR; b=np.sin(2*pi*np.cumsum(56+110*np.exp(-t/.05))/SR)*np.exp(-t/.34); s=np.stack([filtre(g.normal(size=n),[120,5200],'band')*np.exp(-t/.16) for _ in(0,1)],1); m=sum(np.sin(2*pi*f*t+g.random()*6)*np.exp(-t/q) for f,q in((287,.5),(431,.42),(698,.32),(1103,.22),(1789,.15)))/5; return v*(sat(b*1.5,1.6)[:,None]*.9+.75*s+.22*m[:,None])
def caisse(d,v=1.):
    """roulement de caisse claire qui accélère"""
    y=np.zeros((int(SR*d)+4000,2)); t=0.; 
    while t<d-.01: k=t/d; n=int(SR*.12); u=np.arange(n)/SR; x=(filtre(g.normal(size=n),[700,8000],'band')*np.exp(-u/.035)+.6*np.sin(2*pi*(185+90*k)*u)*np.exp(-u/.045)); pose(y,x,t,.30+.70*k**1.4); t+=B/4 if k<.5 else B/8
    return v*y
# ------------------------------------------------------------------ composition (mesure = 2 s)
AC={'Dm':['D3','A3','D4','F4','A4','E5'],'Bb':['Bb2','F3','Bb3','D4','F4','C5'],'F':['F3','C4','F4','A4','C5','G4'],'C':['C3','G3','C4','E4','G4','D5'],'D':['D3','A3','D4','F#4','A4','D5']}; FO={'Dm':'D','Bb':'Bb','F':'F','C':'C','D':'D'}
SUITE={2:'Dm',3:'Bb',4:'F',5:'Dm',6:'Bb',7:'F',8:'C',9:'Dm',10:'Bb',11:'F',12:'C',13:'Dm',14:'Bb',15:'D'}
def grave(ac,o=1): r=FO[ac]; return r+str(o+(0 if r in('D','C','F') else 0)) if r!='Bb' else 'Bb'+str(o-1 if o>1 else 0)
def composer():
    P={k:np.zeros((N,2)) for k in('kick','perc','hats','basse','nappes','arp','lead','fx')}; K=[]
    def K_(t,v=1.,**q): pose(P['kick'],kick(v,**q),t); K.append((t,v))
    # 0-4 s : tension
    n=int(SR*4); t=np.arange(n)/SR; dr=np.stack([scie(note('D2'),n,.1,-6)+scie(note('D2'),n,.6,7)+.7*scie(note('A2'),n,.3,4*c) for c in(1,-1)],1); dr=balaye(dr,160,1500,'low',2,512,1.8)*.16; dr*=np.minimum(1,t/.35)[:,None]*(.55+.45*np.clip(np.sin(2*pi*t/(B/2)*.5)**2,0,1))[:,None]*np.where(t>3.78,np.clip((3.84-t)/.06,0,1),1)[:,None]; pose(P['nappes'],dr,0)
    for i in range(30):                                       # tic-tac qui se resserre
        t_=i*B/4
        if t_<3.7: pose(P['hats'],hat(.16+.16*(i%4==0)+.10*t_/4,.018),t_)
    for t_,v in((0,.75),(.5,.0),(1.,1.),(1.75,.35),(2.,1.),(2.75,.40),(3.,.9),(3.25,.55),(3.5,.7),(3.625,.6)):
        if v: K_(t_,v)
    pose(P['fx'],coup(.50),1.); pose(P['fx'],coup(.60),2.); pose(P['fx'],montee(1.84,260,8500,.42),2.); pose(P['fx'],caisse(.84,.34),3.); pose(P['fx'],inverse(1.1,.50),2.74)
    for i,a in enumerate(('D5','F5','A5','D5','F5','A5','Bb5','A5')): pose(P['arp'],pince(a,.16,.20+.03*i,2600),2.+i*B/2)
    # 4-8 s : la vitre éclate, le logo : ample, demi-tempo
    for m,ac in((2,'Dm'),(3,'Bb')):
        t0=m*2.; pose(P['nappes'],nappe(AC[ac],1.86,(1500,11500),18,.95,.003,.16),t0); pose(P['basse'],basse(grave(ac,1) if ac!='Bb' else 'Bb1',1.7,.95,900),t0)
        for d,v in((0,1.),(.75,.7),(1.25,.8)): K_(t0+d,v)
        pose(P['perc'],clap(.95),t0+1.)
    for i,(a,d) in enumerate((('A4',.5),('D5',.5),('F5',.75),('E5',.25),('D5',.5),('F5',.5),('A5',.75),('G5',.25))): pose(P['lead'],meneur(a,d*.92,.42),4.+sum(x[1] for x in (('A4',.5),('D5',.5),('F5',.75),('E5',.25),('D5',.5),('F5',.5),('A5',.75),('G5',.25))[:i]))
    pose(P['fx'],coup(1.15),4.); pose(P['fx'],chute(2.0,140,44,.85),4.); pose(P['fx'],montee(1.,400,9500,.34),7.); pose(P['fx'],inverse(.8,.42),7.2); pose(P['perc'],caisse(.5,.30),7.5)
    for i in range(16): pose(P['hats'],hat(.20 if i%4==2 else .10,.03),4.+i*B/2)
    # 8-10 s : la voiture se dévoile, creux tendu
    pose(P['fx'],coup(.75),8.); pose(P['nappes'],nappe(AC['F'],1.9,(420,1700),14,.62,.05,.1),8.); pose(P['basse'],basse('F1',.9,.8,420),8.); pose(P['basse'],basse('F1',.45,.85,700),9.); pose(P['basse'],basse('C2',.42,.8,900),9.5); K_(8.,1.); K_(9.,1.); K_(9.5,.75); K_(9.75,.6)
    for i,a in enumerate(('F4','A4','C5','F5','A4','C5','F5','A5','C5','F5','A5','C6','F5','A5','C6','F6')): pose(P['arp'],pince(a,.15,.16+.012*i,1500+260*i),8.+i*B/4)
    pose(P['fx'],montee(1.,350,9000,.30),9.); pose(P['fx'],inverse(.6,.40),9.4)
    # 10-32 s : plein tempo
    MOT={5:('D4','A4','D5','F5'),6:('D4','F4','Bb4','D5'),7:('C4','F4','A4','C5'),8:('C4','E4','G4','C5'),9:('D4','A4','D5','F5'),10:('D4','F4','Bb4','D5'),11:('C4','F4','A4','C5'),12:('C4','E4','G4','C5'),13:('D4','A4','D5','F5'),14:('D4','F4','Bb4','D5')}
    for m in range(5,15):
        t0=m*2.; ac=SUITE[m]; r=dict(Dm='D',Bb='Bb',F='F',C='C')[ac]; o={'D':1,'Bb':1,'F':1,'C':1}[r]; plein=m>=9; coups=m in(5,6,9)
        for b in range(4): K_(t0+b*B,1.)
        if m in(8,12): K_(t0+1.75,.7); pose(P['perc'],caisse(.5,.28),t0+1.5)
        for b in(1,3): pose(P['perc'],clap(.85),t0+b*B)
        for i in range(16): pose(P['hats'],hat((.17,.08,.13,.09)[i%4],.026),t0+i*B/4)
        for b in range(4): pose(P['hats'],hat(.24,ouvert=True),t0+b*B+B/2)
        for i,(d,l) in enumerate(((0,.23),(.25,.12),(.375,.12),(.5,.23),(.75,.23),(1.,.23),(1.25,.12),(1.375,.12),(1.5,.23),(1.75,.23))): pose(P['basse'],basse(r+str(o+(1 if i in(3,8) else 0)),l*.95,.86,820+(500 if plein else 0),1.1),t0+d)
        if coups:                                              # accords plaqués sur chaque vitrage / chaque chiffre
            for d in((0,1.) if m!=9 else(0,.5,1.,1.5)): pose(P['nappes'],nappe(AC[ac],.34 if m!=9 else .30,(900,12000),18,1.10,.002,.14),t0+d); pose(P['fx'],coup(.50 if m!=9 else .78),t0+d)
        else:
            for d,l in((0,.70),(.75,.48),(1.25,.70)): pose(P['nappes'],nappe(AC[ac],l*.95,(1300,10500 if plein else 7200),18,.88,.003,.10),t0+d)
        if m==8:
            for d in(0,.5,1.,1.5): pose(P['fx'],coup(.40),t0+d)
        q=MOT[m]
        for i in range(16): pose(P['arp'],pince(q[(0,2,1,3,2,1,3,2)[i%8]] if i%8!=6 else q[3],.15,.20 if plein else .23,3200+1500*(plein)),t0+i*B/4)
    ME=[(14.,'A4',.75),(14.75,'C5',.25),(15.,'F5',.75),(15.75,'E5',.25),(16.,'E5',.5),(16.5,'G5',.5),(17.,'E5',.5),(17.5,'C5',.45),(20.,'D5',.75),(20.75,'F5',.25),(21.,'Bb5',.5),(21.5,'A5',.45),(22.,'A5',.75),(22.75,'G5',.25),(23.,'F5',.5),(23.5,'C5',.45),(24.,'E5',.5),(24.5,'G5',.5),(25.,'C6',.75),(25.75,'Bb5',.22),(26.,'A5',.5),(26.5,'D5',.25),(26.75,'F5',.25),(27.,'A5',.75),(27.75,'G5',.22),(28.,'F5',.5),(28.5,'Bb4',.25),(28.75,'D5',.25),(29.,'F5',.5),(29.5,'E5',.45)]
    for t_,a,d in ME: pose(P['lead'],meneur(a,d*.93,.46),t_); pose(P['lead'],meneur(a[:-1]+str(int(a[-1])-1),d*.93,.20),t_)
    for t_,v in((14.,.6),(16.,.5),(20.,.8),(22.,.85),(24.,.7),(26.,1.)): pose(P['fx'],coup(v),t_)
    for t_ in(17.,21.,25.): pose(P['fx'],montee(1.,380,9500,.34),t_); pose(P['fx'],inverse(.7,.42),t_+.3)
    pose(P['fx'],montee(2.,250,9500,.36),28.); pose(P['perc'],caisse(1.,.30),29.)
    # 30-32 s : accord final
    pose(P['nappes'],nappe(AC['D'],1.5,(700,12000),18,1.15,.002,1.2),30.); pose(P['basse'],basse('D1',1.6,1.,700),30.); K_(30.,1.1); pose(P['fx'],coup(1.2),30.); pose(P['fx'],chute(1.9,130,44,.65),30.); pose(P['lead'],meneur('D5',1.3,.45),30.); pose(P['lead'],meneur('A5',1.3,.25),30.)
    for i,a in enumerate(('D5','F#5','A5','D6','A5','F#5','D5','A5')): pose(P['arp'],pince(a,.2,.24*(1-.09*i),4200),30.+i*B/4)
    return P,K
def pompe(K,prof=.72,rel=.17):
    """les nappes et la basse s'effacent à chaque grosse caisse"""
    e=np.ones(N); t=np.arange(N)/SR
    for t0,v in K: i=int(t0*SR); n=int(SR*.45); u=np.arange(n)/SR; d=1-prof*min(1,v)*np.exp(-(u/rel)**1.7); m=min(n,N-i); e[i:i+m]=np.minimum(e[i:i+m],d[:m])
    return e[:,None]
def limiteur(x,plafond=.89,ant=.004,rel=.09):
    a=np.abs(x).max(1); w=int(ant*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d; q=np.minimum(1,plafond/np.maximum(maximum_filter1d(a,2*w+1),1e-9)); y=np.empty_like(q); c=np.exp(-1/(rel*SR)); v=1.
    for i in range(0,len(q),16): s=q[i:i+16].min(); v=s if s<v else 1-(1-v)*c**16; v=min(v,s); y[i:i+16]=v
    return x*uniform_filter1d(y,w)[:,None]
def echo(x,d=.375,r=.34,m=.30):
    y=x.copy(); k=int(d*SR); v=m; z=x[:,::-1]
    for i in range(1,5): y[k*i:]+=v*z[:len(x)-k*i]; z=z[:,::-1]; v*=r/.3*.45
    return y
def mixer(P,K):
    d=pompe(K); d2=pompe(K,.45,.12); M={}
    M['kick']=filtre(P['kick'],42,'high')*.66; M['basse']=filtre(P['basse'],34,'high')*d*.60; M['nappes']=ajoute_rv(P['nappes']*d,RV_L,.10)*1.05; M['arp']=ajoute_rv(echo(filtre(P['arp'],320,'high')),RV_L,.09)*d2*.80; M['lead']=ajoute_rv(echo(filtre(P['lead'],260,'high'),.375,.30,.22),RV_L,.11)*d2*.80; M['perc']=ajoute_rv(filtre(P['perc'],160,'high'),RV_C,.10)*.95; M['hats']=P['hats']*1.25; M['fx']=ajoute_rv(filtre(P['fx'],42,'high'),RV_L,.12)*.68
    x=sum(M.values()); b=filtre(x,130); m_=b.mean(1,keepdims=True); x=x-b+m_                                        # graves au centre
    x=x-.55*filtre(x,58); x=x+.45*filtre(x,2600,'high',1); x=sat(x*.72,1.2);                                     # moins d'infra-basses, plus de présence : écoute au téléphone
    f=np.ones(N); e=int(31.2*SR); f[e:]=np.clip(1-(np.arange(N-e)/SR)/1.9,0,1)**1.4; return x*f[:,None],M
if __name__=='__main__':
    P,K=composer(); x,M=mixer(P,K); x=limiteur(x/np.abs(x).max()*1.45); sf.write(sys.argv[1],x.astype(np.float32),SR,subtype='PCM_24'); print('crête',np.abs(x).max().round(3),'efficace',np.sqrt((x**2).mean()).round(3))
    if len(sys.argv)>2: os.makedirs(sys.argv[2],exist_ok=True); [sf.write(f'{sys.argv[2]}/{k}.wav',(v*.8).astype(np.float32),SR) for k,v in M.items()]
