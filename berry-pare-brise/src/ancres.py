"""positions à l'écran des vitrages et des villes, image par image, pour y accrocher les étiquettes -> donnees/ancres.json"""
import sys; A=sys.argv; sys.argv=['x']; from decor import *; import scene_voiture as sv,scene_carte as sc
nouvelle(); H=Vector((0,0,.035)); R={}
PC={n:sv.piece(n)[1] for n in('parebrise','av_d','ar_d','custode_d','lunette','toit','retro_d','retro_g')}; os.makedirs(D+'/donnees',exist_ok=True); tmp=D+'/donnees/_a.json'
v=projections(sv.cam3,{n:(lambda t,f=f:f(t)[0]+H) for n,f in PC.items()},range(240,541),tmp,decal=sv.DECAL)
anc={n:(lambda t,q=q:Vector((q[0],q[1],.13))) for n,q in sc.PV.items()}; anc['centre']=lambda t:Vector((0,0,.9)); anc['rayon']=lambda t:Vector((.80*math.cos(sc.angle(t)),.80*math.sin(sc.angle(t)),.12)); anc['auto']=lambda t:Vector((sc.RAY*math.cos(sc.angle(t)),sc.RAY*math.sin(sc.angle(t)),.12))
c=projections(sc.cam3,anc,range(660,781),tmp,decal=sc.DECAL); os.remove(tmp); json.dump(dict(voiture=v,carte=c,villes={k:round(x,3) for k,x in sc.ALL.items()},avance={i:sc.avance(i/30) for i in range(660,781)}),open(D+'/donnees/ancres.json','w')); print('ancres ok',{k:round(x,2) for k,x in sc.ALL.items()})
