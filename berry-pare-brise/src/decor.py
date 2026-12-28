"""décors, caméra, lumières et boucle de rendu communs à toutes les scènes"""
import sys,os,math,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from mathutils import Vector,Matrix,Quaternion,Euler; import materiaux as mt; from materiaux import MAT,P,emission,verre
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); IPS=30; pi=math.pi
# ------------------------------------------------------------------ temps et courbes
clamp=lambda x,a=0.,b=1.:min(b,max(a,x)); p=lambda t,a,b:clamp((t-a)/(b-a)); mix=lambda a,b,k:a+(b-a)*k
lisse=lambda x:x*x*x*(x*(x*6-15)+10); e_in=lambda x,n=3:x**n; e_out=lambda x,n=3:1-(1-x)**n
def e_io(x,n=3): return .5*(2*x)**n if x<.5 else 1-.5*(2-2*x)**n
def rebond(x,s=1.70158): return 0. if x<=0 else 1. if x>=1 else 1+(s+1)*(x-1)**3+s*(x-1)**2
def ressort(t,f=2.2,z=.32): return 0. if t<=0 else 1-math.exp(-z*2*pi*f*t)*(math.cos(2*pi*f*math.sqrt(1-z*z)*t)+z/math.sqrt(1-z*z)*math.sin(2*pi*f*math.sqrt(1-z*z)*t))
def cles(t,L,ease=lisse):
    """interpolation entre des clés [(t, valeur ou tuple[, courbe])]"""
    if t<=L[0][0]: return np.array(L[0][1],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=(b[2] if len(b)>2 else ease)((t-a[0])/(b[0]-a[0])); return np.array(a[1],float)*(1-k)+np.array(b[1],float)*k
    return np.array(L[-1][1],float)
def trajet(t,L,tension=0.):
    """trajectoire continue (Hermite, vitesses douces) passant par [(t, point)]"""
    T=[a[0] for a in L]; X=[np.array(a[1],float) for a in L]
    if t<=T[0]: return X[0]
    if t>=T[-1]: return X[-1]
    i=max(j for j in range(len(T)-1) if T[j]<=t); m=lambda j:np.zeros_like(X[0]) if j in(0,len(T)-1) else (1-tension)*(X[j+1]-X[j-1])/(T[j+1]-T[j-1])
    h=T[i+1]-T[i]; u=(t-T[i])/h; return (2*u**3-3*u*u+1)*X[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*X[i+1]+(u**3-u*u)*h*m(i+1)
hasard=lambda g:np.random.default_rng(g)
# ------------------------------------------------------------------ mise en scène
def nouvelle(voiture=True):
    if voiture:
        bpy.ops.wm.open_mainfile(filepath=D+'/donnees/citadine.blend'); MAT.update({m.name:m for m in bpy.data.materials}); mt.complements()
    else: bpy.ops.wm.read_factory_settings(use_empty=True); mt.materiaux(D)
    return bpy.context.scene
def lie(o,coll=None): (coll or bpy.context.scene.collection).objects.link(o); return o
def rectangle(loc,cible,sx,sy,e,col,nom='lum',spec=1.,dif=1.,portee=None):
    d=bpy.data.lights.new(nom,'AREA'); d.energy=e; d.color=col; d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.specular_factor=spec; d.diffuse_factor=dif
    if portee is not None: d.spread=portee
    o=bpy.data.objects.new(nom,d); o.location=loc; o.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return lie(o)
def point(loc,e,col,r=.1,nom='pt'): d=bpy.data.lights.new(nom,'POINT'); d.energy=e; d.color=col; d.shadow_soft_size=r; o=bpy.data.objects.new(nom,d); o.location=loc; return lie(o)
def sol(col=(.006,.016,.040),rug=.13,taille=160,relief=.02):
    me=bpy.data.meshes.new('sol'); a=taille/2; me.from_pydata([(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0)],[],[(0,1,2,3)]); m,nt=mt.nouveau('sol'); b=nt.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*col,1); b['Specular IOR Level'].default_value=.6
    N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.9; n.inputs['Detail'].default_value=4; L(tc.outputs['Position'],n.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=rug*.55; r.inputs[4].default_value=rug*1.5; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b['Roughness'])
    if relief: q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=2.2; L(tc.outputs['Position'],q.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=relief; u.inputs['Distance'].default_value=.05; L(q.outputs[0],u.inputs['Height']); L(u.outputs[0],b['Normal'])
    me.materials.append(m); return lie(bpy.data.objects.new('sol',me))
def fond(col=(.004,.012,.034),haut=(.010,.030,.080)):
    w=bpy.data.worlds.new('fond'); s=bpy.context.scene; s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Background']; t=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); L(t.outputs['Generated'],x.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(*haut,1); e[1].position=.55; e[1].color=(*col,1); L(x.outputs[2],r.inputs[0]); L(r.outputs[0],b.inputs[0]); return b
def profil_arche(l=6.2,h=3.7,r=1.0,n=14,bas=.0):
    P_=[(-l/2,bas)]
    for i in range(n+1): a=pi-i*pi/2/n; P_.append((-l/2+r+r*math.cos(a),h-r+r*math.sin(a)))
    for i in range(n+1): a=pi/2-i*pi/2/n; P_.append((l/2-r+r*math.cos(a),h-r+r*math.sin(a)))
    return P_+[(l/2,bas)]
def arche(nom,mat,x=0.,l=6.2,h=3.7,r=1.0,ep=.028,axe='x'):
    """portique lumineux (tube LED) perpendiculaire à l'axe de la route"""
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=3; s=c.splines.new('POLY'); Q=profil_arche(l,h,r); s.points.add(len(Q)-1)
    for i,(y,z) in enumerate(Q): s.points[i].co=(0,y,z,1)
    c.materials.append(mat); o=bpy.data.objects.new(nom,c); o.location=(x,0,0); return lie(o)
def camera(focale=35,ouv=None):
    cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.clip_end=500; cd.lens=focale; o=bpy.data.objects.new('cam',cd); o.rotation_mode='QUATERNION'; bpy.context.scene.camera=lie(o); return o
def viser(pos,cible,roulis=0.):
    d=Vector(cible)-Vector(pos); q=d.to_track_quat('-Z','Y'); return q@Quaternion((0,0,1),roulis)
# ------------------------------------------------------------------ animation : une clé par image (nécessaire au flou de mouvement)
def courbes_action(ob,chemins,T):
    """chemins : {(data_path, index): valeurs} aux temps T (images)"""
    ob.animation_data_clear(); a=bpy.data.actions.new(ob.name); ad=ob.animation_data_create(); ad.action=a; sl=a.slots.new(id_type=ob.id_type,name='s'); ad.action_slot=sl; cb=a.layers.new('l').strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
    for (dp,i),v in chemins.items():
        fc=cb.fcurves.new(dp,index=i); fc.keyframe_points.add(len(T)); q=np.empty(2*len(T)); q[0::2]=T; q[1::2]=v; fc.keyframe_points.foreach_set('co',q); fc.keyframe_points.foreach_set('interpolation',[1]*len(T)); fc.update()
def animer(ob,fn,T,echelle=False):
    """fn(t en secondes) -> (position, quaternion[, échelle])"""
    ob.rotation_mode='QUATERNION'; L=[];R=[];S=[];pq=None
    for t in T:
        r=fn(t/IPS); L.append(tuple(r[0])); q=r[1] if isinstance(r[1],Quaternion) else Quaternion(r[1]); q=q.copy()
        if pq is not None and q.dot(pq)<0: q.negate()
        pq=q; R.append(tuple(q)); S.append(r[2] if len(r)>2 else 1.)
    L,R=np.array(L),np.array(R); C={('location',i):L[:,i] for i in range(3)}; C.update({('rotation_quaternion',i):R[:,i] for i in range(4)})
    if echelle or any(np.ndim(s)>0 or abs(s-1)>1e-9 for s in S): S=np.array([s if np.ndim(s) else (s,s,s) for s in S]); C.update({('scale',i):S[:,i] for i in range(3)})
    courbes_action(ob,C,T)
def temps_cles(images,marge=1): return np.array(sorted({i+d*.5 for i in images for d in range(-2*marge,2*marge+1)}))
def reglages(l=720,h=1280,ech=12,flou=.5,fils=0,rebonds=6):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=ech; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=max(4,ech//3); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=rebonds; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=2; c.volume_bounces=0; c.transparent_max_bounces=20; c.sample_clamp_indirect=5; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.3; c.light_sampling_threshold=.01; c.use_light_tree=True
    r=s.render; r.resolution_x=l; r.resolution_y=h; r.resolution_percentage=100; r.fps=IPS; r.use_persistent_data=True; r.use_motion_blur=flou>0; r.motion_blur_shutter=max(flou,.01); r.threads_mode='FIXED' if fils else 'AUTO'
    if fils: r.threads=fils
    r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'; r.image_settings.color_mode='RGB'; s.view_settings.view_transform='Standard'; return s
def lire_images(q): return sorted({i for a in q.split(',') for i in (range(*[int(x) for x in a.split(':')]) if ':' in a else [int(a)])})
def boucle(images,dossier,maj=None,refaire=False,ancres=None):
    """rend chaque image manquante ; ancres : {nom: fn(t) -> point 3D} projetées pour les textes"""
    s=bpy.context.scene; os.makedirs(dossier,exist_ok=True); cam=s.camera
    for i in images:
        o=f'{dossier}/{i:05d}.exr'
        if os.path.exists(o) and not refaire: continue
        T=time.time(); s.frame_set(i)
        if maj: maj(i/IPS)
        s.render.filepath=o+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(o+'.tmp.exr',o); print('IMG',i,round(time.time()-T,1),'s',flush=True)
def projections(cam_fn,ancres,images,fichier,rap=9/16,decal=0.):
    """position à l'écran (0-1) des ancres, pour poser les étiquettes : cam_fn(t) -> (pos, quat, focale)"""
    R={}
    for i in images:
        t=i/IPS; pos,q,fo=cam_fn(t); M=(Matrix.Translation(Vector(pos))@q.to_matrix().to_4x4()).inverted(); e={}
        for n,fn in ancres.items():
            v=M@Vector(fn(t)); z=-v.z; e[n]=[round(.5+v.x/max(z,1e-3)*fo/36/rap,5),round(.5-v.y/max(z,1e-3)*fo/36+decal,5),round(z,4)]
        R[i]=e
    json.dump(R,open(fichier,'w')); return R
