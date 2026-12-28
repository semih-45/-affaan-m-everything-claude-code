"""impact, fissures et éclats : motif calculé sur la vraie forme de la vitre"""
import math,numpy as np,bpy; from mathutils import Vector; import forme as f; from materiaux import MAT
def cadre(nom='parebrise'):
    """repère à plat de la vitre : origine, axes (largeur, montée, normale)"""
    o=bpy.data.objects['vitre_'+nom]; c=np.array(o['centre']); n=np.array(o['normale']); u=np.array([0,1.,0]) if nom in('parebrise','lunette') else np.array([1.,0,0]); u=u-n*(u@n); u/=np.linalg.norm(u); w=np.cross(n,u)*(1 if nom!='x' else -1)
    if w[2]<0: w=-w
    return c,u,w,n
def sur_vitre(P2,cad,ec=0.):
    """points (largeur, montée) -> points 3D posés sur la surface de la vitre"""
    c,u,w,n=cad; q=c+np.outer(P2[:,0],u)+np.outer(P2[:,1],w)
    for _ in range(6):                                      # avance le long de la normale jusqu'à la surface
        d=f.F(q); g=(f.F(q+n*1e-4)-d)/1e-4; q=q-np.outer(d/np.maximum(g,.3),n)
    return q+f.normales(q)*ec
def contour2d(nom,cad):
    o=bpy.data.objects['vitre_'+nom]; me=o.data; v=np.array([x.co for x in me.vertices])+np.array(o.location); c,u,w,n=cad; q=v-c; from shapely.geometry import MultiPoint; import shapely; h=shapely.concave_hull(MultiPoint(np.stack([q@u,q@w],1)[::3]),ratio=.06); return h.buffer(-.002)
def fissure(rng,p,a,L,ec=.030,courbe=.10,coude=.18):
    """ligne brisée partant de p dans la direction a"""
    pts=[np.array(p,float)]; s=0; b=0
    while s<L: d=ec*(.6+.8*rng.random()); a+=rng.normal(0,courbe)+(rng.normal(0,coude*3) if rng.random()<.10 else 0); pts.append(pts[-1]+d*np.array([math.cos(a),math.sin(a)])); s+=d
    return np.array(pts)
def ruban(chemins,cad,ec=.0012,dedans=None):
    """chemins : [(points 2D, largeur début, largeur fin, départ, arrivée)] -> maillage avec attribut « s » (avancée 0-1) """
    V=[];F_=[];S=[]
    for q,l0,l1,s0,s1 in chemins:
        q=np.asarray(q); 
        if len(q)<2: continue
        d=np.gradient(q,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); n=np.stack([-d[:,1],d[:,0]],1); k=np.linspace(0,1,len(q))[:,None]; w=(l0*(1-k)+l1*k)/2; o=len(V)*0+sum(len(x) for x in V); V.append(np.stack([q+n*w,q-n*w],1).reshape(-1,2)); S+=list(np.repeat(s0+(s1-s0)*k[:,0],2)); F_+=[(o+2*i,o+2*i+1,o+2*i+3,o+2*i+2) for i in range(len(q)-1)]
    v2=np.concatenate(V); v=sur_vitre(v2,cad,ec); return v,F_,np.array(S),v2
