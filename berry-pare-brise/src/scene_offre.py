"""18 s -> 22 s : « 300 € » en lettres géantes, chaque signe tombe sur un temps, puis recul sur la citadine neuve
   python scene_offre.py images largeur hauteur échantillons dossier [fils]"""
from logo3d import *; from plateau import *
from logo3d import _matiere
FRAPPE=[18.,18.5,19.,19.5]; XC,ZC,CORPS=-1.75,2.52,1.60; VUE=20.                                        # position et taille des signes
G=glyphes('300€',etire=1.16); POS=[(c,G_.centroid.x*CORPS,(G_.bounds[0]*CORPS,G_.bounds[2]*CORPS)) for c,G_ in G]; HAUT=max(g.bounds[3] for _,g in G)*CORPS
def cam(t):
    ys=[(b[0]+b[1])/2 for _,_,b in POS]; zc=ZC+HAUT/2; d=2.12; X=XC+.46+d; C=[(18.0,(X,ys[0]-.26,zc-.62,XC,ys[0],zc-.03,34,-.05)),(18.36,(X-.10,ys[0]+.02,zc-.50,XC,ys[0]+.04,zc-.02,34,-.03)),(18.5,(X,ys[1]-.20,zc+.42,XC,ys[1],zc+.03,34,.05)),(18.86,(X-.10,ys[1]+.05,zc+.34,XC,ys[1]+.04,zc+.02,34,.03)),(19.0,(X,ys[2]-.20,zc-.55,XC,ys[2],zc-.03,34,-.05)),(19.36,(X-.10,ys[2]+.05,zc-.45,XC,ys[2]+.04,zc-.02,34,-.03)),(19.5,(X+.05,ys[3]-.12,zc,XC,ys[3],zc,34,.05)),(19.62,(X+.9,ys[3]*.8,zc-.12,XC,ys[3]*.7,zc-.05,34,.04)),(20.05,(7.55,.62,1.42,-.2,.02,1.98,35,.0)),(21.0,(7.35,.10,1.38,-.2,0,1.98,35,0)),(21.75,(7.15,-.32,1.36,-.2,0,1.97,35,0)),(22.0,(5.2,-.40,1.9,XC,0,2.9,35,-.05))]
    v=trajet(t,C,.1); s=max([.030*math.exp(-9*(t-b)) for b in FRAPPE if t>=b] or [0.]); d=Vector((0,s*math.sin(t*91),s*math.sin(t*79+1))); return Vector(v[:3])+d,Vector(v[3:6])+d*.3,float(v[6]),float(v[7])
