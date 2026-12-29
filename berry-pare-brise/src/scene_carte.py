"""22 s -> 26 s : l'épingle tombe sur Châteauroux et un cercle de lumière grandit jusqu'à 150 km ; la caméra plonge ensuite vers « chez vous »
   python scene_carte.py images largeur hauteur échantillons dossier [fils]"""
from studio import *; from titres import *; from calage import RAY,T0,T1,proj,rayon
a=sys.argv; TX=json.load(open(D+'/config/textes.json')); RAD=math.radians
ZC=.050
def cam(t):
    C=[(21.9,(-112,70,6.6,0,-.05,34,-.10)),(22.0,(-111,66,5.6,0,-.12,34,-.07)),(22.42,(-108,57,4.55,0,-.28,34,0)),(23.2,(-103,53,5.70,0,-.40,34,0)),(24.0,(-98,51,6.9,0,-.50,34,0)),(25.35,(-90,49,6.65,0,-.50,34,0)),(25.70,(-86,44,4.9,0,-.10,34,.02)),(26.0,(-81,26,1.5,0,.02,33,.10))]
    v=trajet(t,C,.1); A,e=RAD(v[0]),RAD(v[1]); s=max([k*math.exp(-9*(t-b)) for k,b in((.05,22.),(.05,24.)) if t>=b] or [0.]); c=Vector((v[3],v[4],.08)); d=Vector((s*math.sin(t*90),0,s*math.sin(t*77))); pos=c+Vector((math.cos(A)*math.cos(e),math.sin(A)*math.cos(e),math.sin(e)))*v[2]+d
    return pos,viser(pos,c+d*.3,float(v[6])),float(v[5])
def matiere_carte():
    """plaques laquées sombres ; à l'intérieur du cercle elles s'éclairent de bleu, surtout au passage de l'onde (nœud RAYON)"""
    m,nt=mt.nouveau('carte'); b=nt.nodes['Principled BSDF'].inputs; N=nt.nodes.new; L=nt.links.new
    def M(op,a_,b_=0.,c=0.): q=N('ShaderNodeMath'); q.operation=op; [L(v,q.inputs[i]) if hasattr(v,'links') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a_,b_,c)[:len(q.inputs)])]; return q.outputs[0]
    g=N('ShaderNodeNewGeometry'); x=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],x.inputs[0]); nz=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],nz.inputs[0]); X,Y=x.outputs[0],x.outputs[1]; r=M('SQRT',M('ADD',M('MULTIPLY',X,X),M('MULTIPLY',Y,Y)))
    R=N('ShaderNodeValue'); R.name='RAYON'; f=N('ShaderNodeValue'); f.name='PLEIN'; de=M('SUBTRACT',R.outputs[0],r); ds=M('MULTIPLY',M('GREATER_THAN',de,0.),M('LESS_THAN',r,RAY)); front=M('MULTIPLY',ds,M('EXPONENT',M('MULTIPLY',de,-5.5))); haut=M('GREATER_THAN',nz.outputs[2],.5); loin=M('MAXIMUM',.06,M('SUBTRACT',1.,M('MULTIPLY',r,.27)))
    c=N('ShaderNodeMix'); c.data_type='RGBA'; L(ds,c.inputs['Factor']); c.inputs['A'].default_value=(.006,.022,.075,1); c.inputs['B'].default_value=(.010,.110,.46,1); v=N('ShaderNodeVectorMath'); v.operation='SCALE'; L(c.outputs['Result'],v.inputs[0]); L(loin,v.inputs['Scale']); L(v.outputs[0],b['Base Color']); b['Roughness'].default_value=.34; b['Metallic'].default_value=.35; b['Coat Weight'].default_value=1.; b['Coat Roughness'].default_value=.10
    b['Emission Color'].default_value=(.035,.27,1.,1); L(M('ADD',M('MULTIPLY',M('ADD',M('MULTIPLY',ds,M('ADD',.13,f.outputs[0])),M('MULTIPLY',front,.75)),haut),M('MULTIPLY',.012,loin)),b['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def tour_(nom,P_,mat,n=48,parent=None):
    """solide de révolution autour de z : P_ = [(rayon, hauteur)]"""
    V=[(r*math.cos(2*pi*j/n),r*math.sin(2*pi*j/n),z) for r,z in P_ for j in range(n)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P_)-1) for j in range(n)]; me=bpy.data.meshes.new(nom); me.from_pydata(V,[],F); me.materials.append(mat); me.shade_smooth(); me.set_sharp_from_angle(angle=RAD(35)); return lie(bpy.data.objects.new(nom,me),None) if parent is None else (lambda o:(setattr(o,'parent',parent),lie(o))[1])(bpy.data.objects.new(nom,me))
