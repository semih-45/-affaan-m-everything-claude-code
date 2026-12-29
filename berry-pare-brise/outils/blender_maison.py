"""fichier Blender autonome de la scène « ou à votre domicile » : la citadine devant la maison, prête à ouvrir, tourner autour, modifier et rendre
   python outils/blender_maison.py sortie.blend [--leger]      --leger : s'ouvre en vue simplifiée, sans solliciter la carte graphique, et l'intérieur de la voiture a moins de faces
   Images 1 à 60 = 24 s à 26 s de la vidéo : le pare-brise fissuré part, le neuf se pose ; tout le reste est fixe."""
import os,sys; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,R+'/src'); LEGER='--leger' in sys.argv; SORTIE=os.path.abspath(sys.argv[1]); from scene_lieux import *
DEB,FIN_,VUE=840,900,880; t=VUE/IPS; s,I=construire(np.arange(DEB,FIN_+1.)); s.frame_set(VUE); D_=bpy.data; VL=bpy.context.view_layer
# ------------------------------------------------------------------ état de la prise de vue, comme dans le film à cet instant
c=I['cam']; pos=cam(t)[0]; A=RAD(azimut(t)); suivre(I['P'],pos,k=1.); ciel_vers(math.degrees(A)+180.,.85); eclat_titre('titre_blanc',3.,.22); eclat_titre('titre_bleu',3.,.18); VL.update()
def oter(L): [D_.objects.remove(o,do_unlink=True) for o in L]
oter(I['bureau']+I['LB']+[o for o in I['T'] if o['t0']<TB])
while V_:=[o for o in s.objects if o.type=='EMPTY' and not o.children]: oter(V_)
neuf,vieux=I['neuf'],I['vieux']
for o in s.objects:                                             # tout est figé, sauf les deux pare-brise
    if o.animation_data and o not in(neuf[0],vieux[0]): M=o.matrix_basis.copy(); o.animation_data_clear(); o.matrix_basis=M
# ------------------------------------------------------------------ animation des pare-brise ramenée aux images 1 à 60
def courbes(o): a=o.animation_data; return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
for o in(neuf[0],vieux[0]):
    for f in courbes(o): q=np.empty(2*len(f.keyframe_points)); f.keyframe_points.foreach_get('co',q); q[0::2]-=DEB-1; f.keyframe_points.foreach_set('co',q); f.update()
i_=lambda tt:int(round(tt*IPS))-DEB+1; t1=POSES[1]; IA,IP=i_(t1-.5),i_(t1)               # le neuf arrive ; il est posé
def visible(o,L):
    for f,v in L:
        o.hide_render=o.hide_viewport=not v
        for d in('hide_render','hide_viewport'): o.keyframe_insert(d,frame=f)
for o in neuf: visible(o,[(1,False),(IA,True)])
for o in vieux: visible(o,[(1,True),(IP-2,False)])
l=MAT['lis_neuf'].node_tree.nodes['LUMIERE'].inputs[1]
for f in range(1,FIN_-DEB+1):
    u=(f+DEB-1)/IPS; noeud('neuf','LIBRE',mix(1.,POSE[0],p(u,t1-.12,t1))); noeud('neuf','REFLET',mix(.42,POSE[1],p(u,t1-.12,t1+.35))); noeud('neuf','GLISSE',-1.0+2.2*lisse(p(u,t1-.30,t1+.55))); l.default_value=6.5 if u<t1 else 1.2+18.*math.exp(-6*(u-t1)); l.keyframe_insert('default_value',frame=f)
    for n in('LIBRE','REFLET','GLISSE'): MAT['neuf'].node_tree.nodes[n].outputs[0].keyframe_insert('default_value',frame=f)
if LEGER:                                                       # l'intérieur, vu à travers le vitrage, a la moitié des faces de la scène : 85 % en moins, sans différence visible
    o=D_.objects['interieur']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); VL.objects.active=o; bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth_by_angle(angle=RAD(40)); q=o.modifiers.new('alleger','DECIMATE'); q.ratio=.15; bpy.ops.object.modifier_apply(modifier=q.name); o.select_set(False)
# ------------------------------------------------------------------ rangement : une collection par sujet, un point d'accroche pour déplacer la voiture ou la maison d'un bloc
def ranger(nom,L):
    q=D_.collections.new(nom); s.collection.children.link(q)
    for o in L:
        for k in s.collection.children: k.objects.unlink(o) if o.name in k.objects else None
        if o.name in s.collection.objects: s.collection.objects.unlink(o)
        q.objects.link(o)
    return q
