"""0 s -> 8 s : à bord de la citadine, un gravillon frappe le pare-brise, la fissure court, la caméra traverse la vitre
   qui éclate, le logo s'assemble au milieu des éclats, puis la caméra replonge à travers le pare-brise du logo
   python scene_ouverture.py images largeur hauteur échantillons dossier [fils]"""
from logo3d import *; from plateau import poussiere,hors; import verre_brise as vb
CHOC,FELE,ELAN,BRIS=1.,2.,3.,4.; IMPACT=(-.24,.06); XL,ZL,EL=9.6,2.95,.445; PLONGE,SORTIE=7.15,8.0      # logo : distance, hauteur, échelle
# ------------------------------------------------------------------ vitesse du tunnel (m/s), intégrée en distance
VIT=[(0,10.),(.62,10.),(.82,1.3),(1.35,1.1),(1.62,9.),(1.80,9.),(1.96,1.6),(2.55,1.5),(2.9,8.),(3.3,13.),(3.9,30.),(4.02,3.),(4.6,.8),(5.2,0.),(9,0)]
_t=np.arange(0,9.001,1/600.); _v=np.interp(_t,[a for a,_ in VIT],[b for _,b in VIT]); _d=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2)/600.]); dist=lambda t:float(np.interp(t,_t,_d))
# ------------------------------------------------------------------ caméra
TROU=Vector((XL-.0,-ETOILE[0]*EL,ZL+ETOILE[1]*EL))
def cam(t):
    C=[(0,(.02,.085,1.085,.9,.02,1.215,14.5)),(.9,(.11,.065,1.09,.9,-.06,1.225,14.5)),(1.12,(.135,.040,1.095,.8,-.15,1.225,14.8)),(2.0,(.175,.01,1.10,.8,-.18,1.225,15.)),(2.9,(.215,-.01,1.105,.8,-.19,1.225,15.)),(3.35,(.17,-.03,1.11,.9,-.18,1.23,14.)),(3.75,(.27,-.10,1.15,1.5,-.20,1.26,14.)),(4.0,(.52,-.16,1.205,2.6,-.12,1.36,16.5)),(4.16,(1.25,-.16,1.30,4.2,-.06,1.65,19.)),(4.5,(1.95,-.02,1.52,XL,0,2.45,22.)),(5.0,(2.40,.34,1.72,XL,.02,2.66,24.)),(5.75,(2.80,.62,1.92,XL,.02,2.74,24.6)),(6.6,(3.10,.10,2.12,XL,0,2.78,25.)),(PLONGE,(3.40,-.42,2.30,XL,-.10,2.84,25.5)),(7.6,(5.3,-.95,2.95,XL,TROU.y*.8,TROU.z,24.)),(SORTIE,(XL-.30,TROU.y,TROU.z,XL+2,TROU.y,TROU.z,20.)),(8.1,(XL+1.4,TROU.y,TROU.z,XL+4,TROU.y,TROU.z,20.))]
    v=trajet(t,C,.0); r=.035*math.sin(t*1.1)+cles(t,[(3.4,0.),(4.0,.10),(4.7,-.05),(5.6,0.)])
    s=max([a*math.exp(-9*(t-b)) for a,b in((.012,CHOC),(.010,FELE),(.030,BRIS)) if t>=b] or [0.]); sec=Vector((0,s*math.sin(t*97),s*math.sin(t*83+1)))+Vector((0,1,.7))*.0016*math.sin(t*41)*(t<4)+Vector((0,.6,1))*.004*p(t,3.1,4.)*math.sin(t*71)*(t<4)
    return Vector(v[:3])+sec*(1 if t<4 else 2.),Vector(v[3:6])+sec*.4,float(v[6]),float(r)
