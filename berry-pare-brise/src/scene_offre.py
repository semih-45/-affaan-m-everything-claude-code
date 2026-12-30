"""18 s -> 22 s : deux cadeaux qui s'additionnent, empilés sur le toit de la citadine, un mot par temps :
   « FRANCHISE / OFFERTE / + / JUSQU'À / 300€ / OFFERTS* » ; sur « offerts » (20 s) la pile saute, retombe d'un bloc et fait jaillir les pièces
   python scene_offre.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; import calage as ca
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
COUPS_=list(ca.OFFRE); JU=ca.JUSQUA; OFF=ca.PILE; AZ=RAD(-24); ZP=1.60; LG=3.95; E0=.026                       # orientation du panneau, hauteur du plateau, largeur des mots, dessus du plateau
UX=Vector((-math.sin(AZ),math.cos(AZ),0)); UN=Vector((math.cos(AZ),math.sin(AZ),0)); BASE=Vector((-.30,0,ZP))
def cam(t):
    C=[(18.,(-46,5.9,1.10,-.62,1.90,35)),(18.2,(-41,7.5,1.16,.03,1.90,35)),(18.5,(-38,7.65,1.20,.04,1.96,35)),(18.7,(-36,7.7,1.24,.04,2.06,35)),(19.,(-33,7.75,1.28,.03,2.16,35)),(19.2,(-31,7.85,1.32,.02,2.26,35)),(19.5,(-28,7.95,1.36,0,2.46,35)),(19.72,(-26,8.1,1.40,0,2.70,35)),(20.,(-24,8.05,1.44,0,2.88,35)),(20.25,(-22,7.95,1.48,0,2.92,35)),(21.45,(-12,7.6,1.62,0,2.94,35)),(21.75,(-9,8.7,3.7,0,2.3,34)),(22.,(-7,7.4,8.6,0,1.2,32))]
    v=trajet(t,C,.0); s=max([k_*math.exp(-10*(t-b)) for k_,b in [(.050,b) for b in COUPS_]+[(.075,OFF)] if t>=b] or [0.]); A=RAD(v[0]); pos=Vector((v[1]*math.cos(A),v[1]*math.sin(A),v[2]))
    q=[(BASE+UX*x-pos).to_2d().normalized() for x in(-LG/2,LG/2)]; q=(q[0]+q[1]).normalized()*(BASE-pos).to_2d().length; c=Vector((pos.x+q.x+v[3]*UX.x,pos.y+q.y+v[3]*UX.y,v[4])).lerp(Vector((0,0,v[4])),lisse(p(t,21.45,21.9)))      # le bloc de texte reste au milieu de l'image, même vu de biais
    pos=pos+Vector((0,s*math.sin(t*91),s*math.sin(t*83+1)))
    return pos,viser(pos,c+Vector((0,0,s*.5*math.sin(t*71))),RAD(1.2)*(1-p(t,18.,19.6))),float(v[5])
onde=lambda t,t0,k,w:0. if t<t0 else math.exp(-k*(t-t0))*math.sin(w*(t-t0))
COTE=(-.9,.7,-.2,.5)                                                                          # de quel côté chaque mot fait pencher la voiture
def assiette(t):
    """réaction de la voiture : (enfoncement, roulis du plateau)"""
    z=-sum(.052*onde(t,b,5.2,15.) for b in COUPS_)-.090*onde(t,OFF,4.6,14.); r=-sum(.060*x/1.6*onde(t,b,4.6,12.5) for b,x in zip(COUPS_,COTE)); return z,r
SAUTS=[]                                                                                       # pour chaque ligne, dans l'ordre d'arrivée : (hauteur donnée aux lignes d'avant, sommet du saut, instant du sommet, instant où la pile se repose)
def saut(t,H,pic,ts,tl,retard=0.):
    """la pile saute pour laisser entrer un mot, puis se repose dessus"""
    if t<=ts-.155: return 0.
    if t<ts: return pic*e_out(p(t,ts-.155,ts),2)
    tl+=retard; q=t-tl; return pic-(pic-H)*((t-ts)/(tl-ts))**2 if q<0 else H+.055*math.exp(-9*q)*abs(math.sin(17*q))
HM=[0.,-1]                                                                                    # place de la mention sous la dernière ligne, numéro de cette ligne
def bas(k,t): return E0+(HM[0] if k==HM[1] else 0.)+sum(saut(t,*SAUTS[j],.016*(j-k-1)) for j in range(k+1,len(SAUTS)))     # hauteur du bas de la ligne k au-dessus du plateau
def piece(mat):
    """pièce de monnaie : disque cannelé, listel et « € » en relief sur les deux faces"""
    n=72; r=.115; e=.011; P_=[]
    R_=[(0,e*.55),(r*.80,e*.55),(r*.83,e),(r*.97,e),(r,e*.7),(r,-e*.7),(r*.97,-e),(r*.83,-e),(r*.80,-e*.55),(0,-e*.55)]; me=bpy.data.meshes.new('piece'); V=[];F=[]
    for i,(q,z) in enumerate(R_): V+=[(q*math.cos(2*pi*j/n)*(1-.012*(j%2)*(i in(4,5))),q*math.sin(2*pi*j/n)*(1-.012*(j%2)*(i in(4,5))),z) for j in range(n)]
    for i in range(len(R_)-1): F+=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)]
    me.from_pydata(V,[],F); me.materials.append(mat); from shapely.affinity import scale,translate; from shapely.ops import unary_union; G=unary_union([g for _,g in glyphes('€','montserrat-latin-900-italic')]); b=G.bounds; k=.118/(b[3]-b[1]); G=scale(translate(G,-(b[0]+b[2])/2,-(b[1]+b[3])/2),k,k,origin=(0,0)); L=list(G.geoms) if hasattr(G,'geoms') else [G]
    o=bpy.data.objects.new('piece',me); lie(o); o2=extrusion('euro',L,-e*1.05,e*1.05,mat,None,.0012,.0004); bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get())); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.from_mesh(m2); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(o2); bpy.data.objects.remove(o); me.shade_smooth(); me.set_sharp_from_angle(angle=RAD(32)); return me
def chute_pieces(n,g):
    """trajectoires calculées une fois pour toutes (gravité, rebonds sur le sol mouillé)"""
    dt=1/240.; N=int(2.05/dt); R=[]
    for i in range(n):
        s=1 if i%2 else -1; x=s*(.2+1.9*g.random()); q=BASE+UX*x-UN*(.35+.9*g.random())+Vector((0,0,.2+2.2*g.random())); v=UX*(s*(.3+1.9*g.random()))+UN*(-.6+2.1*g.random()*(abs(x)>1.5)-.7*g.random())+Vector((0,0,4.6+4.0*g.random())); ax=Vector(g.normal(size=3)).normalized(); w=5+11*g.random(); r=Quaternion(Vector(g.normal(size=3)).normalized(),g.random()*6); X=np.zeros((N,7)); q=q.copy()
        for k in range(N):
            X[k]=(*q,*r); v.z-=9.81*dt*.72; q=q+v*dt*.80; r=Quaternion(ax,w*dt)@r
            if q.z<.10 and v.z<0: q.z=.10; v.z*=-.36; v.x*=.72; v.y*=.72; w*=.6
        R.append(X)
    return R,dt
def construire(T):
    O=voiture(); s=bpy.context.scene; matieres_vitres(); matieres_titres(); I={}; sol_studio(); ciel(180.-24,force=1.); I['P']=boites(); I['pluie']=panneau('pluie',(6.5,-4.5,6.5),(0,0,3.),6.5,4.5,0.,(.82,.93,1.),.7); I['pluie2']=panneau('pluie2',(-3.5,3.5,7.5),(0,0,3.),6.,4.,0.,(.35,.68,1.),.7); sans_sol(I['pluie'],I['pluie2']); g=hasard(21)
    # caisse sur suspensions
    corps=lie(bpy.data.objects.new('corps',None)); I['corps']=corps
    for n,o in O.items():
        if not n.startswith('roue') and o.parent is None: o.parent=corps
    # plateau de verre sur le toit, liseré lumineux
    pl=lie(bpy.data.objects.new('plateau',None)); M=vers_camera(BASE,AZ,1.); I['pl']=pl; mv=verre_plateau('plateau_verre',(.80,.92,.98)); noeud(mv,'LIBRE',1.); noeud(mv,'REFLET',.5); lampe(refaire('plateau_led'),(.10,.50,1.),8.); uni(refaire('pied'),(.02,.03,.05),1.,.25,1.)
    L_,P2,E_=2.10,.34,.022; from shapely.geometry import box as bo; f=bo(-L_,-P2,L_,P2).buffer(-.12).buffer(.12); o=extrusion('verre_p',[f],-E_,E_,mv,pl,.004,.001); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Quaternion((1,0,0),pi/2); o2=tube('led_p',[f],0.,.014,MAT['plateau_led'],pl); o2.rotation_mode='QUATERNION'; o2.rotation_quaternion=Quaternion((1,0,0),pi/2); o2.visible_shadow=False
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.13,depth=.13); c_=bpy.context.object; c_.name='pied'; c_.data.materials.clear(); c_.data.materials.append(MAT['pied']); c_.location=(BASE.x,0,ZP-.075); c_.parent=corps
    # la pile de mots : (texte, largeur, matière, épaisseur, biseau, écart entre lettres, espace au-dessus, instant, sommet du saut, avance et retard de la pile)
    me_=TX.get('offre_mention','').strip(); matiere_titre('titre_mention',(1.,1.,1.),(.90,.95,1.),em=2.6,emfl=.16); matiere_titre('titre_plus',(.80,.96,1.),(.34,.74,1.),em=4.2,emfl=.7); I['L']=[]; SAUTS.clear(); DER=3.62 if me_ else LG; WP=.50
    PL=[(TX['offre_1'],LG,'titre_blanc',.40,.011,0.,0.,COUPS_[0],0.,0.,0.),(TX['offre_2'],LG,'titre_bleu',.40,.012,0.,.130,COUPS_[1],.20,.05,.10),(TX['offre_plus'],WP,'titre_plus',.26,.010,0.,.240,COUPS_[2],.18,.04,.07),(TX['offre_3'],1.84,'titre_blanc',.22,.007,0.,.165,JU,.12,.04,.07),(TX['offre_montant'],LG,'titre_blanc',.46,.016,.02,.125,COUPS_[3],.24,.03,.18),(TX['offre_4'],DER,'titre_bleu',.40,.012,0.,.130,OFF,.30,.12,0.)]
    if me_: rm,Lm,hm=ligne('* '+me_,1.86,MAT['titre_mention'],.05,bis=.003); rm.parent=pl; rm.location=(0,.030,.27)      # au bord du plateau, pour ne pas être cachée par sa tranche
    HM[:]=[hm+.105 if me_ else 0.,len(PL)-1]
    for k,(tx,l_,m_,ep,bi,es,esp,b,pic,av,re_) in enumerate(PL):
        r,L,h=ligne(tx,l_,MAT[m_],ep,bis=bi,esp=es); r.parent=pl
        if tx==TX['offre_plus']: h=l_*.49/.544; L[0].location.y=h/2; L[0].location.z=.06      # le signe « + » flotte au-dessus de la ligne de base : on le repose dessus
        H=(h+esp if k else 0.)+(HM[0] if k==HM[1] else 0.); I['L'].append(L); print('ligne',tx,round(h,3),round(r['largeur'],2)); SAUTS.append((H,H+pic,b-av,b+re_)); L[0]['h_ligne']=h
    print('hauteur de la pile',round(E0+sum(q[0] for q in SAUTS)+I['L'][0][0]['h_ligne'],2)); I['L'][5][0].parent.location.x=-(LG-DER)/2
    def poser(o,k,d,arrivee):
        """o, dans la ligne k, est en place à l'instant d ; arrivee(u, q) -> (décalage, rotation), u = temps restant, q = temps écoulé ; les lettres de droite suivent un peu celles de gauche"""
        z0=Vector(o.location); re=.030*(z0.x/LG+.5); o['t0']=d-arrivee.duree
        def fn(t): v,q_=arrivee(max(0.,d-t),max(0.,t-d)); return z0+Vector((0,bas(k,t-re),0))+v,q_
        animer(o,fn,T)
    def tombe(u,q): return Vector((0,3.0*(u/.15)**1.15 if u>0 else .05*math.exp(-10*q)*abs(math.sin(18*q)),0)),Quaternion((0,0,1),.35*min(1.,u/.15))
    def surgit(u,q): return Vector((0,0,4.6*min(1.,u/.17)**1.2)),Quaternion()
    def visse(u,q): return Vector((0,0,3.6*min(1.,u/.17)**1.2)),Quaternion((0,0,1),pi*min(1.,u/.17)+.22*math.exp(-9*q)*math.sin(24*q))
    def leve(u,q): x=1-rebond(1-min(1.,u/.14),1.5); A=-pi/2*x; hj=h_ju/2; return Vector((0,hj*(math.cos(A)-1),hj*math.sin(A))),Quaternion((1,0,0),A)
    def plonge(u,q): return Vector((0,3.3*(u/.17)**1.1+.045*math.exp(-9*q)*abs(math.sin(17*q))*(u<=0),2.9*u/.17)),Quaternion((0,0,1),.55*min(1.,u/.17))
    def pousse(u,q): return Vector((0,-.16*min(1.,u/.09),0)),Quaternion()
    for f_,d_ in((tombe,.15),(surgit,.17),(visse,.17),(leve,.14),(plonge,.17),(pousse,.09)): f_.duree=d_
    L1,L2,LP,L3,L4,L5=I['L']; h_ju=L3[0]['h_ligne']; h_p=LP[0]['h_ligne']
    for i,o in enumerate(L1): poser(o,0,COUPS_[0]+.020*i,tombe)
    for i,o in enumerate(L2): poser(o,1,COUPS_[1]-.015*abs(i-3)+.03,surgit)
    poser(LP[0],2,COUPS_[2],visse)
    for i,o in enumerate(L3): poser(o,3,JU+.010*i,leve)
    for i,o in enumerate(L4): poser(o,4,COUPS_[3]+.045*i,plonge)
    for i,o in enumerate(L5): poser(o,5,OFF-.015*abs(i-3),surgit)
    if me_:
        for i,o in enumerate(Lm): poser(o,6,OFF-.075+.005*i,pousse)
        I['L'].append(Lm)
    I['tout']=[o for L in I['L'] for o in L]
    # de part et d'autre du « + » : un trait lumineux qui part du signe et sépare les deux cadeaux
    from shapely.geometry import box as bx
    for s_ in(-1,1):
        x0=s_*(WP/2+.16); x1=s_*(LG/2-.02); e_=.021; o=extrusion('trait',[bx(min(x0,x1),h_p/2-e_,max(x0,x1),h_p/2+e_)],-.02,.02,MAT['titre_plus'],pl,.004,.0002,centre=(x0,h_p/2)); o['hauteur']=2*e_; o['t0']=COUPS_[2]; z0=Vector(o.location); I['tout'].append(o)
        animer(o,lambda t,z0=z0,x0=x0:(z0+Vector((0,bas(2,t-.030*(x0/LG+.5)),0)),Quaternion(),(max(.001,e_out(p(t,COUPS_[2],COUPS_[2]+.20),3)),1.,1.)),T,True)
    if me_:                                                    # l'astérisque de l'offre, en haut à droite de « OFFERTS »
        r,L,h=ligne('*',.27,MAT['titre_blanc'],.12,bis=.005); r.parent=pl; o=L[0]; o.location.x+=LG/2-.135; o.location.y+=L5[0]['h_ligne']-h; z0=Vector(o.location); o['t0']=OFF+.08; I['tout'].append(o)
        animer(o,lambda t,z0=z0:(z0+Vector((0,bas(5,t),0)),Quaternion((0,0,1),1.2*(1-e_out(p(t,OFF+.08,OFF+.28),3))),max(.001,rebond(p(t,OFF+.08,OFF+.26),2.2))),T,True)
    def plat(t): z,q=assiette(t); MM=Matrix.Translation(Vector((0,0,z)))@M@Matrix.Rotation(q,4,'Z'); return MM.to_translation(),MM.to_quaternion()
    animer(pl,plat,T); animer(corps,lambda t:(lambda zr:(Vector((0,0,zr[0])),Quaternion((1,0,0),.42*zr[1])))(assiette(t)),T)
    # pièces
    uni(refaire('argent'),(.80,.90,1.),1.,.20,.5,.6,.05,.16,(.55,.80,1.)); me=piece(MAT['argent']); TR,dt=chute_pieces(110,g); I['pieces']=[]
    for X in TR:
        o=lie(bpy.data.objects.new('piece',me)); o.scale=(1,1,1); animer(o,lambda t,X=X:(lambda k:(Vector(X[k][:3]),Quaternion(X[k][3:])))(int(clamp((t-OFF)/dt,0,len(X)-1))),T); I['pieces'].append(o)
    c=I['cam']=camera(35); animer(c,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS); co=I['cam']; LED=MAT['LedFrontLight'].node_tree.nodes['LUMIERE'].inputs[1]
    f_=lambda t,k=8.:max([math.exp(-k*(t-b)) for b in COUPS_+[OFF] if t>=b] or [0.])
    def maj(t):
        co.data.lens=cam(t)[2]; suivre(I['P'],cam(t)[0],k=.86+.30*f_(t)); ciel_vers(math.degrees(math.atan2(-cam(t)[0].y,-cam(t)[0].x)),.9+.5*f_(t,6.))
        for o in I['tout']: o.hide_render=t<o['t0']
        for o in I['pieces']: o.hide_render=t<OFF
        F_('pluie',7.*(t>=OFF)); F_('pluie2',9.*(t>=OFF)); LED.default_value=14.*(1+1.6*f_(t)); MAT['plateau_led'].node_tree.nodes['LUMIERE'].inputs[1].default_value=5.+14.*f_(t); eclat_titre('titre_blanc',3.0+1.8*f_(t,9.),.22); eclat_titre('titre_bleu',3.0+2.5*max([math.exp(-7*(t-b)) for b in(COUPS_[1],OFF) if t>=b] or [0.]),.18); eclat_titre('titre_plus',4.2+7.*max([math.exp(-7*(t-b)) for b in(COUPS_[2],OFF) if t>=b] or [0.]),.7)
    boucle(IM,DOS,maj,refaire='refaire' in a)