arbre=lambda r:[r]+[q for k in r.children for q in arbre(k)]; ma=D_.objects['maison']; so=D_.objects['sol']; DAL=[o for o in s.objects if o.name.startswith('dalle')]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in DAL]; VL.objects.active=DAL[0]; bpy.ops.object.join(); al=VL.objects.active; al.name='allee_dallee'; al.select_set(False); oter([o for o in D_.objects if o.name not in s.objects])      # 108 dalles -> un seul objet
MAI=arbre(ma); LUM=list(I['P'].values())+I['LM']; TIT=[o for o in s.objects if o.name.startswith(('bloc','ligne_','lettre_'))]; VOI=[o for o in s.objects if o not in set(MAI+[al,so]+LUM+TIT+[c])]
e=lie(D_.objects.new('VOITURE',None)); e.empty_display_type='ARROWS'
# les textes (titre, plaques) deviennent de vrais textes Blender : Tab pour les réécrire ; la police est rangée dans le fichier
from fontTools.ttLib import TTFont; from fontTools.ttLib.removeOverlaps import removeOverlaps; import tempfile
with tempfile.TemporaryDirectory() as tmp: q=TTFont(D+'/assets/polices/montserrat-latin-900-italic.woff2'); removeOverlaps(q); q.flavor=None; q.save(tmp+'/p.ttf'); PO=D_.fonts.load(tmp+'/p.ttf'); PO.pack(); PO.name='Montserrat Black Italic'      # contours fusionnés (module skia-pathops) : sans cela, le relief du R et du E a des défauts
def texte(nom,mots,larg,maxi,mat,par,M,ep=0.,bis=0.):
    """texte large de « larg » mètres dans le repère M (x vers la droite, y vers le haut), centré sur le milieu des majuscules ; réécrit plus long que « maxi » mètres, il se réduit tout seul -> objet"""
    q=D_.curves.new(nom,'FONT'); q.body=mots; q.font=PO; q.align_x='CENTER'; o=lie(D_.objects.new(nom,q)); VL.update(); x=[v[0] for v in o.bound_box]; q.size=k=larg/(max(x)-min(x)); q.body='H'; VL.update(); h=max(v[1] for v in o.bound_box); q.body=mots; q.offset_y=-h/2
    q.extrude=max(0.,ep/2-bis); q.bevel_depth=bis; q.bevel_resolution=1; q.offset=-bis; q.materials.append(mat); o.parent=par; o.matrix_basis=M; VL.update(); x=[v[0] for v in o.bound_box]; o.matrix_basis=M@Matrix.Translation((-(max(x)+min(x))/2,0,0)); b=q.text_boxes[0]; b.width,b.height,b.x=maxi,0.,-maxi/2; q.overflow='SCALE'; return o
rt=next(o for o in TIT if o.name.startswith('bloc')); LI=[o for o in TIT if o.name.startswith('ligne_')]; NT=[]
for o,l_,m in zip(LI,(1.62,2.24),('titre_blanc','titre_bleu')): NT.append(texte('texte_ligne_%d'%(len(NT)+1),o.name[6:],l_,2.75,MAT[m],rt,Matrix.Translation(o.location+Vector((0,o.children[0].location.y,0))),.12,.010))
oter([o for o in TIT if o!=rt]); rt.name='TEXTE'; TIT=[rt]+NT; ca_=D_.objects['caisse']; me=ca_.data; km=next(i for i,m in enumerate(me.materials) if m.name=='PlaqueTexte'); import bmesh; bm=bmesh.new(); bm.from_mesh(me)
for nom,sg in(('plaque_avant',1),('plaque_arriere',-1)):
    F=[f for f in bm.faces if f.material_index==km and f.calc_center_median().x*sg>0]; n=sum((f.normal*f.calc_area() for f in F),Vector()).normalized(); u=Vector((0,sg,0)); h=n.cross(u).normalized(); X=[v.co for f in F for v in f.verts]; U,H=[x.dot(u) for x in X],[x.dot(h) for x in X]; M=Matrix((u,h,n)).transposed().to_4x4(); M.translation=u*(max(U)+min(U))/2+h*(max(H)+min(H))/2+n*X[0].dot(n); VOI.append(texte(nom,'BERRY PARE-BRISE',L_:=max(U)-min(U),L_*1.1,me.materials[km],None,M))
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==km],context='FACES'); bm.to_mesh(me); bm.free()
for o in VOI:
    if o.parent is None: o.parent=e; o.matrix_parent_inverse=Matrix.Identity(4)