def cam3(t): q=cam(t); return q[0],viser(q[0],q[1],q[3]),q[2]
# ------------------------------------------------------------------ temps ralenti des éclats (secondes vécues par le verre)
def ralenti(t,t0): u=max(0.,t-t0); return .085*(1-math.exp(-u/.05))+.135*u
def construire(T):
    """met tout en scène ; T = temps des clés (images)"""
    g=hasard(11); s=nouvelle(); so=sol(col=(.004,.012,.034),rug=.10,taille=900); fond((.003,.010,.030),(.006,.020,.058)); co=camera(18); I={}
    [setattr(o,'hide_render',True) for o in s.objects if o.name.startswith(('siege_g_tete','siege_d_tete','roue','retro_coque','plaque','embleme'))]
    # tunnel de portiques
    emission('arc_a',(.06,.36,1.),7.,False); emission('arc_b',(.55,.80,1.),8.,False); tun=lie(bpy.data.objects.new('tunnel',None))
    for k in range(-3,74): o=arche('arche',MAT['arc_b' if k%4==0 else 'arc_a'],k*4.2+1.2,6.9,7.4,1.6,.034 if k%4==0 else .026); o.parent=tun
    emission('bout',(.42,.72,1.),1.9,False); me=bpy.data.meshes.new('bout'); me.from_pydata([(0,-3.45,0),(0,3.45,0),(0,3.45,7.4),(0,-3.45,7.4)],[],[(0,1,2,3)]); me.materials.append(MAT['bout']); o=lie(bpy.data.objects.new('bout',me)); o.location=(73*4.2+1.4,0,0); o.parent=tun      # lumière au bout du tunnel
    animer(tun,lambda t:(Vector((-dist(t),0,0)),Quaternion()),T)
    from citadine import par_sdf,boite
    par_sdf('retro_int',lambda x,y,z:boite(x,y,z,0,0,0,.016,.118,.034,.015),((-.03,.03),(-.14,.14),(-.05,.05)),.006,MAT['noir']).matrix_world=Matrix.Translation((.345,0,1.375))@Matrix.Rotation(-.10,4,'Y'); I['retro_int']=[bpy.data.objects['retro_int']]
    me=bpy.data.meshes.new('retro_glace'); K=40; v_=[]
    for i in range(K): q=2*pi*i/K; v_.append((0,math.copysign(abs(math.cos(q))**.4,math.cos(q))*.108,math.copysign(abs(math.sin(q))**.4,math.sin(q))*.026))
    me.from_pydata(v_,[],[tuple(range(K))[::-1]]); me.materials.append(MAT['miroir']); o=lie(bpy.data.objects.new('retro_glace',me)); o.matrix_world=Matrix.Translation((.345,0,1.375))@Matrix.Rotation(-.10,4,'Y')@Matrix.Translation((-.0165,0,0)); I['retro_int'].append(o)
    t_=[n for n in MAT['ecran'].node_tree.nodes if n.type=='TEX_IMAGE'][0]; I['ecran']=(t_,t_.image,[bpy.data.images.load(D+f'/assets/{n}.png') for n in('ecran_impact','ecran_fissure')])
    # lumières : habitacle, capot, logo
    LI=[rectangle((-.9,.0,1.45),(.8,0,.9),.9,.35,9,(.60,.80,1.),'interieur'),rectangle((.55,-1.6,1.9),(.55,0,.95),1.6,.5,26,(.25,.55,1.),'bord'),rectangle((.55,1.6,1.9),(.55,0,.95),1.6,.5,26,(.25,.55,1.),'bord'),rectangle((3.2,0,4.6),(1.2,0,.9),2.6,1.6,120,(.55,.78,1.),'capot')]
    LL=[rectangle((XL-6.5,2.6,6.3),(XL,0,ZL),4.5,1.6,560,(.86,.94,1.),'logo_cle'),rectangle((XL-3.6,-5.2,3.2),(XL,0,ZL),1.,4.5,300,(.35,.64,1.),'logo_cote'),rectangle((XL-3.6,5.2,3.2),(XL,0,ZL),1.,4.5,200,(.35,.64,1.),'logo_cote')]; hors(LL+LI,[so])
    hors([LI[0]],[so]+I['retro_int'],'hors_interieur')
    # pare-brise, fissures, gravillon
    cad=vb.cadre('parebrise'); zone=vb.contour2d('parebrise',cad); FI=vb.etoile_et_fissures(cad,IMPACT,.17,3,7,zone); pt=Vector(vb.sur_vitre(np.array([IMPACT]),cad)[0]); I['point']=pt; I['fissures']=FI
    P('caillou',(.30,.32,.36),0,.7,em=.02); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.030); ca=bpy.context.object; ca.data.materials.append(MAT['caillou'])
    for v in ca.data.vertices: v.co*=1+.32*(math.sin(v.co.x*190+1)*math.sin(v.co.y*160+2)*math.sin(v.co.z*210)); v.co.z*=.75
    def caillou(t):
        k=CHOC-t; n=Vector((.80,-.10,.32)).normalized()
        if k>0: return pt+n*(k*7.5+.03)+Vector((0,0,-1.1*k*k)),Quaternion((.3,.8,.5),t*13)
        return pt+Vector((.55,-.50,.75))*(-k*1.1)+n*.03+Vector((0,0,-.6*k*k)),Quaternion((.3,.8,.5),t*9)
    animer(ca,caillou,T); I['caillou']=ca
    # poudre de verre à l'impact et à la rupture
    EC=vb.eclats(cad,zone,IMPACT); TC=np.arange(BRIS-.03,8.12,1/IPS); CC=np.array([cam(t)[0] for t in TC]); I['eclats']=[]     # caméra sur tout le film : même trajectoire dans tous les lots
    for ob,c0,c2,r,ai in EC:
        d2=np.array([-(c2-np.array(IMPACT))[0]*0+(c2-np.array(IMPACT))[0],(c2-np.array(IMPACT))[1]]); n=np.linalg.norm(d2)+1e-6; ra=d2/n; petit=1/(1+ai/.0012); t0=BRIS-.02+r*.045; vx=4.5+5.5*g.random()+5*petit*g.random()-1.6*r; vr=(1.1+2.6*g.random())*(.35+min(1.,n/.30)); vy=ra[0]*vr+g.normal(0,.5); vz=ra[1]*vr*.8+.55+g.normal(0,.55); axe=Vector(g.normal(size=3)).normalized(); w=(2.+9*g.random())*(.6+petit); c0=Vector(c0)
        f_=lambda t,t0=t0,c0=c0,vx=vx,vy=vy,vz=vz:(lambda q:c0+Vector((vx*q,vy*q,vz*q-1.6*q*q)))(ralenti(t,t0))
        u=np.maximum(0,TC-t0); q_=.085*(1-np.exp(-u/.05))+.135*u
        for _ in range(14):                                     # écarte les éclats qui passeraient dans l'objectif
            d=np.linalg.norm(np.array(c0)+np.stack([vx*q_,vy*q_,vz*q_-1.6*q_*q_],1)-CC,axis=1); m=int(d.argmin())
            if d[m]>.17+.5*math.sqrt(ai): break
            vy+=.45*(1 if c0.y-CC[m][1]+vy*.05>0 else -1); vz+=.22*(1 if c0.z-CC[m][2]>0 else -1); f_=lambda t,t0=t0,c0=c0,vx=vx,vy=vy,vz=vz:(lambda q:c0+Vector((vx*q,vy*q,vz*q-1.6*q*q)))(ralenti(t,t0))
        animer(ob,lambda t,f_=f_,axe=axe,w=w,t0=t0:(f_(t),Quaternion(axe,w*ralenti(t,t0))),T); I['eclats'].append(ob)
    # logo : chaque élément arrive de derrière la caméra et se plaque sur un temps
    ra,O,vit=logo(); ra.matrix_world=face((XL,0,ZL),EL); N=dict(plaque=(4.80,0,0,0),verre=(4.5,-3,2.5,9),cadre=(4.5,-3,2.5,9),reflet=(4.62,3,2,8),vague=(5.0,-4,-1,9),vagueb=(5.0,-4,-1,9),bas=(5.40,0,-3,-7),slogan=(5.5,0,-2.4,8),etoile=(5.5,1.2,1.,10),led=(5.5,0,0,-1.2)); I['logo']=O; I['racine']=ra; I['arrivee']={}
    nb=sum(k.startswith('berry') for k in O); np_=sum(k.startswith('pare') for k in O)
    for k in O:
        if k.startswith('berry'): i=int(k.split('_')[1]); N[k]=(4.5+.0*i,(i-2)*1.1,1.6,12.5+1.1*i)
        if k.startswith('pare'): i=int(k.split('_')[1]); N[k]=(5.0,(i-4.5)*.8,-1.8,12.5+.8*i)
        t1,dx,dy,dz=N[k]; dur=.34 if dz>0 else .30; o=O[k]; r0=Vector(o['repos']); I['arrivee'][k]=t1-dur; tour_=(.5 if k.startswith(('berry','pare')) else .0)*(1 if sum(map(ord,k))%2 else -1)
        def fn(t,t1=t1,dur=dur,r0=r0,d=Vector((dx,dy,dz)),tour_=tour_): u=p(t,t1-dur,t1); e=u**1.7 if d.z>0 else e_out(u,3); q=max(0.,t-t1); z=-.10*math.exp(-9*q)*math.sin(q*34) if u>=1 and d.z>0 else 0.; return r0+d*(1-e)+Vector((0,0,z)),Quaternion((0,1,0),tour_*(1-e))
        if k=='plaque': fn=lambda t,r0=r0:(r0,Quaternion(),(max(.01,e_out(p(t,4.44,4.80),4)),1.,1.)); I['arrivee'][k]=4.46
        animer(o,fn,T)
    hors([LL[0]],[so,O['plaque'],O['verre']],'hors_cle')
    # vitrage du logo : éclate quand la caméra le traverse
    M=ra.matrix_world.copy(); nr=np.array((M.to_3x3()@Vector((0,0,1))).normalized()); 
    def pose(q): v=np.array([M@Vector((a,b,-.09)) for a,b in q]); return v,nr
    E2=vb.eclats(None,vit.buffer(.0),ETOILE,graine=9,r0=.16,crois=1.55,n0=8,ep=.02,pose=pose,ech=4.6); I['eclats2']=[]
    for ob,c0,c2,r,ai in E2:
        d2=c2-np.array(ETOILE); n=np.linalg.norm(d2)+1e-6; ra2=d2/n; t0=SORTIE-.20+r*.012; vx=2.+4*g.random(); vr=2.+3.2*g.random(); vy,vz=-ra2[0]*vr+g.normal(0,.4),ra2[1]*vr+g.normal(0,.4); axe=Vector(g.normal(size=3)).normalized(); w=3+8*g.random(); c0=Vector(c0)
        animer(ob,lambda t,t0=t0,c0=c0,vx=vx,vy=vy,vz=vz,axe=axe,w=w:(lambda q:(c0+Vector((vx*q,vy*q,vz*q)),Quaternion(axe,w*q)))(.55*max(0.,t-t0)),T); I['eclats2'].append(ob)
    poussiere(420,((-1,20),(-5,5),(.1,7.)),6,(.004,.011),0.); I['pous']=bpy.data.objects['poussiere']; animer(co,lambda t:cam3(t)[:2],T); I['cam']=co; I['lumieres']=(LI,[l.data.energy for l in LI],LL,[l.data.energy for l in LL]); return s,I
