"""les vitrages de la citadine : liseré bleu (comme sur le logo) et textes posés sur la courbure du verre"""
from studio import *; from shapely.geometry import Polygon; from shapely.ops import unary_union; from mathutils.bvhtree import BVHTree
from logo3d import glyphes
SENS=dict(parebrise=(0,1,0),lunette=(0,-1,0),toit=(0,1,0),av_d=(1,0,0),ar_d=(1,0,0),coin_d=(1,0,0),av_g=(-1,0,0),ar_g=(-1,0,0),coin_g=(-1,0,0))      # vers la droite du lecteur
class Vitre:
    """un vitrage : repère de lecture (u droite, v haut, n vers le lecteur), contour, surface"""
    def __init__(s,nom):
        s.nom=nom; o=s.o=bpy.data.objects['vitre_'+nom]; me=o.data; s.centre=Vector(o['centre']); N=[m.name for m in me.materials]; g=next((i for i,n in enumerate(N) if n.startswith(('Cristal','verre'))),0)
        co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); F=[f for f in me.polygons if f.material_index==g]; u=Vector(SENS[nom]); dehors=s.centre-Vector((0,0,.75)) if nom!='toit' else Vector((0,0,1))
        n=Vector((0,0,0))
        for f in F:
            if f.normal.dot(dehors)>0: n+=f.normal*f.area
        n.normalize(); u=(u-n*u.dot(n)).normalized(); v=n.cross(u); s.u,s.v,s.n=u,v,n; s.Q0=Matrix((u,v,n)).transposed().to_quaternion()
        E=[f for f in F if f.normal.dot(n)>.25]; s.bvh=BVHTree.FromPolygons([Vector(c) for c in co],[tuple(f.vertices) for f in E]); U=co@np.array(u); V=co@np.array(v)
        P_=unary_union([Polygon([(U[i],V[i]) for i in f.vertices]).buffer(.004) for f in E]).buffer(-.004); L=[Polygon(q.exterior) for q in (P_.geoms if hasattr(P_,'geoms') else [P_]) if q.area>.004]; s.contour=L; b=unary_union(L).bounds; s.boite=b; s.cu,s.cv=(b[0]+b[2])/2,(b[1]+b[3])/2; s.l,s.h=b[2]-b[0],b[3]-b[1]
    def surface(s,a,b):
        """point du verre (repère de l'objet) à la verticale de (a,b)"""
        for k in(1.,.97,.93,.86,.7,.4,0.):
            q=s.u*(s.cu+(a-s.cu)*k)+s.v*(s.cv+(b-s.cv)*k)+s.n*1.; h=s.bvh.ray_cast(q,-s.n)
            if h[0] is not None: w=h[0].dot(s.n); return s.u*a+s.v*b+s.n*w,h[1] if h[1].dot(s.n)>0 else -h[1]
        return s.u*a+s.v*b,s.n
    def lisere(s,mat,ep=.0045):
        c=bpy.data.curves.new('lisere_'+s.nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=2
        for q in s.contour:
            q=q.simplify(.0015); r=q.exterior; m=max(24,int(r.length/.02)); X=[s.surface(*r.interpolate(i/m,normalized=True).coords[0]) for i in range(m)]; k=c.splines.new('POLY'); k.points.add(m-1); k.use_cyclic_u=True
            for i,(p_,n_) in enumerate(X): k.points[i].co=(*(p_+n_*.002),1)
        c.materials.append(mat); o=lie(bpy.data.objects.new('lisere_'+s.nom,c)); o.parent=s.o; o.visible_shadow=False; return o
    def ecrire(s,lignes,mat,larg=.8,inter=.16,dv=0.,du=0.,ep=.004,haut=None,police='montserrat-latin-900-italic',justifie=True,suffixe=''):
        """lignes de texte justifiées sur « larg » (fraction de la largeur du verre), posées sur la surface courbe"""
        from shapely.affinity import scale,translate; B=[]
        for tx in lignes:
            G=unary_union([g for _,g in glyphes(tx,police)]); b=G.bounds; k=larg*s.l/(b[2]-b[0]) if justifie else larg; G=translate(G,-(b[0]+b[2])/2,-b[1]); G=scale(G,k,k,origin=(0,0)); B.append((G,(b[3]-b[1])*k))
        T=sum(h for _,h in B)+inter*max(h for _,h in B)*(len(B)-1); 
        if haut and T>haut*s.h: f=haut*s.h/T; B=[(scale(G,f,f,origin=(0,0)),h*f) for G,h in B]; T*=f
        y=s.cv+dv*s.h+T/2; Z=[]
        for G,h in B: y-=h; Z.append(translate(G,s.cu+du*s.l,y)); y-=inter*max(h for _,h in B)
        cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ep/2
        for G in Z:
            for p_ in (G.geoms if hasattr(G,'geoms') else [G]):
                for r in [p_.exterior]+list(p_.interiors): q=np.array(r.coords)[:-1]; k=cu.splines.new('POLY'); k.points.add(len(q)-1); k.use_cyclic_u=True; k.points.foreach_set('co',np.c_[q,np.zeros(len(q)),np.ones(len(q))].ravel())
        t=lie(bpy.data.objects.new('t',cu)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.name='texte_'+s.nom
        for w in me.vertices: a,b,z=w.co; p_,n_=s.surface(a,b); w.co=p_+n_*(.004+ep/2+z)
        me.materials.clear(); me.materials.append(mat); o=lie(bpy.data.objects.new('texte_'+s.nom+suffixe,me)); o.parent=s.o; o.visible_shadow=False; return o
    def vers(s,qcam,k=1.,tang=0.,lacet=0.,roulis=0.):
        """orientation : k=0 en place, k=1 face à la caméra (avec un léger angle)"""
        f=qcam@Quaternion((0,1,0),lacet)@Quaternion((1,0,0),tang)@Quaternion((0,0,1),roulis)@s.Q0.inverted(); return Quaternion((1,0,0,0)).slerp(f if f.w>=0 else -f,k)
def matieres_vitres():
    lampe(refaire('lisere'),(.10,.50,1.),7.); lampe(refaire('texte_verre'),(.90,.96,1.),4.)
