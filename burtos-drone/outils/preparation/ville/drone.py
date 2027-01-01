# Éléments durs du décor, calculés dans Blender (Cycles) : avant du drone (bras, moteurs, hélices qui tournent) et bord du toit
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import bpy, sys, math, numpy as np, time
from mathutils import Vector
V=AT+'/ville/'; SO=AT+'/blend/'
quoi=sys.argv[sys.argv.index('--')+1]; ech=float(sys.argv[sys.argv.index('--')+2]) if len(sys.argv)>sys.argv.index('--')+2 else 1.
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=96; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; S.render.film_transparent=True; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'; S.render.threads_mode='FIXED'; S.render.threads=4; C.max_bounces=6
def mat(nom,**k):
    m=bpy.data.materials.new(nom); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items(): b.inputs[a].default_value=v
    return m,m.node_tree,b
def objet(o,m,biseau=0,lisse=True):
    o.data.materials.append(m)
    if biseau: d=o.modifiers.new('b','BEVEL'); d.width=biseau; d.segments=4; d.limit_method='ANGLE'
    if lisse:
        for f in o.data.polygons: f.use_smooth=True
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); o.select_set(False)
    return o
def boite(c,t,m,rz=0,ry=0,rx=0,biseau=.0008): bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(rx,ry,rz)); o=bpy.context.object; o.scale=t; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return objet(o,m,biseau)
def cyl(c,r,h,m,n=64,biseau=.0006,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=c)
    else: bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r2,depth=h,location=c)
    return objet(bpy.context.object,m,biseau)
def plan_photo(img,c,l,h,rx,force,rz=0):
    """grande photo de la ville, lumineuse : elle éclaire la scène et s'y reflète, sans être vue par la caméra"""
    bpy.ops.mesh.primitive_plane_add(size=1,location=c,rotation=(rx,0,rz)); o=bpy.context.object; o.scale=(l,h,1); m=bpy.data.materials.new('ville'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); e=t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=force; s=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(i.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],s.inputs[0]); o.data.materials.append(m); o.visible_camera=False; return o
def zone(c,vers,t,w,col):
    l=bpy.data.lights.new('z','AREA'); l.energy=w; l.color=col; l.shape='RECTANGLE'; l.size,l.size_y=t; o=bpy.data.objects.new('z',l); o.location=c; o.rotation_euler=(Vector(vers)-Vector(c)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); o.visible_camera=False; return o
