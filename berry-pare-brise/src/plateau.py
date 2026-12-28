"""plateau circulaire : disque tournant cerclé de LED, anneau lumineux au plafond, barres verticales bleues, poussières"""
from decor import *
def anneau(nom,r,z,ep,mat,n=160):
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(n-1); s.use_cyclic_u=True
    for i in range(n): a=2*pi*i/n; s.points[i].co=(r*math.cos(a),r*math.sin(a),z,1)
    c.materials.append(mat); return lie(bpy.data.objects.new(nom,c))
def hors(lampes,objets,nom='hors_sol'):
    """ces lampes n'éclairent pas ces objets (évite les taches blanches dans le sol verni)"""
    c=bpy.data.collections.new(nom); [c.objects.link(o) for o in objets]
    for q in c.collection_objects: q.light_linking.link_state='EXCLUDE'
    for l in lampes: l.light_linking.receiver_collection=c
def poussiere(n=260,zone=((-7,7),(-7,7),(.1,4.6)),graine=8,taille=(.003,.008),exclu=2.4,mat=None):
    """petites particules lumineuses en suspension : donnent la profondeur quand la caméra bouge"""
    g=hasard(graine); V=[];F=[]; k=0
    while k<n:
        q=np.array([a+(b-a)*g.random() for a,b in zone])
        if exclu and np.hypot(q[0],q[1])<exclu and q[2]<2.1: continue
        r=taille[0]+(taille[1]-taille[0])*g.random()**3; b=len(V); V+=[tuple(q+r*np.array(d)) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; F+=[(b+i,b+j,b+l) for i,j,l in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]; k+=1
    me=bpy.data.meshes.new('poussiere'); me.from_pydata(V,[],F); me.materials.append(mat or emission('poussiere',(.55,.80,1.),2.4,False)); return lie(bpy.data.objects.new('poussiere',me))
def plateau(barres=34,rayon=13.,graine=4,cle=1.,poudre=True,halo=(2.75,3.75)):
    so=sol(col=(.004,.013,.036),rug=.12); fond()
    emission('led_sol',(.10,.45,1.),14.,False); emission('led_plafond',(.62,.83,1.),7.,False); emission('led_barre',(.08,.36,1.),5.,False); emission('led_barre2',(.45,.75,1.),7.,False); P('disque_sol',(.008,.020,.048),.2,.14,.6)
    me=bpy.data.meshes.new('disque'); K=160; R=2.55; h=.035; v=[(R*math.cos(2*pi*i/K),R*math.sin(2*pi*i/K),h) for i in range(K)]+[((R+.02)*math.cos(2*pi*i/K),(R+.02)*math.sin(2*pi*i/K),.0) for i in range(K)]; me.from_pydata(v,[],[tuple(range(K))]+[(K+i,K+(i+1)%K,(i+1)%K,i) for i in range(K)]); me.materials.append(MAT['disque_sol']); dq=lie(bpy.data.objects.new('disque',me))
    anneau('led_sol',2.60,.022,.013,MAT['led_sol']); anneau('halo',halo[0],halo[1],.045,MAT['led_plafond']); g=hasard(graine)
    for i in range(barres):
        a=2*pi*(i+.35*g.random())/barres; r=rayon*(1+.35*g.random()); H=2.2+5.5*g.random()**1.5; c=bpy.data.curves.new('barre','CURVE'); c.dimensions='3D'; c.bevel_depth=.032; s=c.splines.new('POLY'); s.points.add(1); z0=.0 if g.random()<.6 else 1.+g.random(); s.points[0].co=(r*math.cos(a),r*math.sin(a),z0,1); s.points[1].co=(r*math.cos(a),r*math.sin(a),z0+H,1); c.materials.append(MAT['led_barre2' if g.random()<.28 else 'led_barre']); lie(bpy.data.objects.new('barre',c))
    L=[rectangle((.1,0,4.3),(0,0,0),4.4,1.5,330*cle,(.86,.94,1.),'cle')]
    for a,e,co in ((-58,210,(.72,.87,1.)),(62,170,(.45,.70,1.)),(150,190,(.35,.62,1.)),(-140,190,(.55,.78,1.))): b=math.radians(a); L.append(rectangle((5.6*math.cos(b),5.6*math.sin(b),1.75),(0,0,.7),.5,3.4,e*cle,co,'cote'))
    hors(L,[so,dq]); s2=rectangle((0,0,5.2),(0,0,0),7,7,55*cle,(.30,.60,1.),'sol_doux',0.); L.append(s2)
    L.append(point((-.15,0,1.22),7,(.80,.90,1.),.18,'habitacle')); 
    if poudre: poussiere()
    return dq,L
def racine_voiture(nom='voiture'):
    """rattache toute la citadine à un point : déplacer/tourner/mettre à l'échelle ce point déplace la voiture entière"""
    r=lie(bpy.data.objects.new(nom,None))
    for o in list(bpy.context.scene.objects):
        if o.parent is None and o is not r and o.users_collection and o.users_collection[0].name=='citadine': o.parent=r
    return r
