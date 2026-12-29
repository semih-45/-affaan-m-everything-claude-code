"""26 s -> 30 s : le pare-brise fissuré est remplacé là où se trouve le client : devant son lieu de travail, puis devant chez lui
   python scene_lieux.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; from scene_ouverture import toile; import calage as ca; from shapely.geometry import box as bo
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
TA,TB,TF=ca.LIEUX; POSES=ca.POSES; FOC,HAUT=36.,-.196                                           # début de chaque plan, fin ; le pare-brise neuf se pose ; objectif, décentrement (les verticales restent droites)
# ------------------------------------------------------------------ caméra : elle descend devant le bureau, puis fait le tour de la voiture d'un coup : derrière, c'est la maison
def azimut(t): return mix(-36.5+2.6*(t-TA),30.5+2.6*(t-TB),lisse(p(t,TB-.20,TB+.20)))+16*e_in(p(t,TF-.15,TF),2)
def cam(t):
    k=1-e_out(p(t,TA,TA+.44),3); A=RAD(azimut(t)-9*k); r=8.35+4.4*k-.10*(t-TA); z=2.62+3.4*k; s=max([.035*math.exp(-10*(t-b)) for b in POSES if t>=b] or [0.]); pos=Vector((r*math.cos(A),r*math.sin(A),z+s*math.sin(t*80)))
    return pos,viser(pos,(0,0,pos.z-.9*k)),FOC
# ------------------------------------------------------------------ bâtiments : repère de façade (x vers la droite, y vers le haut, z vers le spectateur)
def matiere_piece(nom,col,force):
    """intérieur éclairé : la lumière est peinte sur les murs (attribut « lum »), donc sans aucun grain"""
    m=bpy.data.materials.new(nom); nt=m.node_tree if m.use_nodes else None; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; MAT[nom]=m; at=N('ShaderNodeAttribute'); at.attribute_name='lum'; k=N('ShaderNodeMath'); k.name='FORCE'; k.operation='MULTIPLY'; L(at.outputs['Fac'],k.inputs[0]); k.inputs[1].default_value=force; e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L(k.outputs[0],e.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def piece(par,x0,x1,y0,y1,z1,prof,mat,lum=1.):
    """pièce derrière une fenêtre : fond, deux côtés, plafond, sol"""
    z0=z1-prof; V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; F=[(0,1,2,3),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)]; q=(.26,.26,1.,1., .16,.22,.90,.60, .22,.16,.60,.90, 1.5,1.5,1.15,1.15, .10,.10,.16,.16)
    me=bpy.data.meshes.new('piece'); me.from_pydata(V,[],F); me.materials.append(mat); at=me.attributes.new('lum','FLOAT','CORNER'); at.data.foreach_set('value',[v*lum for v in q]); o=lie(bpy.data.objects.new('piece',me)); o.parent=par; o.visible_shadow=False; return o
def cadre(par,x0,x1,y0,y1,mat,z=0.,e=.045,ep=.05,mx=(),my=(),verre=None):
    """fenêtre : dormant, montants, traverses, et sa vitre qui prend les reflets"""
    f=bo(x0,y0,x1,y1); G=[f.difference(f.buffer(-e,join_style=2))]+[bo(x-e/2,y0,x+e/2,y1) for x in mx]+[bo(x0,y-e/2,x1,y+e/2) for y in my]; o=extrusion('cadre',[unary_union(G)],z-ep,z+.012,mat,par,.004,.0004)
    if verre: v=boite('vitre_f',x0,x1,y0,y1,z-ep*.6,z-ep*.6+.004,verre,par); v.visible_shadow=False
    return o
def bureau(par,g):
    """petit immeuble de bureaux : bardage bleu nuit, fenêtres en bandeau, hall vitré ; façade de x=0 à x=L"""
    L,H,h0,he=6.9,6.40,2.40,1.92; nc=5; pas=L/nc; FE=[(i*pas+.16,(i+1)*pas-.16,h0+j*he+.42,h0+(j+1)*he-.16) for j in range(2) for i in range(nc)]; hall=(1.5,5.5,0.,2.12); murs=bo(0,0,L,H)
    for x0,x1,y0,y1 in FE+[hall]: murs=murs.difference(bo(x0,y0,x1,y1))
    extrusion('bureau_mur',[murs],-.16,0.,MAT['bardage'],par,.010,.0005); boite('bureau_toit',0,L,H-.02,H,-3.5,-.05,MAT['bardage2'],par)
    for y in(h0+.10,h0+he+.10): boite('bandeau',-.02,L+.02,y,y+.16,0.,.05,MAT['bardage2'],par,.008)
    boite('acrotere',-.05,L+.05,H-.06,H+.06,-3.5,.07,MAT['bardage2'],par,.012); o=boite('led_toit',0,L,H-.115,H-.085,.012,.030,MAT['led_bat'],par); o.visible_shadow=False
    for i in range(nc+1): boite('lame',min(L-.05,max(0.,i*pas-.035)),min(L,max(.05,i*pas+.035)),h0+.26,H-.12,0.,.17,MAT['lame'],par,.006)
    for k,(x0,x1,y0,y1) in enumerate(FE):
        l=float((1.,.92,.34,1.05,.86,.60,1.02,.95,.22,1.)[k]); piece(par,x0,x1,y0,y1,-.16,1.7,MAT['piece_b'],l); cadre(par,x0,x1,y0,y1,MAT['alu'],0.,.040,.07,mx=((x0+x1)/2,),verre=MAT['vitre_b'])
        if l>.5:                                                                       # rampes au plafond, bureau, écran
            boite('rampe',x0+.12,x1-.12,y1-.045,y1-.02,-1.05,-.85,MAT['rampe_b'],par); d=g.uniform(-.12,.22); xm=(x0+x1)/2+d; boite('table',xm-.42,xm+.42,y0,y0+.20,-.95,-.60,MAT['ombre_b'],par); boite('ecran',xm-.17,xm+.17,y0+.23,y0+.47,-.80,-.78,MAT['ombre_b'],par); boite('etagere',x0+.05,x0+.26,y0,y0+.85,-1.65,-1.35,MAT['ombre_b2'],par) if k%3==0 else None
        if k in(1,6): boite('store',x0+.04,x1-.04,y1-.55,y1-.02,-.22,-.20,MAT['store'],par)
    x0,x1,y0,y1=hall; piece(par,x0,x1,y0,y1,-.16,2.6,MAT['piece_b'],1.12); cadre(par,x0,x1,y0,y1,MAT['alu'],0.,.055,.09,mx=(x0+1.,x0+2.,x0+3.),my=(1.86,),verre=MAT['vitre_b']); boite('comptoir',x0+.5,x0+1.9,0,.95,-2.2,-1.8,MAT['ombre_b'],par); boite('rampe_h',x0+.3,x1-.3,y1-.05,y1-.02,-1.6,-1.3,MAT['rampe_b'],par)
    boite('auvent',x0-.35,x1+.35,2.20,2.34,0.,1.15,MAT['bardage2'],par,.012); o=boite('led_auvent',x0-.30,x1+.30,2.215,2.255,1.15,1.165,MAT['led_bat'],par); o.visible_shadow=False
    # pignon visible (x = 0) : un mur plein et deux bandes de fenêtres
    c=lie(bpy.data.objects.new('pignon',None)); c.parent=par; c.matrix_local=Matrix.Rotation(-pi/2,4,'Y')@Matrix.Translation((0,0,0)); m=bo(-3.5,0,0,H); FP=[(-3.05,-1.90,h0+j*he+.42,h0+(j+1)*he-.16) for j in range(2)]+[(-1.55,-.4,h0+j*he+.42,h0+(j+1)*he-.16) for j in range(2)]
    for q in FP: m=m.difference(bo(q[0],q[2],q[1],q[3]))
    extrusion('pignon_mur',[m],-.16,.0,MAT['bardage'],c,.010,.0005)
    for k,(x0,x1,y0,y1) in enumerate(FP): l=(.9,.3,1.,.75)[k]; piece(c,x0,x1,y0,y1,-.16,1.2,MAT['piece_b'],l); cadre(c,x0,x1,y0,y1,MAT['alu'],0.,.04,.07,mx=((x0+x1)/2,),verre=MAT['vitre_b'])
def maison(par,g):
    """maison à pignon : murs clairs, toit d'ardoise, fenêtres chaudes, garage accolé ; façade de x=-L à x=0 (le garage est à gauche)"""
    L,E,F_,P_=4.9,2.75,5.55,5.2; cx=-L/2; pig=Polygon([(-L,0),(0,0),(0,E),(cx,F_),(-L,E)]); FE=[(-4.35,-2.35,.55,2.15),(cx-.62,cx+.62,3.15,4.30)]; por=(-1.60,-.62,0.,2.15); m=pig
    for x0,x1,y0,y1 in FE+[por]: m=m.difference(bo(x0,y0,x1,y1))
    extrusion('maison_mur',[m],-.18,0.,MAT['crepi'],par,.010,.0005); extrusion('maison_corps',[pig.difference(pig.buffer(-.16,join_style=2))],-P_,-.18,MAT['crepi'],par,.006,.0005)
    d=.34; dv=d*(F_-E)/(L/2); ep=.17; toit=Polygon([(-L-d,E-dv),(cx,F_),(d,E-dv),(d,E-dv+ep*1.25),(cx,F_+ep*1.25),(-L-d,E-dv+ep*1.25)]); extrusion('toit_maison',[toit],-P_-.25,.38,MAT['ardoise'],par,.012,.0005); boite('cheminee',cx+1.05,cx+1.55,E+1.0,F_+.62,-2.6,-2.1,MAT['crepi'],par,.012); boite('mitron',cx+1.0,cx+1.6,F_+.62,F_+.70,-2.65,-2.05,MAT['ardoise'],par,.008)
    # séjour : baie, rideaux, suspension, canapé, plante ; chambre à l'étage
    x0,x1,y0,y1=FE[0]; piece(par,x0,x1,y0-.4,y1+.1,-.18,2.4,MAT['piece_m'],1.); cadre(par,x0,x1,y0,y1,MAT['alu_m'],0.,.06,.08,mx=((x0+x1)/2,),verre=MAT['vitre_b']); [boite('rideau_m',q0,q1,y0-.3,y1+.1,-.30,-.26,MAT['rideau_m'],par) for q0,q1 in((x0,x0+.26),(x1-.26,x1))]; boite('canape',x0+.35,x0+1.25,y0-.4,y0+.18,-1.7,-1.1,MAT['ombre_m'],par,.05); boule(par,(x1-.62,y1-.42,-1.2),.13,MAT['lampe_m']); boite('fil',x1-.625,x1-.615,y1-.30,y1+.1,-1.21,-1.20,MAT['ombre_m'],par); boite('tableau',x0+.62,x0+1.12,y0+.62,y0+1.0,-2.56,-2.54,MAT['ombre_m'],par)
    x0,x1,y0,y1=FE[1]; piece(par,x0,x1,y0-.2,y1+.05,-.18,1.6,MAT['piece_m'],.86); cadre(par,x0,x1,y0,y1,MAT['alu_m'],0.,.055,.08,mx=((x0+x1)/2,),verre=MAT['vitre_b']); [boite('rideau_m',q0,q1,y0-.1,y1,-.30,-.26,MAT['rideau_m'],par) for q0,q1 in((x0,x0+.20),(x1-.20,x1))]; boule(par,(cx,y1-.22,-.9),.10,MAT['lampe_m']); boite('appui',x0-.08,x1+.08,y0-.07,y0,-.02,.10,MAT['alu_m'],par,.006)
    # porte d'entrée, applique, marche, numéro
    x0,x1,y0,y1=por; boite('porte',x0,x1,y0,y1,-.12,-.06,MAT['porte'],par,.006); cadre(par,x0,x1,y0,y1,MAT['alu_m'],0.,.05,.08); o=boite('oculus',x0+.66,x0+.78,.45,1.85,-.062,-.050,MAT['lampe_p'],par); boite('marche',x0-.25,x1+.25,0,.10,0,.62,MAT['pierre'],par,.012); o=boite('applique',x1+.17,x1+.25,1.55,1.85,.02,.09,MAT['lampe_m2'],par,.006); boite('marquise',x0-.16,x1+.16,y1+.12,y1+.18,0,.62,MAT['ardoise'],par,.006)
    # garage : toit plat, porte à panneaux, réglette
    gx0,gx1=-L-3.0,-L-.02; gp=(gx0+.32,gx1-.30,0.,2.05); m=bo(gx0,0,gx1,2.62).difference(bo(gp[0],gp[2],gp[1],gp[3])); extrusion('garage_mur',[m],-.55,-.35,MAT['crepi'],par,.010,.0005); boite('garage_corps',gx0,gx1,2.50,2.62,-4.8,-.36,MAT['crepi'],par); boite('garage_cote',gx0,gx0+.16,0,2.62,-4.8,-.36,MAT['crepi'],par); boite('garage_toit',gx0-.12,gx1,2.62,2.74,-4.9,-.20,MAT['ardoise'],par,.010)
    for k in range(5): boite('panneau_g',gp[0],gp[1],gp[2]+k*.41+.008,gp[2]+(k+1)*.41-.008,-.50,-.455,MAT['garage'],par,.012)
    o=boite('reglette',gp[0]+.1,gp[1]-.1,2.16,2.19,-.35,-.33,MAT['lampe_m2'],par)
    # flanc visible (x = 0) : une fenêtre
    c=lie(bpy.data.objects.new('flanc',None)); c.parent=par; c.matrix_local=Matrix.Rotation(pi/2,4,'Y'); x0,x1,y0,y1=1.3,2.9,.85,2.10; boite('fen_flanc',x0,x1,y0,y1,.004,.010,MAT['fen_m'],c); cadre(c,x0,x1,y0,y1,MAT['alu_m'],.05,.055,.05,mx=((x0+x1)/2,))
    # buis taillés, haie
    for x,r in((-4.75,.36),(-2.05,.31),(.42,.40)): boule(par,(x,r*.92,.62),r,MAT['buis'],.05,g)
