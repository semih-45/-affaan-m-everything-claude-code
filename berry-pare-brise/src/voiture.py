"""prépare la citadine : python voiture.py [donnees/modele/citadine.glb] [donnees/voiture.blend]
   modèle « Honda E (Detailed Interior) » de Xlay3D, CC BY 4.0, modifié ici : marques et inscriptions retirées, repeint,
   vitrages séparés un par un, toit remplacé par un panneau de verre. Avant vers +X, sol à z = 0, mètres."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,numpy as np; from mathutils import Matrix,Vector
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); a=sys.argv
SRC=a[1] if len(a)>1 else D+'/donnees/modele/citadine.glb'; DST=a[2] if len(a)>2 else D+'/donnees/voiture.blend'
JETER=('Honda','Sombra','Xlay3d','LUZ_','PantallaCristal','Plane.0','LimpiaTrasero')       # marques, inscriptions, essuie-glace arrière (il flotterait quand la lunette s'en va)
VITRES={'parebrise':['FrontWindshield_','FrontWindshield.StickerBlack','GomasWindshield','GomaWindshieldTop'],'lunette':['CristalTrasero_','CristalTraseroStickerBlack'],
        'av':['CristalLateral_Cristal_'],'ar':['CristalLateral_CristalTintado'],'coin':['CristalLateralEsquina'],'toit':['Chassis_Techo']}
ROUES={'roue_av':['Llanta_','Pneumatico_','TornillosLlanta_','TaponLlanta_'],'roue_ar':['LlantaTrasera','PneumaticoTrasero','TornillosLlantaTrasera','TaponLlantaTrasera']}
def lire():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.use_scripts_auto_execute=False
    bpy.ops.import_scene.gltf(filepath=SRC); bpy.context.view_layer.update()
    W=Matrix.Translation((1.335,0,.189))@Matrix.Rotation(np.pi,4,'Z')@Matrix.Scale(.01,4); O={}
    for o in [o for o in bpy.data.objects if o.type=='MESH']: M=W@o.matrix_world; o.data=o.data.copy(); o.parent=None; o.matrix_world=Matrix(); o.data.transform(M); (o.data.flip_normals() if M.determinant()<0 else None); O[o.name]=o
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type!='MESH']; return O
def coller(L,nom):
    """fusionne des objets (une matière par emplacement) en gardant leurs normales"""
    if not L: return None
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=o.data.name=nom; return o
def moitie(o,signe,nom):
    """garde un seul côté (gauche : y > 0)"""
    q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); b=bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.y*signe<0],context='VERTS'); b.to_mesh(q.data); b.free(); q.name=q.data.name=nom; return q
def recentrer(o):
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); c=(v.min(0)+v.max(0))/2; o.data.transform(Matrix.Translation(-Vector(c))); o.location=c; o['centre']=list(map(float,c)); o['taille']=list(map(float,v.max(0)-v.min(0))); return o
def plaque(o,texte='BERRY PARE-BRISE',larg=.84):
    """la plaque du modèle devient une plaque blanche au nom de l'entreprise -> objet du texte"""
    from logo3d import glyphes; from shapely.ops import unary_union; from shapely.affinity import scale,translate
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=Vector((0,0,0))
    for f in o.data.polygons: n+=f.normal*f.area
    n.normalize(); u=Vector((0,1 if n.x>0 else -1,0)); h=n.cross(u).normalized(); c=(v.min(0)+v.max(0))/2; U,H=v@np.array(u),v@np.array(h); face=Vector(c)+n*(float((v@np.array(n)).max())-Vector(c).dot(n)+.0009)
    m=bpy.data.materials.get('Plaque') or bpy.data.materials.new('Plaque'); o.data.materials.clear(); o.data.materials.append(m); mt=bpy.data.materials.get('PlaqueTexte') or bpy.data.materials.new('PlaqueTexte')
    G=unary_union([g for _,g in glyphes(texte)]); b=G.bounds; k=larg*(U.max()-U.min())/(b[2]-b[0]); G=scale(translate(G,-(b[0]+b[2])/2,-(b[1]+b[3])/2),k,k,origin=(0,0)); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for p in(G.geoms if hasattr(G,'geoms') else [G]):
        for r in [p.exterior]+list(p.interiors): q=np.array(r.coords)[:-1]; s=cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; s.points.foreach_set('co',np.c_[q,np.zeros(len(q)),np.ones(len(q))].ravel())
    t=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.transform(Matrix.Translation(face)@Matrix((u,h,n)).transposed().to_4x4()); me.materials.clear(); me.materials.append(mt); r=bpy.data.objects.new('PlaqueTexte_'+o.name,me); bpy.context.scene.collection.objects.link(r); return r
if __name__=='__main__':
    O=lire(); O.update({t.name:t for t in [plaque(o) for n,o in list(O.items()) if n.startswith('Matricula')]}); prend=lambda ks:[O.pop(n) for n in list(O) if any(n.startswith(k) for k in ks)]
    LED={k:prend([n]) for k,n in(('led_av','LUZ_circuloLuzFarosDelanteros'),('led_ar','LUZ_circuloLuzFarosTrasero'))}; [bpy.data.objects.remove(o) for o in prend(JETER)]
    for k,L in LED.items(): coller(L,k)
    F={}
    for k,ks in VITRES.items():
        o=coller(prend(ks),'vitre_'+k)
        if k in('av','ar','coin'):
            for s,c in((1,'g'),(-1,'d')): recentrer(moitie(o,s,f'vitre_{k}_{c}'))
            bpy.data.objects.remove(o)
        else: recentrer(o)
    for k,ks in ROUES.items(): recentrer(coller(prend(ks),k))
    T=prend(['TechoInteriorDarkStiker','TechoInterior','LucesTecho']); coller(T,'pavillon')
    I=[o for o in O.values()]; ext=[o for o in I if any(o.data.materials[0].name.startswith(m) for m in('Plaque','CarPaint','Camera','Rubber','Plastic25','HeadLamp','RearLamp','Chromed','Cristal','BackRed','RetroGlass','BlackNoSp','CarUnder'))]; coller(ext,'caisse'); coller([o for o in bpy.data.objects if o.type=='MESH' and o in I and o.name!='caisse'],'interieur')
    for o in bpy.data.objects: print(o.name,len(o.data.polygons),[m.name for m in o.data.materials],[round(x,2) for x in o.dimensions],[round(x,2) for x in o.location])
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=DST,compress=True); print('ok',DST,os.path.getsize(DST)//10**6,'Mo')