def materiau_fissure(nom='fissure',col=(.75,.90,1.),force=1.6):
    """la fissure se dessine selon la valeur du nœud AVANCE (0 à 1)"""
    import materiaux as mt; m,nt=mt.nouveau(nom); nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; at=N('ShaderNodeAttribute'); at.attribute_name='s'; v=N('ShaderNodeValue'); v.name='AVANCE'; v.outputs[0].default_value=1.; c=N('ShaderNodeMath'); c.operation='LESS_THAN'; L(at.outputs['Fac'],c.inputs[0]); L(v.outputs[0],c.inputs[1])
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); fo=N('ShaderNodeValue'); fo.name='FORCE'; fo.outputs[0].default_value=force; L(fo.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); L(c.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(x.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def etoile_et_fissures(cad,ctr,ray,graine=3,longues=7,zone=None):
    """l'étoile du logo à l'endroit de l'impact + fissures fines + grandes fissures -> (étoile, fines, longues) : objets"""
    from citadine import etoile_logo; from shapely.geometry import LineString; rng=np.random.default_rng(graine); ctr=np.array(ctr,float); out=[]
    # étoile pleine (avec son trou)
    E=[np.array(p)*ray for p in etoile_logo()]; cu=bpy.data.curves.new('tmp','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for p_ in E: s=cu.splines.new('POLY'); s.points.add(len(p_)-1); s.use_cyclic_u=True; [setattr(s.points[i],'co',(a[0],a[1],0,1)) for i,a in enumerate(p_)]
    o=bpy.data.objects.new('tmp',cu); bpy.context.scene.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    q=np.array([(a.co.x,a.co.y) for a in me.vertices]); c,u,w,n=cad; mir=1.; v=sur_vitre(q*[mir,1]+ctr,cad,.0016); r=np.hypot(*q.T)/np.hypot(*q.T).max(); out.append(('etoile',v,[tuple(p_.vertices) for p_ in me.polygons],r))
    def coupe(q):
        if zone is None: return q
        g=LineString(q).intersection(zone); 
        if g.is_empty: return None
        if hasattr(g,'geoms'): g=max(g.geoms,key=lambda a:a.length if a.geom_type=='LineString' else 0)
        q2=np.array(g.coords); return q2 if len(q2)>1 and np.hypot(*(q2[0]-ctr))<np.hypot(*(q2[-1]-ctr))+1e-6 else q2[::-1] if len(q2)>1 else None
    fines=[]
    for i in range(26): a=2*math.pi*(i+rng.random()*.7)/26; L=ray*(.7+1.1*rng.random()**2); q=coupe(fissure(rng,ctr+ray*.16*np.array([math.cos(a),math.sin(a)]),a,L,.016,.10,.2)); q is not None and fines.append((q,.0022,.0006,.05,.35+.6*rng.random()))
    for k in range(9):                                        # arcs entre les rayons
        R=ray*(.30+.105*k)*(1+.05*rng.normal()); a=2*math.pi*rng.random(); da=.35+.75*rng.random(); th=np.linspace(a,a+da,12); q=coupe(ctr+np.stack([np.cos(th),np.sin(th)],1)*(R*(1+.03*rng.normal(size=12)))[:,None]); q is not None and fines.append((q,.0014,.0009,.3+.07*k,.36+.07*k))
    v,F_,S,_=ruban(fines,cad,.0013); out.append(('fines',v,F_,S)); L_=[]
    for i in range(longues):
        a=2*math.pi*(i+.25+.5*rng.random())/longues; q=coupe(fissure(rng,ctr+ray*.25*np.array([math.cos(a),math.sin(a)]),a,1.6,.040,.055,.12)); 
        if q is None: continue
        L_.append((q,.0042,.0016,0,1))
        for _ in range(2): j=int(len(q)*(.25+.5*rng.random())); b=math.atan2(*(q[min(j+1,len(q)-1)]-q[j])[::-1])+rng.choice([-1,1])*(.45+.4*rng.random()); q2=coupe(fissure(rng,q[j],b,.18+.35*rng.random(),.030,.08,.15)); q2 is not None and L_.append((q2,.0026,.0008,j/len(q),min(1.,j/len(q)+.4)))
    v,F_,S,_=ruban(L_,cad,.0014); out.append(('longues',v,F_,S)); R=[]
    for nom,v,F_,S in out:
        me=bpy.data.meshes.new('fissure_'+nom); me.from_pydata((v-c).tolist(),[],F_); a=me.attributes.new('s','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(S,np.float32)); m=materiau_fissure('fissure_'+nom,force={'etoile':2.6,'fines':1.3,'longues':1.5}[nom]); me.materials.append(m); ob=bpy.data.objects.new('fissure_'+nom,me); bpy.context.scene.collection.objects.link(ob); ob.visible_shadow=False; ob.location=c; R.append(ob)
    return R
def eclats(cad,zone,ctr,graine=5,r0=.022,crois=1.42,n0=9,ep=.0055,mat=('verre_eclat','tranche_eclat'),pose=None,ech=1.):
    """découpe la vitre en éclats autour de l'impact -> [(objet, centre 3D, centre 2D, distance)]"""
    from shapely.geometry import Polygon; rng=np.random.default_rng(graine); ctr=np.array(ctr,float); R=[0.]; r=r0
    while r<2.2*ech: R.append(r); r*=crois
    R=np.array(R); N=[n0]
    for i in range(1,len(R)-1): N.append(int(min(46,n0+i*3.2)))
    an=[]
    for i in range(len(R)): n=N[min(i,len(N)-1)]; an.append(np.sort((np.arange(n)+.62*rng.random(n)+.4*i)/n*2*math.pi))
    out=[]; pose=pose or (lambda q:(lambda t3:(t3,f.normales(t3.mean(0)[None])[0]))(sur_vitre(q,cad)))
    for i in range(len(R)-1):
        A=an[i]; n=len(A)
        for k in range(n):
            a0,a1=A[k],A[(k+1)%n]+(2*math.pi if k==n-1 else 0); m=max(2,int((a1-a0)*R[i+1]/(.07*ech))+1); th=np.linspace(a0,a1,m); jr=lambda q:1+.10*np.sin(q*7.3+i*2.1)+.06*np.sin(q*17+i); o_=np.stack([np.cos(th),np.sin(th)],1)*(R[i+1]*jr(th))[:,None]; i_=(np.stack([np.cos(th),np.sin(th)],1)*(R[i]*(1+.10*np.sin(th*7.3+(i-1)*2.1)+.06*np.sin(th*17+(i-1))))[:,None])[::-1] if i else np.zeros((1,2)); P=Polygon(np.concatenate([o_,i_])+ctr).buffer(0).intersection(zone)
            G=[g for g in (P.geoms if hasattr(P,'geoms') else [P]) if g.geom_type=='Polygon' and g.area>1.2e-5*ech**2]
            for g in G:
                if g.area>.012*ech**2 and rng.random()<.75:          # recoupe les grands morceaux
                    x0,y0,x1,y1=g.bounds; q=np.array(g.representative_point().coords[0]); b=rng.random()*math.pi; d=np.array([math.cos(b),math.sin(b)])*3; e=np.array([-d[1],d[0]]); H=Polygon([q-d,q+d,q+d+e,q-d+e]); G2=[g.intersection(H),g.difference(H)]
                else: G2=[g]
                for h in G2:
                    for z in (h.geoms if hasattr(h,'geoms') else [h]):
                        if z.geom_type!='Polygon' or z.area<1e-5*ech**2: continue
                        q=np.array(z.exterior.coords)[:-1]; keep=[0]
                        for j in range(1,len(q)):
                            if np.hypot(*(q[j]-q[keep[-1]]))>.003*ech: keep.append(j)
                        q=q[keep]
                        if len(q)<3: continue
                        if Polygon(q).exterior.is_ccw is False: q=q[::-1]
                        t3,nv=pose(q); cc=t3.mean(0); b3=t3-nv*ep; K=len(q); v=np.concatenate([t3,b3])-cc+nv*ep/2; cc=cc-nv*ep/2; F_=[tuple(range(K)),tuple(range(2*K-1,K-1,-1))]+[(K+j,K+(j+1)%K,(j+1)%K,j) for j in range(K)]
                        nrm=np.cross(t3[1]-t3[0],t3[2]-t3[0])
                        if nrm@nv<0: F_=[t_[::-1] for t_ in F_]
                        me=bpy.data.meshes.new('eclat'); me.from_pydata(v.tolist(),[],F_); me.materials.append(MAT[mat[0]]); me.materials.append(MAT[mat[1]]); me.polygons.foreach_set('material_index',[0,0]+[1]*K); me.update(); ob=bpy.data.objects.new('eclat',me); ob.location=cc; bpy.context.scene.collection.objects.link(ob); c2=q.mean(0); out.append((ob,cc,c2,float(np.hypot(*(c2-ctr))),float(z.area)))
    return out