def boule(par,c,r,mat,bosse=0.,g=None):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=5 if bosse else 3,radius=r); me=bpy.data.meshes.new('boule')
    if bosse:
        from mathutils import noise
        for v in b.verts: v.co*=1+bosse*(noise.noise(v.co*9.)+.9*noise.noise(v.co*26.))
    b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(mat); o=lie(bpy.data.objects.new('boule',me)); o.location=c; o.parent=par; return o
def construire(T):
    O=voiture(); s=bpy.context.scene; matieres_vitres(); matieres_titres(); I={}; g=hasard(12); sol_studio(rug=.115,fondu=(9.,30.)); ciel(180.,force=.85,larg=.8,epais=.34); I['P']=boites()
    uni(refaire('bardage'),(.0085,.030,.098),.55,.34,.3); uni(refaire('bardage2'),(.005,.014,.040),.6,.30,.4); uni(refaire('lame'),(.016,.070,.26),.55,.30,.4); uni(refaire('alu'),(.010,.016,.028),.7,.32); uni(refaire('alu_m'),(.030,.040,.058),.3,.38); uni(refaire('crepi'),(.50,.58,.70),0,.82,0.,.25); uni(refaire('ardoise'),(.010,.017,.032),.15,.42,.25); uni(refaire('pierre'),(.12,.15,.20),0,.6); uni(refaire('garage'),(.17,.22,.31),.1,.42,.2); uni(refaire('porte'),(.004,.085,.42),.1,.30,.6); uni(refaire('buis'),(.006,.030,.024),0,.85,0.,.2)
    matiere_piece('piece_b',(.36,.64,1.),1.30); matiere_piece('piece_m',(1.,.50,.15),1.10); lampe(refaire('rampe_b'),(.86,.95,1.),5.); lampe(refaire('led_bat'),(.10,.50,1.),6.); uni(refaire('ombre_b'),(.01,.02,.04),0,.6,0.,.3,.03,.05,(.10,.25,.55)); uni(refaire('ombre_b2'),(.03,.05,.09),0,.6,0.,.3,.03,.16,(.20,.38,.70)); lampe(refaire('store'),(.34,.60,1.),.60)
    lampe(refaire('lampe_m'),(1.,.74,.42),9.); lampe(refaire('lampe_m2'),(1.,.80,.55),7.); lampe(refaire('lampe_p'),(1.,.66,.32),1.7); lampe(refaire('rideau_m'),(1.,.60,.26),.80); lampe(refaire('fen_m'),(1.,.52,.17),.80); uni(refaire('ombre_m'),(.05,.02,.01),0,.7,0.,.3,.03,.13,(.80,.30,.08)); vitre(refaire('vitre_b'),(.93,.97,1.),1.5,.8)
    # façades parallèles, de part et d'autre de la voiture : le bureau dans l'axe du premier plan, la maison dans l'axe du second
    XF=-5.3; bu=lie(bpy.data.objects.new('bureau',None)); bu.matrix_world=vers_camera((XF,.95,0),0.); bureau(bu,g); ma=lie(bpy.data.objects.new('maison',None)); ma.matrix_world=vers_camera((XF+.1,-.95,0),0.); maison(ma,g)
    def arbre(r): return [r]+[q for c in r.children for q in arbre(c)]
    bpy.context.view_layer.update(); I['bureau'],I['maison']=arbre(bu),arbre(ma)
    # au sol : places de stationnement devant le bureau, allée dallée devant la maison
    uni(refaire('peinture_sol'),(.62,.72,.86),0,.5); uni(refaire('dalle'),(.0060,.0125,.030),0,.15,.4); PK=[boite('ligne_sol',-2.55,2.35,y-.05,y+.05,.001,.004,MAT['peinture_sol']) for y in(-1.35,1.35,4.05,6.75)]; AL=[boite('dalle',-5.1+i*1.18,-3.94+i*1.18,-4.13+j*1.18,-2.97+j*1.18,.0005,.006,MAT['dalle'],None,.004) for i in range(12) for j in range(9)]; I['bureau']+=PK; I['maison']+=AL
    # lumières de façade
    LB=[rectangle((-1.2,4.4,8.2),(XF,4.4,3.0),7.,.8,900,(.42,.70,1.),'mur_b'),rectangle((XF+.9,4.45,.25),(XF,4.45,4.4),6.6,.25,110,(.16,.46,1.),'rase_b')]; LM=[rectangle((-.6,-4.2,7.6),(XF,-4.2,2.6),7.5,.8,420,(.55,.78,1.),'mur_m'),rectangle((XF+.45,-4.3,1.3),(XF+3.,-4.3,0.),1.9,1.3,34,(1.,.58,.25),'baie'),rectangle((XF+.42,-1.45,2.0),(XF+.7,-1.6,0.),.3,.3,26,(1.,.62,.30),'porche')]
    for l in LB+LM: l.visible_glossy=False
    I['LB'],I['LM']=LB,LM; hors(I['P'].values(),[o for o in I['bureau']+I['maison'] if o.type!='EMPTY'],'hors_facades')      # les boîtes du studio n'éclairent que la voiture : pas de taches blanches sur les façades
    # pare-brise : le fissuré (copie) et le neuf, avec son liseré bleu
    V=Vitre('parebrise'); mv=verre_plateau('neuf',(.93,.975,.99),phys=POSE[2]); vieux=V.o.copy(); vieux.data=V.o.data.copy(); lie(vieux); mf=verre_plateau('fendu',(.74,.84,.90),phys=POSE[2])
    for ob,m in((V.o,mv),(vieux,mf)):
        for i,q in enumerate(ob.data.materials):
            if q.name.startswith('Cristal'): ob.data.materials[i]=m
    lampe(refaire('lis_neuf'),(.10,.50,1.),7.); li=V.lisere(MAT['lis_neuf'],.0065); z=V.contour[0]; ctr=(V.cu-.06*V.l,V.cv+.08*V.h)
    def sur(q): return np.array([tuple(w+n_*.006) for w,n_ in (V.surface(*k) for k in q)])
    fi=toile(ctr,sur,23,.95,.0030,z.buffer(-.012)); fi.parent=vieux; nf=MAT['fissures'].node_tree.nodes['LUMIERE'].inputs[0]; nf.default_value=(.86,.95,1.,1); im=boule(vieux,(0,0,0),.030,MAT['fissures']); w,n_=V.surface(*ctr); im.location=w+n_*.004; im.scale=(1.,1.,.35); I['neuf'],I['vieux']=[V.o,li],[vieux,fi,im]; c0=V.centre
    def etape(t): return POSES[0 if t<TB else 1]
    def neuf(t):
        """le neuf descend d'en haut, tourné vers nous, et se cale dans sa baie"""
        t1=etape(t); r=1-e_io(p(t,t1-.50,t1),2); A=RAD(azimut(t)); v=Vector((math.cos(A),math.sin(A),0)); d=Vector((-math.sin(A),math.cos(A),0)); pos=c0+(v*.9+d*1.35+Vector((0,0,1.55)))*r+V.n*.12*math.sin(pi*r); return pos,V.vers(cam(t)[1],min(1.,1.15*r),RAD(-6),RAD(-16)*r,RAD(-10)*r)
    def ancien(t):
        """le fissuré se décolle, se tourne vers nous et s'en va par le haut, de l'autre côté"""
        t1=etape(t); u=max(0.,t-(t1-.5)); k=e_out(p(u,0,.10),2); r=p(u,.03,.42); A=RAD(azimut(t)); d=Vector((-math.sin(A),math.cos(A),0)); pos=c0+V.n*(.20*k)+(Vector((0,0,4.3))-d*1.9)*(r**1.35); return pos,V.vers(cam(t)[1],e_out(p(u,.02,.22),2),RAD(-8),RAD(22)*r,RAD(26)*r)
    animer(V.o,neuf,T); animer(vieux,ancien,T); I['etape']=etape
    # titres posés devant la voiture, tournés vers la caméra
    def titre(l1,l2,w1,w2,t1,t2,ts):
        r,L,h,Q=bloc([l1,l2],[w1,w2],[MAT['titre_blanc'],MAT['titre_bleu']],.12,.30); R=[]
        def suit(t): A=RAD(azimut(t)); M=vers_camera((2.72*math.cos(A),2.72*math.sin(A),.10),A,1.,-.10); return M.to_translation(),M.to_quaternion()
        animer(r,suit,T)
        for li_,(lt,t0) in enumerate(zip(L,(t1,t2))):
            for i,o in enumerate(lt): z0=Vector(o.location); d=t0+.016*i; q_=ts+.008*i; animer(o,lambda t,z0=z0,d=d,q_=q_:(z0+Vector((0,-1.05*(1-rebond(p(t,d,d+.32),1.2))-1.25*e_in(p(t,q_,q_+.20),2),0)),Quaternion()),T); o['t0']=d; o['t1']=q_+.21; R.append(o)
        return R
    I['T']=titre(TX['lieu_1'],TX['lieu_2'],1.45,2.42,26.10,26.44,27.66)+titre(TX['lieu_3'],TX['lieu_4'],1.62,2.24,28.02,28.26,40.)
    c=I['cam']=camera(FOC); c.data.shift_y=HAUT; animer(c,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS,8); co=I['cam']; LU=lambda n:MAT[n].node_tree.nodes['LUMIERE'].inputs[1]
    def maj(t):
        pos=cam(t)[0]; A=RAD(azimut(t)); suivre(I['P'],pos,k=1.); ciel_vers(math.degrees(A)+180.,.85); av=t<TB; t1=I['etape'](t)
        for o in I['bureau']: o.hide_render=not av
        for o in I['maison']: o.hide_render=av
        for o in I['LB']: o.hide_render=not av
        for o in I['LM']: o.hide_render=av
        for o in I['neuf']: o.hide_render=t<t1-.50
        for o in I['vieux']: o.hide_render=t>t1-.08
        for o in I['T']: o.hide_render=not(o['t0']-.02<=t<o['t1'])
        f=max([math.exp(-6*(t-b)) for b in POSES if t>=b] or [0.]); LU('lis_neuf').default_value=6.5+13.*f if t<t1+.02 else 1.2+18.*f; noeud('neuf','LIBRE',mix(1.,POSE[0],p(t,t1-.12,t1))); noeud('neuf','REFLET',mix(.42,POSE[1],p(t,t1-.12,t1+.35))); noeud('neuf','GLISSE',-1.0+2.2*lisse(p(t,t1-.30,t1+.55)))
        LU('LedFrontLight').default_value=16.*(1+.9*f); eclat_titre('titre_blanc',3.,.22); eclat_titre('titre_bleu',3.,.18)
    boucle(IM,DOS,maj,refaire='refaire' in a)
