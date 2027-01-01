"""recolle une zone recalculée sur des images déjà faites, avec un bord fondu : utile quand seul un texte change
   ZONE=.06,.94,.275,.395 python src/scene_fin.py 969:1080 1080 1920 6 rendus/zone 2      (gauche, droite, haut, bas, en parts de l'image)
   python outils/recoller.py rendus/final rendus/zone rendus/final_neuf .06,.94,.275,.395 [bord en pixels : 24]
   chaque image de rendus/zone est posée sur la même image de rendus/final -> rendus/final_neuf ; affiche l'écart au bord de la zone (il doit être proche de 0 : rien d'autre n'a bougé)"""
import glob,os,sys,numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
import OpenEXR; from compo import lire,courbe
AVANT,ZONE,SORTIE=sys.argv[1:4]; x0,x1,y0,y1=[float(v) for v in sys.argv[4].split(',')]; BORD=int(sys.argv[5]) if len(sys.argv)>5 else 24; os.makedirs(SORTIE,exist_ok=True); PIRE=(0.,'')
def rampe(n,a,b,debut,fin):
    """1 dans la zone, 0 dehors, fondu sur BORD pixels ; un côté collé au bord de l'image n'est pas fondu"""
    i=np.arange(n)+.5; r=np.ones(n); r=np.minimum(r,(i-a)/BORD) if debut else r; r=np.minimum(r,(b-i)/BORD) if fin else r; r=np.clip(r,0,1); r=r*r*(3-2*r); return np.where((i>a)&(i<b),r,0.)
for f in sorted(glob.glob(ZONE+'/[0-9]*.exr')):
    n=os.path.basename(f)
    if n.endswith('.tmp.exr'): continue
    a,z=lire(f'{AVANT}/{n}'),lire(f); h,l=a.shape[:2]; m=rampe(h,round(y0*h)+1,round(y1*h)-1,y0>0,y1<1)[:,None]*rampe(l,round(x0*l)+1,round(x1*l)-1,x0>0,x1<1)[None]
    e=np.abs(courbe(a)-courbe(z)).mean(2); bord=(m>0)&(m<.9); q=float(np.percentile(e[bord],99)); PIRE=max(PIRE,(q,n)); m=m[...,None]; y=(a*(1-m)+z*m).astype(np.float16); o=f'{SORTIE}/{n}'
    with OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage},{c:y[...,i].copy() for i,c in enumerate('RGB')}) as s: s.write(o+'.tmp')
    os.replace(o+'.tmp',o)
print(f'écart au bord de la zone (99 % des points, sur 255) : {PIRE[0]*255:.2f} au pire, image {PIRE[1]}')
