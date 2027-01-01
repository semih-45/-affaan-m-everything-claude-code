"""2 s -> 7,84 s, le début du film : le logo derrière un pare-brise ; un gravillon tape, la fissure avance, « Besoin de changer votre pare-brise ? » ;
   la vitre éclate : « Bientôt disponible à Châteauroux » ;
   la caméra traverse le pare-brise du logo (la suite, la voiture entière, est dans scene_voiture)
   python scene_ouverture.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; import verre_brise as vb,calage as ca
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
LQ,XQ,LA=(3.25,4.55,4.55),10.05,(2.75,3.60,3.95)                                 # largeur de chaque ligne (m) et distance de la question, plus près de nous que le logo ; largeur des lignes de l'annonce
XL,ZL,EL=8.0,2.72,.385; CHOC,TRAVERSE=4.0,ca.TRAVERSE; ES=Vector((XL,ETOILE[0]*EL,ZL+ETOILE[1]*EL))        # étoile du logo
# ------------------------------------------------------------------ caméra
CLES=[(ca.ECLATE,(19.45,-.46,2.62,XL,.0,2.36,35,-1.6)),(4.235,(18.25,-.62,2.34,XL,0,2.14,35,-.7)),(4.52,(17.42,-.72,2.06,XL,0,2.00,35,0)),(5.3,(17.28,-.52,1.96,XL,0,1.94,35,0)),(6.2,(17.05,.02,1.96,XL,0,1.95,35,0)),(6.90,(16.50,.40,2.05,XL,.06,2.03,35,0)),
      (7.22,(13.60,.40,2.98,XL-1.5,.20,2.46,35,.6)),(7.50,(9.30,.22,3.40,3.0,.14,1.80,35,1.4)),(TRAVERSE,(8.0,.16,3.10,1.2,.12,1.22,35,1.)),(8.08,(6.05,.36,2.62,1.5,.28,.92,35,0))]      # la dernière clé ne sert qu'à donner l'élan : après le verre, scene_voiture prend la suite
def cam(t):
    v=list(trajet(t,CLES,.0)); u=max(0.,ca.ECLATE-t); v[:3]=Vector(v[:3])+(Vector(v[:3])-ES)*(.028*u); v[7]+=.3*u      # avant l'éclat, elle avance droit vers l'étoile : la fissure reste posée dessus
    s=.05*math.exp(-9*max(0,t-DEP))*(t>=DEP)+.025*math.exp(-10*max(0,t-TRAVERSE))*(t>=TRAVERSE)+sum(a_*math.exp(-13*(t-t0)) for (t0,_),a_ in zip(ca.FISSURES,(.016,.008,.011,.016)) if t>=t0); sec=Vector((0,s*math.sin(t*97),s*math.sin(t*83+1)))
    pos=Vector(v[:3])+sec; return pos,viser(pos,Vector(v[3:6])+sec*.5,RAD(float(v[7]))),float(v[6])
DEP=ca.ECLATE                                                                  # la vitre fissurée éclate
def vecu(u): return 0. if u<=0 else .17*(1-math.exp(-u/.055))+.15*u+1.5*max(0.,u-.38)**2                 # temps vécu par les éclats : choc, ralenti, puis ils retombent et dégagent l'image
def matiere_eclat():
    """éclats : verre clair dont les faces accrochent les reflets du studio en tournant ; tranche vive seulement du côté de la lumière"""
    m=verre_plateau('eclat_verre',(.86,.94,.975)); noeud(m,'LIBRE',1.); noeud(m,'REFLET',1.); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; v=nt.nodes['GLISSE']; cibles=[l.to_socket for l in v.outputs[0].links]
    oi=N('ShaderNodeObjectInfo'); tc=N('ShaderNodeTexCoord'); d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(tc.outputs['Object'],d.inputs[0]); d.inputs[1].default_value=(0,2.4,3.0); b=N('ShaderNodeMath'); b.operation='MULTIPLY_ADD'; L(oi.outputs['Random'],b.inputs[0]); b.inputs[1].default_value=1.5; L(d.outputs['Value'],b.inputs[2])
    for s_ in cibles: L(b.outputs[0],s_)                                                                    # chaque éclat a ses reflets, qui courent sur sa face
    m,nt=mt.nouveau('eclat_tranche'); nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); vt=N('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='CAMERA'; L(g.outputs['Normal'],vt.inputs[0]); d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(vt.outputs[0],d.inputs[0]); d.inputs[1].default_value=(-.52,.78,.34)
    q=N('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; q.inputs[1].default_value=.15; q.inputs[2].default_value=1.; q.inputs[3].default_value=.03; q.inputs[4].default_value=1.; L(d.outputs['Value'],q.inputs[0]); k=N('ShaderNodeMath'); k.name='TRANCHE'; k.operation='MULTIPLY_ADD'; L(q.outputs[0],k.inputs[0]); k.inputs[1].default_value=1.5; r=N('ShaderNodeObjectInfo'); r2=N('ShaderNodeMath'); r2.operation='POWER'; L(r.outputs['Random'],r2.inputs[0]); r2.inputs[1].default_value=2.2; r3=N('ShaderNodeMath'); r3.name='FISSURE'; r3.operation='MULTIPLY'; L(r2.outputs[0],r3.inputs[0]); r3.inputs[1].default_value=0.; L(r3.outputs[0],k.inputs[2]); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.52,.84,1.,1); L(k.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.34,.58,.70,1); a_=N('ShaderNodeAddShader'); L(e.outputs[0],a_.inputs[0]); L(t.outputs[0],a_.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(a_.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
def toile(ctr,pose,graine=11,R=1.45,ep=.00085,zone=None):
    """fissures fines qui partent de l'impact : rayons brisés qui se divisent, arcs entre les rayons -> courbe (elles poussent avec bevel_factor_end) ; zone = contour du verre"""
    g=hasard(graine); L=[]; n=25; A=[2*pi*(i+.62*g.random())/n for i in range(n)]; P=[]
    for i,a_ in enumerate(A):                                      # rayons
        r=.018; b=a_; q=[(r,b)]; lim=R*(1. if g.random()<.55 else .16+.5*g.random())
        while r<lim: r+=(.012+.055*r)*(.5+g.random()); b+=g.normal(0,.030)/(1+2.2*r); q.append((r,b))
        P.append(q); L.append((q,1.,1.))
        if g.random()<.75:                                         # une branche
            j=int(len(q)*(.35+.35*g.random())); r,b=q[j]; q2=[(r,b)]; s=g.choice([-1,1])*(.16+.12*g.random()); l2=r+(.10+.45*g.random())
            while r<l2: r+=(.02+.08*r)*(.7+.6*g.random()); b+=s*.055/r*(.6+.8*g.random())*.35; q2.append((r,b))
            L.append((q2,.62,.55))
    ang=lambda q,r:float(np.interp(r,[k[0] for k in q],[k[1] for k in q])); r=.040
    while r<R*.72:                                                 # arcs, tendus vers l'impact entre deux rayons
        for i in range(n):
            q,s=P[i],P[(i+1)%n]
            if q[-1][0]<r or s[-1][0]<r or g.random()<.20+.42*min(1.,r/.8): continue
            a0=ang(q,r); a1=a0+(ang(s,r)-a0+pi)%(2*pi)-pi
            if abs(a1-a0)>.75: continue
            r0,r1=r*(1+.09*g.normal()),r*(1+.09*g.normal()); m=5; L.append(([((r0*(1-k)+r1*k)*(1-.045*math.sin(pi*k)),a0+(a1-a0)*k) for k in np.linspace(0,1,m)],.40,.40))
        r*=1.42
    c=bpy.data.curves.new('toile','CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=1; c.use_fill_caps=False
    if zone is not None:                                           # rien ne dépasse du verre
        from shapely.geometry import Point; dans=lambda r,b:zone.contains(Point(ctr[0]+r*math.cos(b),ctr[1]+r*math.sin(b))); L=[(q[:next((i for i,z in enumerate(q) if not dans(*z)),len(q))],l0,l1) for q,l0,l1 in L]; L=[z for z in L if len(z[0])>1]
    for q,l0,l1 in L:
        X=pose(np.array([[ctr[0]+r*math.cos(b),ctr[1]+r*math.sin(b)] for r,b in q])); s=c.splines.new('POLY'); s.points.add(len(q)-1)
        for i,(p_,(r,_)) in enumerate(zip(X,q)): s.points[i].co=(*p_,1); s.points[i].radius=(l0+(l1-l0)*i/max(1,len(q)-1))*(.42+.90*math.exp(-r/.16))
    # la lumière accroche les fissures par endroits
    lampe(refaire('fissures'),(.70,.90,1.),2.6); nt=MAT['fissures'].node_tree; N=nt.nodes.new; k=nt.links.new; tc=N('ShaderNodeTexCoord'); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=11.; no.inputs['Detail'].default_value=3.; k(tc.outputs['Object'],no.inputs['Vector']); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.36; mr.inputs[2].default_value=.66; mr.inputs[3].default_value=.35; mr.inputs[4].default_value=4.2; k(no.outputs[0],mr.inputs[0]); k(mr.outputs[0],nt.nodes['LUMIERE'].inputs[1]); c.materials.append(MAT['fissures'])
    # la fissure avance : on ne voit que ce qui est à moins de RAYON de l'impact ; son front est plus vif
    im=pose(np.array([ctr],float))[0]; d=N('ShaderNodeVectorMath'); d.operation='DISTANCE'; k(tc.outputs['Object'],d.inputs[0]); d.inputs[1].default_value=tuple(float(v) for v in im); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.6; nz=N('ShaderNodeVectorMath'); nz.operation='SUBTRACT'; k(tc.outputs['Object'],nz.inputs[0]); nz.inputs[1].default_value=tuple(float(v) for v in im); nn=N('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; k(nz.outputs[0],nn.inputs[0]); k(nn.outputs[0],n2.inputs['Vector'])
    def calc(op,a_,b_,c_=None):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a_,b_,c_)):
            if v is None: continue
            if hasattr(v,'default_value') and not isinstance(v,(int,float)): k(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    ra=N('ShaderNodeValue'); ra.name='RAYON'; ra.outputs[0].default_value=9.; fr=N('ShaderNodeValue'); fr.name='FRONT'; fr.outputs[0].default_value=0.; av=calc('SUBTRACT',ra.outputs[0],calc('MULTIPLY',d.outputs['Value'],calc('MULTIPLY_ADD',n2.outputs[0],.60,.70)))
    vu=N('ShaderNodeMapRange'); vu.inputs[2].default_value=.010; k(av,vu.inputs[0]); vf=N('ShaderNodeMapRange'); vf.inputs[2].default_value=.16; vf.inputs[3].default_value=1.; vf.inputs[4].default_value=0.; k(av,vf.inputs[0]); k(calc('MULTIPLY',mr.outputs[0],calc('MULTIPLY_ADD',vf.outputs[0],fr.outputs[0],1.)),nt.nodes['LUMIERE'].inputs[1])
    mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); k(vu.outputs[0],mx.inputs[0]); k(tr.outputs[0],mx.inputs[1]); k(nt.nodes['LUMIERE'].outputs[0],mx.inputs[2]); k(mx.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs[0])
    o=lie(bpy.data.objects.new('toile',c)); o.visible_shadow=False; o.visible_glossy=False; o.visible_diffuse=False; return o
