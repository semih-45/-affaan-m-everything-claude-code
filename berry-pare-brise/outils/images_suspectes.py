"""cherche les images abîmées avant l'assemblage : chacune est comparée à ses deux voisines (objet faux, tache, image vide)
   python images_suspectes.py dossier_exr [planche.jpg] [--de 120 --a 1080] : liste les écarts anormaux et en fait une planche (avant, image, après)"""
import os,sys,argparse; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
import cv2,numpy as np,compo; from multiprocessing import Pool
COUPES=(236,540,660,780,840,900)                                       # changements de scène : une différence y est normale
def petite(a):
    f=f'{a[0]}/{a[1]:05d}.exr'
    if not os.path.exists(f): return None
    x=compo.lire(f); vide=not np.isfinite(x).all() or float(x.max())<=0; x=cv2.resize(np.nan_to_num(x),(216,384),interpolation=cv2.INTER_AREA); return None if vide else compo.filmique(np.maximum(x,0)).astype(np.float32)
if __name__=='__main__':
    q=argparse.ArgumentParser(); q.add_argument('dos'); q.add_argument('planche',nargs='?'); q.add_argument('--de',type=int,default=120); q.add_argument('--a',type=int,default=1080); q.add_argument('--proc',type=int,default=2); a=q.parse_args(); I=[i for i in range(a.de,a.a) if os.path.exists(f'{a.dos}/{i:05d}.exr')]
    with Pool(a.proc) as P: X=dict(zip(I,P.map(petite,[(a.dos,i) for i in I],chunksize=8)))
    print('images',len(I),'| vides ou abîmées :',[i for i in I if X[i] is None],'| manquantes :',sum(1 for i in range(a.de,a.a) if i not in X)); E=[]
    for i in I:
        v=[X.get(i-1),X[i],X.get(i+1)]
        if any(z is None for z in v) or any(c in(i,i+1) for c in COUPES): continue
        g=cv2.GaussianBlur(np.abs(v[1]-(v[0]+v[2])/2).max(2),(0,0),2.); m=cv2.GaussianBlur(np.abs(v[2]-v[0]).max(2),(0,0),6.); E.append((float((g/(m+.05)).max()),i))       # écart propre à l'image, rapporté au mouvement local
    E.sort(reverse=True); print('écarts les plus forts :',[(i,round(e,1)) for e,i in E[:24]])
    if a.planche and E:
        L=[np.hstack([cv2.putText((np.clip(X[j],0,1)*255).astype(np.uint8)[...,::-1].copy(),str(j),(4,16),0,.5,(255,255,255),1,cv2.LINE_AA) for j in(i-1,i,i+1)]) for _,i in E[:9]]; L+=[np.zeros_like(L[0])]*(-len(L)%3); cv2.imwrite(a.planche,np.vstack([np.hstack(L[k:k+3]) for k in range(0,len(L),3)]),[1,90])
