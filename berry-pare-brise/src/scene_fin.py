"""26 s -> 32 s : écran de fin, logo en enseigne au-dessus de la citadine sur le plateau tournant
   python scene_fin.py images largeur hauteur échantillons dossier [fils]"""
from logo3d import *; from plateau import *
DEB,COUP1,COUP2=26.,28.,30.; DECAL=-.095; EL=.405; ZL=2.94; XL=-1.15
def cam(t):
    C=[(25.95,(4.4,.9,1.75,-.6,0,2.2,33,.10)),(26.42,(8.15,.95,1.62,-.35,.0,1.62,35,.0)),(28.0,(8.45,.42,1.58,-.35,0,1.60,35,0)),(30.0,(8.55,-.12,1.55,-.35,0,1.60,35,0)),(32.1,(8.45,-.60,1.53,-.35,0,1.60,35,0))]
    v=trajet(t,C,.1); s=max([a*math.exp(-9*(t-b)) for a,b in((.02,26.),(.012,28.),(.018,30.)) if t>=b] or [0.]); d=Vector((0,s*math.sin(t*91),s*math.sin(t*79+1))); return Vector(v[:3])+d,Vector(v[3:6])+d*.3,float(v[6]),float(v[7])
def cam3(t): q=cam(t); return q[0],viser(q[0],q[1],q[3]),q[2]
lacet=lambda t:math.radians(-50+34*(t-26)/6+16*e_out(p(t,26,27.2)))                               # la voiture tourne lentement avec le plateau
if __name__=='__main__':
    a=sys.argv; IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; s=nouvelle(); dq,LUM=plateau(halo=(3.4,5.3)); hors([LUM[0]],[o for o in s.objects if o.name in('sol','disque','vitre_parebrise','vitre_lunette')],'hors_cle'); reglages(W,H,ECH,.5,int(a[6]) if len(a)>6 else 0); co=camera(35); co.data.shift_y=DECAL; T=temps_cles(IM); r=racine_voiture(); MAT['alu_clair'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55
    animer(r,lambda t:(Vector((.15,0,.035)),Quaternion((0,0,1),lacet(t))),T); ra,O,vit=logo(); M0=face((0,0,0),1.).to_quaternion(); demi=Quaternion((0,0,1),pi)
    def pose_logo(t): u=rebond(p(t,26.0,26.34),1.1); return Vector((XL,0,ZL+.018*math.sin(t*1.6)+1.8*(1-u))),Quaternion((0,0,1),.10*math.sin((t-26)*.55)+.9*(1-u))@demi@M0,EL
    animer(ra,pose_logo,T,True)
    LUM+=[rectangle((3.2,-3.4,5.6),(XL,0,ZL),2.6,.7,46,(.88,.95,1.),'enseigne'),rectangle((6.2,2.4,2.9),(1.2,0,.7),2.8,1.2,170,(.80,.91,1.),'face')]; hors(LUM[-2:-1],[o for o in s.objects if o.name in('sol','disque')],'hors_sol2'); hors(LUM[-1:],[o for o in s.objects if o.name in('sol','disque','vitre_parebrise')]+list(O.values()),'hors_face'); animer(co,lambda t:cam3(t)[:2],T); EM=lambda m:MAT[m].node_tree.nodes['Emission'].inputs[1]
    for n in('hors_cle','hors_sol','hors_balai'):
        c_=bpy.data.collections.get(n) or bpy.data.collections.new(n); [c_.objects.link(o) for o in O.values() if o.name not in c_.objects]; [setattr(q.light_linking,'link_state','EXCLUDE') for q in c_.collection_objects]
    c_=bpy.data.collections['hors_balai']; b_=MAT['logo_plaque'].node_tree.nodes['Principled BSDF'].inputs; b_['Roughness'].default_value=.32; b_['Coat Weight'].default_value=.25; b_['Specular IOR Level'].default_value=.25
    # reflet qui balaie la carrosserie
    bal=rectangle((3.2,-4.2,2.6),(0,0,.8),.35,3.2,0.,(.85,.94,1.),'balayage'); [c_.objects.link(o) for o in s.objects if o.name in('sol','disque')]; [setattr(q.light_linking,'link_state','EXCLUDE') for q in c_.collection_objects]; bal.light_linking.receiver_collection=c_; animer(bal,lambda t:(Vector((4.2,-5+10*((t-26.3)%2.)/1.1,2.4)),viser((4.2,-5+10*((t-26.3)%2.)/1.1,2.4),(0,0,.8))),T)
    def maj(t):
        co.data.lens=cam3(t)[2]; c=max([math.exp(-6*(t-b)) for b in(26.,27.,28.,29.,30.) if t>=b] or [0.]); al=lisse(p(t,25.95,26.3)); EM('led_sol').default_value=14*(1+1.2*c); EM('led_barre').default_value=5*(1+.6*c); EM('led_barre2').default_value=7*(1+.6*c); EM('logo_led').default_value=3.2+5*c; EM('led_av').default_value=9*(1+1.2*math.exp(-4*max(0,t-26.))*(t>=26)+1.4*math.exp(-6*max(0,t-30.))*(t>=30)); f=((t-26.3)%2.)/1.1; bal.data.energy=420*math.sin(pi*clamp(f))**2 if f<1 else 0.
        MAT['logo_etoile'].node_tree.nodes['EMISSION'].inputs[4].default_value=1.6+5*c
    boucle(IM,DOS,maj,refaire='refaire' in a)
