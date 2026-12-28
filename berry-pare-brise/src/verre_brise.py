"""vitre qui éclate : anneaux et rayons autour de l'impact, morceaux recoupés au hasard"""
import math,numpy as np,bpy; from materiaux import MAT
def eclats(zone,ctr,pose,graine=5,r0=.022,crois=1.42,n0=9,ep=.0055,mat=('eclat_verre','eclat_tranche'),ech=1.,amax=.012):
    """découpe une vitre plane en éclats autour de l'impact ; pose(points 2D) -> (points 3D, normale) ; renvoie [(objet, centre 3D, centre 2D, distance, surface)]"""
    from shapely.geometry import Polygon; rng=np.random.default_rng(graine); ctr=np.array(ctr,float); R=[0.]; r=r0
    while r<2.2*ech: R.append(r); r*=crois
    R=np.array(R); N=[n0]
    for i in range(1,len(R)-1): N.append(int(min(46,n0+i*3.2)))
    an=[]
    for i in range(len(R)): n=N[min(i,len(N)-1)]; an.append(np.sort((np.arange(n)+.62*rng.random(n)+.4*i)/n*2*math.pi))
    out=[]
    for i in range(len(R)-1):
        A=an[i]; n=len(A)
        for k in range(n):
            a0,a1=A[k],A[(k+1)%n]+(2*math.pi if k==n-1 else 0); m=max(2,int((a1-a0)*R[i+1]/(.07*ech))+1); th=np.linspace(a0,a1,m); jr=lambda q:1+.10*np.sin(q*7.3+i*2.1)+.06*np.sin(q*17+i); o_=np.stack([np.cos(th),np.sin(th)],1)*(R[i+1]*jr(th))[:,None]; i_=(np.stack([np.cos(th),np.sin(th)],1)*(R[i]*(1+.10*np.sin(th*7.3+(i-1)*2.1)+.06*np.sin(th*17+(i-1))))[:,None])[::-1] if i else np.zeros((1,2)); P=Polygon(np.concatenate([o_,i_])+ctr).buffer(0).intersection(zone)
            G=[g for g in (P.geoms if hasattr(P,'geoms') else [P]) if g.geom_type=='Polygon' and g.area>1.2e-5*ech**2]
            for g in G:
                pile=[g]; G2=[]
                while pile:                                      # recoupe les grands morceaux
                    g=pile.pop()
                    if g.geom_type!='Polygon' or g.area<=amax*ech**2 or rng.random()>.88: G2.append(g); continue
                    q=np.array(g.representative_point().coords[0]); b=rng.random()*math.pi; d=np.array([math.cos(b),math.sin(b)])*3; e=np.array([-d[1],d[0]]); H=Polygon([q-d,q+d,q+d+e,q-d+e])
                    for h in(g.intersection(H),g.difference(H)): pile+=[z for z in(h.geoms if hasattr(h,'geoms') else [h]) if z.geom_type=='Polygon' and z.area>1e-6]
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