ma.name='MAISON'
ranger('Texte (à cocher)',TIT); ranger('Voiture',[e]+VOI); ranger('Maison',MAI); ranger('Sol',[al,so]); ranger('Lumières',LUM); ranger('Caméra',[c]); VL.layer_collection.children['Texte (à cocher)'].exclude=True
NOMS=dict(boule='suspension',cadre='fenetre_cadre',piece='piece_interieur',vitre_f='fenetre_vitre',panneau_g='porte_garage',rideau_m='rideau',fen_flanc='fenetre_cote',flanc='cote_maison',reglette='lampe_garage',oculus='porte_vitre',porte='porte_entree',applique='lampe_entree',marche='marche_entree',marquise='auvent_entree',appui='appui_fenetre',fil='suspension_fil',maison_mur='mur_facade',maison_corps='murs',toit_maison='toit',mitron='cheminee_haut')
for o in MAI: b=o.name.split('.')[0]; o.name='buisson' if b=='boule' and o.data.materials[0].name=='buis' else NOMS.get(b,b)
for n,o in I['P'].items(): o.name='studio_'+n
for o,n in[(neuf[0],'pare_brise_neuf'),(neuf[1],'pare_brise_neuf_lisere'),(vieux[0],'pare_brise_fissure'),(vieux[1],'fissures'),(vieux[2],'impact'),(c,'Caméra'),*zip(I['LM'],('lumiere_facade','lumiere_baie','lumiere_porche'))]: o.name=n
for m,n in(('neuf','verre_neuf'),('fendu','verre_fissure'),('lis_neuf','lisere_bleu'),('piece_m','interieur_maison'),('fen_m','fenetre_cote'),('alu_m','menuiseries'),('vitre_b','vitre_maison'),('CarPaintWhite','peinture_voiture'),('CarPaintBlack','noir_brillant'),('crepi','murs_maison'),('ardoise','toit_maison'),('porte','porte_entree'),('garage','porte_garage'),('dalle','dalles'),('buis','buissons'),('Plaque','plaque'),('PlaqueTexte','plaque_texte')): D_.materials[m].name=n
for o in D_.objects: [o.pop(k) for k in('t0','t1','centre') if k in o]
# les boîtes à lumière sont de grands panneaux : invisibles aussi dans l'aperçu (moteur EEVEE), et verrouillées pour ne pas attraper les clics à la place de la voiture ou de la maison
for o in I['P'].values():
    o.hide_select=True; nt=o.data.materials[0].node_tree; E=next(n for n in nt.nodes if n.type=='EMISSION'); f=E.inputs[1].links[0].from_socket; lp=nt.nodes.new('ShaderNodeLightPath'); q=nt.nodes.new('ShaderNodeMath'); q.operation='SUBTRACT'; q.inputs[0].default_value=1.; nt.links.new(lp.outputs['Is Camera Ray'],q.inputs[1]); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; nt.links.new(f,k.inputs[0]); nt.links.new(q.outputs[0],k.inputs[1]); nt.links.new(k.outputs[0],E.inputs[1])
# aperçu en temps réel (EEVEE) : il ignore les boîtes à lumière, ces lampes les remplacent ; leurs nœuds sont à zéro, donc Cycles (le vrai rendu) ne les voit pas
AP=[]
for (n,o),w_ in zip(I['P'].items(),(180,58,40,100,30)):
    X=np.array([v.co for v in o.data.vertices]); d=D_.lights.new('apercu_'+n,'AREA'); d.shape='RECTANGLE'; d.size,d.size_y=np.ptp(X[:,0]),np.ptp(X[:,1]); d.energy=w_; d.color=tuple(next(q for q in o.data.materials[0].node_tree.nodes if q.type=='EMISSION').inputs[0].default_value)[:3]; d.use_nodes=True; next(q for q in d.node_tree.nodes if q.type=='EMISSION').inputs['Strength'].default_value=0.
    q=lie(D_.objects.new('apercu_'+n,d)); q.rotation_mode='QUATERNION'; q.location=o.location; q.rotation_quaternion=o.rotation_quaternion@Quaternion((1,0,0),pi); q.light_linking.receiver_collection=o.light_linking.receiver_collection; AP.append(q)
