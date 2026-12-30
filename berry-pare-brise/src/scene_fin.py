"""30 s -> 36 s : l'enseigne s'allume sur la façade de l'atelier, le rideau se lève sur la citadine, coordonnées sur une vitrine de verre
   (les instants écrits ici vont de 26 à 32 : la scène joue calage.FIN = 4 s plus tard dans le film ; les numéros d'images sont ceux du film)
   python scene_fin.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; import calage as ca; from shapely.geometry import box as bo
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
EL,ZL=.405,3.85; DL,DH=1.86,2.12; OUV,FER=[x-ca.FIN for x in ca.RIDEAU]; VIT=ca.VITRINE-ca.FIN; XV=4.95                        # enseigne, porte (demi-largeur, hauteur), ouverture du rideau, arrivée de la vitrine
def cam(t):
    C=[(26.,(14.2,-1.5,1.80,33,-.045)),(26.38,(9.9,-1.0,1.70,35,-.045)),(27.35,(9.35,-.44,1.66,35,-.050)),(28.20,(10.72,-.15,1.66,35,-.098)),(32.,(10.36,0.,1.66,35,-.102))]
    v=trajet(t,C,.0); r=lisse(p(t,26.,26.38))*(1-lisse(p(t,27.35,28.20))); s=.05*math.exp(-10*max(0,t-30.))*(t>=30.); pos=Vector((v[0]+.60*r,v[1]+s*math.sin(t*89),v[2]+s*math.sin(t*77))); return pos,viser(pos,(0,.22*v[1]*(1-r),pos.z)),float(v[3]),float(v[4])      # r : recul et recentrage pendant que l'enseigne s'allume, pour laisser de l'air autour du logo
def leve(t):
    """hauteur du rideau : petit sursaut au déverrouillage, montée franche, arrêt amorti"""
    if t<OUV: return 0.
    u=p(t,OUV,FER); return (DH+.10)*(.018*min(1.,u/.04)+.982*lisse(min(1.,u*1.02)))+.006*math.sin(t*95)*(0<u<.95)
def avance(t): return -3.7+3.95*e_io(p(t,28.30,30.0),2)                                           # la citadine sort de l'atelier
def construire(T):
    O=voiture(); s=bpy.context.scene; matieres_vitres(); matieres_titres(); I={}; sol_studio(rug=.13,fondu=(14.,34.)); ciel(180.,force=.35); g=hasard(9)
    def boite(nom,x0,x1,y0,y1,z0,z1,mat,bis=0.):
        me=bpy.data.meshes.new(nom); V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; me.from_pydata(V,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mat); o=lie(bpy.data.objects.new(nom,me))
        if bis: q=o.modifiers.new('b','BEVEL'); q.width=bis; q.segments=2
        return o
    # façade : mur et cassettes métalliques
    uni(refaire('mur'),(.0015,.003,.008),0,.8); boite('mur_g',-.25,-.03,-9,-DL-.06,0,11,MAT['mur']); boite('mur_d',-.25,-.03,DL+.06,9,0,11,MAT['mur']); boite('mur_h',-.25,-.03,-DL-.06,DL+.06,DH+.05,11,MAT['mur'])
    CA=[uni(refaire(f'cassette_{i}'),(.0040+.0012*i,.0135+.0035*i,.045+.010*i),.62,.30+.05*i,.35,.5,.12) for i in range(3)]; LX,LZ=1.24,.62; por=bo(-DL-.07,-1,DL+.07,DH+.06); k=0
    for j in range(17):
        for i in range(-8,9):
            y0=(i+(.5 if j%2 else 0))*LX; q=bo(y0,j*LZ,y0+LX,(j+1)*LZ).buffer(-.007,join_style=2).difference(por)
            for r in (q.geoms if hasattr(q,'geoms') else [q]):
                if r.is_empty or r.area<.002: continue
                b=r.bounds; k+=1; o=extrusion(f'cassette',[r],-.02,.02,CA[int(g.integers(3))],None,.006,.0005); M_=vers_camera((0,0,0),0.); q0=Matrix.Rotation(RAD(.22)*g.normal(),4,'Y')@Matrix.Rotation(RAD(.22)*g.normal(),4,'X'); o.matrix_world=M_@Matrix.Translation(o.location)@q0
    # porte : liseré lumineux, rideau à lames, texte peint
    c=bpy.data.curves.new('cadre_led','CURVE'); c.dimensions='3D'; c.bevel_depth=.020; c.bevel_resolution=3; r_=.10; Q=[(.045,-DL,0.)]+[(.045,-DL+r_-r_*math.cos(q),DH-r_+r_*math.sin(q)) for q in np.linspace(0,pi/2,9)]+[(.045,DL-r_+r_*math.sin(q),DH-r_+r_*math.cos(q)) for q in np.linspace(0,pi/2,9)]+[(.045,DL,0.)]; sp=c.splines.new('POLY'); sp.points.add(len(Q)-1); [setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(Q)]; lampe(refaire('cadre_led'),(.10,.50,1.),7.); c.materials.append(MAT['cadre_led']); lie(bpy.data.objects.new('cadre_led',c))
    vo=lie(bpy.data.objects.new('volet',None)); uni(refaire('volet'),(.022,.062,.165),.85,.30,.3,.5,.10); n=22; h_=(DH+.06)/n; pr=[(0,0),(.010,.004),(.026,.018),(.032,h_*.45),(.028,h_*.78),(.012,h_*.95),(0,h_*.985)]; V=[];F=[]
    for i in range(n):
        for x,z in pr: V+=[(-.36+x,-DL-.05,.045+i*h_+z),(-.36+x,DL+.05,.045+i*h_+z)]
    m_=len(V)//2; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m_-1)]; me=bpy.data.meshes.new('volet'); me.from_pydata(V,[],F); me.materials.append(MAT['volet']); o=lie(bpy.data.objects.new('volet_lames',me)); o.parent=vo; uni(refaire('barre'),(.02,.03,.05),.9,.25,.5); o=boite('barre',-.385,-.305,-DL-.05,DL+.05,.012,.062,MAT['barre'],.006); o.parent=vo; lampe(refaire('barre_led'),(.35,.72,1.),6.); o=boite('barre_led',-.306,-.300,-DL+.04,DL-.04,.026,.046,MAT['barre_led']); o.parent=vo; animer(vo,lambda t:(Vector((0,0,leve(t))),Quaternion()),T)
    w=TX['fin_titre'].split(' ',1); matiere_titre('peint',(1.,1.,1.),(.86,.93,1.),em=1.35,emfl=.2); r,L,h,Q_=bloc(w,2.95,[MAT['peint'],MAT['peint']],.012,.26,bis=.002); r.parent=vo; r.matrix_world=vers_camera((-.318,0,DH/2-h/2+.03),0.); I['peint']=[o for l in L for o in l]
    # atelier : murs clairs, plafonniers, rampes au fond
    uni(refaire('atelier'),(.085,.135,.23),0,.40,.3); X0,Y0,Z0=-7.4,3.3,3.25; boite('fond_a',X0-.1,X0,-Y0,Y0,0,Z0,MAT['atelier']); boite('cote_g',X0,-.26,-Y0-.1,-Y0,0,Z0,MAT['atelier']); boite('cote_d',X0,-.26,Y0,Y0+.1,0,Z0,MAT['atelier']); boite('plafond_a',X0,-.26,-Y0,Y0,Z0,Z0+.1,MAT['atelier']); lampe(refaire('neon_a'),(.82,.93,1.),12.); lampe(refaire('neon_b'),(.10,.46,1.),9.)
    for y in(-1.7,0,1.7): boite('neon_pl',X0+.6,-.8,y-.05,y+.05,Z0-.06,Z0-.02,MAT['neon_a'])
    for y in np.linspace(-2.9,2.9,9): boite('neon_mur',X0+.01,X0+.03,y-.022,y+.022,.25,2.9,MAT['neon_b'])
    LA=[rectangle((-3.6,0,Z0-.12),(-3.6,0,0),6.,4.6,520,(.80,.91,1.),'plafonnier'),rectangle((-.55,0,1.95),(-2.6,0,.6),3.2,.35,60,(.75,.88,1.),'seuil')]; [setattr(l,'visible_glossy',False) for l in LA]; I['LA']=(LA,[l.data.energy for l in LA])
    I['tapis']=panneau('tapis',(2.5,0,.004),(2.5,0,1.),5.4,4.3,0.,(.42,.72,1.),1.,camera=True); I['tapis'].visible_glossy=False
    # vitrages neufs rangés de chaque côté
    VP=Vitre('parebrise'); lampe(refaire('neuf_led'),(.10,.50,1.),4.5); mn=verre_plateau('neuf_verre',(.55,.72,.84)); noeud(mn,'LIBRE',1.); noeud(mn,'REFLET',.30); li=VP.lisere(MAT['neuf_led'],.006); me=VP.o.data.copy()
    for i,m in enumerate(me.materials):
        if m.name.startswith('Cristal'): me.materials[i]=mn
    for cote in(-1,1):
        for i in range(3):
            q=vers_camera((-2.7-.85*i,cote*(2.02+.16*i),.98),0.)@Matrix.Rotation(-cote*RAD(24),4,'Y')@Matrix.Rotation(RAD(-9),4,'X')@VP.Q0.inverted().to_matrix().to_4x4()
            for d in(me,li.data): o=lie(bpy.data.objects.new('neuf',d)); o.matrix_world=q; o.visible_shadow=False
    bpy.data.objects.remove(li)
    # voiture
    cx=lie(bpy.data.objects.new('auto',None))
    for n_,o in O.items():
        if o.parent is None and not n_.startswith('sol'): o.parent=cx
    animer(cx,lambda t:(Vector((avance(t),0,0)),Quaternion((0,1,0),RAD(.9)*math.exp(-6*max(0,t-29.75))*math.sin(13*max(0,t-29.75)))),T)
    for n_ in('roue_av','roue_ar'):
        o=O[n_]; ct=Vector(o.get('centre',(1.25 if n_=='roue_av' else -1.25,0,.31))); l0=Vector(o.location); ce=ct-l0 if o.data and Vector(o.bound_box[0]).length>.8 else Vector((0,0,0)); I.setdefault('roues',[]).append((o,l0,ce))
        def tourne(t,l0=l0,ce=ce): q=Quaternion((0,1,0),(avance(t)+3.7)/.31); return l0+ce-q@ce,q
        animer(o,tourne,T)
    # enseigne
    ra,LO,vit=logo(slogan=True); ra.matrix_world=vers_camera((.33,0,ZL),0.,EL); I['logo']=LO; vg=verre_plateau('logo_vitrage3',(.40,.56,.70)); LO['verre'].data.materials.clear(); LO['verre'].data.materials.append(vg); noeud(vg,'LIBRE',1.); noeud(vg,'REFLET',.55); I['em']={}
    for k_,o in LO.items():
        f=k_.split('_')[0]; v={'berry':3.0,'slogan':2.5,'reflet':2.2,'vagueb':2.4,'etoile':5.}.get(f,1.75); M0=[m.node_tree.nodes['EMISSION'] for m in o.data.materials if m and m.use_nodes and 'EMISSION' in m.node_tree.nodes]; I['em'][k_]=(M0,v,.12 if f!='etoile' else .8)
    # une matière par famille, pour allumer l'enseigne en trois temps
    for f,t0 in(('berry',26.10),('slogan',26.42)):
        L_=[o for k_,o in LO.items() if k_.startswith(f)]; m=L_[0].data.materials[0].copy(); m.name='ens_'+f
        for o in L_: o.data.materials.clear(); o.data.materials.append(m)
        [I['em'].__setitem__(k_,([m.node_tree.nodes['EMISSION']],I['em'][k_][1],.12)) for k_ in LO if k_.startswith(f)]
    I['halo']=panneau('halo',(.05,0,ZL),(1.,0,ZL),9.6,6.2,0.,(.05,.30,1.),1.,camera=True); I['LS']=[rectangle((1.5,0,ZL+2.1),(0,0,ZL-.4),4.6,.5,0.,(.30,.62,1.),'enseigne_h'),rectangle((1.1,0,2.70),(0,0,1.2),4.4,.3,0.,(.45,.74,1.),'enseigne_b')]; [setattr(l,'visible_glossy',False) for l in I['LS']]
    r,L,h=ligne(TX['fin_titre'],4.15,MAT['titre_blanc'],.07,bis=.006); r.matrix_world=vers_camera((.12,0,DH+.17),0.); I['bandeau']=L; [setattr(o,'visible_glossy',False) for o in L]      # pas de texte à l'envers dans le pare-brise
    # vitrine des coordonnées : dalle de verre qui sort du sol mouillé
    vi=lie(bpy.data.objects.new('vitrine',None)); W_,H_=2.72,.86; f=bo(-W_/2,0,W_/2,H_).buffer(-.06).buffer(.06); mv=verre_plateau('vitrine_verre',(.10,.19,.34)); noeud(mv,'LIBRE',1.); noeud(mv,'REFLET',.16); extrusion('vitrine_v',[f],-.02,.02,mv,vi,.004,.0005); lampe(refaire('vitrine_led'),(.10,.50,1.),7.); o=tube('vitrine_l',[f],.022,.0075,MAT['vitrine_led'],vi); o.visible_shadow=False
    matiere_titre('info',(1.,1.,1.),(.93,.97,1.),em=2.0,emfl=.2); matiere_titre('info_mail',(1.,1.,1.),(.93,.97,1.),em=1.9,emfl=.2); uni(refaire('pastille_o'),(.010,.14,.85),0,.2,1.,.5,.02,.42,(.02,.24,1.)); Z=[]
    def pose(tx,larg,y,mat,police,t0,ic=None,hi=0.,prof=.020):
        r,L,h=ligne(tx,larg,mat,prof,police=police,bis=.0022); r.parent=vi; dx=0.
        if ic: oi,wi=icone(ic,hi or h,mat,vi); e=.42*(hi or h); tot=larg+wi+e; dx=(wi+e)/2; oi.location=(-tot/2+wi/2,y+h/2-(0 if ic=='tel' else .012),.030); Z.append((oi,t0-.05,oi.location.copy(),'saute'))
        r.location=(dx,y,.032)
        for i,o in enumerate(L): Z.append((o,t0+.018*i,Vector(o.location),'monte'))
        return h
    po='montserrat-latin-900-italic'; h1=pose(TX['telephone'],2.02,.592,MAT['info'],po,28.02,'tel',.185); h2=pose(TX['email'],2.10,.388,MAT['info_mail'],'montserrat-latin-800-normal',28.5,'mail',.120)
    me_='\n'.join(q for q in(TX.get('fin_offre_2','').strip(),TX.get('offre_mention','').strip()) if q); lm=.70 if me_ else 0.; lo=1.40 if me_ else 1.50; ec=.10 if me_ else 0.; r,L,h3=ligne(TX['fin_offre'],lo,MAT['info'],.016,police=po,bis=.0016); r.parent=vi; r.location=(-(lm+ec)/2,.206,.050); Z+=[(o,29.02+.010*i,Vector(o.location),'monte') for i,o in enumerate(L)]; d_=(lo+lm+ec)/2+.10
    if me_: r,L,hm=mention(me_,lm,MAT['info_mail'],.012,inter=.42,justifie='\n' in me_,police=po,bis=.0011); r.parent=vi; r.location=((lo+ec)/2,.206+(h3-hm)/2,.050); Z+=[(o,29.10+.010*i,Vector(o.location),'monte') for i,o in enumerate(L)]; print('mention',round(hm,3),'offre',round(h3,3))
    b_=(-d_,.206-.050,d_,.206+h3+.050); q_=.055; o=extrusion('pastille_o',[Polygon([(b_[0]+q_,b_[1]),(b_[2]+q_,b_[1]),(b_[2]-0,b_[3]),(b_[0]-0,b_[3])]) if False else Polygon([(b_[0]-q_/2,b_[1]),(b_[2]-q_/2,b_[1]),(b_[2]+q_/2,b_[3]),(b_[0]+q_/2,b_[3])])],0,.012,MAT['pastille_o'],vi,.002,.0002,centre=(0,(b_[1]+b_[3])/2)); o.location.z=.030; Z.append((o,28.96,o.location.copy(),'saute'))
    r,L,h4=ligne(TX['fin_zone'],1.62,MAT['info_mail'],.014,police='montserrat-latin-800-normal',bis=.0014); r.parent=vi; r.location=(0,.055,.032); Z+=[(o,29.22+.008*i,Vector(o.location),'monte') for i,o in enumerate(L)]; print('hauteurs',[round(v,3) for v in(h1,h2,h3,h4)])
    for o,t0,z0,ty in Z:
        if ty=='monte': animer(o,lambda t,z0=z0,t0=t0:(z0+Vector((0,-.06*(1-e_out(p(t,t0,t0+.18),3)),.10*(1-e_out(p(t,t0,t0+.16),3)))),Quaternion()),T)
        else: animer(o,lambda t,z0=z0,t0=t0:(z0,Quaternion(),max(.001,rebond(p(t,t0,t0+.24),2.0))),T,True)
    I['Z']=Z; MV=vers_camera((XV,0,.03),0.); animer(vi,lambda t:((MV@Matrix.Translation((0,-(H_+.25)*(1-rebond(p(t,VIT,VIT+.30),1.1)),0))).to_translation(),MV.to_quaternion()),T); I['vi']=vi; I['dalle']=[o for o in s.objects if o.parent is vi and o.name.startswith('vitrine')]
    # boîtes à lumière devant la façade
    I['P']=[panneau('devant',(8.5,0,6.6),(0,0,2.8),7.5,2.0,0.,(.55,.78,1.),.8),panneau('flanc_g',(3.8,5.6,2.4),(0,0,1.6),1.0,4.8,0.,(.18,.48,1.),.7),panneau('flanc_d',(3.8,-5.6,2.4),(0,0,1.6),1.0,4.8,0.,(.18,.48,1.),.7)]; sans_sol(*I['P'])
    co=I['cam']=camera(35); animer(co,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    DEC=round(ca.FIN*IPS); IM=[i-DEC for i in lire_images(a[1])]; W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS); co=I['cam']; LU=lambda n:MAT[n].node_tree.nodes['LUMIERE'].inputs[1]; LL=MAT['logo_led'].node_tree.nodes['Emission'].inputs[1]
    def neon(t,t0):
        """allumage d'un tube : deux hésitations puis plein feu"""
        u=t-t0; return 0. if u<0 else .55 if u<.035 else .08 if u<.075 else .75 if u<.11 else .25 if u<.14 else 1.+.9*math.exp(-9*(u-.14))
    def maj(t):
        q=cam(t); co.data.lens=q[2]; co.data.shift_y=q[3]; f=math.exp(-5.5*(t-30.)) if t>=30. else 0.; n0,n1,n2,n3=neon(t,25.99),neon(t,26.10),neon(t,26.24),neon(t,26.42); LL.default_value=5.5*n0*(1+1.6*f)
        for k_,(M_,v,fl) in I['em'].items():
            e=n1 if k_.startswith('berry') else n3 if k_.startswith('slogan') else n2 if k_.startswith('pare') else n0; z=(1+2.2*f) if k_=='etoile' else 1+.25*f
            for m in M_: m.inputs[4].default_value=v*e*z; m.inputs[3].default_value=fl*e
        eg=(n0+n1+n2)/3; F_('halo',.46*eg); I['LS'][0].data.energy=120*eg; I['LS'][1].data.energy=46*eg; F_('devant',2.2*(.35+.65*eg)); F_('flanc_g',5.*eg); F_('flanc_d',5.*eg); LU('cadre_led').default_value=6.*neon(t,26.55)*(1+.8*f); LU('barre_led').default_value=5.*neon(t,26.55)
        o=leve(t)/DH; F_('tapis',.62*(o**.8)+.04); LA,e0=I['LA']; LA[1].data.energy=e0[1]*(.25+.75*o)
        LED=LU('LedFrontLight'); LED.default_value=15.*(1+1.4*f+1.2*(math.exp(-7*(t-28.35)) if t>=28.35 else 0))
        for i,l in enumerate(I['bandeau']): l.hide_render=t<27.92
        k=neon(t,27.94); eclat_titre('titre_blanc',2.7*k,.2*k); eclat_titre('peint',1.35*max(.12,neon(t,26.60)),.2)
        for o_ in I['peint']: o_.hide_render=leve(t)>1.9
        for o_ in I['dalle']: o_.hide_render=t<VIT
        for o_,t0,_,ty in I['Z']: o_.hide_render=t<t0
        noeud('logo_vitrage3','GLISSE',-.9+1.2*lisse(p(t,26.1,28.6))+1.3*lisse(p(t,29.9,30.7))); noeud('vitrine_verre','GLISSE',-1.1+1.0*lisse(p(t,28.,29.))+1.5*lisse(p(t,30.0,30.9))); LU('vitrine_led').default_value=6.*(1+1.3*f+1.5*math.exp(-7*max(0,t-VIT-.12)))
    boucle(IM,DOS,maj,refaire='refaire' in a,decale=DEC)
