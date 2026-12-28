"""18 s -> 22 s : 3, 0, 0, € tombent un par un sur le toit de la citadine, « OFFERTS » se glisse dessous, pluie de pièces
   python scene_offre.py images largeur hauteur échantillons dossier [fils]"""
from vitres import *; from titres import *; import calage as ca
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
COUPS_=list(ca.CHIFFRES); OFF=ca.OFFERTS; AZ=RAD(-24); ZP=1.60; HO=.50                              # orientation du panneau, hauteur du plateau, place laissée à « OFFERTS »
UX=Vector((-math.sin(AZ),math.cos(AZ),0)); UN=Vector((math.cos(AZ),math.sin(AZ),0)); BASE=Vector((-.30,0,ZP))
def cam(t):
    C=[(18.,(-41,5.9,.92,-.62,2.05,35)),(18.42,(-39,5.9,.95,-.55,2.05,35)),(18.62,(-36,6.6,.98,-.32,2.06,35)),(18.95,(-34,6.7,1.0,-.28,2.06,35)),(19.14,(-31,7.4,1.03,-.10,2.05,35)),(19.45,(-29,7.5,1.06,-.06,2.05,35)),(19.66,(-26,8.1,1.10,0,2.04,35)),(20.,(-24,8.15,1.14,0,2.08,35)),(20.25,(-22,8.05,1.20,0,2.16,35)),(21.45,(-12,7.55,1.36,0,2.14,35)),(21.75,(-9,8.4,3.6,0,1.9,34)),(22.,(-7,7.4,8.6,0,1.2,32))]
    v=trajet(t,C,.0); s=max([k_*math.exp(-10*(t-b)) for k_,b in [(.050,b) for b in COUPS_]+[(.075,OFF)] if t>=b] or [0.]); A=RAD(v[0]); c=Vector((v[3]*UX.x,v[3]*UX.y,v[4])); pos=Vector((v[1]*math.cos(A),v[1]*math.sin(A),v[2]))+Vector((0,s*math.sin(t*91),s*math.sin(t*83+1)))
    return pos,viser(pos,c+Vector((0,0,s*.5*math.sin(t*71))),RAD(1.2)*(1-p(t,18.,19.6))),float(v[5])
onde=lambda t,t0,k,w:0. if t<t0 else math.exp(-k*(t-t0))*math.sin(w*(t-t0))
XC=[]                                                                                          # position (gauche-droite) de chaque chiffre sur le plateau
def assiette(t):
    """réaction de la voiture : (enfoncement, roulis du plateau)"""
    z=-sum(.052*onde(t,b,5.2,15.) for b in COUPS_)-.075*onde(t,OFF,4.6,14.); r=-sum(.060*x/1.6*onde(t,b,4.6,12.5) for b,x in zip(COUPS_,XC)); return z,r