ranger("Lumières de l'aperçu",AP); s.eevee.use_raytracing=True
# couleurs du mode « solide »
for m in D_.materials:
    N=m.node_tree.nodes if m.node_tree else []; k,al_=(.5,.5,.5),1.
    for n in N:
        if n.type=='BSDF_PRINCIPLED': k=tuple(n.inputs['Base Color'].default_value)[:3] if not n.inputs['Base Color'].links else (.55,.56,.58)
        elif n.type=='EMISSION': k=tuple(n.inputs[0].default_value)[:3]
    if m.name!='sol' and any(n.type=='BSDF_TRANSPARENT' for n in N): k,al_=(.55,.72,.90),.22
    k=dict(titre_blanc=(.92,.95,1.),titre_bleu=(.38,.70,1.)).get(m.name,k); m.diffuse_color=(*k,.03 if m.name in I['P'] else al_)
    n=next((n for n in N if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].links),None)      # ... et elles suivent « Base Color » quand on la change
    for i in range(3) if n else(): v=m.driver_add('diffuse_color',i).driver; v.type='AVERAGE'; x=v.variables.new(); x.targets[0].id_type='MATERIAL'; x.targets[0].id=m; x.targets[0].data_path=f'node_tree.nodes["{n.name}"].inputs[0].default_value[{i}]'
