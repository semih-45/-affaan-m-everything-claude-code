"""instants partagés par l'image et le son (sans Blender) : question du début, carte des 150 km, vitrages, offre, lieux, rideau de l'atelier"""
import math,numpy as np
_p=lambda t,a,b:min(1.,max(0.,(t-a)/(b-a)))
# ------------------------------------------------------------------ carte
CTR=(46.8106,1.6911); KM=1/100.; RAY=150*KM                                                    # Châteauroux au centre ; 1 m de maquette = 100 km
def proj(lat,lon):
    """projection équidistante centrée sur Châteauroux : le cercle de 150 km est exact"""
    a,b=np.radians(CTR[0]),np.radians(CTR[1]); la,lo=np.radians(lat),np.radians(lon); c=np.arccos(np.clip(np.sin(a)*np.sin(la)+np.cos(a)*np.cos(la)*np.cos(lo-b),-1,1)); k=np.where(c<1e-9,1.,c/np.maximum(np.sin(c),1e-12))*6371.0088*KM; return k*np.cos(la)*np.sin(lo-b),k*(np.cos(a)*np.sin(la)-np.sin(a)*np.cos(la)*np.cos(lo-b))
T0,T1=22.42,24.00
def rayon(t):
    """rayon du cercle de lumière, en mètres de maquette"""
    if t<T0: return .001
    u=_p(t,T0,T1); return RAY*(.12+.88*(u*u*(3-2*u)*.45+.55*u))
# ------------------------------------------------------------------ ouverture, vitrages, chiffres, atelier
DEBUT=2.                                                                                      # le film commence là (image 60), directement sur le logo
FISSURES=((2.035,.20),(2.5,.36),(3.,.62),(3.5,1.75))                                          # un gravillon tape le pare-brise, puis la fissure avance à chaque temps : (instant, rayon atteint en mètres)
QUESTION=(2.12,2.5,3.)                                                                        # « Besoin de » / « changer votre » / « pare-brise ? »
ECLATE=4.085; TRAVERSE=7.84                                                                   # la vitre fissurée éclate ; la caméra traverse le verre du logo
ANNONCE=(5.,5.24,5.5)                                                                         # « Bientôt » / « disponible » / « à Châteauroux »
def fissure(t):
    """rayon de la toile de fissures : elle bondit à chaque temps, puis continue d'avancer doucement"""
    r=0.
    for k,(t0,R) in enumerate(FISSURES):
        if t>=t0: d=R-(FISSURES[k-1][1] if k else 0.); r+=d*(.80*(1-(1-_p(t,t0,t0+.11))**3)+.20*_p(t,t0,FISSURES[k+1][0] if k+1<len(FISSURES) else ECLATE))
    return r
TITRE=(9.42,9.90)                                                                             # « On change » / « tout ! » (qui frappe à 10 s, sur la reprise de la musique)
DEPART=dict(parebrise=11.,av_d=12.06,ar_d=12.,coin_d=12.10,lunette=13.)                        # la vitre quitte la voiture
RETOUR=dict(lunette=16.,ar_d=16.5,av_d=16.58,coin_d=16.66,ar_g=17.,av_g=17.08,coin_g=17.16,parebrise=17.5)      # les vitrages neufs reviennent, le pare-brise en dernier ; le toit ne bouge pas
OFFRE=(18.,18.5,19.,19.5); JUSQUA=19.25; PILE=20.                                             # « franchise / offerte / + / 300 € » : un par temps ; « jusqu'à » entre deux ; « offerts » : la pile saute et retombe dessus
LIEUX=(26.,28.,30.); POSES=(27.,29.)                                                          # au travail, à domicile : début de chaque plan ; le pare-brise neuf se pose
FIN=4.                                                                                        # la scène de fin, écrite pour 26-32 s, joue 4 s plus tard
RIDEAU=(27.50+FIN,28.80+FIN); VITRINE=27.95+FIN; DUREE=36.
if __name__=='__main__': print('rayon',[(t,round(rayon(t)/KM)) for t in (22.5,23.,23.5,24.)])