def construire(T):
    O=voiture(); s=bpy.context.scene; matieres_vitres(); matieres_titres(); matiere_eclat(); g=hasard(5); I={}; sol_studio(rug=.11,fondu=(16.,48.)); ciel(180.,force=1.)
    P_=I['P']=dict(plafond=panneau('plafond',(.2,0,3.9),(.2,0,0),6.4,2.8,11.5,(.88,.95,1.),fondu=(.5,.42)),gauche=panneau('gauche',(1.1,3.8,1.5),(.2,0,.55),5.2,.55,13.,(.62,.82,1.),.6),droite=panneau('droite',(1.1,-3.8,1.5),(.2,0,.55),5.2,.55,9.,(.30,.60,1.),.6),contre=panneau('contre',(-4.8,0,2.5),(0,0,.8),4.5,.9,16.,(.45,.72,1.),.6),
        dessus=panneau('dessus',(XL+2.6,0,6.4),(XL,0,2.4),6.5,2.2,7.,(.80,.92,1.),.7),flanc_g=panneau('flanc_g',(XL+2.4,4.6,2.6),(XL,0,2.2),1.0,5.2,8.,(.45,.75,1.),.6),flanc_d=panneau('flanc_d',(XL+2.4,-4.6,2.6),(XL,0,2.2),1.0,5.2,6.,(.25,.58,1.),.6),
        eclat_a=panneau('eclat_a',(22.5,3.4,5.2),(16.5,0,2.2),3.2,3.2,0.,(.86,.95,1.),.5),eclat_b=panneau('eclat_b',(21.5,-4.2,1.6),(16.5,0,2.2),1.6,5.0,0.,(.40,.72,1.),.5),eclat_c=panneau('eclat_c',(12.6,-3.8,6.0),(16.5,0,2.2),2.6,2.6,0.,(.55,.82,1.),.5))
    sans_sol(*P_.values())
    # le logo
    ra,LO,vit=logo(slogan=True); ra.matrix_world=vers_camera((XL,0,ZL),0.,EL); I['logo']=LO; vg=verre_plateau('logo_vitrage2',(.55,.72,.83)); LO['verre'].data.materials.clear(); LO['verre'].data.materials.append(vg); noeud(vg,'LIBRE',1.); noeud(vg,'REFLET',.55); hors([P_['contre']],LO.values(),'hors_logo')      # le contre-jour de la voiture ne se reflète pas sous le cadre du logo
    def em(o,face_,flanc=None):
        for m in o.data.materials:
            n=m.node_tree.nodes.get('EMISSION') if m and m.use_nodes else None
            if n: n.inputs[4].default_value=face_; n.inputs[3].default_value=flanc if flanc is not None else n.inputs[3].default_value
    for k,o in LO.items(): em(o,{'berry':3.1,'slogan':2.6,'reflet':2.2,'vagueb':2.4,'etoile':5.}.get(k.split('_')[0],1.75),.12 if k!='etoile' else .8)
    for k,o in LO.items():                                     # l'onde du choc traverse le logo : chaque élément recule puis revient
        if k in('plaque','verre'): continue
        r0=Vector(o['repos']); d=math.hypot(r0.x-ETOILE[0],r0.y-ETOILE[1]); t0=DEP-.035+.030*d; am=(1.5 if k.startswith(('berry','pare')) else .5 if k!='led' else 0.)*(1.-.05*d); s_=1 if sum(map(ord,k))%2 else -1
        def fn(t,r0=r0,t0=t0,am=am,s_=s_): u=max(0.,t-t0); q=math.exp(-6.2*u)*math.sin(17*u)*(u>0); return r0+Vector((0,0,am*max(q,-.05))),Quaternion((0,1,0),.16*s_*max(q,0.)*(am>1))      # toujours devant la plaque
        animer(o,fn,T)
    # la question, au sol devant le logo : ses lettres sortent du sol, puis l'éclat de la vitre les souffle vers nous, sous l'objectif
    r,L,h,Q=bloc([TX['question_1'],TX['question_2'],TX['question_3']],LQ,[MAT['titre_blanc'],MAT['titre_blanc'],MAT['titre_bleu']],.16,.30); r.matrix_world=vers_camera((XQ,0,.06),0.); I['question']=[]; print('question',round(h,3)); gq=hasard(21)
    for lt,t0 in zip(L,ca.QUESTION):
        for i,o in enumerate(lt):
            z0=Vector(o.location); d=t0-.07+.013*i; v=Vector((3.2*z0.x/2.2+gq.normal(0,.9),-.3+gq.normal(0,.7),27+9*gq.random())); ax=Vector(gq.normal(size=3)).normalized(); om=5+8*gq.random(); b_=DEP+.004+.010*math.hypot(z0.x-ES.y,2.2)
            animer(o,lambda t,z0=z0,d=d,v=v,ax=ax,om=om,b_=b_:(z0+Vector((0,-2.1*(1-rebond(p(t,d,d+.30),1.1)),0))+v*max(0.,t-b_),Quaternion(ax,om*max(0.,t-b_))),T); o['t0']=d; I['question'].append(o)
    # l'annonce, posée au sol sous le logo
    w=TX['ouvre_1'].rsplit(' ',1); r,L,h,Q=bloc([w[0],w[1],TX['ouvre_2']],LA,[MAT['titre_blanc'],MAT['titre_blanc'],MAT['titre_bleu']],.16,.46); r.matrix_world=vers_camera((XL+.35,0,.06),0.); I['phrase']=[]; print('phrase',round(h,3))
    for lt,t0 in zip(L,ca.ANNONCE):
        for i,o in enumerate(lt): z0=Vector(o.location); d=t0-.10+.016*i; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,-1.9*(1-rebond(p(t,d,d+.36),1.1)),0)),Quaternion()),T); o['t0']=d; I['phrase'].append(o)
    # la vitre qui éclate devant l'objectif, exactement sur l'étoile du logo
    c0=cam(CHOC)[0]; xp=c0.x-1.15; k=(c0.x-xp)/(c0.x-XL); ip=c0.lerp(ES,k); zone=box(-.62,-1.02,.62,1.02); org=Vector((xp,c0.y+k*(0-c0.y),c0.z+k*(2.6-c0.z))); ctr=(ip.y-org.y,ip.z-org.z); nr=np.array([1.,0,0])
    EC=vb.eclats(zone,ctr,graine=7,r0=.030,crois=1.40,n0=9,ep=.005,amax=.0065,mat=('eclat_verre','eclat_tranche'),pose=lambda q:(np.stack([np.full(len(q),org.x),org.y+q[:,0],org.z+q[:,1]],1),nr)); I['eclats']=[]; TC=np.arange(CHOC,6.6,1/IPS); CC=np.array([cam(t)[0] for t in TC]); VU=np.array([vecu(t-DEP) for t in TC])
    for ob,cc,c2,r_,ai in EC:
        d2=c2-np.array(ctr); n=np.linalg.norm(d2)+1e-6; ra_=d2/n; pet=1/(1+ai/.0016); vx=-(2.2+6.5*g.random()+4.*pet*g.random()) if g.random()<.62 else .5+2.4*g.random(); vr=(.7+2.6*g.random())*(.5+min(1.,n/.4)); vy,vz=ra_[0]*vr+g.normal(0,.35),ra_[1]*vr+.35+g.normal(0,.35); axe=Vector(g.normal(size=3)).normalized(); om=(1.5+7*g.random())*(.6+pet); cc=np.array(cc)
        for _ in range(16):                                    # écarte ce qui frapperait l'objectif
            X=cc+np.stack([vx*VU,vy*VU,vz*VU-1.5*VU*VU],1); d=np.linalg.norm(X-CC,axis=1); m=int(d.argmin())
            if d[m]>.17+.6*math.sqrt(ai): break
            vy+=.5*(1 if X[m,1]>=CC[m,1] else -1); vz+=.3*(1 if X[m,2]>=CC[m,2] else -1)
        q0=Quaternion(Vector(g.normal(size=3)).normalized(),.010+.030*g.random()); animer(ob,lambda t,cc=cc,vx=vx,vy=vy,vz=vz,axe=axe,om=om,q0=q0:(lambda q:(Vector(cc+np.array([vx*q,vy*q,vz*q-1.5*q*q])),Quaternion(axe,om*q)@q0))(vecu(t-DEP)),T); ob.visible_shadow=False; ob['taille']=math.sqrt(ai); I['eclats'].append(ob)
    I['toile']=toile(ctr,lambda q:np.stack([np.full(len(q),org.x+.004),org.y+q[:,0],org.z+q[:,1]],1)); print('éclats',len(EC)); I['voiture']=[o for n,o in O.items() if o.type=='MESH' and not o.name.startswith('sol')]; I['caches']={o.name:o.hide_render for o in I['voiture']}; c=I['cam']=camera(35); c.data.clip_start=.02; animer(c,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS,8); s.cycles.transmission_bounces=6; co=I['cam']; LO=I['logo']; LED=MAT['LedFrontLight'].node_tree.nodes['LUMIERE'].inputs[1]; F=lambda n,v:setattr(MAT[n].node_tree.nodes['FORCE'].inputs[1],'default_value',v); LL=MAT['logo_led'].node_tree.nodes['Emission'].inputs[1]
    grille=lambda t,t0:0. if t<t0 else (.15 if .055<t-t0<.12 else 1.)*(1+1.1*math.exp(-7*(t-t0)))
    nd=MAT['eclat_tranche'].node_tree.nodes; EV,EC0=nd['TRANCHE'].inputs[1],nd['FISSURE'].inputs[1]
    ETO=next(m for m in LO['etoile'].data.materials if m.node_tree.nodes.get('EMISSION')).node_tree.nodes['EMISSION'].inputs[4]
    def maj(t):
        co.data.lens=cam(t)[2]; av=t<TRAVERSE; f=co.data.dof; f.use_dof=DEP<t<7.2; I['toile'].hide_render=t>=DEP; f.focus_distance=max(1.,cam(t)[0].x-XL-.2); f.aperture_fstop=mix(9.,1.7,lisse(p(t,DEP,DEP+.12))); noeud('eclat_verre','REFLET',mix(.018,1.,lisse(p(t,DEP-.01,DEP+.10)))); EV.default_value=mix(.0,1.15,lisse(p(t,DEP-.02,DEP+.05))); EC0.default_value=0.      # vitre encore en place : seules les fissures se voient ; ensuite, mise au point sur le logo et éclats proches doux
        d0=f.focus_distance; ou=.035/f.aperture_fstop; pc=cam(t)[0]; s.cycles.samples=ECH*2 if t<5.3 else ECH; s.cycles.adaptive_threshold=.008 if t<5.3 else .02
        noeud('fissures','RAYON',ca.fissure(t)); u_=min([t-t0 for t0,_ in ca.FISSURES if t>=t0] or [9.]); noeud('fissures','FRONT',5.*math.exp(-9*u_)); ETO.default_value=5.*(1+1.4*math.exp(-9*u_))
        for o in I['eclats']: d=(o.matrix_world.translation-pc).length; o.hide_render=t<ca.FISSURES[-1][0] or t>6.4 or (t>DEP+.03 and o['taille']<.75*ou*max(0.,1-d/d0))
        for o in I['question']: o.hide_render=not o['t0']<=t<DEP+.42
        for o in I['phrase']: o.hide_render=t<o['t0'] or not av
        for o in LO.values(): o.hide_render=t>TRAVERSE+.02
        LO['verre'].hide_render=t>=TRAVERSE-.012
        for o in I['voiture']: o.hide_render=I['caches'][o.name] or t<7.35
        F('eclat_a',5.*(t<6.4)); F('eclat_b',4.*(t<6.4)); F('eclat_c',5.*(t<6.4))
        LL.default_value=6.*grille(t,4.42); LED.default_value=17.*grille(t,8.03)
        k=lisse(p(t,8.04,8.55)); n=.045+.955*k; F('plafond',11.5*n); F('gauche',13.*n); F('droite',9.*n); F('contre',16.*(.55+.45*k)); e=1. if av else 0.; F('dessus',7.*e); F('flanc_g',8.*e); F('flanc_d',6.*e)
        k=lisse(p(t,7.15,7.50)); noeud('logo_vitrage2','REFLET',mix(.55,.17,k)); MAT['logo_vitrage2'].node_tree.nodes['TEINTE'].inputs[0].default_value=(*(mix(u,v,k) for u,v in zip((.55,.72,.83),(.86,.95,1.))),1)      # le verre s'éclaircit : on voit la voiture à travers
        noeud('logo_vitrage2','GLISSE',-.9+1.3*lisse(p(t,4.3,6.4))-1.0*lisse(p(t,7.0,7.84))); ciel_vers(180.,.62+.38*lisse(p(t,7.9,8.5)))
    boucle(IM,DOS,maj,refaire='refaire' in a)
