"""7,87 s -> 18 s : la caméra sort du verre du logo et découvre la voiture entière, « On change tout ! », puis chaque vitrage se détache avec son nom
   écrit sur le verre, vue éclatée, vitrages neufs remis en place (le toit reste sur la voiture)
   python scene_voiture.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; import calage as ca
a=sys.argv; TX=json.load(open(D+'/config/textes.json'))
RAD=math.radians; FOC=40.; SIN=lambda x:math.sin(x)
def orbite(az,dist,haut,cible,foc=FOC,roulis=0.): A=RAD(az); c=Vector(cible); p_=Vector((c.x+dist*math.cos(A),c.y+dist*math.sin(A),haut)); return p_,viser(p_,c,RAD(roulis)),foc
def rampe(t,t0,t1,av=.16,ap=.12):
    """-1 -> 0 en arrivant (freinage), 0 pendant le plan, 0 -> 1 en partant (accélération)"""
    return -(1-e_out(p(t,t0,t0+av),3)) if t<t0+av else e_in(p(t,t1-ap,t1),2)
# ------------------------------------------------------------------ caméra, plan par plan
PLANS=[ca.TRAVERSE,11.,12.,13.,14.,18.]
def decouverte(az,dist,haut,cz,foc,roulis=0.): A=RAD(az); return (.06+dist*math.cos(A),.10+dist*math.sin(A),haut,.06,.10,cz,foc,roulis)
ENTREE=[(ca.TRAVERSE,(8.0,.16,3.10,1.2,.12,1.22,35,1.)),(8.42,(6.95,-.95,2.05,.35,.10,1.12,37.5,.2)),(9.30,decouverte(-22,7.95,.98,1.46,41.5)),(10.05,decouverte(-27.5,7.82,.86,1.50,42)),(11.12,decouverte(-31.5,7.62,.80,1.52,42))]
ELAN=(-5.603,.241,-1.345,-2.586,.241,-1.517,0.,-2.41)                                          # vitesse de la caméra quand elle traverse le verre (fin de scene_ouverture)
def cam(t):
    if t<11.: v=trajet(t,ENTREE,.0,ELAN,(-.42,-.36,-.04,0,0,.015,0,0)); s=.025*math.exp(-10*max(0,t-ca.TRAVERSE)); sec=Vector((0,s*math.sin(t*97),s*math.sin(t*83+1))); pos=Vector(v[:3])+sec; return pos,viser(pos,Vector(v[3:6])+sec*.5,RAD(float(v[7]))),float(v[6])
    if t<12.: u=t-11.; r=rampe(t,11.,12.); return orbite(-19+8*u,5.45-.40*u+1.6*(-min(0,r))-1.5*max(0,r),1.80,(.71,0,1.20),42,1.5*r)
    if t<13.: u=t-12.; r=rampe(t,12.,13.); return orbite(-76+10*u,5.3-.40*u+1.6*(-min(0,r))-1.4*max(0,r),1.62,(-.22,0,1.10),42,-1.5*r)
    if t<14.: u=t-13.; r=rampe(t,13.,14.); return orbite(-161-9*u,5.4-.40*u+1.6*(-min(0,r))-1.4*max(0,r),1.85,(-1.0,0,1.12),42,1.5*r)
    C=[(14.,(-52,6.6,4.6,1.0,44)),(14.45,(-46,7.9,3.9,1.18,40)),(16.,(-25,8.1,3.2,1.16,40)),(17.40,(3,8.0,2.1,1.02,40)),(18.25,(24,4.7,.95,.78,40))]; v=trajet(t,C,.1); return orbite(v[0],v[1],v[2],(.1,0,v[3]),v[4])
def cadre_cam(t): q=cam(t); return q[0],q[1],q[2]
def ecran(t,x,y,d):
    """point 3D vu à l'écran en (x,y) (-1..1) à la distance d de la caméra de l'instant t"""
    p_,q,f=cam(t); return p_+q@Vector((x*d*10.125/f,y*d*18/f,-d))
# ------------------------------------------------------------------ vitrages
G1=ca.DEPART                                                                                   # départ de chaque vitrage
HERO=dict(parebrise=(11.5,0.,.20,3.18,(9,-8,-2.5)),ar_d=(12.5,-.17,.50,2.35,(-10,-6,-3)),av_d=(12.5,.02,.03,2.52,(-10,-4,-3)),coin_d=(12.5,.70,.44,2.6,(-16,-4,-8)),lunette=(13.5,0.,.27,2.75,(-9,-8,2.5)))     # instant de référence, x, y, distance, (lacet, tangage, roulis)
LOIN=dict(parebrise=(1.02,0,.98),lunette=(-.86,0,1.02),av_d=(.22,-1.02,.44),ar_d=(-.34,-1.02,.50),coin_d=(.66,-1.00,.36),av_g=(.22,1.02,.44),ar_g=(-.34,1.02,.50),coin_g=(.66,1.00,.36))
RET=ca.RETOUR
ORDRE=['parebrise','ar_d','av_d','coin_d','lunette','av_g','ar_g','coin_g']      # le toit n'en fait pas partie : il reste sur la voiture
def mouvement(v):
    n=v.nom; g=hasard(sum(map(ord,n))); ph=g.random()*6
    def fn(t):
        c=v.centre
        if t<14.:
            if n not in G1 or t<G1[n]: return c,Quaternion(),0.
            tr,x,y,d,(la,ta,ro)=HERO[n]; u=t-G1[n]; q0=cam(tr)[1]; k=ressort(u,2.1,.72) if u<.9 else 1.; h=ecran(tr,x,y,d); k1=e_out(p(u,0,.10),2)
            l=RAD(la)*(1-1.7*lisse(p(u,.10,1.05))); q=v.vers(q0,min(1.,e_out(p(u,.02,.26),3)),RAD(ta),l,RAD(ro)*(1-.5*u)); pos=c.lerp(h,k)+v.n*(.16*math.sin(pi*p(u,0,.22))); return pos,q,1.
        if n in RET and t>=RET[n]: return c,Quaternion(),0.
        u=t-14.; k=.55+.45*ressort(u,1.5,.60); r=p(t,RET[n]-.40,RET[n]); r=r**2.6; f=.045*math.sin(1.3*u+ph); pos=c+Vector(LOIN[n])*k*(1-r)+Vector((0,0,f*(1-r))); ax=Vector((math.sin(ph),math.cos(ph),.4)).normalized(); q=Quaternion(ax,RAD(3)*math.sin(1.1*u+ph)*(1-r))
        if n in('parebrise',): q=Quaternion((0,1,0),-RAD(7)*(1-r))@q
        return pos,q,1-r
    return fn
def construire(T):
    O=voiture(); s=bpy.context.scene; matieres_vitres(); matieres_titres(); I={}; sol_studio(); ciel(180.,force=1.)
    I['P']={n:o for n,o in (('plafond',panneau('plafond',(.2,0,3.9),(.2,0,0),6.4,2.8,11.5,(.88,.95,1.),fondu=(.5,.42))),('gauche',panneau('gauche',(.6,3.7,1.5),(.2,0,.55),5.2,.55,13.,(.62,.82,1.),.6)),('droite',panneau('droite',(.6,-3.7,1.5),(.2,0,.55),5.2,.55,9.,(.30,.60,1.),.6)),('contre',panneau('contre',(-4.6,0,2.4),(0,0,.8),4.5,.9,16.,(.45,.72,1.),.6)),('devant',panneau('devant',(5.2,0,2.6),(0,0,.8),4.5,.7,9.,(.62,.82,1.),.6)),('balai',panneau('balai',(3,0,2.6),(0,0,.5),.55,4.4,0.,(.95,.98,1.),.8)))}
    sans_sol(*I['P'].values()); V=I['V']={n:Vitre(n) for n in ORDRE}; TE=dict(parebrise=(.93,.975,.99),av_d=(.93,.975,.99),av_g=(.93,.975,.99),coin_d=(.93,.975,.99),coin_g=(.93,.975,.99),ar_d=(.62,.74,.84),ar_g=(.62,.74,.84),lunette=(.62,.74,.84))
    for n,v in V.items():
        m=verre_plateau('verre_'+n,TE[n],phys=POSE[2]); 
        for i,q in enumerate(v.o.data.materials):
            if q.name.startswith('Cristal'): v.o.data.materials[i]=m
        lampe(refaire('lis_'+n),(.10,.50,1.),7.); v.lis=v.lisere(MAT['lis_'+n]); lampe(refaire('txt_'+n),(.92,.97,1.),0.)
    b=TX['vitrages']; I['txt']={'parebrise':V['parebrise'].ecrire([b[0]],MAT['txt_parebrise'],.82,dv=-.03),'ar_d':V['ar_d'].ecrire([b[1].split()[0]],MAT['txt_ar_d'],.74),'av_d':V['av_d'].ecrire([b[1].split()[1]],MAT['txt_av_d'],.74,du=-.03),'lunette':V['lunette'].ecrire(b[2].split(),MAT['txt_lunette'],.70,haut=.66,dv=-.02)}
    for n,v in V.items(): f=mouvement(v); I.setdefault('mv',{})[n]=f; animer(v.o,lambda t,f=f:f(t)[:2],T)
    # « on change tout ! »
    r,L,h,Q=bloc([TX['change_1'],TX['change_2']],[4.10,2.95],[MAT['titre_blanc'],MAT['titre_bleu']],.20,.34); A=RAD(-29.); I['titre']=r; I['tl']=L; r.matrix_world=vers_camera((-2.5*math.cos(A),-2.5*math.sin(A),2.02),A)
    for li,(lt,t0) in enumerate(zip(L,ca.TITRE)):
        for i,o in enumerate(lt):
            z0=Vector(o.location); d=t0+.022*i
            animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,-.10*(1-e_out(p(t,d,d+.22),3)),2.6*(1-e_out(p(t,d-.10,d+.12),2)))),Quaternion((0,1,0),.7*(1-e_out(p(t,d-.10,d+.16),3)))),T); o['t0']=d; o.visible_glossy=False      # sol propre : seule la voiture s'y reflète
    # « tout vitrage automobile »
    r2,L2,h2,Q2=bloc([TX['tout_1'],TX['tout_2']],2.66,[MAT['titre_blanc'],MAT['titre_bleu']],.12,.30); I['titre2']=r2; I['tl2']=L2
    def suit(t): A=math.atan2(cam(t)[0].y,cam(t)[0].x); M=vers_camera((2.55*math.cos(A)+.1,2.55*math.sin(A),.10),A,1.,-.10); return M.to_translation(),M.to_quaternion()
    animer(r2,suit,T)
    for li,(lt,t0) in enumerate(zip(L2,(14.06,14.5))):
        for i,o in enumerate(lt): z0=Vector(o.location); d=t0+.018*i; s_=17.20+.011*i+.03*li; animer(o,lambda t,z0=z0,d=d,s_=s_:(z0+Vector((0,-.95*(1-rebond(p(t,d,d+.34),1.2))-1.15*e_in(p(t,s_,s_+.24),2),0)),Quaternion()),T); o['t0']=d; o['t1']=s_+.25
    c=I['cam']=camera(FOC); animer(c,lambda t:cam(t)[:2],T); return s,I
BATT=[10.,11,12,13,14,16,16.5,17,17.5]
coup=lambda t,L=BATT,k=7.:max([math.exp(-k*(t-b)) for b in L if t>=b] or [0.])
def lumiere(I,t):
    """la lumière suit la caméra : une boîte derrière elle, un contre-jour en face"""
    P_=I['P']; c,q,f=cam(t); A=math.atan2(c.y,c.x); u=Vector((math.cos(A),math.sin(A),0)); w=Vector((-math.sin(A),math.cos(A),0)); F=lambda n,v:setattr(MAT[n].node_tree.nodes['FORCE'].inputs[1],'default_value',v)
    def place(o,l,cible): o.location=l; o.rotation_quaternion=(Vector(cible)-Vector(l)).to_track_quat('Z','Y')
    k=lisse(p(t,8.04,8.55)); n=.045+.955*k; place(P_['contre'],-u*4.8+Vector((0,0,2.5)),(0,0,.8)); place(P_['gauche'],w*3.8+u*.9+Vector((0,0,1.5)),(0,0,.55)); place(P_['droite'],-w*3.8+u*.9+Vector((0,0,1.5)),(0,0,.55)); place(P_['devant'],u*5.6+Vector((0,0,3.1)),(0,0,.8))
    F('plafond',11.5*n); F('contre',16.*(.55+.45*k)); F('gauche',13.*n); F('droite',9.*n); F('devant',6.*n)      # le studio s'allume juste après les phares
    k=1. if 8.55<t<9.60 else 0.; x=mix(-3.2,3.4,p(t,8.60,9.50))
    if 17.5<t<18: k=1.; x=mix(-3.,3.4,p(t,17.52,18.))
    place(P_['balai'],(x,0,2.5),(x*.8,0,.4)); F('balai',26.*k)
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS); co=I['cam']; V=I['V']; LED=MAT['LedFrontLight'].node_tree.nodes['LUMIERE'].inputs[1]
    def maj(t):
        co.data.lens=cam(t)[2]; lumiere(I,t); A=math.degrees(math.atan2(-cam(t)[0].y,-cam(t)[0].x)); s.world=ciel_vers(A,.62+.38*lisse(p(t,7.9,8.5)))
        [setattr(o,'hide_render',not(o['t0']-.09<=t<11.)) for l in I['tl'] for o in l]; [setattr(o,'hide_render',not(o['t0']<=t<o['t1'])) for l in I['tl2'] for o in l]
        for n,v in V.items():
            pos,q,k=I['mv'][n](t); enl=(n in G1 and t>=G1[n]+1. and t<14.) or (13.<=t<14. and n[-1]=='g'); v.o.hide_render=enl; v.lis.hide_render=enl or k<=0; libre=k>.02; noeud('verre_'+n,'LIBRE',1. if libre else POSE[0]); u=t-(G1.get(n,14.) if t<14 else 14.); noeud('verre_'+n,'GLISSE',(-.55+.95*lisse(p(u,.05,.95))) if t<14 else .25*math.sin(u*.9+len(n))); noeud('verre_'+n,'REFLET',(.62 if t<14 else .55) if libre else POSE[1])
            MAT['lis_'+n].node_tree.nodes['LUMIERE'].inputs[1].default_value=(6.+10*math.exp(-9*max(0,u)))*min(1.,k*4)
            if n in I['txt']: x=I['txt'][n]; x.hide_render=enl or t>=14. or u<.02; MAT['txt_'+n].node_tree.nodes['LUMIERE'].inputs[1].default_value=4.2*(1 if u>.14 or .05<u<.09 else .25)
        LED.default_value=16.*(1+1.2*coup(t)) if t>=9. else 17.*(0. if t<8.03 else (.15 if .055<t-8.03<.12 else 1.)*(1+1.1*math.exp(-7*(t-8.03))))      # les phares s'allument à 8,03 s, en trois temps
    from studio import ciel_vers
    boucle(IM,DOS,maj,refaire='refaire' in a)
