"""studio de prise de vue : sol laqué, grande boîte à lumière, réglettes, fond bleu, et la citadine avec ses matières de pub"""
from decor import *
POSE=(.50,.20,.30)                                                               # vitrage posé sur la voiture : part des reflets calculés, leur force, force du vrai reflet
def _nt(m): m.use_nodes=True; m.node_tree.nodes.clear(); return m.node_tree,m.node_tree.nodes.new,m.node_tree.links.new
def _pose(nt,sortie): o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(sortie,o.inputs[0])
def refaire(nom,mat=None): m=mat or bpy.data.materials.get(nom) or bpy.data.materials.new(nom); MAT[nom]=m; return m
def peinture(m,col=(.002,.150,.60),metal=.82,rug=.30,paillettes=.10):
    """laque bleue métallisée : base pailletée sous un vernis lisse"""
    nt,N,L=_nt(m); b=N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.012; b.inputs['Coat IOR'].default_value=1.55
    if paillettes:
        tc=N('ShaderNodeTexCoord'); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1400.; L(tc.outputs['Object'],v.inputs['Vector']); g=N('ShaderNodeNewGeometry'); x=N('ShaderNodeVectorMath'); x.operation='SUBTRACT'; L(v.outputs['Color'],x.inputs[0]); x.inputs[1].default_value=(.5,.5,.5); s=N('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs['Scale'].default_value=paillettes; L(x.outputs[0],s.inputs[0]); q=N('ShaderNodeVectorMath'); q.operation='ADD'; L(g.outputs['Normal'],q.inputs[0]); L(s.outputs[0],q.inputs[1]); z=N('ShaderNodeVectorMath'); z.operation='NORMALIZE'; L(q.outputs[0],z.inputs[0]); L(z.outputs[0],b.inputs['Normal'])
    _pose(nt,b.outputs[0]); return m
def uni(m,col,metal=0.,rug=.4,vernis=0.,spec=.5,vr=.03,em=0.,emcol=None):
    nt,N,L=_nt(m); b=N('ShaderNodeBsdfPrincipled'); i=b.inputs; i['Base Color'].default_value=(*col,1); i['Metallic'].default_value=metal; i['Roughness'].default_value=rug; i['Coat Weight'].default_value=vernis; i['Coat Roughness'].default_value=vr; i['Specular IOR Level'].default_value=spec
    if em: i['Emission Color'].default_value=(*(emcol or col),1); i['Emission Strength'].default_value=em
    m.cycles.emission_sampling='NONE'; _pose(nt,b.outputs[0]); return m
def lampe(m,col,force):
    nt,N,L=_nt(m); e=N('ShaderNodeEmission'); e.name='LUMIERE'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=force; m.cycles.emission_sampling='NONE'; _pose(nt,e.outputs[0]); return m
def vitre(m,teinte,ior=1.52,force=1.,lueur=0.,col=(.25,.65,1.)):
    """verre mince : transparence teintée + reflet franc selon l'angle (nœud LUEUR : liseré bleuté réglable)"""
    s=verre('_tmp',teinte,ior,force,lueur,col); m.use_nodes=True; nom=m.name; m.user_remap(s); bpy.data.materials.remove(m); s.name=nom; MAT[nom]=s; return s
def cristal(m,teinte):
    """vitrage de la voiture : moitié vrai reflet du studio, moitié reflets nets calculés -> un verre propre et brillant"""
    nom=m.name; s=verre_plateau("_tmp",teinte,phys=POSE[2]); noeud(s,'LIBRE',POSE[0]); noeud(s,'REFLET',POSE[1]); m.user_remap(s); bpy.data.materials.remove(m); s.name=nom; MAT.pop('_tmp',None); MAT[nom]=s; return s
def habiller_voiture():
    M=bpy.data.materials; g=lambda n:M.get(n)
    peinture(g('CarPaintWhite')); uni(g('CarPaintBlack'),(.006,.007,.010),.0,.16,1.,.5,.02); uni(g('Pneumatic'),(.012,.012,.013),0,.62); uni(g('Rubber'),(.006,.006,.007),0,.42); uni(g('Plastic25'),(.010,.011,.013),0,.42)
    for n in('CarUnderBlack','BlackNoSplecular'):
        if g(n): uni(g(n),(.002,.002,.003),0,.9)
    uni(g('WindowsBlackSticker'),(.0025,.003,.004),0,.10,1.); uni(g('BackRedReflectors'),(.30,.006,.004),0,.12,1.)
    cristal(g('Cristal'),(.86,.95,.985)); vitre(g('CristalTintado'),(.30,.40,.50),force=.7)
    for n,c in(('HeadLampGlasses',(.95,.97,1.)),('RearLampGlasses',(.95,.35,.33)),('CamerasCristal',(.6,.7,.8)),('RetroGlass',(.9,.95,1.))):
        if g(n): vitre(g(n),c,1.45)
    if g('Plaque'): uni(g('Plaque'),(.60,.65,.72),0,.28,.5); uni(g('PlaqueTexte'),(.002,.014,.085),0,.35)
    if g('LedFrontLight'): lampe(g('LedFrontLight'),(.80,.91,1.),16.)
    if g('LedRearLight'): lampe(g('LedRearLight'),(1.,.03,.015),7.)
    for n in('ScreenTexture','RetroScreens'):
        if g(n): uni(g(n),(.004,.006,.010),0,.1,1.)
    for m in M: MAT.setdefault(m.name,m)
    # toit : plein, laqué noir (le toit panoramique n'est pas proposé : il ne doit pas ressembler à un vitrage)
    t=bpy.data.objects['vitre_toit']; t.data.materials.clear(); t.data.materials.append(uni(refaire('toit_laque'),(.006,.008,.013),0,.14,1.,.5,.02))
def boite(nom,x0,x1,y0,y1,z0,z1,mat,parent=None,bis=0.):
    """pavé droit entre deux coins"""
    me=bpy.data.meshes.new(nom); me.from_pydata([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mat); o=lie(bpy.data.objects.new(nom,me)); o.parent=parent
    if bis: q=o.modifiers.new('b','BEVEL'); q.width=bis; q.segments=2
    return o
def panneau(nom,loc,cible,sx,sy,force,col,adouci=.45,camera=False,sol_visible=True,fondu=None):
    """boîte à lumière : panneau émissif au bord dégradé, invisible pour la caméra mais présent dans tous les reflets
       (transparent hors lumière : pas de rectangle noir dans les reflets)"""
    me=bpy.data.meshes.new(nom); me.from_pydata([(-sx/2,-sy/2,0),(sx/2,-sy/2,0),(sx/2,sy/2,0),(-sx/2,sy/2,0)],[],[(0,1,2,3)]); m=bpy.data.materials.new(nom); nt,N,L=_nt(m); MAT[nom]=m
    tc=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],s.inputs[0])
    def bord(i,l):
        r=min(.5,adouci*min(sx,sy)/l/2+1e-3) if fondu is None else fondu[i]; u=N('ShaderNodeMath'); u.operation='PINGPONG'; L(s.outputs[i],u.inputs[0]); u.inputs[1].default_value=.5; q=N('ShaderNodeMapRange'); q.interpolation_type='SMOOTHERSTEP'; q.inputs[1].default_value=0.; q.inputs[2].default_value=r; L(u.outputs[0],q.inputs[0]); return q.outputs[0]
    k=N('ShaderNodeMath'); k.operation='MULTIPLY'; L(bord(0,sx),k.inputs[0]); L(bord(1,sy),k.inputs[1]); f=N('ShaderNodeMath'); f.operation='MULTIPLY'; f.name='FORCE'; L(k.outputs[0],f.inputs[0]); f.inputs[1].default_value=force; g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeMath'); d.operation='SUBTRACT'; d.inputs[0].default_value=1.; L(g.outputs['Backfacing'],d.inputs[1]); h=N('ShaderNodeMath'); h.operation='MULTIPLY'; L(f.outputs[0],h.inputs[0]); L(d.outputs[0],h.inputs[1])
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L(h.outputs[0],e.inputs[1]); tr=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(tr.outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); _pose(nt,ad.outputs[0]); m.cycles.emission_sampling='FRONT'; me.materials.append(m); o=lie(bpy.data.objects.new(nom,me)); o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(cible)-Vector(loc)).to_track_quat('Z','Y'); o.visible_camera=camera; o.visible_shadow=False; o.visible_transmission=camera; return o
def ciel(axe=180.,bas=(.0015,.0045,.014),haut=(.0012,.0035,.011),halo=(.020,.120,.46),force=1.,larg=.55,epais=.20):
    """fond : nuit bleue avec une lueur d'horizon douce dans la direction « axe » (degrés)"""
    w=bpy.data.worlds.new('ciel'); s=bpy.context.scene; s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Background']; t=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); L(t.outputs['Generated'],x.inputs[0])
    def m(op,a,b_=None):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if hasattr(v,'links'): L(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    A=math.radians(axe); AX,AY=N('ShaderNodeValue'),N('ShaderNodeValue'); AX.name,AY.name='AXE_X','AXE_Y'; AX.outputs[0].default_value,AY.outputs[0].default_value=math.cos(A),math.sin(A); d=m('ADD',m('MULTIPLY',x.outputs[0],AX.outputs[0]),m('MULTIPLY',x.outputs[1],AY.outputs[0]))        # cosinus de l'écart à l'axe
    h=m('EXPONENT',m('MULTIPLY',m('POWER',m('DIVIDE',m('SUBTRACT',1.,d),larg),2.),-1.)); v=m('EXPONENT',m('MULTIPLY',m('POWER',m('DIVIDE',m('ABSOLUTE',x.outputs[2]),epais),1.6),-1.)); k=N('ShaderNodeMath'); k.operation='MULTIPLY'; k.name='HALO'; L(m('MULTIPLY',h,v),k.inputs[0]); k.inputs[1].default_value=force
    g=N('ShaderNodeValToRGB'); e=g.color_ramp.elements; e[0].position=.45; e[0].color=(*bas,1); e[1].position=1.; e[1].color=(*haut,1); L(m('ADD',m('MULTIPLY',x.outputs[2],.5),.5),g.inputs[0]); y=N('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='ADD'; y.inputs['Factor'].default_value=1.; L(g.outputs[0],y.inputs['A']); c=N('ShaderNodeVectorMath'); c.operation='SCALE'; c.inputs[0].default_value=halo; L(k.outputs[0],c.inputs['Scale']); L(c.outputs[0],y.inputs['B']); L(y.outputs['Result'],b.inputs[0]); return w
def voiture():
    """ouvre la citadine habillée ; renvoie {nom: objet}"""
    bpy.ops.wm.open_mainfile(filepath=D+'/donnees/voiture.blend'); MAT.clear(); habiller_voiture(); return {o.name:o for o in bpy.data.objects}
def sol_studio(col=(.0030,.0085,.024),rug=.085,fondu=(7.,26.),relief=.010,taille=140.):
    """sol laqué humide qui se fond dans le ciel (pas de ligne d'horizon)"""
    so=sol(col=col,rug=rug,taille=taille,relief=relief); m=MAT['sol']; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath'); d.operation='LENGTH'; L(g.outputs['Position'],d.inputs[0]); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=fondu[0]; r.inputs[2].default_value=fondu[1]; L(d.outputs['Value'],r.inputs[0]); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); L(r.outputs[0],x.inputs[0]); L(b.outputs[0],x.inputs[1]); L(t.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return so
def sans_sol(*panneaux):
    """ces boîtes à lumière ne se voient pas dans le sol : elles n'éclairent que la voiture et les vitrages"""
    for o in panneaux:
        m=o.data.materials[0]; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; f=nt.nodes['FORCE']; e=next(n for n in nt.nodes if n.type=='EMISSION'); s=e.inputs[1].links[0].from_socket
        q=N('ShaderNodeNewGeometry'); z=N('ShaderNodeSeparateXYZ'); L(q.outputs['Incoming'],z.inputs[0]); lp=N('ShaderNodeLightPath'); h=N('ShaderNodeVectorMath'); h.operation='MULTIPLY_ADD'; L(q.outputs['Incoming'],h.inputs[0]); c=N('ShaderNodeCombineXYZ'); [L(lp.outputs['Ray Length'],c.inputs[i]) for i in range(3)]; L(c.outputs[0],h.inputs[1]); L(q.outputs['Position'],h.inputs[2]); y=N('ShaderNodeSeparateXYZ'); L(h.outputs[0],y.inputs[0])      # d'où vient le regard : hauteur du point éclairé
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.004; r.inputs[2].default_value=.05; L(y.outputs[2],r.inputs[0]); k=N('ShaderNodeMath'); k.operation='MULTIPLY'; L(s,k.inputs[0]); L(r.outputs[0],k.inputs[1]); L(k.outputs[0],e.inputs[1])
def hors(lampes,objets,nom='hors_sol'):
    """ces lampes n'éclairent pas ces objets"""
    c=bpy.data.collections.new(nom); [c.objects.link(o) for o in objets]
    for q in c.collection_objects: q.light_linking.link_state='EXCLUDE'
    for l in lampes: l.light_linking.receiver_collection=c
def verre_plateau(nom,teinte,force=1.,phys=1.):
    """verre des vitrages vedettes : teinte + reflets de studio calculés (bandes obliques nettes, sans grain), réglables par les nœuds
       REFLET (force), GLISSE (position des bandes), LIBRE (0 = vrai reflet du décor, quand la vitre est sur la voiture ; 1 = reflets de studio)"""
    m,nt=mt.nouveau(nom); nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    def M(op,a,b=None,c=None,borne=False):
        q=N('ShaderNodeMath'); q.operation=op; q.use_clamp=borne
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if hasattr(v,'links'): L(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    def val(n,v): q=N('ShaderNodeValue'); q.name=n; q.outputs[0].default_value=v; return q.outputs[0]
    g=N('ShaderNodeNewGeometry'); dot=N('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; L(g.outputs['Normal'],dot.inputs[0]); L(g.outputs['Incoming'],dot.inputs[1]); c=M('ABSOLUTE',dot.outputs['Value'])
    nv=N('ShaderNodeVectorMath'); nv.operation='SCALE'; L(g.outputs['Incoming'],nv.inputs[0]); nv.inputs['Scale'].default_value=-1.; rf=N('ShaderNodeVectorMath'); rf.operation='REFLECT'; L(nv.outputs[0],rf.inputs[0]); L(g.outputs['Normal'],rf.inputs[1]); vt=N('ShaderNodeVectorTransform'); vt.vector_type='VECTOR'; vt.convert_from='WORLD'; vt.convert_to='CAMERA'; L(rf.outputs[0],vt.inputs[0]); s=N('ShaderNodeSeparateXYZ'); L(vt.outputs[0],s.inputs[0])
    gl=val('GLISSE',0.); a=M('ADD',M('ADD',M('MULTIPLY',s.outputs[0],.94),M('MULTIPLY',s.outputs[1],.34)),gl)
    def bande(c0,l,d,i):
        r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs[1].default_value=l+d; r.inputs[2].default_value=l; L(M('ABSOLUTE',M('SUBTRACT',a,c0)),r.inputs[0]); return M('MULTIPLY',r.outputs[0],i)
    h=N('ShaderNodeMapRange'); h.interpolation_type='SMOOTHSTEP'; h.inputs[1].default_value=-.55; h.inputs[2].default_value=.55; L(s.outputs[1],h.inputs[0]); fondu=M('ADD',M('MULTIPLY',h.outputs[0],.75),.25)
    b=M('ADD',M('ADD',bande(.36,.11,.05,1.),bande(.56,.022,.018,.8)),M('ADD',bande(-.62,.20,.16,.42),bande(-1.3,.3,.2,.6))); ciel_=N('ShaderNodeMapRange'); ciel_.interpolation_type='SMOOTHSTEP'; ciel_.inputs[1].default_value=.15; ciel_.inputs[2].default_value=.95; L(s.outputs[1],ciel_.inputs[0]); b=M('ADD',M('MULTIPLY',b,fondu),M('MULTIPLY',ciel_.outputs[0],.22))
    fr=M('ADD',.55,M('MULTIPLY',M('POWER',M('SUBTRACT',1.,c),2.5),3.)); dos=M('SUBTRACT',1.,M('MULTIPLY',g.outputs['Backfacing'],.62)); lp=N('ShaderNodeLightPath'); cam_=M('MAXIMUM',lp.outputs['Is Camera Ray'],M('MULTIPLY',lp.outputs['Is Glossy Ray'],.6)); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.80,.92,1.,1); L(M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',b,fr),dos),M('MULTIPLY',val('REFLET',force),cam_)),e.inputs[1])
    t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*teinte,1); t.name='TEINTE'; ad=N('ShaderNodeAddShader'); L(t.outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1])
    gb=N('ShaderNodeBsdfGlossy'); gb.inputs['Roughness'].default_value=0.; f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.52; i=M('ADD',M('MULTIPLY',g.outputs['Backfacing'],1/1.52-1.52),1.52); L(i,f.inputs[0]); x=N('ShaderNodeMixShader'); L(M('MULTIPLY',f.outputs[0],phys,None,True),x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(gb.outputs[0],x.inputs[2])
    y=N('ShaderNodeMixShader'); L(val('LIBRE',0.),y.inputs[0]); L(x.outputs[0],y.inputs[1]); L(ad.outputs[0],y.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(y.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def noeud(mat,nom,v): (MAT[mat] if isinstance(mat,str) else mat).node_tree.nodes[nom].outputs[0].default_value=v
def ciel_vers(axe,force=1.):
    """tourne la lueur d'horizon vers « axe » (degrés)"""
    w=bpy.data.worlds['ciel']; n=w.node_tree.nodes; n['AXE_X'].outputs[0].default_value=math.cos(math.radians(axe)); n['AXE_Y'].outputs[0].default_value=math.sin(math.radians(axe)); n['HALO'].inputs[1].default_value=force; return w
F_=lambda n,v:setattr(MAT[n].node_tree.nodes['FORCE'].inputs[1],'default_value',v)                       # puissance d'une boîte à lumière
def boites():
    """jeu de boîtes à lumière du studio voiture"""
    P_=dict(plafond=panneau('plafond',(.2,0,3.9),(.2,0,0),6.4,2.8,11.5,(.88,.95,1.),fondu=(.5,.42)),gauche=panneau('gauche',(.6,3.7,1.5),(.2,0,.55),5.2,.55,13.,(.62,.82,1.),.6),droite=panneau('droite',(.6,-3.7,1.5),(.2,0,.55),5.2,.55,9.,(.30,.60,1.),.6),contre=panneau('contre',(-4.6,0,2.4),(0,0,.8),4.5,.9,16.,(.45,.72,1.),.6),devant=panneau('devant',(5.2,0,2.6),(0,0,.8),4.5,.7,9.,(.62,.82,1.),.6)); sans_sol(*P_.values()); return P_
def suivre(P_,pos,ctr=(0,0),k=1.,plafond=11.5,contre=16.,gauche=13.,droite=9.,devant=6.):
    """les boîtes tournent avec la caméra : une derrière elle, un contre-jour en face, deux sur les flancs"""
    c=Vector((ctr[0],ctr[1],0)); A=math.atan2(pos[1]-c.y,pos[0]-c.x); u=Vector((math.cos(A),math.sin(A),0)); w=Vector((-math.sin(A),math.cos(A),0))
    for n,l,z in(('contre',c-u*4.8+Vector((0,0,2.5)),.8),('gauche',c+w*3.8+u*.9+Vector((0,0,1.5)),.55),('droite',c-w*3.8+u*.9+Vector((0,0,1.5)),.55),('devant',c+u*5.6+Vector((0,0,3.1)),.8)): P_[n].location=l; P_[n].rotation_quaternion=(c+Vector((0,0,z))-l).to_track_quat('Z','Y')
    P_['plafond'].location=c+Vector((.2,0,3.9))
    for n,v in(('plafond',plafond),('contre',contre),('gauche',gauche),('droite',droite),('devant',devant)): F_(n,v*k)
