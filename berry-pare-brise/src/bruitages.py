"""bruitages calés sur l'image : vrais verres cassés et ventouses (son/sources, CC0) + sons fabriqués (chocs, souffles, déclics, moteur) -> piste stéréo
   python bruitages.py sortie.wav"""
import os,sys,math,numpy as np,soundfile as sf; from scipy.signal import resample; import musique as m,calage as ca; from musique import SR,filtre,balaye,pose,env,ajoute_rv,RV_L,RV_C,sat,pi
g=np.random.default_rng(77); N=int(SR*(ca.DUREE+1.5)); ca_T=ca.TRAVERSE      # instant où la caméra traverse le verre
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
def passage(v=1.):
    """la caméra traverse le verre : nappe de cristal aspirée, « voum » grave, puis le verre qui chante derrière nous"""
    n=int(SR*1.5); t=np.arange(n)/SR; c=np.zeros((n,2))
    for f,a_,q in((1046.5,.30,.42),(1568.,.28,.36),(2093.,.20,.30),(2793.8,.16,.24),(3520.,.12,.20),(5274.,.07,.14)):
        for s in(-1,1): c+=pan(a_*np.sin(2*pi*f*(1+.0022*s)*t+g.random()*6)*np.exp(-t/q)*(1+.35*np.sin(2*pi*(7+3*g.random())*t)),s*.7)
    r=c[:int(.42*SR)][::-1]*np.linspace(0,1,int(.42*SR))[:,None]**1.6; y=np.zeros((int(SR*2.0),2)); pose(y,r*.55,0); pose(y,c*.62,.42); k=int(SR*.55); u=np.arange(k)/SR
    pose(y,pan(sat(np.sin(2*pi*np.cumsum(44+85*np.exp(-u/.05))/SR)*1.5)*np.exp(-u/.17),0),.42,1.0); pose(y,np.stack([balaye(g.normal(size=k),7000,420,'band',2)*np.exp(-u/.10) for _ in(0,1)],1),.42,1.1); return v*y
def tole(v=1.):
    """chiffre lourd qui tombe sur le toit : tôle, basse, suspension"""
    n=int(SR*.75); t=np.arange(n)/SR; y=sat(np.sin(2*pi*np.cumsum(50+120*np.exp(-t/.022))/SR)*1.7)*np.exp(-t/.13)*1.05+filtre(g.normal(size=n),[140,1500],'band')*np.exp(-t/.030)*1.1
    for f,a_,q in((148,.42,.12),(236,.30,.10),(391,.24,.08),(642,.16,.055),(1130,.10,.035)): y+=a_*np.sin(2*pi*f*t+g.random()*6)*np.exp(-t/q)
    b=.10*np.sin(2*pi*np.cumsum(330+70*np.sin(2*pi*2.4*t))/SR)*np.exp(-np.maximum(0,t-.10)/.10)*(t>.08)*(1+.5*np.sin(2*pi*61*t)); return v*(y+b)
def rideau(d,v=1.):
    """rideau métallique qui monte : moteur, lames qui claquent, butée"""
    y=np.zeros((int(SR*(d+.6)),2)); n=int(SR*d); k=np.linspace(0,1,n); s=np.sin(pi*k)**.45; f=62+16*s; mo=(m.scie(1,n)*0+np.sin(2*pi*np.cumsum(f)/SR)+.6*np.sin(2*pi*np.cumsum(2*f)/SR+1)+.45*np.sin(2*pi*np.cumsum(5*f)/SR)); mo=sat(mo*.8)*s*.34+filtre(g.normal(size=n),[250,2400],'band')*s*.20; pose(y,pan(mo,0),0); t=0.; h=0.
    while t<d-.03:
        q=int(SR*.09); u=np.arange(q)/SR; c=filtre(g.normal(size=q),[700,7000],'band')*np.exp(-u/.0045)*1.1+sum(a_*np.sin(2*pi*f_*(1+.04*g.random())*u)*np.exp(-u/r) for f_,a_,r in((420,.40,.018),(880,.30,.014),(1570,.22,.010),(2640,.14,.008))); pose(y,pan(c*(.55+.35*g.random()),g.uniform(-.6,.6)),t,.62); t+=.105-.050*math.sin(pi*min(1.,t/d))+.006*g.random()
    q=int(SR*.4); u=np.arange(q)/SR; pose(y,pan(sat(np.sin(2*pi*np.cumsum(58+60*np.exp(-u/.02))/SR)*1.4)*np.exp(-u/.09)+filtre(g.normal(size=q),[500,5000],'band')*np.exp(-u/.010)*.8,0),d-.02,.85); return v*y
