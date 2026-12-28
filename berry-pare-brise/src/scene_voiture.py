"""8 s -> 18 s : la citadine apparaît, ses vitrages s'envolent un par un, puis des vitrages neufs se remettent en place
   python scene_voiture.py images largeur hauteur échantillons dossier [fils]"""
import sys; from plateau import *; import verre_brise as vb
a=sys.argv; PRINCIPAL=__name__=='__main__'
# ------------------------------------------------------------------ chorégraphie (secondes)
DEP=dict(parebrise=10.,av_d=11.,ar_d=11.125,custode_d=11.25,av_g=11.0,ar_g=11.125,custode_g=11.25,lunette=12.,toit=13.,retro_d=13.5,retro_g=13.5)
RET=dict(parebrise=16.,av_d=16.5,ar_d=16.625,custode_d=16.75,av_g=16.5,ar_g=16.625,custode_g=16.75,lunette=17.,toit=17.5,retro_d=17.75,retro_g=17.75)
VERS=dict(parebrise=(.50,0,.52),toit=(0,0,.80),lunette=(-.66,0,.40),av_d=(.26,-.86,.44),av_g=(.26,.86,.44),ar_d=(-.04,-.96,.47),ar_g=(-.04,.96,.47),custode_d=(-.42,-.86,.45),custode_g=(-.42,.86,.45),retro_d=(-.34,-.20,.05),retro_g=(-.34,.20,.05))   # sortie
LOIN=dict(parebrise=(.92,0,.74),toit=(-.05,0,1.20),lunette=(-.95,0,.66),av_d=(.46,-.98,.62),av_g=(.46,.98,.62),ar_d=(-.04,-1.10,.66),ar_g=(-.04,1.10,.66),custode_d=(-.62,-.98,.62),custode_g=(-.62,.98,.62),retro_d=(-.10,-.52,.36),retro_g=(-.10,.52,.36))  # grande vue éclatée
DECAL=-.075; ECLATE=(13.72,14.02); AX=dict(parebrise=(0,1,0),toit=(1,0,0),lunette=(0,1,0)); NEUF=15.25                    # instant où le pare-brise se retourne, neuf
def ecart(n,t):
    """éloignement (0 = en place, 1 = sorti) : départ sec, flottement, retour accéléré"""
    t0,t1=DEP[n],RET[n]
    if t<t0 or t>=t1: return 0.
    o=ressort(t-t0,1.25,.62)*(1+.05*math.sin((t-t0)*1.7)); r=p(t,t1-.42,t1); return o*(1-r**3.2)
def vecteur(n,t): k=e_io(p(t,*ECLATE)); k=k if t<ECLATE[1] else 1+.06*math.sin(min(1.,(t-ECLATE[1])/1.6)*pi); return Vector(VERS[n]).lerp(Vector(LOIN[n]),k)
def piece(n):
    o=bpy.data.objects['vitre_'+n]; c=Vector(o['centre']); g=hasard(sum(map(ord,n))); ax=Vector(AX.get(n,(0,0,1))); s=-1 if n.endswith('_d') else 1; ph=g.random()*6
    def fn(t):
        k=ecart(n,t); q=Quaternion((1,0,0,0))
        if k>0:
            u=t-DEP[n]; fl=k*(.10*math.sin(u*1.3+ph)); q=Quaternion(ax,(fl+(.16*k if n=='parebrise' else -.16*k if n=='lunette' else .10*s*k)))@Quaternion((1,0,0),.07*k*math.sin(u*1.05+ph))
            if n=='parebrise': q=Quaternion((0,1,0),-2*pi*lisse(p(t,NEUF-.45,NEUF+.45)))@q
            inc=lisse(p(t,13.75,14.3))*(1-lisse(p(t,RET[n]-.75,RET[n]-.1)))
            if n=='toit' and inc>0: ca=cam(t)[0]; h=Vector((ca.x,ca.y,0)).normalized(); q=Quaternion(Vector((0,0,1)).cross(h),.42*inc)@q
        return c+vecteur(n,t)*k+Vector((0,0,.02*k*math.sin(t*2+ph))),q
    return o,fn
