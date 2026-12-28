"""22 s -> 26 s : carte en relief, la citadine trace le cercle des 150 km autour de Châteauroux
   python scene_carte.py images largeur hauteur échantillons dossier [fils]"""
from logo3d import *; from plateau import racine_voiture,hors,poussiere,anneau; from citadine import tour,etoile_logo
CTR=(46.8106,1.6911); KM=1/100.; RAY=150*KM                                                    # 1 m = 100 km ; Châteauroux au centre
def proj(lat,lon):
    """projection équidistante centrée sur Châteauroux : le cercle de 150 km est exact"""
    a,b=np.radians(CTR[0]),np.radians(CTR[1]); la,lo=np.radians(lat),np.radians(lon); c=np.arccos(np.clip(np.sin(a)*np.sin(la)+np.cos(a)*np.cos(la)*np.cos(lo-b),-1,1)); k=np.where(c<1e-9,1.,c/np.maximum(np.sin(c),1e-12))*6371.0088*KM; return k*np.cos(la)*np.sin(lo-b),k*(np.cos(a)*np.sin(la)-np.sin(a)*np.cos(la)*np.cos(lo-b))
VILLES=dict(Bourges=(47.0810,2.3988),Blois=(47.5861,1.3359),Tours=(47.3941,.6848),Orléans=(47.9029,1.9039),Poitiers=(46.5802,.3404),Limoges=(45.8336,1.2611),Guéret=(46.1719,1.8717),Montluçon=(46.3403,2.6033),Nevers=(46.9896,3.1590))
PV={n:tuple(float(v) for v in proj(*c)) for n,c in VILLES.items()}; T0,T1=22.20,24.00; ANG0=math.radians(-20); DECAL=-.052          # la voiture part de la droite et y revient : jamais cachée par les textes
def avance(t): u=p(t,T0,T1); return u*u*(3-2*u)*.55+.45*u if u<1 else 1.                         # part du cercle déjà tracée
def angle(t): return ANG0+2*pi*avance(t)
def allume(n):
    """instant où la voiture passe dans l'axe de la ville"""
    x,y=PV[n]; f=((math.atan2(y,x)-ANG0)/(2*pi))%1.; return next((q for q in np.arange(T0,T1+.01,.004) if avance(q)>=f),T1)
ALL={n:float(allume(n)) for n in VILLES}
def cam(t):
    C=[(21.9,(-118,82,10.5,0,.2,32,-.25)),(22.0,(-116,78,9.2,0,.15,33,-.18)),(22.42,(-108,60,6.9,0,.02,35,-.05)),(23.2,(-101,55,6.75,0,-.02,35,0)),(24.0,(-92,52,6.75,0,-.05,35,0)),(25.4,(-84,50,6.35,0,-.05,35,0)),(25.72,(-83,46,5.2,0,.0,35,.02)),(26.0,(-81,30,1.7,0,.02,33,.10))]
    v=trajet(t,C,.1); a,e=math.radians(v[0]),math.radians(v[1]); s=max([a_*math.exp(-9*(t-b)) for a_,b in((.05,22.),(.03,24.)) if t>=b] or [0.]); c=Vector((v[3],v[4],.08)); d=Vector((s*math.sin(t*90),0,s*math.sin(t*77))); return c+Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*v[2]+d,c+d*.3,float(v[5]),float(v[6])