def cam3(t): q=cam(t); return q[0],viser(q[0],q[1],q[3]),q[2]
if __name__=='__main__':
    a=sys.argv; IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; s=nouvelle(); dq,LUM=plateau(halo=(3.3,5.2)); hors([LUM[0]],[o for o in s.objects if o.name in('sol','disque','vitre_parebrise','vitre_lunette')],'hors_cle'); reglages(W,H,ECH,.5,int(a[6]) if len(a)>6 else 0); co=camera(35); T=temps_cles(IM); r=racine_voiture(); r.location.z=.035
    MAT['alu_clair'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55; M=Matrix(((0,0,1,XC),(1,0,0,0),(0,1,0,ZC),(0,0,0,1))); g=hasard(21)
    fa=_matiere('chiffre',(.86,.93,1.),(.008,.085,.52),.42,rug=.16,emflanc=.10,degrade=(.0,HAUT*.92,(.10,.42,.98))); emission('chiffre_led',(.10,.50,1.),8.,False); verre('eclat_or',(.75,.90,1.),1.7,1.2,.12); N=[]
    for i,(c,G_) in enumerate(G):
        from shapely.affinity import scale; Q=scale(G_,CORPS,CORPS,origin=(0,0)); v=lie(bpy.data.objects.new('signe',None)); ct=Q.centroid; o=extrusion('chiffre',[Q],0,.46,MAT['chiffre'],v,.030,.003,centre=(ct.x,0)); o.location=(0,0,.23); l=tube('chiffre_led',[Polygon(z_.exterior) for z_ in (lambda q:q.geoms if hasattr(q,'geoms') else [q])(Q.buffer(.040).simplify(.003))],-.01,.013,MAT['chiffre_led'],v); l.location=(-ct.x,0,0); t0=FRAPPE[i]; R0=M@Matrix.Translation((ct.x,0,0))
        def fn(t,t0=t0,R0=R0):
            u=p(t,t0-.17,t0); q=max(0.,t-t0); h=2.9*(1-u**2.2)+.045*math.exp(-8*q)*abs(math.sin(q*30))*(u>=1); s_=.022*math.exp(-10*q)*math.sin(q*42)*(u>=1); MM=Matrix.Translation((0,0,h+.03*math.sin((t-t0)*1.5)*(q>1)))@R0; return MM.to_translation(),MM.to_quaternion()@Quaternion((0,0,1),s_+.10*(1-u))
        animer(v,fn,T); N.append((v,t0))
        for k in range(46):                                    # éclats de verre soufflés par le choc
            z=.018+.055*g.random()**2; th=np.sort(g.random(4)*2*pi); me=bpy.data.meshes.new('e'); e=.006; P2=[(z*math.cos(q),z*math.sin(q)) for q in th]; me.from_pydata([(x,y,e) for x,y in P2]+[(x,y,-e) for x,y in P2],[],[(0,1,2,3),(7,6,5,4)]+[(4+j,4+(j+1)%4,(j+1)%4,j) for j in range(4)]); me.materials.append(MAT['eclat_or']); me.materials.append(MAT['tranche_eclat']); me.polygons.foreach_set('material_index',[0,0,1,1,1,1]); me.update(); e_=lie(bpy.data.objects.new('eclat',me)); y=POS[i][2][0]+(POS[i][2][1]-POS[i][2][0])*g.random(); c0=Vector((XC+.32*g.random(),y,ZC+.05*g.random())); V=Vector((.6+2.8*g.random(),(y-POS[i][1])*2.2+g.normal(0,.7),1.0+2.6*g.random())); ax=Vector(g.normal(size=3)).normalized(); w=3+9*g.random()
            animer(e_,lambda t,t0=t0,c0=c0,V=V,ax=ax,w=w:(lambda q:(c0+V*q+Vector((0,0,-1.5*q*q)),Quaternion(ax,w*q)))(.10*(1-math.exp(-max(0.,t-t0)/.05))+.42*max(0.,t-t0)),T); N.append((e_,t0+.17))
    ch=[o for o in s.objects if o.name.startswith('chiffre') and not o.name.startswith('chiffre_led')]; ex=bpy.data.collections['hors_cle']; [ex.objects.link(o) for o in ch]; [setattr(q.light_linking,'link_state','EXCLUDE') for q in ex.collection_objects]; e2=bpy.data.collections['hors_sol']; [e2.objects.link(o) for o in ch]; [setattr(q.light_linking,'link_state','EXCLUDE') for q in e2.collection_objects]
    LUM+= [rectangle((2.6,-3.2,4.9),(XC,0,3.2),2.4,.9,70,(.86,.94,1.),'chiffres'),rectangle((-3.4,0,4.4),(XC,0,2.6),4.5,.6,210,(.18,.50,1.),'contre')]; hors(LUM[-2:],[o for o in s.objects if o.name in('sol','disque')],'hors_sol2'); LUM.append(rectangle((6.4,1.8,2.7),(1.5,0,.7),2.6,1.1,170,(.80,.91,1.),'face')); hors(LUM[-1:],[o for o in s.objects if o.name in('sol','disque','vitre_parebrise')]+ch,'hors_face'); animer(co,lambda t:cam3(t)[:2],T); LED=MAT['led_av'].node_tree.nodes['Emission'].inputs[1]; EM=lambda m:MAT[m].node_tree.nodes['Emission'].inputs[1]
    def maj(t):
        co.data.lens=cam3(t)[2]; co.data.shift_y=-.02*lisse(p(t,19.6,20.05)); c=max([math.exp(-6.5*(t-b)) for b in FRAPPE+[20.] if t>=b] or [0.])
        for o,t0 in N:
            h=t<t0-.17
            for q in [o]+list(o.children): q.hide_render=h
        EM('chiffre_led').default_value=5.+9*c; EM('led_sol').default_value=14*(1+1.8*c); EM('led_barre').default_value=5*(1+.9*c); EM('led_barre2').default_value=7*(1+.9*c); LED.default_value=9*(1+(1.6*math.exp(-4*(t-20.)) if t>=20. else 0)); MAT['chiffre'].node_tree.nodes['EMISSION'].inputs[4].default_value=.42+.45*c
    boucle(IM,DOS,maj,refaire='refaire' in a)