# ------------------------------------------------------------------ réglages : même rendu que la vidéo (« Filmic », contraste moyen : la courbe de Blender la plus proche de l'étalonnage du film ; halo léger)
reglages(1080,1920,24,.5,0,8); s.cycles.preview_samples=24; s.cycles.use_preview_denoising=True; r=s.render;      # 24 passes : au-delà (64, 160), l'antibruit garde un grain sur le pare-brise
r.use_persistent_data=False; s.cycles.device='GPU'; s.cycles.denoising_use_gpu=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.color_depth='8'; r.filepath='//rendu_'; s.frame_start,s.frame_end=1,FIN_-DEB; s.view_settings.view_transform='Filmic'; s.view_settings.look='Medium High Contrast'; s.name='Voiture et maison'
g=D_.node_groups.new('Halo lumineux','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); a_=g.nodes.new('CompositorNodeRLayers'); b=g.nodes.new('CompositorNodeGlare'); o_=g.nodes.new('NodeGroupOutput'); a_.location,b.location,o_.location=(-300,0),(0,0),(300,0)
for n,v in(('Type','Bloom'),('Quality','High'),('Threshold',1.2),('Strength',.30),('Size',.45),('Maximum',8.),('Clamp',True)): b.inputs[n].default_value=v
g.links.new(a_.outputs['Image'],b.inputs['Image']); g.links.new(b.outputs['Image'],o_.inputs[0]); s.compositing_node_group=g; r.use_compositing=True
# ------------------------------------------------------------------ fenêtre : à l'ouverture, on voit la scène depuis la caméra, en couleurs
c.data.passepartout_alpha=.8
for w in D_.workspaces:
    for ar in(q for sc in w.screens for q in sc.areas if q.type=='VIEW_3D'): v=ar.spaces.active; v.shading.type='MATERIAL' if w.name in('Layout','Shading') and not LEGER else 'SOLID'; v.shading.color_type='MATERIAL'; v.shading.background_type='VIEWPORT'; v.shading.background_color=(.008,.032,.100); v.shading.show_object_outline=False; v.shading.show_cavity=True; v.shading.cavity_type='SCREEN'; v.shading.use_scene_lights=v.shading.use_scene_world=True; v.clip_end=500.; v.region_3d.view_perspective='CAMERA'; v.region_3d.view_camera_zoom=22; q=v.overlay; q.show_relationship_lines=q.show_floor=q.show_axis_x=q.show_axis_y=q.show_cursor=q.show_extras=False
lm=D_.texts.new('LISEZ-MOI'); lm.write("""BERRY PARE-BRISE : la voiture devant la maison
(scène « Ou à votre domicile » de la vidéo)

SE DÉPLACER
- Molette : approcher. Molette appuyée : tourner autour (sans molette : tirer la boule X Y Z, en haut à droite de la vue).
- Revenir à la vue de départ : l'icône caméra, sous la boule (ou 0 du pavé numérique).
- Barre d'espace : le pare-brise fissuré part, le neuf se pose (images 1 à 60).

MODIFIER (Ctrl+Z pour annuler)
- Une couleur : cliquer sur l'objet, puis changer « Base Color » (Couleur de base) dans le panneau de droite.
  Voiture : matériau « peinture_voiture ». Murs : « murs_maison ». Toit : « toit_maison ».
- Un texte (titre, plaques) : cliquer dessus, touche Tab, effacer, écrire, touche Tab. Trop long, il se réduit tout seul.
  Le titre « OU À VOTRE DOMICILE » est caché : cocher « Texte » dans la liste en haut à droite.
- Déplacer toute la voiture ou toute la maison : cliquer sur VOITURE ou MAISON dans la liste, puis touche G avec la souris sur la vue, bouger, cliquer.
- Changer l'angle de l'image : cliquer sur le cadenas, sous l'icône caméra (le cadre devient rouge) ; tourner avec la boule ou la molette appuyée ; recliquer sur le cadenas.
  Le cadenas n'apparaît que dans la vue de départ : cliquer d'abord sur l'icône caméra s'il n'est pas là.
- Enlever un objet : cliquer dessus, puis Suppr.

CALCULER LA VRAIE IMAGE : F12 (1080 x 1920, moteur Cycles), puis Image > Save dans la fenêtre qui s'ouvre. La vue de travail n'est qu'un aperçu rapide.
"""+("""  Ce fichier s'ouvre en vue simplifiée, pour ne pas ralentir l'ordinateur. Vue éclairée : la troisième des quatre petites boules, en haut à droite de la vue.
""" if LEGER else '')+"""  Garder 24 passes de calcul (« samples ») : avec 64 ou plus, du grain apparaît sur le pare-brise.

Les panneaux de lumière « studio_... » sont invisibles et verrouillés (petite flèche, dans les filtres de la liste, pour les déverrouiller).

CRÉDIT À CITER si vous publiez une image ou une vidéo de cette voiture :
Voiture 3D : Honda E par Xlay3D, CC BY 4.0, modifiée
https://sketchfab.com/3d-models/free-honda-e-detailed-interior-2021-814cf3f8cfd64594b1c4f96e873c3cef
https://creativecommons.org/licenses/by/4.0/
(marques retirées, repeinte, vitrages séparés, plaques)
Police des textes : Montserrat (SIL Open Font License)
"""); lm.cursor_set(0)
for ar in(q for sc in D_.screens for q in sc.areas if q.type=='TEXT_EDITOR'): v=ar.spaces.active; v.text=lm; v.show_word_wrap=True; v.show_syntax_highlight=v.show_line_numbers=False      # onglet « Scripting » : le mode d'emploi est affiché
# ------------------------------------------------------------------ allègement : coordonnées de texture inutilisées, données orphelines ; textures rangées dans le fichier, sans chemin de l'atelier
for me in D_.meshes:
    U={n.uv_map for m in me.materials if m and m.node_tree for n in m.node_tree.nodes if n.type in('UVMAP','NORMAL_MAP')}; T_=any(n.type=='TEX_IMAGE' for m in me.materials if m and m.node_tree for n in m.node_tree.nodes)
    for n in[u.name for u in me.uv_layers if not(T_ and(u.active_render or u.name in U))]: me.uv_layers.remove(me.uv_layers[n])
s.frame_set(FIN_-DEB); VL.objects.active=ca_; ca_.active_material_index=ca_.data.materials.find('peinture_voiture')      # à l'ouverture, la couleur de la voiture est déjà affichée à droite
for ar in(q for w in D_.workspaces if w.name in('Layout','Modeling') for sc in w.screens for q in sc.areas if q.type=='PROPERTIES'): ar.spaces.active.context='MATERIAL'
for _ in range(4): D_.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
PO.filepath='//polices/Montserrat-BlackItalic.ttf'
for i in D_.images:
    ext='.jpg' if i.packed_file.data[:2]==b'\xff\xd8' else '.png'; i.filepath_raw='//textures/'+i.name+ext
    for q in i.packed_files: q.filepath=i.filepath_raw
bpy.ops.wm.save_as_mainfile(filepath=SORTIE,compress=True,relative_remap=False); print('ECRIT',SORTIE,round(os.path.getsize(SORTIE)/1e6,1),'Mo |',len(s.objects),'objets,',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),'faces')