def saut(t):
    """les chiffres sautent pour laisser passer « OFFERTS », puis se reposent dessus"""
    if t<19.80: return 0.
    if t<20.02: return .86*e_out(p(t,19.80,19.96),2)
    q=t-20.02; f=.86-7.*q*q-1.2*q; return max(f,HO) if f>HO else HO+.075*math.exp(-8*(q-.12))*abs(math.sin(16*(q-.12)))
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
        s=1 if i%2 else -1; x=s*(.2+1.9*g.random()); q=BASE+UX*x-UN*(.35+.9*g.random())+Vector((0,0,.2+1.2*g.random())); v=UX*(s*(.3+1.9*g.random()))+UN*(-.6+2.1*g.random()*(abs(x)>1.5)-.7*g.random())+Vector((0,0,4.2+3.4*g.random())); ax=Vector(g.normal(size=3)).normalized(); w=5+11*g.random(); r=Quaternion(Vector(g.normal(size=3)).normalized(),g.random()*6); X=np.zeros((N,7)); q=q.copy()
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
    # 300 €
    r,L,h=ligne(TX['offre_montant'],3.95,MAT['titre_blanc'],.46,bis=.016,esp=.02); r.parent=pl; XC[:]=[o.location.x for o in L]; I['ch']=L; I['h']=h; print('chiffres',round(h,3),[round(x,2) for x in XC])
    def chiffre(z0,b):
        def fn(t): u=b-t; q=t-b; return z0+Vector((0,E_+.004+(5.2*(u/.17)**1.15 if u>0 else .085*math.exp(-9*q)*abs(math.sin(17*q)))+saut(t),0)),Quaternion((0,0,1),(.55*min(1.,u/.17)) if u>0 else 0.)
        return fn
    for o,b in zip(L,COUPS_): animer(o,chiffre(Vector(o.location),b),T)
    # OFFERTS glisse sous les chiffres
    me_=TX.get('offre_mention','').strip(); r2,L2,h2=ligne(TX['offre_2'],3.30,MAT['titre_bleu'],.40,bis=.010,hmax=HO-(.08 if me_ else .06)); r2.parent=pl; I['of']=L2; I['me']=[]
    for i,o in enumerate(L2): z0=Vector(o.location); d=OFF-.015*abs(i-3); animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,E_+.004,4.6*(1-p(t,d-.17,d))**1.2)),Quaternion()),T)
    if me_:                                                    # « VOIR CONDITIONS » : à droite d'OFFERTS, sur la largeur des chiffres
        r2.location.x=-3.95/2+r2['largeur']/2; lm=3.95-r2['largeur']-.13; matiere_titre('titre_mention',(1.,1.,1.),(.90,.95,1.),em=2.6,emfl=.16); r4,L4,h4=mention(TX['offre_mention'],lm,MAT['titre_mention'],.10,inter=.42,justifie=True,bis=.004); r4.parent=pl; r4.location=(3.95/2-lm/2,0,.15); I['me']=L4; print('offerts',round(h2,3),round(r2['largeur'],2),'mention',round(lm,2),round(h4,3))
        for i,o in enumerate(L4): z0=Vector(o.location); d=OFF+.10+.006*i; o['t0']=d-.14; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,E_+.004,2.4*(1-p(t,d-.14,d))**1.2)),Quaternion()),T)
    # JUSQU'À au-dessus
    r3,L3,h3=ligne(TX['offre_1'],2.25,MAT['titre_blanc'],.14); r3.parent=pl; I['ju']=L3; zj=h+E_+.17
    for i,o in enumerate(L3): z0=Vector(o.location); d=18.02+.028*i; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,zj+saut(t-.03)+.7*(1-rebond(p(t,d,d+.26),1.4)),0)),Quaternion((1,0,0),1.4*(1-e_out(p(t,d,d+.24),3)))),T); o['t0']=d
    def plat(t): z,q=assiette(t); MM=Matrix.Translation(Vector((0,0,z)))@M@Matrix.Rotation(q,4,'Z'); return MM.to_translation(),MM.to_quaternion()
    animer(pl,plat,T); animer(corps,lambda t:(lambda zr:(Vector((0,0,zr[0])),Quaternion((1,0,0),.42*zr[1])))(assiette(t)),T)
    # pièces
    uni(refaire('argent'),(.80,.90,1.),1.,.20,.5,.6,.05,.16,(.55,.80,1.)); me=piece(MAT['argent']); TR,dt=chute_pieces(84,g); I['pieces']=[]
    for X in TR:
        o=lie(bpy.data.objects.new('piece',me)); o.scale=(1,1,1); animer(o,lambda t,X=X:(lambda k:(Vector(X[k][:3]),Quaternion(X[k][3:])))(int(clamp((t-OFF)/dt,0,len(X)-1))),T); I['pieces'].append(o)
    c=I['cam']=camera(35); animer(c,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS); co=I['cam']; LED=MAT['LedFrontLight'].node_tree.nodes['LUMIERE'].inputs[1]
    f_=lambda t,k=8.:max([math.exp(-k*(t-b)) for b in COUPS_+[OFF] if t>=b] or [0.])
    def maj(t):
        co.data.lens=cam(t)[2]; suivre(I['P'],cam(t)[0],k=.86+.30*f_(t)); ciel_vers(math.degrees(math.atan2(-cam(t)[0].y,-cam(t)[0].x)),.9+.5*f_(t,6.))
        for o,b in zip(I['ch'],COUPS_): o.hide_render=t<b-.17
        for o in I['of']: o.hide_render=t<OFF-.21
        for o in I['ju']+I['me']: o.hide_render=t<o['t0']
        for o in I['pieces']: o.hide_render=t<OFF
        F_('pluie',7.*(t>=OFF)); F_('pluie2',9.*(t>=OFF)); LED.default_value=14.*(1+1.6*f_(t)); MAT['plateau_led'].node_tree.nodes['LUMIERE'].inputs[1].default_value=5.+14.*f_(t); eclat_titre('titre_blanc',3.0+1.8*f_(t,9.),.22); eclat_titre('titre_bleu',3.0+2.5*(math.exp(-7*(t-OFF)) if t>=OFF else 0),.18)
    boucle(IM,DOS,maj,refaire='refaire' in a)