def tic(f=1.,v=1.): n=int(SR*.05); t=np.arange(n)/SR; return v*(filtre(g.normal(size=n),[2600,9000],'band')*np.exp(-t/.0018)+.35*np.sin(2*pi*1700*f*t)*np.exp(-t/.010))
def frappe(v=1.):
    """grand mot qui se pose : claquement court + basse"""
    n=int(SR*.4); t=np.arange(n)/SR; return v*(sat(np.sin(2*pi*np.cumsum(52+150*np.exp(-t/.016))/SR)*1.5)*np.exp(-t/.10)+filtre(g.normal(size=n),[900,8000],'band')*np.exp(-t/.006)*.8)
def ascension(d,v=1.,f0=196.,f1=587.3):
    """le cercle de lumière qui grandit : un son qui monte doucement, avec de l'air autour"""
    n=int(SR*d); k=np.linspace(0,1,n); f=f0*(f1/f0)**(k*k*(3-2*k)*.5+k*.5); y=np.zeros((n,2))
    for r,a in((1,.55),(1.503,.30),(2.004,.26),(3.01,.10)):
        for s in(-1,1): y+=pan(a*np.sin(2*pi*np.cumsum(f*r*(1+.0025*s))/SR+g.random()*6),s*.6)
    return v*y*(k**1.3*np.minimum(1,(1-k)/.05))[:,None]*(.85+.15*np.sin(2*pi*8*np.arange(n)/SR))[:,None]
def mots(F,t,n,pas,v=.22):
    """lettres qui arrivent une par une"""
    for i in range(n): pose(F,pan(tic(.9+.05*i,v),-.5+i/max(1,n-1)),t+pas*i)
