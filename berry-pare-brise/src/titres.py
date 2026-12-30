"""titres en volume : lettres-enseignes blanches ou bleues, flancs bleu nuit, une lettre = un objet (pour les faire arriver une par une)"""
from logo3d import *; from studio import MAT
from shapely.affinity import scale,translate
def matiere_titre(nom,haut,bas,flanc=(.010,.060,.34),em=3.2,emfl=.22):
    """face lumineuse en dégradé vertical, flancs laqués légèrement lumineux"""
    m,nt=mt.nouveau(nom); N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF'].inputs; b['Roughness'].default_value=.22; b['Coat Weight'].default_value=1.; b['Coat Roughness'].default_value=.04
    g=N('ShaderNodeNewGeometry'); vt=N('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='OBJECT'; L(g.outputs['Normal'],vt.inputs[0]); s=N('ShaderNodeSeparateXYZ'); L(vt.outputs[0],s.inputs[0]); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.55; r.inputs[2].default_value=.85; L(s.outputs[2],r.inputs[0])
    at=N('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='hauteur'; tc=N('ShaderNodeTexCoord'); y=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],y.inputs[0]); d=N('ShaderNodeMath'); d.operation='DIVIDE'; L(y.outputs[1],d.inputs[0]); L(at.outputs['Fac'],d.inputs[1]); q=N('ShaderNodeMath'); q.operation='ADD'; L(d.outputs[0],q.inputs[0]); q.inputs[1].default_value=.5
    c=N('ShaderNodeMix'); c.data_type='RGBA'; L(q.outputs[0],c.inputs['Factor']); c.inputs['A'].default_value=(*bas,1); c.inputs['B'].default_value=(*haut,1); x=N('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs['Factor']); x.inputs['A'].default_value=(*flanc,1); L(c.outputs['Result'],x.inputs['B']); L(x.outputs['Result'],b['Base Color']); L(x.outputs['Result'],b['Emission Color'])
    f=N('ShaderNodeMapRange'); f.name='FACE'; f.inputs[3].default_value=emfl; f.inputs[4].default_value=em; L(r.outputs[0],f.inputs[0]); L(f.outputs[0],b['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def eclat_titre(nom,em,emfl=None):
    f=MAT[nom].node_tree.nodes['FACE'].inputs; f[4].default_value=em
    if emfl is not None: f[3].default_value=emfl
def matieres_titres():
    matiere_titre('titre_blanc',(1.,1.,1.),(.80,.90,1.)); matiere_titre('titre_bleu',(.42,.76,1.),(.07,.36,1.),em=3.0,emfl=.18)
def vers_camera(pos,az,ech=1.,tang=0.):
    """matrice d'un titre posé en pos et tourné vers une caméra placée dans la direction az (radians)"""
    c,s=math.cos(az),math.sin(az); M=Matrix(((-s,0,c,0),(c,0,s,0),(0,1,0,0),(0,0,0,1))); return Matrix.Translation(Vector(pos))@M@Matrix.Rotation(tang,4,'X')@Matrix.Scale(ech,4)
def ligne(tx,larg,mat,prof=.16,police='montserrat-latin-900-italic',etire=1.,hmax=None,bis=.010,esp=0.):
    """une ligne de texte large de « larg » mètres : -> (racine, [lettres], hauteur) ; base de la ligne à y = 0, centrée en x, face vers +z"""
    G=glyphes(tx.replace('’',"'") if False else tx,police,etire); 
    if esp: G=[(c,translate(g,esp*(i-(len(G)-1)/2),0)) for i,(c,g) in enumerate(G)]
    x0=min(g.bounds[0] for _,g in G); x1=max(g.bounds[2] for _,g in G); k=larg/(x1-x0); M_=[g for c,g in G if c not in "ÀÂÉÈÊÎÔÛÇ,’'!-"] or [g for _,g in G]; h=max(g.bounds[3] for g in M_)*k
    if hmax and h>hmax: k*=hmax/h; h=hmax
    r=lie(bpy.data.objects.new('ligne_'+tx,None)); r['largeur']=float((x1-x0)*k); O=[]
    for i,(c,g) in enumerate(G):
        g=scale(translate(g,-(x0+x1)/2,0),k,k,origin=(0,0)); b=g.bounds; o=extrusion(f'lettre_{i}',[g],-prof/2,prof/2,mat,r,bis,.0006,centre=((b[0]+b[2])/2,h/2)); o['hauteur']=float(h); O.append(o)
    return r,O,h
def bloc(lignes,larg,mats,prof=.16,inter=.20,**k):
    """plusieurs lignes justifiées, de haut en bas ; base de la dernière à y = 0 ; -> (racine, [[lettres]], hauteur totale)"""
    r=lie(bpy.data.objects.new('bloc',None)); L=[ligne(t,larg if np.ndim(larg)==0 else larg[i],m,prof,**k) for i,(t,m) in enumerate(zip(lignes,mats))]; y=0.; R=[]
    for q,O,h in reversed(L): q.parent=r; q.location=(0,y,0); R.append(O); y+=h+inter*h
    return r,R[::-1],y-inter*L[0][2],[q for q,_,_ in L]
def mention(tx,larg,mat,prof,inter=.32,justifie=False,**k):
    """petite mention (« VOIR CONDITIONS ») sur deux lignes calées à gauche, ou justifiées (coupées au retour à la ligne, sinon après le premier mot) ; -> (racine, [lettres], hauteur) ; base à y = 0, centrée en x"""
    r=lie(bpy.data.objects.new('mention',None)); A=tx.split('\n',1) if '\n' in tx else tx.split(' ',1); q,L,h=ligne(A[-1],larg,mat,prof,**k); q.parent=r
    if len(A)<2: return r,L,h
    q0,L0,h0=ligne(A[0],larg,mat,prof,**k) if justifie else ligne(A[0],larg,mat,prof,hmax=h,**k); q0.parent=r; q0.location=((q0['largeur']-larg)/2,h*(1+inter),0); return r,L0+L,h*(1+inter)+h0
def chiffres(h,mat,prof,police='montserrat-latin-900-italic',bis=.010):
    """les dix chiffres à la hauteur h, chacun centré sur x = 0 (pour un compteur) -> [objet 0 … objet 9]"""
    R=[]; G=[glyphes(str(n),police)[0][1] for n in range(10)]; k=h/max(g.bounds[3] for g in G)
    for n,g in enumerate(G): b=g.bounds; g=scale(translate(g,-(b[0]+b[2])/2,0),k,k,origin=(0,0)); o=extrusion(f'compteur_{n}',[g],-prof/2,prof/2,mat,None,bis,.0006,centre=(0,h/2)); o['hauteur']=float(h); R.append(o)
    return R
def trace_svg(d,pas=16):
    """tracé SVG (M L H V C S Z, absolu ou relatif) -> polygone, les contours intérieurs étant des trous ; y vers le haut"""
    import re; tk=re.findall(r'[MmLlHhVvCcSsZz]|-?(?:\d+\.\d+|\.\d+|\d+)',d); C=[]; cur=[]; i=0; x=y=sx=sy=cx=cy=0.; op=None
    def n():
        nonlocal i; v=float(tk[i]); i+=1; return v
    def bez(a,b,c,e): cur.extend([tuple((1-k)**3*a[j]+3*k*(1-k)**2*b[j]+3*k*k*(1-k)*c[j]+k**3*e[j] for j in(0,1)) for k in [(q+1)/pas for q in range(pas)]])
    while i<len(tk):
        if tk[i].isalpha(): op=tk[i]; i+=1
        r=op.islower(); o=op.upper(); bx,by=(x,y) if r else (0.,0.)
        if o=='M':
            if len(cur)>2: C.append(cur)
            x,y=bx+n(),by+n(); cur=[(x,y)]; sx,sy=x,y; op='l' if r else 'L'
        elif o=='L': x,y=bx+n(),by+n(); cur.append((x,y))
        elif o=='H': x=bx+n(); cur.append((x,y))
        elif o=='V': y=by+n(); cur.append((x,y))
        elif o=='C': q=[n() for _ in range(6)]; bez((x,y),(bx+q[0],by+q[1]),(bx+q[2],by+q[3]),(bx+q[4],by+q[5])); cx,cy=bx+q[2],by+q[3]; x,y=bx+q[4],by+q[5]; continue
        elif o=='S': q=[n() for _ in range(4)]; bez((x,y),(2*x-cx,2*y-cy),(bx+q[0],by+q[1]),(bx+q[2],by+q[3])); cx,cy=bx+q[0],by+q[1]; x,y=bx+q[2],by+q[3]; continue
        elif o=='Z': C.append(cur); cur=[]; x,y=sx,sy
        cx,cy=x,y
    G=None
    for c in C: q=Polygon([(a,-b) for a,b in c]).buffer(0); G=q if G is None else G.symmetric_difference(q)
    return G
ICONES=dict(tel="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z",mail="M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z")
def icone(nom,haut,mat,parent=None,ep=.018):
    """pictogramme (tel, mail) en relief, posé sur y = 0 et centré en x -> (objet, largeur)"""
    G=trace_svg(ICONES[nom]); b=G.bounds; k=haut/(b[3]-b[1]); G=scale(translate(G,-(b[0]+b[2])/2,-b[1]),k,k,origin=(0,0)); return extrusion('icone_'+nom,list(G.geoms) if hasattr(G,'geoms') else [G],0,ep,mat,parent,.0015,.0005,centre=(0,haut/2)),(b[2]-b[0])*k
