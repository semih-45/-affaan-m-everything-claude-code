"""le logo Berry Pare-Brise en volume : couches extrudées, vrai vitrage dans le pare-brise, étoile d'impact, liseré LED
   repère local : x vers la droite, y vers le haut, z vers le spectateur ; 1 unité = 100 pixels du logo d'origine (largeur 11,8)"""
import json; from decor import *; from shapely.geometry import Polygon,MultiPolygon,box; from shapely.ops import unary_union; from citadine import etoile_logo
CX,CY=606.,262.; vers=lambda q:np.stack([(np.asarray(q)[:,0]-CX)/100,-(np.asarray(q)[:,1]-CY)/100],1); ETOILE=((862-CX)/100,-(157-CY)/100)
def _lire():
    L=json.load(open(D+'/assets/logo/logo.json')); R={}
    for c in('contour','bleu','blanc'):
        E=[(Polygon(p).buffer(0),not Polygon(p).exterior.is_ccw) for p in L[c]]; pl=[a for a,k in E if k]; tr=[a for a,k in E if not k]; R[c]=[a.difference(unary_union([t for t in tr if a.contains(t.representative_point())])) if any(a.contains(t.representative_point()) for t in tr) else a for a in pl]
    return R
def extrusion(nom,polys,z0,z1,mat,parent=None,bis=.012,simp=.002,centre=None):
    """polygones (unités locales) -> objet extrudé de z0 à z1 (face avant = z1) avec un petit biseau"""
    cu=bpy.data.curves.new(nom,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; h=(z1-z0)/2; cu.extrude=max(0,h-bis); cu.bevel_depth=bis; cu.bevel_resolution=1; cu.offset=-bis; ctr=np.array([p.centroid.coords[0] for p in polys]).mean(0) if centre is None else np.array(centre,float)
    for P_ in polys:
        for G in (P_.geoms if hasattr(P_,'geoms') else [P_]):
            G=G.simplify(simp)
            for r in [G.exterior]+list(G.interiors):
                q=np.array(r.coords)[:-1]-ctr
                if len(q)<3: continue
                s=cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; s.points.foreach_set('co',np.c_[q,np.zeros(len(q)),np.ones(len(q))].ravel())
    cu.materials.append(mat); o=lie(bpy.data.objects.new(nom,cu)); o.location=(ctr[0],ctr[1],(z0+z1)/2); o.parent=parent; o['repos']=[float(a) for a in o.location]; return o
def tube(nom,polys,z,ep,mat,parent=None):
    """liseré LED suivant le contour de polygones"""
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=2
    for P_ in polys:
        for G in (P_.geoms if hasattr(P_,'geoms') else [P_]):
            for r in [G.exterior]+list(G.interiors): q=np.array(r.coords)[:-1]; s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; s.points.foreach_set('co',np.c_[q,np.full(len(q),z),np.ones(len(q))].ravel())
    c.materials.append(mat); o=lie(bpy.data.objects.new(nom,c)); o.parent=parent; o['repos']=[0.,0.,0.]; return o
def _couche(nom,polys,z0,z1,mat,parent,bis=.012,simp=.22):
    from shapely.ops import transform; return extrusion(nom,[transform(lambda x,y,z=None:((np.asarray(x)-CX)/100,-(np.asarray(y)-CY)/100),p_) for p_ in polys],z0,z1,mat,parent,bis,simp/100)
def glyphes(texte,police='montserrat-latin-900-italic',etire=1.):
    """texte -> [(caractère, polygone)] en cadratins (1 = corps), centré en x, posé sur y=0"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from fontTools.pens.basePen import decomposeQuadraticSegment
    f=TTFont(D+f'/assets/polices/{police}.woff2'); g=f.getGlyphSet(); cm=f.getBestCmap(); u=f['head'].unitsPerEm; x=0; R=[]
    for c in texte:
        n=cm[ord(c)]; pn=DecomposingRecordingPen(g); g[n].draw(pn); C=[];cur=[]
        for op,a in pn.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op=='qCurveTo':
                for q1,q2 in decomposeQuadraticSegment(a): p0=cur[-1]; cur+=[((1-k)**2*p0[0]+2*k*(1-k)*q1[0]+k*k*q2[0],(1-k)**2*p0[1]+2*k*(1-k)*q1[1]+k*k*q2[1]) for k in (.125,.25,.375,.5,.625,.75,.875,1.)]
            elif op=='curveTo':
                p0,(q1,q2,q3)=cur[-1],a; cur+=[tuple((1-k)**3*p0[i]+3*k*(1-k)**2*q1[i]+3*k*k*(1-k)*q2[i]+k**3*q3[i] for i in(0,1)) for k in (.125,.25,.375,.5,.625,.75,.875,1.)]
            elif op=='closePath' and len(cur)>2: C.append(cur)
        G=None; sg=lambda q:sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))); S0=sorted(C,key=lambda q:-abs(sg(q)))
        for c_ in S0:                                           # même sens que le grand contour : matière ; sens inverse : trou
            q=Polygon([((a+x)/u,b/u*etire) for a,b in c_]).buffer(0); G=q if G is None else G.union(q) if sg(c_)*sg(S0[0])>0 else G.difference(q)
        if G is not None: R.append((c,G))
        x+=g[n].width
    from shapely.affinity import translate; m=(min(a.bounds[0] for _,a in R)+max(a.bounds[2] for _,a in R))/2; return [(c,translate(a,-m,0)) for c,a in R]
def _matiere(nom,face,flanc,em,texture=False,rug=.22,emflanc=.0,degrade=None):
    """face avant claire (légèrement lumineuse), flancs plus sombres : le volume se lit même de face"""
    m=P(nom,face,0.,rug,1.,.5,em,face); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF'].inputs; g=N('ShaderNodeNewGeometry'); vt=N('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='OBJECT'; L(g.outputs['Normal'],vt.inputs[0]); s=N('ShaderNodeSeparateXYZ'); L(vt.outputs[0],s.inputs[0]); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.55; r.inputs[2].default_value=.8; L(s.outputs[2],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs['Factor']); x.inputs['A'].default_value=(*flanc,1); x.inputs['B'].default_value=(*face,1)
    if texture:
        tc=N('ShaderNodeTexCoord'); vm=N('ShaderNodeVectorTransform'); mp=N('ShaderNodeAttribute'); mp.attribute_type='INSTANCER'; gg=N('ShaderNodeMapping'); gg.name='PLACE'; L(tc.outputs['Object'],gg.inputs[0]); gg.inputs['Scale'].default_value=(1/12.06,1/5.10,1); t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'/assets/logo/couleurs.png',check_existing=True); t.extension='EXTEND'; L(gg.outputs[0],t.inputs[0]); L(t.outputs[0],x.inputs['B'])
    if degrade:                                                # dégradé vertical : (bas, haut, couleur du bas)
        tc=N('ShaderNodeTexCoord'); sy=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sy.inputs[0]); rr=N('ShaderNodeMapRange'); rr.inputs[1].default_value=degrade[0]; rr.inputs[2].default_value=degrade[1]; L(sy.outputs[1],rr.inputs[0]); y_=N('ShaderNodeMix'); y_.data_type='RGBA'; L(rr.outputs[0],y_.inputs['Factor']); y_.inputs['A'].default_value=(*degrade[2],1); y_.inputs['B'].default_value=(*face,1); L(y_.outputs['Result'],x.inputs['B'])
    L(x.outputs['Result'],b['Base Color']); L(x.outputs['Result'],b['Emission Color']); f=N('ShaderNodeMapRange'); f.inputs[3].default_value=emflanc; f.inputs[4].default_value=em; f.name='EMISSION'; L(r.outputs[0],f.inputs[0]); L(f.outputs[0],b['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def logo(ep=.34,verre_teinte=(.16,.24,.32),slogan=True):
    """construit le logo ; renvoie (racine, {nom: objet}, polygone du vitrage en coordonnées locales)"""
    R=_lire(); racine=lie(bpy.data.objects.new('logo',None)); C=unary_union(R['contour']).buffer(0); BL,BC=R['bleu'],R['blanc']; O={}
    et=[np.array(p) for p in etoile_logo()]; yb=max(BC,key=lambda a:a.area*(a.bounds[0]>700 and a.bounds[2]<990)); Y=yb.intersection(box(700,207.4,1000,330)); Y=max(Y.geoms,key=lambda g:g.area) if hasattr(Y,'geoms') else Y
    berry=[a for a in BC if a.bounds[1]>205 and a.bounds[3]<320 and a.bounds[2]<735]+[Y]; berry.sort(key=lambda a:a.bounds[0]); pare=[a for a in BL if a.bounds[1]>318 and a.bounds[3]<408 and a.bounds[0]>320]; pare.sort(key=lambda a:a.bounds[0]); slog=[a for a in BC if a.bounds[1]>410]; slog.sort(key=lambda a:a.bounds[0])
    cadre=max(BL,key=lambda a:(a.bounds[1]<60)*a.area); vague=[a for a in BL if a.bounds[2]<350 and a.bounds[1]>320]; bas=[a for a in BL if a.bounds[1]>395 and a.bounds[2]>1100]; reflet=[a for a in BC if 380<a.bounds[0]<400 and a.bounds[3]<200]; vagueb=[a for a in BC if a.bounds[0]<210 and 360<a.bounds[1]<380]
    u=unary_union([cadre.buffer(5.5)]+[a.buffer(13) for a in berry]); tr=[Polygon(r) for g in (u.geoms if hasattr(u,'geoms') else [u]) for r in g.interiors]; vit=max(tr,key=lambda g:g.area).buffer(-1).buffer(1)   # la zone vitrée du logo
    _matiere('logo_blanc',(.90,.94,1.),(.03,.16,.55),.62); _matiere('logo_noir',(.004,.005,.008),(.010,.035,.110),0.,rug=.10); P('logo_plaque',(.004,.005,.008),0,.10,1.); emission('logo_led',(.10,.52,1.),9.,False)
    def bleu(nom,ctr,em=.34): m=_matiere(nom,(.10,.42,.95),(.010,.060,.30),em,True,emflanc=.02); m.node_tree.nodes['PLACE'].inputs['Location'].default_value=((ctr[0]+CX/100)/12.06,1-(CY/100-ctr[1])/5.10,0); return m
    O['plaque']=_couche('logo_plaque',[C.difference(vit)],-ep,0.,MAT['logo_plaque'],racine,.02)
    v=_couche('logo_verre',[vit.buffer(1.5)],-.13,-.09,verre('logo_vitrage',verre_teinte,1.6,1.,.05),racine,.002); O['verre']=v
    def pose(nom,polys,z0,z1,mat=None,bis=.014):
        o=_couche('logo_'+nom,polys,z0,z1,mat or MAT['logo_blanc'],racine,bis)
        if mat is None and nom.split('_')[0] in('cadre','pare','vague','bas'): o.data.materials.clear(); o.data.materials.append(bleu('logo_bleu_'+nom,o['repos'],.34 if not nom.startswith('bas') else .9))
        O[nom]=o; return o
    pose('cadre',[cadre],-.02,.11); pose('vague',vague,-.02,.07); pose('vagueb',vagueb,-.02,.05); pose('bas',bas,-.10,.05); pose('reflet',reflet,-.085,-.07,bis=.002)
    for i,a in enumerate(berry): pose(f'berry_{i}',[a],-.02,.20)
    for i,a in enumerate(pare): pose(f'pare_{i}',[a],-.02,.17)
    if slogan: pose('slogan',slog,-.01,.055,bis=.006)
    E=Polygon([(x*100+862,157-y*100) for x,y in et[0]],[[(x*100+862,157-y*100) for x,y in h] for h in et[1:]]).buffer(0); mE=_matiere('logo_etoile',(.92,.97,1.),(.30,.60,1.),1.6); pose('etoile',[E],-.082,-.04,mE,.004)
    # liseré LED derrière la plaque
    g=C.buffer(4.5).simplify(.4)
    O['led']=tube('logo_led',[Polygon(vers(np.array(G.exterior.coords))) for G in (g.geoms if hasattr(g,'geoms') else [g])],-ep+.02,.024,MAT['logo_led'],racine)
    vl=Polygon(vers(np.array(vit.exterior.coords))); return racine,O,vl
def face(pos,ech,cap=0.,tang=0.):
    """matrice du logo tourné vers une caméra qui regarde vers +x (cap = rotation autour de z, en radians)"""
    M=Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1))); return Matrix.Translation(Vector(pos))@Matrix.Rotation(cap,4,'Z')@M@Matrix.Rotation(tang,4,'X')@Matrix.Scale(ech,4)
if __name__=='__main__':                                       # aperçu : python logo3d.py sortie.exr
    s=nouvelle(False); fond(); sol(); r,O,v=logo(); r.matrix_world=face((0,0,2.6),.46); reglages(540,960,24,0); c=camera(35); c.location=(-9.2,-1.6,2.2); c.rotation_quaternion=viser(c.location,(0,0,2.5)); rectangle((-6,0,7),(0,0,2.5),6,2,500,(.85,.93,1.)); rectangle((-5,5,3),(0,0,2.5),1,5,260,(.4,.68,1.)); rectangle((-5,-5,3),(0,0,2.5),1,5,260,(.4,.68,1.)); emission('arche',(.10,.45,1.),6.,False)
    for i in range(5): arche('a',MAT['arche'],2+i*3.,6.8,7.6,1.5)
    s.frame_set(0); s.render.filepath=sys.argv[1]; T=time.time(); bpy.ops.render.render(write_still=True); print('IMG',round(time.time()-T,1),'s')
