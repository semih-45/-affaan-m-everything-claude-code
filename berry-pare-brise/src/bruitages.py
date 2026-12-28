"""bruitages calés sur l'image : vrais verres cassés et ventouses (son/sources, CC0) + sons fabriqués (chocs, souffles, déclics, moteur) -> piste stéréo
   python bruitages.py sortie.wav"""
import os,sys,numpy as np,soundfile as sf; from scipy.signal import resample; import musique as m; from musique import SR,N,filtre,balaye,pose,env,ajoute_rv,RV_L,RV_C,sat,pi
g=np.random.default_rng(77)
def pan(x,a): a=np.clip(a,-1,1); return np.stack([x*np.sqrt((1-a)/2),x*np.sqrt((1+a)/2)],1)*1.41
def ton(f,d,dec): n=int(SR*d); t=np.arange(n)/SR; return np.sin(2*pi*f*t+g.random()*6)*np.exp(-t/dec)
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','son','sources'); _R={}
def reel(nom,v=1.,vit=1.,a=0.,b=None,large=.025):
    """vrai enregistrement : vit = vitesse de lecture (moins de 1 : plus grave et plus long), a-b = passage (s), large = écart gauche/droite"""
    if nom not in _R: _R[nom]=sf.read(os.path.join(SRC,nom+'.flac'))[0]
    x=_R[nom][int(a*SR):None if b is None else int(b*SR)].copy(); q=min(len(x)//4,int(.03*SR)); x[-q:]*=np.linspace(1,0,q); L=[resample(x,int(len(x)/(vit*(1+s*large)))) for s in(-1,1)]; n=min(map(len,L)); return v*np.stack([c[:n] for c in L],1)
def gravier(v=1.):
    """gravillon sur le pare-brise : « tac » sec + verre qui sonne"""
    n=int(SR*.5); t=np.arange(n)/SR; y=filtre(g.normal(size=n),[900,14000],'band')*np.exp(-t/.0035)*1.3+np.sin(2*pi*np.cumsum(150+500*np.exp(-t/.006))/SR)*np.exp(-t/.045)*.9
    for f,a,d in((2350,.30,.05),(3720,.26,.040),(5180,.20,.03),(7930,.16,.022),(1240,.22,.06)): y+=a*np.sin(2*pi*f*t+g.random()*6)*np.exp(-t/d)
    return v*y
def tintement(v=1.,grave=0.):
    """petit morceau de verre"""
    f=np.exp(g.uniform(np.log(2300-1100*grave),np.log(8600-3500*grave))); n=int(SR*(.10+.35*g.random())); t=np.arange(n)/SR; y=sum(a*np.sin(2*pi*f*r*t+g.random()*6)*np.exp(-t/(q*(.6+.8*g.random()))) for r,a,q in((1,1.,.055),(1.47,.55,.040),(2.09,.40,.028),(2.76,.25,.018))); y+=filtre(g.normal(size=n),[4000,15000],'band')*np.exp(-t/.002)*.8; return v*y
def fissure(d,v=1.):
    """craquement qui court : grains de plus en plus serrés"""
    y=np.zeros((int(SR*(d+.3)),2)); t=0.
    while t<d: k=t/d; n=int(SR*.018); u=np.arange(n)/SR; x=filtre(g.normal(size=n),[1800+1800*g.random(),12500],'band')*np.exp(-u/(.0012+.002*g.random())); pose(y,pan(x*(.35+.65*g.random()),g.uniform(-.9,.9)),t,v*(1-.55*k)); t+=g.exponential(.011+.022*k)
    for _ in range(5): pose(y,pan(tintement(.12),g.uniform(-1,1)),g.random()*d)
    return y
def bris(v=1.,d=2.4,n=150,ralenti=True):
    """pare-brise qui éclate : claque, rafale, puis pluie d'éclats au ralenti"""
    y=np.zeros((int(SR*(d+.6)),2)); k=int(SR*.5); t=np.arange(k)/SR; pose(y,np.stack([filtre(g.normal(size=k),[500,15000],'band')*(np.exp(-t/.018)*1.5+.5*np.exp(-t/.12)) for _ in(0,1)],1),0); pose(y,pan(sat(np.sin(2*pi*np.cumsum(70+260*np.exp(-t/.02))/SR)*1.6)*np.exp(-t/.10),0),0,.9)
    for i in range(n): a=g.random()**2.2*d; pose(y,pan(tintement(.42*np.exp(-a*1.05)+.05,g.random()*.8),g.uniform(-1,1)),.006+a)
    return v*y
def explosion(v=1.):
    """le pare-brise traversé : deux vrais bris empilés (un ralenti, plus grave), notre claque, puis les éclats qui retombent"""
    y=np.zeros((int(SR*3.4),2)); pose(y,bris(.62,2.6,120),0); pose(y,reel('verre_eclate',1.25,.93),0); pose(y,reel('miroir',1.15,.70),.004); pose(y,reel('verre_eclate',.55,.66,.86),.62); return v*y
def eclat(i,v=1.,vit=.9):
    """petit bris : un vrai verre + quelques tintements"""
    y=np.zeros((int(SR*1.4),2)); pose(y,bris(.45,.8,26),0); pose(y,reel(f'verre_{i%4+1}',1.1,vit),0); return v*y
def souffle(d,f0,f1,v=1.,sens=0,forme=.5):
    """passage d'air : monte puis retombe (forme = position du sommet)"""
    n=int(SR*d); k=np.linspace(0,1,n); e=np.where(k<forme,(k/forme)**2.2,((1-k)/(1-forme))**1.8); h=int(n*forme); x=g.normal(size=n); y=np.concatenate([balaye(x[:h],f0,f1,'band',2),balaye(x[h:],f1,f0*.8,'band',2)]); q=np.linspace(-.8,.8,n)*sens; return v*1.7*np.stack([y*e*np.sqrt((1-q)/2),y*e*np.sqrt((1+q)/2)],1)*1.41
def ventouse(v=1.):
    """vitre qu'on décolle : « pop » d'aspiration + joint + tintement"""
    n=int(SR*.30); t=np.arange(n)/SR; p=np.sin(2*pi*np.cumsum(240+520*np.clip(t/.05,0,1)**2*np.exp(-np.maximum(0,t-.05)/.05))/SR)*np.exp(-np.maximum(0,t-.03)/.028)*np.minimum(1,t/.004); s=filtre(g.normal(size=n),[600,5200],'band')*np.exp(-t/.05)*.45; y=pan(p*.9+s,0); 
    z=np.zeros((int(SR*.9),2)); pose(z,y,0); f=1480; u=np.arange(int(SR*.8))/SR; pose(z,pan(sum(a*np.sin(2*pi*f*r*u)*np.exp(-u/q) for r,a,q in((1,.16,.30),(2.32,.10,.16),(3.9,.05,.08))),0),.045); return v*z
def decolle(i,v=1.,s=0.):
    """vitre qu'on enlève : vraie ventouse + joint et résonance du verre"""
    y=pan(ventouse(.55).mean(1),s); pose(y,reel(f'ventouse_{i%4+1}',1.35,.80),0); return v*y
def declic(v=1.,f=1.):
    """vitre neuve qui se clipse : verrouillage net + basse courte"""
    n=int(SR*.28); t=np.arange(n)/SR; y=filtre(g.normal(size=n),[1500*f,11000],'band')*np.exp(-t/.0035)*1.1; q=np.roll(filtre(g.normal(size=n),[900*f,7000],'band')*np.exp(-t/.006),int(.034*SR)); q[:int(.034*SR)]=0; b=np.sin(2*pi*np.cumsum(82+130*np.exp(-t/.012))/SR)*np.exp(-t/.075); c=.20*np.sin(2*pi*2637*f*t)*np.exp(-t/.09)+.12*np.sin(2*pi*3951*f*t)*np.exp(-t/.06); return v*(y+q*.9+b*1.1+c)
def neon(v=1.):
    """LED qui s'allume : petit grésillement puis claquement"""
    n=int(SR*.55); t=np.arange(n)/SR; b=(m.scie(100,n)*.5+m.scie(200,n,.2)*.35)*np.where((t<.035)|((t>.10)&(t<.14))|(t>.18),1,0)*np.exp(-np.maximum(0,t-.18)/.16); return v*pan(filtre(b,[300,6500],'band')+filtre(g.normal(size=n),[2500,12000],'band')*np.exp(-t/.003)*.8,0)
def moteur(d,v=1.):
    """petite voiture électrique qui tourne"""
    n=int(SR*d); k=np.linspace(0,1,n); s=np.sin(pi*k)**.6; f=210+430*s; y=sum(a*np.sin(2*pi*np.cumsum(f*r)/SR) for r,a in((1,.45),(2.01,.30),(3.02,.18),(6.05,.12),(8.1,.07)))+filtre(g.normal(size=n),[300,2600],'band')*.35*s; q=np.sin(2*pi*k*1.); return v*np.stack([y*np.sqrt((1-.7*q)/2),y*np.sqrt((1+.7*q)/2)],1)*np.minimum(1,np.minimum(k/.08,(1-k)/.10))[:,None]
def ding(f=1318.5,v=1.,d=.9): n=int(SR*d); t=np.arange(n)/SR; return v*sum(a*np.sin(2*pi*f*r*t)*np.exp(-t/q) for r,a,q in((1,.6,.30),(2,.28,.18),(3.01,.14,.10),(4.2,.07,.06)))*np.minimum(1,t/.002)
def piece(v=1.):
    """tintement de pièce"""
    n=int(SR*.7); t=np.arange(n)/SR; f=np.where(t<.075,1975.5,2637.); return v*(np.sign(np.sin(2*pi*np.cumsum(f)/SR))*.25+.6*np.sin(2*pi*np.cumsum(f)/SR))*np.where(t<.075,1,np.exp(-(t-.075)/.17))
def tout():
    F=np.zeros((N,2)); Pp=lambda x,t,v=1.,a=0.:pose(F,x if x.ndim==2 else pan(x,a),t,v)
    # 0-4 : route, gravillon, fissure
    n=int(SR*4); t=np.arange(n)/SR; r=np.stack([filtre(g.normal(size=n),[60,900],'band') for _ in(0,1)],1); v=np.interp(t,[0,.6,.85,1.4,1.65,1.85,2.,2.6,3.,3.9,3.97,4.],[.8,.85,.25,.22,.8,.8,.25,.25,.7,1.5,1.6,0]); Pp(r*v[:,None]*.42,0)
    for tt in(.10,.36,.62,1.72,2.72,2.98,3.18,3.36,3.52,3.66,3.78,3.88): Pp(souffle(.22,300,1500,.30,g.choice([-1,1])),tt-.10)
    Pp(souffle(.45,400,5200,.55,.6,.86),.60); Pp(gravier(1.1),1.,1,.45); Pp(reel('miroir',.75,1.12,b=.16),1.); Pp(fissure(.30,.55),1.02); Pp(ding(880,.22,.35),1.12); Pp(ding(880,.22,.35),1.30); Pp(fissure(.62,1.),1.985); Pp(reel('miroir',.85,.86,b=.5),1.99); Pp(reel('verre_2',.30,.8),2.16); Pp(ding(740,.24,.3),2.12); Pp(ding(740,.24,.3),2.28); Pp(ding(740,.24,.3),2.44); Pp(fissure(.9,.50),3.05)
    # 4-8 : traversée du pare-brise, logo
    Pp(explosion(1.25),3.985); Pp(souffle(1.3,180,3800,.75,0,.18),3.95)
    for tt,s in((4.5,-1),(5.,1),(5.5,-1)): Pp(souffle(.42,350,4600,.60,s,.86),tt-.37); Pp(declic(.75,.8),tt)
    Pp(neon(.7),5.43); Pp(ding(1567,.30),5.5); Pp(ding(2349,.18),5.56); Pp(souffle(.95,250,5200,.85,0,.90),7.10); Pp(bris(.55,1.0,60),7.84); Pp(reel('coupe',.85,.88),7.84); Pp(reel('verre_eclate',.55,1.1,b=.9),7.86)
    # 8-10 : phares, révélation
    Pp(neon(1.),8.03); Pp(neon(.8),8.98); Pp(souffle(.6,200,2600,.55,-1,.4),8.98); Pp(moteur(1.2,.10),8.7)
    # 10-14 : chaque vitrage se décolle
    for i,(tt,s) in enumerate(((10.,.2),(11.,.5),(12.,-.3),(13.,0.))): Pp(decolle(i,1.05,s),tt); Pp(souffle(.5,300,3400,.62,1 if i%2 else -1,.25),tt-.02); Pp(souffle(.34,400,5000,.45,-1 if i%2 else 1,.85),tt-.32)
    Pp(decolle(2,.55,.6),11.125); Pp(decolle(3,.45,.7),11.25); Pp(decolle(1,.45,-.6),13.5)
    for tt in np.arange(10.3,15.8,.42): Pp(tintement(.055),tt,1,g.uniform(-1,1))
    Pp(souffle(1.0,150,2600,.60,1,.45),13.65); Pp(souffle(.9,400,3000,.35,-1,.5),14.8)
    # 16-18 : vitrages neufs qui se clipsent
    for tt,f in((16.,.85),(16.5,.95),(16.625,1.05),(16.75,1.1),(17.,1.),(17.5,1.12),(17.75,1.25)): Pp(souffle(.32,500,4200,.42 if tt not in(16.625,16.75,17.75) else .15,g.choice([-1,1]),.93),tt-.30); Pp(declic(1.05 if tt in(16.,16.5,17.,17.5) else .55,f),tt)
    Pp(ding(2093,.26),17.8); Pp(souffle(.5,300,5200,.6,0,.92),17.52)
    # 18-22 : 300 €
    for i,tt in enumerate((18.,18.5,19.,19.5)): Pp(souffle(.24,300,3800,.55,g.choice([-1,1]),.92),tt-.22); Pp(eclat(i,.62,.84+.05*i),tt); Pp(piece(.24+.03*i),tt+.02)
    Pp(piece(.42),20.); Pp(piece(.34),20.10); Pp(souffle(.7,250,2600,.55,0,.35),19.58); Pp(souffle(.5,300,4800,.6,0,.93),21.52)
    # 22-26 : carte, la voiture trace le cercle
    Pp(declic(1.2,.6),22.); Pp(moteur(1.95,.24),22.12)
    import json; q=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','donnees','ancres.json'); V=json.load(open(q))['villes'] if os.path.exists(q) else {}
    for i,(k,tt) in enumerate(sorted(V.items(),key=lambda a:a[1])): Pp(ding([1174.7,1318.5,1568.,1760.,2093.,2349.3][i%6]*(1 if i<6 else 1.5),.17,.5),tt)
    Pp(souffle(.9,200,3200,.62,0,.12),23.98); Pp(ding(1174.7,.34,1.4),24.); Pp(ding(1760,.24,1.4),24.02); Pp(souffle(.6,300,5000,.62,0,.92),25.46)
    # 26-32 : écran de fin
    Pp(neon(.8),26.); Pp(souffle(.8,200,2600,.5,0,.2),25.98)
    for tt in(27.,27.5,28.): Pp(souffle(.24,500,4200,.32,g.choice([-1,1]),.9),tt-.2); Pp(declic(.60,1.1),tt)
    Pp(piece(.30),28.05); Pp(ding(2349,.24),30.02); Pp(bris(.28,1.6,40),30.); Pp(reel('coupe',.42,.95),30.)
    a=filtre(F,6500,'high'); F=F-.32*a      # aigus adoucis
    return ajoute_rv(F,RV_L,.075)
if __name__=='__main__': x=tout(); print('crête',np.abs(x).max().round(2)); sf.write(sys.argv[1],(x*.5).astype(np.float32),SR,subtype='FLOAT')