def tout():
    F=np.zeros((N,2)); Pp=lambda x,t,v=1.,a=0.:pose(F,x if x.ndim==2 else pan(x,a),t,v)
    # 2-7,8 : un gravillon tape le pare-brise (la suite de la fissure est à la fin), la vitre éclate, le logo est là ; « bientôt disponible à Châteauroux »
    Pp(gravier(1.05),ca.FISSURES[0][0]-.004); Pp(fissure(.09,.55),ca.FISSURES[0][0]); Pp(explosion(1.25),ca.ECLATE-.012); Pp(souffle(1.3,180,3800,.75,0,.10),ca.ECLATE-.012); Pp(neon(.62),4.42); Pp(ding(2349,.16),4.60)
    for tt,s,n in zip(ca.ANNONCE,(-1,1,-1),(7,7,12)): Pp(souffle(.34,350,4600,.46,s,.86),tt-.29); Pp(frappe(.62),tt); mots(F,tt-.06,n,.016,.16)
    # 7-7,84 : la caméra plonge vers le logo, reste un instant devant son pare-brise, puis le traverse
    Pp(souffle(.64,220,4800,.95,0,.72),6.96); Pp(souffle(.32,600,5600,.60,0,.94),ca_T-.30); Pp(passage(1.),ca_T-.42); Pp(reel('coupe',.38,1.15),ca_T)
    # 8-11 : phares, la voiture entière apparaît, un reflet passe dessus, « on change tout ! »
    a_,b_=ca.TITRE; Pp(neon(1.),8.03); Pp(moteur(1.1,.10),8.05); Pp(souffle(1.0,300,5200,.34,1,.62),8.55); Pp(ding(2093,.12,.8),9.20); Pp(souffle(.34,350,4600,.45,-1,.86),a_-.28); Pp(frappe(.95),a_+.05); mots(F,a_-.02,8,.022,.20); Pp(souffle(.34,350,4600,.45,1,.86),b_-.24); Pp(frappe(1.15),b_+.10); mots(F,b_-.02,5,.022,.20)
    # 11-14 : pare-brise, vitres latérales, lunette arrière : chaque vitrage se décolle
    for i,(tt,s) in enumerate(((ca.DEPART['parebrise'],.2),(ca.DEPART['ar_d'],.5),(ca.DEPART['lunette'],-.3))): Pp(decolle(i,1.05,s),tt); Pp(souffle(.5,300,3400,.62,1 if i%2 else -1,.25),tt-.02); Pp(souffle(.34,400,5000,.45,-1 if i%2 else 1,.85),tt-.32); Pp(ding(2093 if i%2 else 1760,.10,.5),tt+.12)
    Pp(decolle(2,.55,.6),ca.DEPART['av_d']+.05)
    for tt in np.arange(11.3,15.8,.42): Pp(tintement(.055),tt,1,g.uniform(-1,1))
    # 14-16 : vue éclatée, « tout vitrage automobile »
    Pp(souffle(1.0,150,2600,.60,1,.45),13.65); Pp(frappe(.7),14.06); mots(F,14.04,11,.018,.15); Pp(frappe(.75),14.5); mots(F,14.48,10,.018,.15); Pp(souffle(.9,400,3000,.30,-1,.5),14.9)
    # 16-18 : vitrages neufs qui se clipsent, le pare-brise en dernier, balayage de lumière
    R=ca.RETOUR; FORT={R['lunette']:.85,R['ar_d']:.95,R['ar_g']:1.,R['parebrise']:1.12}
    for tt,f in sorted({**FORT,R['av_d']:1.05,R['coin_d']:1.1,R['av_g']:1.08,R['coin_g']:1.14}.items()): Pp(souffle(.32,500,4200,.42 if tt in FORT else .12,g.choice([-1,1]),.93),tt-.30); Pp(declic(1.05 if tt in FORT else .50,f),tt)
    Pp(ding(2093,.26),17.62); Pp(souffle(.5,300,5200,.6,0,.92),17.52)
    # 18-22 : « franchise », « offerte », « + », « 300 € » s'empilent sur le toit ; la pile saute et retombe sur « offerts » ; pluie de pièces
    for i,tt in enumerate(ca.OFFRE): Pp(souffle(.24,300,3800,.55,g.choice([-1,1]),.92),tt-.22); Pp(tole(1.05),tt); Pp(eclat(i,.30,.90+.05*i),tt); Pp(piece(.24+.03*i),tt+.02)
    Pp(souffle(.26,500,3600,.42,0,.5),19.80); Pp(tole(1.15),ca.PILE); Pp(piece(.42),20.); Pp(piece(.34),20.10); Pp(frappe(.6),ca.PILE)
    for i in range(34): Pp(ding(np.exp(g.uniform(np.log(2600),np.log(6200))),.075*(1-.018*i),.35),20.15+1.5*g.random()**.8,1,g.uniform(-1,1))
    Pp(souffle(.5,300,4800,.6,0,.93),21.52)
    # 22-26 : l'épingle se plante sur Châteauroux, le cercle grandit jusqu'à 150 km, puis la caméra plonge
    Pp(declic(1.2,.6),22.); Pp(frappe(.85),22.); Pp(ding(1174.7,.16,.9),22.02); mots(F,22.,11,.020,.14); Pp(ascension(ca.T1-ca.T0+.05,.30),ca.T0-.02); Pp(souffle(1.6,220,3600,.34,0,.92),ca.T0); mots(F,23.46,10,.016,.08)
    Pp(frappe(.95),24.); Pp(souffle(.9,200,3200,.62,0,.12),23.98); mots(F,23.92,13,.012,.12); Pp(ding(1174.7,.34,1.4),24.); Pp(ding(1760,.24,1.4),24.02); Pp(souffle(.6,300,5000,.70,0,.92),25.46)
    # 26-30 : devant le bureau, puis devant la maison : le fissuré part, le neuf se clipse
    A_,B_,C_=ca.LIEUX; Pp(souffle(.8,200,2600,.55,0,.2),A_-.02); Pp(frappe(.6),A_+.02)
    for t0,n1,n2,d1,d2 in((A_,8,13,.10,.44),(B_,9,8,.02,.26)): Pp(frappe(.55),t0+d1+.06); mots(F,t0+d1,n1,.016,.13); Pp(frappe(.65),t0+d2+.08); mots(F,t0+d2,n2,.016,.13)
    for i,tt in enumerate(ca.POSES): s=.35 if i else -.35; Pp(decolle(i,1.05,s),tt-.5); Pp(eclat(i+1,.20,1.05),tt-.49); Pp(souffle(.42,300,3600,.50,-1,.3),tt-.50); Pp(souffle(.40,500,4400,.45,1,.93),tt-.37); Pp(declic(1.15,.95+.08*i),tt); Pp(ding(1760 if i else 1568,.24,.9),tt+.03); Pp(ding(2637 if i else 2349,.13,.8),tt+.10)
    Pp(souffle(.56,260,4600,.80,1,.5),B_-.28); Pp(souffle(.34,400,4800,.50,1,.93),C_-.32)
    # 30-36 : l'enseigne s'allume, le rideau se lève, la voiture sort, coordonnées (instants de scene_fin + FIN)
    f=ca.FIN; Pp(neon(.85),25.98+f); Pp(neon(.45),26.24+f); Pp(souffle(.8,200,2600,.5,0,.2),25.98+f); Pp(neon(.40),26.55+f); a_,b_=ca.RIDEAU; Pp(declic(1.1,.55),a_); Pp(rideau(b_-a_-.05,.52),a_+.05)
    Pp(souffle(.34,400,4200,.40,0,.9),ca.VITRINE-.24); Pp(frappe(.75),ca.VITRINE+.08); Pp(ding(1568,.20,.8),ca.VITRINE+.10); mots(F,28.02+f,10,.018,.16); Pp(moteur(1.8,.15),28.25+f); Pp(frappe(.45),28.5+f); mots(F,28.5+f,20,.018,.09); Pp(piece(.30),29.+f); Pp(frappe(.40),29.+f)
    Pp(ding(2349,.24),30.02+f); Pp(bris(.22,1.6,40),30.+f); Pp(reel('coupe',.42,.95),30.+f); Pp(frappe(.7),30.+f)
    # 18-22, suite : les lettres de « franchise » se posent une à une, les 0, 0, € suivent le 3 (à la fin, pour ne rien changer aux autres sons)
    mots(F,ca.OFFRE[0],9,.020,.17); mots(F,ca.OFFRE[1]-.02,7,.012,.12); mots(F,ca.JUSQUA,7,.010,.13); mots(F,ca.PILE-.03,7,.012,.10)
    Pp(ding(1976,.30,.7),ca.OFFRE[2]); Pp(ding(2637,.16,.6),ca.OFFRE[2]+.05); Pp(tole(.50),ca.JUSQUA)      # le « + » sonne comme un cadeau de plus ; « jusqu'à » se relève
    Pp(tic(1.3,.40),29.08+ca.FIN); Pp(piece(.24),29.16+ca.FIN); Pp(frappe(.34),29.16+ca.FIN)      # écran de fin : le « + », puis la deuxième pastille
    for i in range(1,4): Pp(tole(.42-.05*i),ca.OFFRE[3]+.045*i); Pp(tic(1.,.30),ca.OFFRE[3]+.045*i)
    # 2-4, suite : la question se pose ligne par ligne, la fissure avance à chaque temps, l'air est aspiré juste avant l'éclat
    for t_,n in zip(ca.QUESTION,(8,12,11)): mots(F,t_-.05,n,.013,.15); Pp(frappe(.50),t_+.03)
    for (t_,_),d,v,i in zip(ca.FISSURES[1:],(.14,.20,.40),(1.,1.3,1.9),(1,3,2)): Pp(fissure(d,v),t_-.004); Pp(gravier(.36*v),t_-.004); Pp(reel(f'verre_{i}',.34*v,.80),t_)
    Pp(souffle(.50,260,4200,.50,0,.95),ca.ECLATE-.49)
    a=filtre(F,6500,'high'); F=F-.32*a      # aigus adoucis
    return ajoute_rv(F,RV_L,.075)
if __name__=='__main__': x=tout(); print('crête',np.abs(x).max().round(2)); sf.write(sys.argv[1],(x*.5).astype(np.float32),SR,subtype='FLOAT')