def cam3(t): q=cam(t); return q[0],viser(q[0],q[1],q[3]),q[2]
def matiere_carte():
    """plaques sombres ; la zone déjà balayée par la voiture s'allume en bleu, comme un radar"""
    m,nt=mt.nouveau('carte'); b=nt.nodes['Principled BSDF'].inputs; N=nt.nodes.new; L=nt.links.new
    def M(op,a,b_=0.,c=0.): q=N('ShaderNodeMath'); q.operation=op; [L(v,q.inputs[i]) if hasattr(v,'links') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b_,c)[:len(q.inputs)])]; return q.outputs[0]
    g=N('ShaderNodeNewGeometry'); x=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],x.inputs[0]); nz=N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],nz.inputs[0]); X,Y=x.outputs[0],x.outputs[1]; r=M('SQRT',M('ADD',M('MULTIPLY',X,X),M('MULTIPLY',Y,Y))); an=M('FRACT',M('ADD',M('DIVIDE',M('SUBTRACT',M('ARCTAN2',Y,X),ANG0),2*pi),2.))
    v=N('ShaderNodeValue'); v.name='AVANCE'; k=N('ShaderNodeValue'); k.name='PLEIN'; ds=M('MULTIPLY',M('LESS_THAN',an,v.outputs[0]),M('LESS_THAN',r,RAY)); tr=M('POWER',M('SUBTRACT',1.,M('MINIMUM',1.,M('MULTIPLY',M('SUBTRACT',v.outputs[0],an),7.))),2.); traine=M('MULTIPLY',tr,ds); haut=M('GREATER_THAN',nz.outputs[2],.5)
    f=M('MULTIPLY',ds,M('ADD',M('ADD',.20,M('MULTIPLY',traine,.75)),k.outputs[0])); loin=M('MAXIMUM',.12,M('SUBTRACT',1.,M('MULTIPLY',r,.24))); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(ds,mx.inputs['Factor']); mx.inputs['A'].default_value=(.012,.036,.095,1); mx.inputs['B'].default_value=(.020,.150,.52,1); L(mx.outputs['Result'],b['Base Color']); b['Roughness'].default_value=.30; b['Coat Weight'].default_value=.6; b['Coat Roughness'].default_value=.12
    b['Emission Color'].default_value=(.05,.32,1.,1); L(M('ADD',M('MULTIPLY',f,haut),M('MULTIPLY',.010,loin)),b['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
if __name__=='__main__':
    a=sys.argv; IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; s=nouvelle(); T=temps_cles(IM); reglages(W,H,ECH,.5,int(a[6]) if len(a)>6 else 0); co=camera(35); co.data.shift_y=DECAL; fond((.002,.007,.020),(.004,.014,.040)); g=hasard(3)
    from shapely.geometry import shape; from shapely.ops import transform
    F=json.load(open(D+'/assets/carte/departements.geojson'))['features']; m=matiere_carte(); DEP={}
    for f in F:
        q=transform(lambda x,y,z=None:proj(np.asarray(y),np.asarray(x)),shape(f['geometry'])).buffer(-.0055)
        if q.is_empty or q.distance(Point0:=Polygon([(-.01,-.01),(.01,-.01),(.01,.01),(-.01,.01)]))>5.2: continue
        DEP[f['properties']['code']]=q
    me=bpy.data.meshes.new('mer'); me.from_pydata([(-14,-14,0),(14,-14,0),(14,14,0),(-14,14,0)],[],[(0,1,2,3)]); P('mer',(.003,.010,.028),0,.16,.4); me.materials.append(MAT['mer']); lie(bpy.data.objects.new('mer',me))
    emission('trait',(.12,.46,1.),1.5,False); emission('trait36',(.50,.80,1.),5.,False); emission('piste',(.40,.75,1.),16.,False); emission('rayon',(.55,.82,1.),7.,False); emission('ville',(.75,.90,1.),9.,False)
    for c,q in DEP.items():
        if c=='36': continue
        P_=[u for u in (q.geoms if hasattr(q,'geoms') else [q]) if u.area>.0006]
        if P_:
            for tol in(.0012,.0018,.0009,.0024,.0032):      # certains contours se remplissent mal : on change la simplification jusqu'à une surface juste
                o=extrusion('dep_'+c,P_,.0,.050,m,None,.004,tol); bpy.context.view_layer.update(); e_=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ok=abs(sum(w_.area for w_ in e_.polygons if w_.normal.z>.9)/sum(u.area for u in P_)-1)<.05
                if ok: break
                bpy.data.objects.remove(o)
            if not ok: print('CONTOUR MAL REMPLI',c)
        if q.distance(Polygon([(0,0),(.01,0),(0,.01)]))<2.4: tube('trait_'+c,P_,.050,.0024,MAT['trait'])
    ind=lie(bpy.data.objects.new('indre',None)); q=DEP['36']; extrusion('dep_36',[q],-.10,.050,m,ind,.005,.001); tube('trait_36',[q],.052,.0060,MAT['trait36'],ind)
    animer(ind,lambda t:(Vector((0,0,.075*rebond(p(t,22.0,22.30)))),Quaternion()),T)
    # voiture miniature, piste lumineuse, rayon
    EV=.225; r=racine_voiture(); piste=lambda b:Vector((RAY*math.cos(b),RAY*math.sin(b),.052))
    animer(r,lambda t:(piste(angle(t))+Vector((0,0,.10*(1-e_out(p(t,22.,22.2)))) ),Quaternion((0,0,1),angle(t)+pi/2+.10*math.sin(pi*p(t,T0,T1)))@Quaternion((1,0,0),.05*math.sin(pi*p(t,T0,T1))),EV),T,True)
    c=bpy.data.curves.new('piste','CURVE'); c.dimensions='3D'; c.bevel_depth=.0125; c.bevel_resolution=3; sp=c.splines.new('POLY'); n=361; sp.points.add(n-1); [setattr(sp.points[i],'co',(*piste(ANG0+2*pi*i/(n-1)),1)) for i in range(n)]; c.bevel_factor_mapping_start=c.bevel_factor_mapping_end='SPLINE'; c.materials.append(MAT['piste']); lie(bpy.data.objects.new('piste',c)); [setattr(q_.co,'z',.060) for q_ in sp.points]
    me=bpy.data.meshes.new('rayon'); me.from_pydata([(0,-.006,.150),(RAY-.03,-.006,.075),(RAY-.03,.006,.075),(0,.006,.150)],[],[(0,1,2,3)]); me.materials.append(MAT['rayon']); ry=lie(bpy.data.objects.new('rayon',me)); animer(ry,lambda t:(Vector((0,0,0)),Quaternion((0,0,1),angle(t))),T)
    # villes : plots lumineux ; Châteauroux : épingle avec l'étoile du logo
    for n,(x,y) in PV.items():
        o=tour('ville_'+n,[(.0005,.070),(.020,.070),(.024,.066),(.024,0)],MAT['ville'],28); t0=ALL[n]; animer(o,lambda t,x=x,y=y,t0=t0:(Vector((x,y,.050)),Quaternion(),(1,1,1) if t>=t0+.3 else (max(.001,rebond(p(t,t0,t0+.25),2.6)),)*3),T,True)
        o2=tour('onde_'+n,[(.052,.003),(.060,.003)],MAT['ville'],48); animer(o2,lambda t,x=x,y=y,t0=t0:(Vector((x,y,.052)),Quaternion(),(max(.001,.35+1.5*e_out(p(t,t0,t0+.55))),)*3 if t0<t<t0+.55 else (.001,)*3),T,True)
    P('epingle',(.02,.20,.85),.35,.20,1.,.5,.10,(.05,.35,1.)); P('pastille',(.95,.97,1.),0,.3,.6,.5,.7,(.85,.93,1.)); ep=lie(bpy.data.objects.new('epingle',None)); K=24; prof=[(.0005,0.)]+[(.135*math.sin(q_)*(1 if q_>1.15 else 1),.40-.135*math.cos(q_)) for q_ in np.linspace(1.15,pi-.001,K)]; o=tour('epingle_corps',prof,MAT['epingle'],64); o.parent=ep
    # disque blanc + étoile, tournés vers la caméra
    fa=lie(bpy.data.objects.new('epingle_face',None)); fa.parent=ep; fa.location=(0,0,.40); d1=tour('pastille',[(.0005,.1365),(.090,.1365),(.094,.132),(.094,.10)],MAT['pastille'],64); d1.parent=fa; from shapely.affinity import scale; B_=scale(glyphes('B')[0][1],.17,.17,origin=(0,0)); et=extrusion('lettre_ep',[B_],.1365,.1430,MAT['epingle'],fa,.0008,.0004); et.location.y-=.0595; fa.rotation_mode='QUATERNION'
    def epingle(t): u=p(t,21.80,22.0); q_=max(0.,t-22.); return Vector((0,0,.125+3.6*(1-u**2)+.10*math.exp(-6*q_)*abs(math.sin(q_*17))*(u>=1))),Quaternion((0,0,1),0),(1.5*(1+.16*math.exp(-9*q_)*math.sin(q_*30)*(u>=1)),)*3
    animer(ep,epingle,T,True); animer(fa,lambda t:(Vector((0,0,.40)),(cam(t)[0]-Vector((0,0,.5))).to_track_quat('Z','Y')),T)
    ON=[]; 
    for t0,rm in((22.0,.9),(22.12,.9),(24.0,3.4)): o=tour('choc',[(.985,.004),(1.,.004)],MAT['piste'],128); animer(o,lambda t,t0=t0,rm=rm:(Vector((0,0,.075 if rm<1 else .056)),Quaternion(),((.02+rm*e_out(p(t,t0,t0+.7)),)*2+(1,)) if t>=t0 else (.001,)*3),T,True); ON.append((o,t0))
    [setattr(MAT[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',v_) for k,v_ in(('bleu',.42),)]; MAT['bleu'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.03,.25,.95,1); LU=[rectangle((-3.5,-3.,5.5),(0,0,0),4,1.2,260,(.62,.82,1.),'cle'),rectangle((4.,3.2,3.2),(0,0,0),1.,5,150,(.18,.48,1.),'contre'),rectangle((0,0,7),(0,0,0),6,6,70,(.30,.55,1.),'ciel',.25)]; hors(LU[:1],[bpy.data.objects['mer']]); [setattr(l_,'visible_glossy',False) for l_ in LU]; LV=[rectangle((-1.6,-3.6,3.6),(0,0,0),2.4,1.2,620,(.85,.93,1.),'voiture'),rectangle((2.6,2.8,3.4),(0,0,0),2.4,1.2,420,(.40,.68,1.),'voiture')]; hors(LV,[o for o in s.objects if o.name.startswith(('dep_','mer'))],'hors_carte'); poussiere(240,((-3.5,3.5),(-4,3.5),(.25,3.4)),12,(.0015,.0045),0.); animer(co,lambda t:cam3(t)[:2],T); N=m.node_tree.nodes; EM=lambda k:MAT[k].node_tree.nodes['Emission'].inputs[1]
    def maj(t):
        co.data.lens=cam3(t)[2]; k=avance(t); N['AVANCE'].outputs[0].default_value=k; c.bevel_factor_end=max(.0001,k); f=math.exp(-4*(t-24.)) if t>=24 else 0.; N['PLEIN'].outputs[0].default_value=.10*p(t,23.9,24.05)+.55*f; EM('piste').default_value=12+22*f; EM('trait36').default_value=5+9*(math.exp(-5*(t-22.)) if t>=22 else 0)
        ry.hide_render=not(T0<=t<=25.75); bpy.data.objects['piste'].hide_render=t<T0
        for o,t0 in ON: o.hide_render=not(t0-.001<=t<t0+.7)
    boucle(IM,DOS,maj,refaire='refaire' in a)