def construire(T):
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT.clear(); s=bpy.context.scene; matieres_titres(); I={}; sol_studio(col=(.0022,.0065,.020),rug=.10,fondu=(3.2,9.)); ciel(90.,force=.85,larg=.75,epais=.95,halo=(.016,.115,.46)); g=hasard(3)
    from shapely.geometry import shape,Point; from shapely.ops import transform
    F=json.load(open(D+'/assets/carte/departements.geojson'))['features']; m=matiere_carte(); DEP={}
    for f in F:
        q=transform(lambda x,y,z=None:proj(np.asarray(y),np.asarray(x)),shape(f['geometry'])).buffer(-.0062)
        if q.is_empty or q.distance(Point(0,0))>4.6: continue
        DEP[f['properties']['code']]=q
    lampe(refaire('trait'),(.06,.34,1.),.85); lampe(refaire('trait36'),(.45,.78,1.),5.); lampe(refaire('cercle'),(.40,.75,1.),16.);
    for c,q in DEP.items():
        if c=='36': continue
        P_=[u for u in (q.geoms if hasattr(q,'geoms') else [q]) if u.area>.0006]
        if not P_: continue
        for tol in(.0012,.0018,.0009,.0024,.0032,.0006,.0045,.0060,.0080):              # certains contours se remplissent mal : on change la simplification jusqu'à une surface juste
            o=extrusion('dep_'+c,P_,.0,ZC,m,None,.005,tol); bpy.context.view_layer.update(); e_=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ok=abs(sum(w_.area for w_ in e_.polygons if w_.normal.z>.9)/sum(u.area for u in P_)-1)<.05
            if ok: break
            bpy.data.objects.remove(o)
        if not ok: print('CONTOUR MAL REMPLI',c)
        if q.distance(Point(0,0))<2.3: tube('trait_'+c,P_,ZC,.0018,MAT['trait'])
    ind=lie(bpy.data.objects.new('indre',None)); q=DEP['36']; extrusion('dep_36',[q],-.10,ZC,m,ind,.006,.001); tube('trait_36',[q],ZC+.002,.0055,MAT['trait36'],ind); animer(ind,lambda t:(Vector((0,0,.060*rebond(p(t,22.0,22.30)))),Quaternion()),T)
    # le cercle des 150 km et son onde
    def courbe(nom,Q,ep,mat,ferme=False):
        c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=3; sp=c.splines.new('POLY'); sp.points.add(len(Q)-1); sp.use_cyclic_u=ferme; [setattr(sp.points[i],'co',(*q_,1)) for i,q_ in enumerate(Q)]; c.bevel_factor_mapping_start=c.bevel_factor_mapping_end='SPLINE'; c.materials.append(mat); o=lie(bpy.data.objects.new(nom,c)); o.visible_shadow=False; return o
    I['cercle']=courbe('cercle',[(RAY*math.cos(2*pi*i/360),RAY*math.sin(2*pi*i/360),0) for i in range(360)],.0125,MAT['cercle'],True)
    animer(I['cercle'],lambda t:(Vector((0,0,ZC+.012)),Quaternion(),(rayon(t)/RAY,rayon(t)/RAY,1.)),T,True); I['onde']=courbe('onde',[(math.cos(2*pi*i/256),math.sin(2*pi*i/256),0) for i in range(256)],.004,MAT['cercle'],True); I['onde'].visible_glossy=False; animer(I['onde'],lambda t:(Vector((0,0,ZC+.010)),Quaternion(),(RAY+2.6*e_out(p(t,24.,24.8),2),)*2+(1.,)),T,True)
    # épingle de Châteauroux
    ep=lie(bpy.data.objects.new('epingle',None)); uni(refaire('epingle'),(.010,.14,.85),.55,.16,1.,.5,.02,.16,(.03,.30,1.)); uni(refaire('pastille'),(.95,.97,1.),0,.3,1.,.5,.03,1.5,(.90,.96,1.)); K=30; prof=[(.0005,0.)]+[(.135*math.sin(q_),.40-.135*math.cos(q_)) for q_ in np.linspace(1.15,pi-.001,K)]; tour_('epingle_corps',prof,MAT['epingle'],64,ep)
    fa=lie(bpy.data.objects.new('epingle_face',None)); fa.parent=ep; tour_('pastille',[(.094,.10),(.094,.132),(.090,.1365),(.0005,.1365)],MAT['pastille'],64,fa); B_=scale(glyphes('B')[0][1],.17,.17,origin=(0,0)); b_=B_.bounds; B_=translate(B_,-(b_[0]+b_[2])/2,-(b_[1]+b_[3])/2); extrusion('lettre_ep',[B_],.1365,.1440,MAT['epingle'],fa,.0008,.0004)
    def epingle(t): u=p(t,21.80,22.0); q_=max(0.,t-22.); return Vector((0,0,ZC+.058+3.6*(1-u**2)+.10*math.exp(-6*q_)*abs(math.sin(q_*17))*(u>=1))),Quaternion(),(1.18*(1+.16*math.exp(-9*q_)*math.sin(q_*30)*(u>=1)),)*3
    animer(ep,epingle,T,True); animer(fa,lambda t:(Vector((0,0,.40)),(cam(t)[0]-Vector((0,0,.5))).to_track_quat('Z','Y')),T)
    # titres : solidaires de la caméra, dans le tiers bas
    bl=lie(bpy.data.objects.new('titres',None)); I['bl']=bl
    def suit(t): c,q,f=cam(t); d=3.9*f/34; k=p(t,25.42,25.72); return c+q@Vector((0,-(1.13+1.7*k*k),-d)),q@Quaternion((1,0,0),RAD(-15)),1.
    animer(bl,suit,T); W0=2.02
    r1,L1,h1=ligne(TX['zone_1'],W0,MAT['titre_blanc'],.085,bis=.006); r3,L3,h3=ligne(TX['zone_3'],W0,MAT['titre_bleu'],.085,bis=.006); r2,L2,h2=ligne(TX['zone_2'],.74,MAT['titre_blanc'],.05,bis=.004)
    for r_,y in((r1,h3+.075+h2+.075),(r2,h3+.075),(r3,0.)): r_.parent=bl; r_.location=(0,y,0)
    for i,o in enumerate(L1): z0=Vector(o.location); d=22.+.020*i; o['t0']=d; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,-.55*(1-rebond(p(t,d,d+.26),1.6)),0)),Quaternion((1,0,0),1.1*(1-e_out(p(t,d,d+.22),3)))),T)
    for i,o in enumerate(L2): z0=Vector(o.location); d=23.46+.016*i; o['t0']=d; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,.05*(1-rebond(p(t,d,d+.2),1.6)),.25*(1-e_out(p(t,d,d+.14),3)))),Quaternion()),T)
    coup=lambda t:.10*math.exp(-9*max(0,t-24.))*math.cos(24*max(0,t-24.))*(t>=24.)
    for i,o in enumerate(L3): z0=Vector(o.location); d=23.86+.012*i; o['t0']=d; animer(o,lambda t,z0=z0,d=d:(z0+Vector((0,-.45*(1-rebond(p(t,d,d+.24),1.6)),coup(t))),Quaternion((1,0,0),1.0*(1-e_out(p(t,d,d+.20),3)))),T)
    I['L1'],I['L2'],I['L3']=L1,L2,L3
    for o in [*L1,*L2,*L3]: o.visible_shadow=False; o.visible_glossy=False      # pas de traînée sous les mots
    # lumière : la laque de la carte reflète le ciel ; les boîtes à lumière n'éclairent que l'épingle et les lettres
    I['P']=[panneau('haut',(0,-1.5,4.2),(0,-.3,0),4.6,2.2,7.,(.86,.95,1.),.8),panneau('bord_e',(4.4,-1.6,1.9),(.4,-.6,0),3.2,1.5,10.,(.35,.66,1.),.7),panneau('bord_o',(-4.4,-1.6,1.9),(.4,-.6,0),3.2,1.5,8.,(.20,.48,1.),.7),panneau('sud',(.8,-4.6,2.2),(.4,-.6,0),4.6,1.1,6.,(.75,.90,1.),.7)]
    hors(I['P'],[o for o in s.objects if o.name.startswith(('dep_','sol'))],'hors_carte')
    c=I['cam']=camera(34); animer(c,lambda t:cam(t)[:2],T); return s,I
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s,I=construire(temps_cles(IM)); reglages(W,H,ECH,.5,FILS); co=I['cam']; N=MAT['carte'].node_tree.nodes; LU=lambda n:MAT[n].node_tree.nodes['LUMIERE'].inputs[1]
    def maj(t):
        co.data.lens=cam(t)[2]; f=math.exp(-4.5*(t-24.)) if t>=24. else 0.; R=rayon(t); N['RAYON'].outputs[0].default_value=R+.012; N['PLEIN'].outputs[0].default_value=.05*p(t,23.9,24.05)+.60*f; LU('cercle').default_value=11.+26.*f; LU('trait36').default_value=4.+9.*(math.exp(-5*(t-22.)) if t>=22 else 0); I['cercle'].hide_render=t<T0; I['onde'].hide_render=not(24.<=t<24.8)
        for L in(I['L1'],I['L2'],I['L3']):
            for o in L: o.hide_render=t<o['t0'] or t>25.75
        eclat_titre('titre_bleu',3.0+2.6*f,.18); eclat_titre('titre_blanc',3.0+1.8*(math.exp(-7*(t-22.)) if t>=22 else 0),.22)
    boucle(IM,DOS,maj,refaire='refaire' in a)