def cam(t):
    """un angle par vitrage, arrivée rapide sur chaque temps puis glissé lent (azimut, distance, hauteur, cible, focale, roulis)"""
    C=[(8.0,(-21,2.62,.56,1.62,-.50,.67,40,0)),(8.62,(-14,2.86,.60,1.62,-.34,.67,38,.02)),(9.0,(-12,3.35,.60,1.3,-.12,.70,35,.03)),(9.38,(-33,6.3,1.02,.15,0,.74,35,0)),(9.8,(-35,6.4,1.15,.12,0,.80,35,0)),
       (10.0,(-30,4.75,1.72,.62,0,1.10,35,-.03)),(10.72,(-38,4.50,1.80,.68,0,1.24,35,-.01)),(11.0,(-66,5.05,2.05,-.02,-.55,1.12,35,.03)),(11.72,(-80,4.90,2.15,-.06,-.60,1.16,35,.0)),
       (12.0,(-152,4.85,1.62,-1.05,0,1.00,35,-.02)),(12.72,(-163,4.72,1.72,-1.12,0,1.08,35,0)),(13.0,(-194,5.35,2.95,-.18,0,1.10,35,.03)),(13.68,(-206,5.65,3.15,-.18,0,1.18,35,.01)),
       (14.05,(-232,7.3,4.15,0,0,1.30,35,0)),(15.0,(-268,7.5,4.05,0,0,1.32,35,0)),(15.85,(-304,7.1,3.2,.05,0,1.18,35,0)),(16.5,(-317,6.5,2.2,.08,0,.98,35,0)),(17.5,(-329,6.0,1.45,.1,0,.82,35,0)),(18.0,(-333,5.4,1.15,.2,0,.78,35,0))]
    v=trajet(t,C,.15); b=math.radians(v[0]); q=v[7]; return Vector((v[1]*math.cos(b),v[1]*math.sin(b),v[2])),Vector((v[3],v[4],v[5])),v[6],q
def cam3(t): q=cam(t); return q[0],viser(q[0],q[1],q[3]),q[2]
BATT=[10,11,12,13,16,16.5,17,17.5]
def coup(t,L,k=7.): return max([math.exp(-k*(t-b)) for b in L if t>=b] or [0.])
if __name__=='__main__':
    IM=lire_images(a[1]); W,H,ECH,DOS=int(a[2]),int(a[3]),int(a[4]),a[5]; FILS=int(a[6]) if len(a)>6 else 0; s=nouvelle(); dq,LUM=plateau(); hors([LUM[0]],[o for o in s.objects if o.name in('sol','disque','vitre_parebrise','vitre_lunette')],'hors_cle'); MAT['alu_clair'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55; MAT['jante_noire'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.04,.05,.07,1); reglages(W,H,ECH,.5,FILS); co=camera(35); co.data.shift_y=DECAL; T=temps_cles(IM); [setattr(o,'visible_shadow',False) for o in s.objects if o.name.startswith('phare_glace')]
    for o in [o for o in s.objects if o.parent is None and (o.users_collection and o.users_collection[0].name=='citadine')]: o.location.z+=.035
    PCS=[piece(n) for n in DEP]
    # impact sur l'ancien pare-brise
    cad=vb.cadre('parebrise'); z=vb.contour2d('parebrise',cad); FI=vb.etoile_et_fissures(cad,(-.24,.06),.17,3,7,z)
    for o,fn in PCS: animer(o,lambda t,fn=fn:(fn(t)[0]+Vector((0,0,.035)),fn(t)[1]),T)
    pb=dict((o.name,fn) for o,fn in PCS)['vitre_parebrise']
    for o in FI: animer(o,lambda t:(pb(t)[0]+Vector((0,0,.035)),pb(t)[1]),T)
    animer(co,lambda t:cam3(t)[:2],T); LED=MAT['led_av'].node_tree.nodes['Emission'].inputs[1]; SO=MAT['led_sol'].node_tree.nodes['Emission'].inputs[1]; TR=MAT['tranche'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e0=[l.data.energy for l in LUM]; None; B1,B2,PF=[MAT[n].node_tree.nodes['Emission'].inputs[1] for n in('led_barre','led_barre2','led_plafond')]
    def maj(t):
        co.data.lens=cam3(t)[2]; al=p(t,8.0,8.9); c=coup(t,BATT)
        LED.default_value=9.*(0 if t<8.06 else 1.6*math.exp(-6*(t-8.06))+1 if not .16<t-8.06<.24 else .15); SO.default_value=14*(.25+.75*lisse(p(t,8.2,8.9)))*(1+1.6*c); TR.default_value=.55+3.2*c+2.9*p(t,9.95,10.3)*(1-p(t,17.4,17.9)); PF.default_value=7*lisse(p(t,8.25,8.8))*(1-.42*lisse(p(t,13.75,14.15))*(1-lisse(p(t,16.2,16.8)))); k=lisse(p(t,8.3,9.2)); B1.default_value=5*k*(1+.7*c); B2.default_value=7*k*(1+.7*c)
        for l,e in zip(LUM,e0): l.data.energy=e*(.06+.94*lisse(p(t,8.2,9.0)))
        for m in('verre','verre_sombre','verre_toit'): MAT[m].node_tree.nodes['LUEUR'].outputs[0].default_value=.05+(.17+.13*lisse(p(t,10.9,11.1))*(1-lisse(p(t,11.8,12.1))))*lisse(p(t,9.9,10.4))*(1-p(t,17.4,18))
        for o in FI: o.hide_render=t>=NEUF
    boucle(IM,DOS,maj,refaire='refaire' in a)