if __name__=='__main__':
    a=sys.argv; IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; reg=lambda:reglages(W,H,ECH,.5,int(a[6]) if len(a)>6 else 0); s,I=construire(temps_cles(IM)); reg(); co=I['cam']; O=I['logo']; vp=bpy.data.objects['vitre_parebrise']; FI=I['fissures']; av=lambda o:o.data.materials[0].node_tree.nodes['AVANCE'].outputs[0]; EM=lambda m:MAT[m].node_tree.nodes['Emission'].inputs[1]
    voit=[o for o in s.objects if o.users_collection and o.users_collection[0].name=='citadine']; det={o.name:o.hide_render for o in voit}
    def maj(t):
        co.data.lens=cam3(t)[2]; et,fi,lo=FI; av(et).default_value=1.05*e_out(p(t,CHOC-.01,CHOC+.07)); av(fi).default_value=1.05*e_out(p(t,CHOC,CHOC+.30))*(.55 if t<FELE else 1); av(lo).default_value=1.05*e_out(p(t,FELE-.01,FELE+.55),2)
        te,i0,ie=I['ecran']; te.image=i0 if t<CHOC+.06 else ie[0] if t<FELE+.06 else ie[1]; [setattr(o,'hide_render',t>=BRIS-.001) for o in I['retro_int']]
        cas=t>=BRIS-.001; vp.hide_render=cas; [setattr(o,'hide_render',cas or t<CHOC-.02) for o in FI]; [setattr(o,'hide_render',not cas or t>7.4) for o in I['eclats']]; I['caillou'].hide_render=not(.45<t<1.7)
        for o in voit: o.hide_render=det[o.name] or (t>5.2) or (o.name=='vitre_parebrise' and cas)
        for k,o in O.items(): o.hide_render=t<I['arrivee'][k]-.02 or (k in('verre',) and t>=SORTIE-.21) or (k in('etoile','reflet') and t>=SORTIE-.12)
        [setattr(o,'hide_render',t<SORTIE-.21) for o in I['eclats2']]; I['pous'].hide_render=t<BRIS
        c=max([math.exp(-6*(t-b)) for b in(4.,4.5,5.,5.5) if t>=b] or [0.]); k=lisse(p(t,4.0,5.0)); EM('arc_a').default_value=7*(1-.45*k)+9*c*k; EM('arc_b').default_value=8*(1-.35*k)+9*c*k; EM('logo_led').default_value=0 if t<5.44 else 6.5*(.15 if .06<t-5.44<.12 else 1)+8*math.exp(-6*(t-5.5))
        LI,e0,LL,e1=I['lumieres']; [setattr(l.data,'energy',e*(1 if t<4.3 else 0.)) for l,e in zip(LI,e0)]; [setattr(l.data,'energy',e*lisse(p(t,4.1,4.9))) for l,e in zip(LL,e1)]
        MAT['logo_etoile'].node_tree.nodes['EMISSION'].inputs[4].default_value=1.6+7*math.exp(-5*max(0,t-5.5))*(t>=5.5)+5*p(t,7.2,8.)**2
    boucle(IM,DOS,maj,refaire='refaire' in a)
