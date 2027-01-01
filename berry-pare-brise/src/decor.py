"""courbes de mouvement, caméra, lumières et boucle de rendu communes à toutes les scènes"""
import sys,os,math,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from mathutils import Vector,Matrix,Quaternion,Euler; import materiaux as mt; from materiaux import MAT,P,emission,verre
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); IPS=30; pi=math.pi
# ------------------------------------------------------------------ temps et courbes
clamp=lambda x,a=0.,b=1.:min(b,max(a,x)); p=lambda t,a,b:clamp((t-a)/(b-a)); mix=lambda a,b,k:a+(b-a)*k
lisse=lambda x:x*x*x*(x*(x*6-15)+10); e_in=lambda x,n=3:x**n; e_out=lambda x,n=3:1-(1-x)**n
def e_io(x,n=3): return .5*(2*x)**n if x<.5 else 1-.5*(2-2*x)**n
def rebond(x,s=1.70158): return 0. if x<=0 else 1. if x>=1 else 1+(s+1)*(x-1)**3+s*(x-1)**2
def ressort(t,f=2.2,z=.32): return 0. if t<=0 else 1-math.exp(-z*2*pi*f*t)*(math.cos(2*pi*f*math.sqrt(1-z*z)*t)+z/math.sqrt(1-z*z)*math.sin(2*pi*f*math.sqrt(1-z*z)*t))
def trajet(t,L,tension=0.,dep=None,arr=None):
    """trajectoire continue (Hermite, vitesses douces) passant par [(t, point)] ; dep, arr = vitesses au départ et à l'arrivée (nulles par défaut)"""
    T=[a[0] for a in L]; X=[np.array(a[1],float) for a in L]
    if t<=T[0]: return X[0]
    if t>=T[-1]: return X[-1]
    def m(j):
        if j==0: return np.zeros_like(X[0]) if dep is None else np.array(dep,float)
        if j==len(T)-1: return np.zeros_like(X[0]) if arr is None else np.array(arr,float)
        return (1-tension)*(X[j+1]-X[j-1])/(T[j+1]-T[j-1])
    i=max(j for j in range(len(T)-1) if T[j]<=t)
    h=T[i+1]-T[i]; u=(t-T[i])/h; return (2*u**3-3*u*u+1)*X[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*X[i+1]+(u**3-u*u)*h*m(i+1)
hasard=lambda g:np.random.default_rng(g)
# ------------------------------------------------------------------ mise en scène
def lie(o,coll=None): (coll or bpy.context.scene.collection).objects.link(o); return o
def rectangle(loc,cible,sx,sy,e,col,nom='lum',spec=1.,dif=1.,portee=None):
    d=bpy.data.lights.new(nom,'AREA'); d.energy=e; d.color=col; d.shape='RECTANGLE'; d.size=sx; d.size_y=sy; d.specular_factor=spec; d.diffuse_factor=dif
    if portee is not None: d.spread=portee
    o=bpy.data.objects.new(nom,d); o.location=loc; o.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return lie(o)
def sol(col=(.006,.016,.040),rug=.13,taille=160,relief=.02):
    me=bpy.data.meshes.new('sol'); a=taille/2; me.from_pydata([(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0)],[],[(0,1,2,3)]); m,nt=mt.nouveau('sol'); b=nt.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*col,1); b['Specular IOR Level'].default_value=.6
    N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.9; n.inputs['Detail'].default_value=4; L(tc.outputs['Position'],n.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=rug*.55; r.inputs[4].default_value=rug*1.5; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b['Roughness'])
    if relief: q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=2.2; L(tc.outputs['Position'],q.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=relief; u.inputs['Distance'].default_value=.05; L(q.outputs[0],u.inputs['Height']); L(u.outputs[0],b['Normal'])
    me.materials.append(m); return lie(bpy.data.objects.new('sol',me))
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
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=ech; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.adaptive_min_samples=max(4,ech//3); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'      # nettoie d'abord les guides : sans cela, les objets flous gardent un grain blanc
    c.max_bounces=rebonds; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=2; c.volume_bounces=0; c.transparent_max_bounces=20; c.sample_clamp_indirect=5; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.3; c.light_sampling_threshold=.01; c.use_light_tree=True
    r=s.render; r.resolution_x=l; r.resolution_y=h; r.resolution_percentage=100; r.fps=IPS; r.use_persistent_data=True; r.use_motion_blur=flou>0; r.motion_blur_shutter=max(flou,.01); r.threads_mode='FIXED' if fils else 'AUTO'
    if fils: r.threads=fils
    r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'; r.image_settings.color_mode='RGB'; s.view_settings.view_transform='Standard'
    z=os.environ.get('ZONE')      # « gauche,droite,haut,bas » en parts de l'image : ne calcule que cette zone (voir outils/recoller.py)
    if z: q=[float(v) for v in z.split(',')]; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q[0],q[1],1-q[3],1-q[2]
    return s
def lire_images(q): return sorted({i for a in q.split(',') for i in (range(*[int(x) for x in a.split(':')]) if ':' in a else [int(a)])})
def reserve(o):
    """plusieurs processus peuvent parcourir la même liste : chaque image n'est calculée que par un seul ; la réservation d'un processus arrêté en route est reprise"""
    f=o+'.pris'
    for _ in(0,1):
        try: d=os.open(f,os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.write(d,str(os.getpid()).encode()); os.close(d); return True
        except FileExistsError: pass
        try:
            q=open(f).read()
            if q: os.kill(int(q),0)                                      # signal 0 : ne fait que vérifier que ce processus existe encore
            return False
        except ProcessLookupError: os.remove(f)
        except FileNotFoundError: return False
    return False
def boucle(images,dossier,maj=None,refaire=False,decale=0):
    """rend chaque image manquante ; maj(t) règle lumières, textes et visibilité avant chaque image ; decale = numéro du film moins numéro de la scène"""
    s=bpy.context.scene; os.makedirs(dossier,exist_ok=True); vus=None
    for i in images:
        o=f'{dossier}/{i+decale:05d}.exr'
        if (os.path.exists(o) and not refaire) or not reserve(o): continue
        if os.path.exists(o) and not refaire: os.remove(o+'.pris'); continue
        T=time.time(); s.frame_set(i)
        if maj: maj(i/IPS)
        v={q.name for q in s.objects if not q.hide_render}
        if vus is not None and v!=vus and s.render.use_persistent_data: s.render.use_persistent_data=False; s.render.use_persistent_data=True      # objets montrés ou cachés : on repart d'une scène propre (sinon Cycles peut dessiner un objet à la place d'un autre)
        vus=v
        s.render.filepath=o+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(o+'.tmp.exr',o); os.remove(o+'.pris'); print('IMG',i+decale,round(time.time()-T,1),'s',flush=True)