def camera(pos,rx,fov,lx,ly,foc,f):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); o.location=pos; o.rotation_euler=(rx,0,0); S.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=8.8; c.lens=8.8/2/math.tan(math.radians(fov/2)); c.clip_start=.01; c.clip_end=2000; c.dof.use_dof=True; c.dof.focus_distance=foc; c.dof.aperture_fstop=f; c.dof.aperture_blades=7; S.render.resolution_x,S.render.resolution_y=int(lx*ech),int(ly*ech); S.render.resolution_percentage=100
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.010,.018,.040,1); W.node_tree.nodes['Background'].inputs[1].default_value=1.
def rendre(nom): t=time.time(); S.render.filepath=SO+nom; bpy.ops.render.render(write_still=True); print('RENDU',nom,f'{time.time()-t:.0f}s',flush=True)
if quoi=='helices':
    # carbone : tissage 2x2 très fin, vernis brillant
    n=512; y,x=np.mgrid[0:n,0:n]; q=8; u,v=(x//(n//(q*4))),(y//(n//(q*4))); tw=((u+v)%4<2).astype(float); fx=(x%(n//(q*4)))/(n/(q*4)); fy=(y%(n//(q*4)))/(n/(q*4)); br=np.where(tw>0,np.sin(fx*math.pi),np.sin(fy*math.pi)); px=np.zeros((n,n,4),np.float32); px[...,:3]=(.012+.05*br*np.where(tw>0,1,.55))[...,None]; px[...,3]=1; im=bpy.data.images.new('carb',n,n,float_buffer=True); im.pixels.foreach_set(px.ravel()); im.pack()
    carb,t,b=mat('carbone',Roughness=.38,Metallic=.35); b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.06; i=t.nodes.new('ShaderNodeTexImage'); i.image=im; i.projection='BOX'; c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(38,38,38); t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],i.inputs[0]); t.links.new(i.outputs[0],b.inputs['Base Color'])
    alu,_,_=mat('alu',Metallic=1.,Roughness=.24); alu.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.10,.11,1); jaune,_,bj=mat('jaune',Metallic=.9,Roughness=.25); bj.inputs['Base Color'].default_value=(.95,.52,.02,1)
    cuivre,_,bc=mat('cuivre',Metallic=1.,Roughness=.3); bc.inputs['Base Color'].default_value=(.85,.34,.12,1); noir,_,bn=mat('noir',Roughness=.5); bn.inputs['Base Color'].default_value=(.012,.012,.014,1)
    led,_,bl=mat('led'); bl.inputs['Emission Color'].default_value=(1,.55,.06,1); bl.inputs['Emission Strength'].default_value=7
    plast,_,bp=mat('helice',Roughness=.22); bp.inputs['Base Color'].default_value=(.93,.55,.03,1); bp.inputs['Transmission Weight'].default_value=0.; bp.inputs['IOR'].default_value=1.45
    hel=[]
    for s in (-1,1):
        mx,my,mz=s*.0605,.268,.098; d=Vector((mx-s*.010,my+.02,0)); ang=math.atan2(my+.06,mx-s*.008)
        L=.34; cx,cy=mx-math.cos(ang)*L/2,my-math.sin(ang)*L/2; boite((cx,cy,mz-.0095),(L,.0135,.005),carb,rz=ang); cyl((mx,my,mz-.0095),.0125,.005,carb)
        boite((mx-math.cos(ang)*.055,my-math.sin(ang)*.055,mz-.0128),(.050,.0016,.0012),led,rz=ang,biseau=.0004)                       # bande lumineuse sous le bras
        cyl((mx,my,mz-.0045),.0108,.004,alu); cyl((mx,my,mz+.0012),.0088,.0075,cuivre,n=36)
        for k in range(12): a=k*math.pi/6; boite((mx+math.cos(a)*.0098,my+math.sin(a)*.0098,mz+.0012),(.0022,.0024,.0078),alu,rz=a,biseau=.0002)
        cyl((mx,my,mz+.0066),.0113,.0034,jaune); cyl((mx,my,mz+.0098),.0104,.003,alu,r2=.0075); cyl((mx,my,mz+.0135),.0026,.006,alu,n=6)
        for k in range(4): a=k*math.pi/2+.5; cyl((mx+math.cos(a)*.0062,my+math.sin(a)*.0062,mz-.0125),.0013,.0016,alu,n=24)
        # hélice à 3 pales : chaque pale est vrillée et courbée
        P=bpy.data.objects.new('axe',None); S.collection.objects.link(P); P.location=(mx,my,mz+.0135); hel.append((P,s))
        for k in range(3):
            n1,n2=26,7; vs=[];fs=[]
            for i in range(n1):
                r=.006+(.063-.006)*i/(n1-1); u=i/(n1-1); corde=.0135*(.55+.75*math.sin(math.pi*min(1,u*.85+.12)))*(1 if u<.93 else max(.25,1-(u-.93)*9)); vr=math.radians(30*(1-u)+9); fl=.004*math.sin(u*math.pi*.9)
                for j in range(n2): w=(j/(n2-1)-.5); X=r; Y=w*corde*math.cos(vr)*s+fl; Z=-w*corde*math.sin(vr)+.0012*(1-4*w*w); vs.append((X,Y,Z))
            for i in range(n1-1):
                for j in range(n2-1): a=i*n2+j; fs.append((a,a+1,a+n2+1,a+n2))
            me=bpy.data.meshes.new('pale'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('pale',me); S.collection.objects.link(o); o.parent=P; o.rotation_euler=(0,0,k*2*math.pi/3); me.materials.append(plast); so=o.modifiers.new('e','SOLIDIFY'); so.thickness=.0011
            for f in me.polygons: f.use_smooth=True
    plan_photo(V+'skyline.png',(0,60,-2),104,69,math.pi/2,2.2); zone((0,-.3,-.05),(0,.27,.1),(.5,.3),5.5,(.62,.78,1)); zone((-.5,.5,-.15),(-.06,.27,.1),(.4,.4),4.5,(1,.66,.32)); zone((.5,.5,-.15),(.06,.27,.1),(.4,.4),4.5,(1,.66,.32))
    camera((0,0,0),math.pi/2,50,2160,3840,40,3.4); S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x=0; S.render.border_max_x=1; S.render.border_min_y=.70; S.render.border_max_y=1
    S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.; S.render.motion_blur_position='CENTER'; S.frame_start,S.frame_end=1,8
    for ph in range(3):
        for P,s in hel:
            P.animation_data_clear(); P.rotation_mode='XYZ'
            for f,d in ((0,-1),(1,0),(2,1)): P.rotation_euler=(0,0,s*(math.radians(ph*40+12)+d*math.radians(64))); P.keyframe_insert('rotation_euler',frame=f)
            a=P.animation_data.action
            try: cv=a.fcurves
            except AttributeError: cv=a.layers[0].strips[0].channelbags[0].fcurves
            for c in cv:
                for k in c.keyframe_points: k.interpolation='LINEAR'
        S.frame_set(1); rendre(f'helices-{ph}.png')
if quoi=='parapet':
    beton,t,b=mat('pierre',Roughness=.5); N=t.nodes; l=t.links; co=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=2.2; n1.inputs['Detail'].default_value=10; n1.inputs['Roughness'].default_value=.62; n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=60; n2.inputs['Detail'].default_value=8; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(.045,.043,.042,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.23,.215,.20,1)
    l.new(co.outputs['Object'],n1.inputs[0]); l.new(co.outputs['Object'],n2.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='FLOAT'; mx.inputs[0].default_value=.35; l.new(n1.outputs[0],mx.inputs[2]); l.new(n2.outputs[0],mx.inputs[3]); l.new(mx.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.006; l.new(n2.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],b.inputs['Normal'])
    rr=N.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.4; rr.inputs[2].default_value=.62; rr.inputs[3].default_value=.10; rr.inputs[4].default_value=.62; l.new(n1.outputs[0],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness'])     # flaques : zones brillantes
    for k in range(-5,6): boite((k*1.52,1.35,-.06),(1.508,.46,.12),beton,biseau=.014)
    for k in range(-5,6): boite((k*1.52+.3,1.35,-.62),(1.515,.36,1.0),beton,biseau=.008)
    met,_,bm=mat('metal',Metallic=1.,Roughness=.28); bm.inputs['Base Color'].default_value=(.32,.32,.34,1); rouge,_,br=mat('rouge'); br.inputs['Emission Color'].default_value=(1,.03,.01,1); br.inputs['Emission Strength'].default_value=30
    X=.62; cyl((X,1.35,.03),.045,.06,met); cyl((X,1.35,.10),.034,.085,rouge); cyl((X,1.35,.155),.040,.022,met); 
    for k in range(6): a=k*math.pi/3; cyl((X+math.cos(a)*.040,1.35+math.sin(a)*.040,.10),.0028,.1,met,n=12)
    lp=bpy.data.lights.new('r','POINT'); lp.energy=2.2; lp.color=(1,.05,.02); lp.shadow_soft_size=.03; o=bpy.data.objects.new('r',lp); o.location=(X,1.27,.11); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.016,depth=18,location=(0,1.18,.20),rotation=(0,math.pi/2,0)); objet(bpy.context.object,met)
    for k in range(-6,7): cyl((k*1.27+.18,1.18,.08),.011,.24,met,n=24)
    plan_photo(V+'skyline.png',(0,60,-8),104,69,math.pi/2,3.2); zone((-3,-2,4),(0,1.3,0),(4,3),70,(.45,.62,1)); zone((0,5,-1.5),(0,1.3,0),(8,1),90,(1,.60,.26))
    camera((0,0,.42),math.radians(74),50,3600,2000,5,2.0); rendre('parapet.png')
