"""instants partagés par l'image et le son (sans Blender) : carte des 150 km et villes, vitrages, chiffres, rideau de l'atelier"""
import math,numpy as np
_p=lambda t,a,b:min(1.,max(0.,(t-a)/(b-a)))
# ------------------------------------------------------------------ carte
CTR=(46.8106,1.6911); KM=1/100.; RAY=150*KM                                                    # Châteauroux au centre ; 1 m de maquette = 100 km
def proj(lat,lon):
    """projection équidistante centrée sur Châteauroux : le cercle de 150 km est exact"""
    a,b=np.radians(CTR[0]),np.radians(CTR[1]); la,lo=np.radians(lat),np.radians(lon); c=np.arccos(np.clip(np.sin(a)*np.sin(la)+np.cos(a)*np.cos(la)*np.cos(lo-b),-1,1)); k=np.where(c<1e-9,1.,c/np.maximum(np.sin(c),1e-12))*6371.0088*KM; return k*np.cos(la)*np.sin(lo-b),k*(np.cos(a)*np.sin(la)-np.sin(a)*np.cos(la)*np.cos(lo-b))
VILLES=dict(Bourges=(47.0810,2.3988),Blois=(47.5861,1.3359),Tours=(47.3941,.6848),Orléans=(47.9029,1.9039),Poitiers=(46.5802,.3404),Limoges=(45.8336,1.2611),Guéret=(46.1719,1.8717),Montluçon=(46.3403,2.6033),Nevers=(46.9896,3.1590))
PV={n:tuple(float(v) for v in proj(*c)) for n,c in VILLES.items()}; T0,T1=22.42,24.00
def rayon(t):
    """rayon du cercle de lumière, en mètres de maquette"""
    if t<T0: return .001
    u=_p(t,T0,T1); return RAY*(.12+.88*(u*u*(3-2*u)*.45+.55*u))
def allume(n):
    """instant où le cercle atteint la ville"""
    d=math.hypot(*PV[n]); return float(next((q for q in np.arange(T0,T1+.01,.004) if rayon(q)>=d),T1))
ALL={n:allume(n) for n in VILLES}
# ------------------------------------------------------------------ ouverture, vitrages, chiffres, atelier
ECLATE=4.085; TRAVERSE=7.84                                                                   # la vitre fissurée éclate ; la caméra traverse le verre du logo
DEPART=dict(parebrise=10.,av_d=11.06,ar_d=11.,coin_d=11.10,lunette=12.,toit=13.)               # la vitre quitte la voiture
RETOUR=dict(parebrise=16.,av_d=16.5,ar_d=16.625,coin_d=16.75,av_g=16.5,ar_g=16.625,coin_g=16.75,lunette=17.,toit=17.5)
CHIFFRES=(18.,18.5,19.,19.5); OFFERTS=20.
RIDEAU=(27.50,28.80); VITRINE=27.95
if __name__=='__main__': print({n:(round(100*math.hypot(*PV[n])),round(t,2)) for n,t in sorted(ALL.items(),key=lambda a:a[1])})
