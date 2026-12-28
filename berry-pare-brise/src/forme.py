"""Citadine Berry : forme de la caisse décrite par des surfaces lisses (champs de distance), sans aucun modèle de marque.
   x : longueur (avant = +x) · y : largeur (gauche = +y) · z : hauteur (sol = 0) — en mètres."""
import numpy as np
AX_AV,AX_AR,R_ROUE,Y_ROUE=1.195,-1.155,.318,.748          # essieux, rayon des roues, voie
# ------------------------------------------------------------------ outils
def smax(a,b,k):                                            # maximum lissé (courbure continue) : arrondi entre deux surfaces
    h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*h*(4-h)*k/16
def smin(a,b,k): return -smax(-a,-b,k)
def rampe(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(t*6-15)+10)
def courbe(xs,ys):                                          # courbe lisse passant par des points (spline cubique naturelle)
    from scipy.interpolate import CubicSpline
    o=np.argsort(xs); c=CubicSpline(np.array(xs)[o],np.array(ys)[o],bc_type='natural'); lo,hi=min(xs),max(xs)
    def f(x):
        q=np.clip(x,lo,hi); return c(q)+(x-q)*c(q,1)        # prolongée en ligne droite
    return f
# ------------------------------------------------------------------ profils de la caisse (longueur 3,52 m, hauteur 1,55 m)
z_haut=courbe([1.95,1.66,1.35,1.0,.6,0,-.6,-1.2,-1.8],[.750,.848,.905,.938,.952,.962,.975,.986,.986])   # capot puis ligne de caisse
x_av  =courbe([.10,.30,.50,.70,.90],[1.715,1.782,1.800,1.788,1.735])                                    # face avant
x_ar  =courbe([.10,.30,.50,.75,1.0],[1.640,1.708,1.724,1.704,1.655])                                    # face arrière
y_cot =courbe([.10,.25,.45,.62,.80,.95],[.808,.838,.860,.865,.850,.818])                                # flancs
z_toit=courbe([.60,.20,-.20,-.60,-1.0,-1.4,-1.8],[1.420,1.500,1.540,1.551,1.540,1.508,1.455])           # pavillon
def champs(x,y,z):
    """toutes les surfaces ; négatif = à l'intérieur"""
    Y=np.sqrt(y*y+1e-8); c={}
    # --- bas de caisse
    r_av=np.hypot(x-AX_AV,z-R_ROUE); r_ar=np.hypot(x-AX_AR,z-R_ROUE)
    aile=.022*np.exp(-((r_av-.40)/.12)**2)+.030*np.exp(-((r_ar-.40)/.13)**2)                            # galbe des ailes
    ys=y_cot(z)-.030*(np.maximum(np.abs(x-.02)-.50,0)/1.2)**2+aile
    f_cot=(Y-ys); f_av=x-x_av(z)+Y**2/(2*1.50); f_ar=-x-x_ar(z)+Y**2/(2*1.75)
    f_haut=(z-z_haut(x)+Y**2*.075+.05*rampe(Y,.45,.95)*rampe(x,.6,1.6))
    f_bas=.185-z+.105*rampe(x,1.22,1.60)+.135*rampe(-x,1.18,1.56)
    B=smax(smax(f_av,f_ar,.02),f_cot,.50); B=smax(B,f_haut,.17); B=smax(B,f_bas,.10)
    # --- habitacle
    d=np.array([-.745,.535]); L=np.hypot(*d); s=((x-1.00)*d[0]+(z-.945)*d[1])/L-.455; n=np.array([d[1],-d[0]])/L
    f_pb=n[0]*(x-1.00)+n[1]*(z-.945)+Y**2/(2*2.2)+s*s/(2*3.8)-.026                                       # pare-brise
    d=np.array([-.185,-.46]); L=np.hypot(*d); s=((x+1.405)*d[0]+(z-1.445)*d[1])/L-.25; n=np.array([d[1],-d[0]])/L
    f_lu=n[0]*(x+1.405)+n[1]*(z-1.445)+Y**2/(2*2.1)+s*s/(2*2.6)-.012                                      # lunette arrière
    f_to=(z-z_toit(x)+Y**2/(2*2.5)+.022*rampe(Y,.35,.75))                                               # toit
    yh=.794-(z-.95)*.300-.24*np.maximum(z-.95,0)**2-.032*((x+.15)/1.25)**2                              # vitres latérales
    f_vl=(Y-yh)*.95
    H=smax(smax(f_pb,f_to,.17),f_lu,.16); H=smax(H,f_vl,.16); H=smax(H,.80-z,.02)
    F=smin(B,H,.060)
    c.update(F=F,B=B,H=H,cot=f_cot,av=f_av,ar=f_ar,haut=f_haut,bas=f_bas,pb=f_pb,lu=f_lu,to=f_to,vl=f_vl,rav=r_av,rar=r_ar,Y=Y)
    return c
def F(p): return champs(p[:,0],p[:,1],p[:,2])['F']
def grad(p,f=F,e=2e-4):
    g=np.empty_like(p)
    for i in range(3): d=np.zeros(3); d[i]=e; g[:,i]=(f(p+d)-f(p-d))/(2*e)
    return g
def projeter(p,n=5,f=F,iso=0.):
    for _ in range(n): g=grad(p,f); p=p-((f(p)-iso)/np.maximum((g*g).sum(1),1e-9))[:,None]*g
    return p
def normales(p,f=F): g=grad(p,f); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def polygoniser(f3,bornes,pas):
    from skimage.measure import marching_cubes
    ax=[np.arange(a,b+pas,pas) for a,b in bornes]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); V=f3(X,Y,Z)
    v,t,_,_=marching_cubes(V.astype(np.float32),0.,spacing=(pas,)*3); v=v+[a[0] for a in ax]; v=v.astype(np.float64); t=t.astype(np.int64)
    k=len(t)//7; q=t[::k]; a=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); m=v[q].mean(1); e=1e-3; g=np.stack([f3(*(m+np.eye(3)[i]*e).T)-f3(*(m-np.eye(3)[i]*e).T) for i in range(3)],1)
    return v,(t if (a*g).sum()>0 else t[:,::-1])
# ------------------------------------------------------------------ découpe d'un maillage le long d'une ligne phi = 0
def couper(v,t,phi):
    """coupe les triangles le long de phi=0 ; renvoie (v, t, cote, origine) : signe par triangle, et triangle dont il est issu"""
    phi=np.where(np.abs(phi)<1e-9,1e-9,phi); s=phi>0; n=s[t].sum(1); garde=(n==0)|(n==3); T=t[garde]; C=np.where(n[garde]==3,1,-1); m=t[~garde]
    if len(m)==0: return v,t,C,np.arange(len(t))
    k=s[m]; seul=np.where(k.sum(1)==1,k.argmax(1),(~k).argmax(1)); i=np.arange(len(m)); a=m[i,seul]; b=m[i,(seul+1)%3]; c=m[i,(seul+2)%3]
    def pt(p,q):
        lo,hi=np.minimum(p,q),np.maximum(p,q); return lo*(len(v)+0)+hi,lo,hi
    k1,l1,h1=pt(a,b); k2,l2,h2=pt(a,c); K=np.r_[k1,k2]; u,first,inv=np.unique(K,return_index=True,return_inverse=True); lo=np.r_[l1,l2][first]; hi=np.r_[h1,h2][first]
    w=(phi[lo]/(phi[lo]-phi[hi]))[:,None]; nv=v[lo]*(1-w)+v[hi]*w; p1=len(v)+inv[:len(m)]; p2=len(v)+inv[len(m):]; sa=np.where(s[a],1,-1)
    orig=np.nonzero(~garde)[0]; O=np.concatenate([np.nonzero(garde)[0],orig,orig,orig]); T=np.concatenate([T,np.stack([a,p1,p2],1),np.stack([p1,b,c],1),np.stack([p1,c,p2],1)]); C=np.concatenate([C,sa,-sa,-sa]); return np.concatenate([v,nv]),T,C,O
def nettoyer(v,t):
    u,inv=np.unique(t,return_inverse=True); return v[u],inv.reshape(t.shape),u
def bords(t):
    """arêtes de bord orientées"""
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); k=np.sort(e,1); k=k[:,0]*(t.max()+1)+k[:,1]; u,i,c=np.unique(k,return_index=True,return_counts=True); return e[i[c==1]]
def boucles(e):
    nx={a:b for a,b in e}; out=[]
    while nx:
        a,b=next(iter(nx.items())); L=[a]; del nx[a]
        while b in nx and b!=L[0]: L.append(b); b=nx.pop(b)
        out.append(L)
    return out
# ------------------------------------------------------------------ formes 2D
def rect(u,v,cu,cv,hu,hv,r):
    a=np.abs(u-cu)-hu+r; b=np.abs(v-cv)-hv+r; return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def polygone(u,v,pts,r=0.):
    """distance signée à un polygone (négatif dedans), coins arrondis de rayon r"""
    P=np.array(pts,float)
    if r>0:                                                 # rétrécit le polygone de r
        n=len(P); A=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if A>0 else P[::-1]; Q=[]
        for i in range(n):
            a,b,c=P[i-1],P[i],P[(i+1)%n]; d1=(b-a)/np.hypot(*(b-a)); d2=(c-b)/np.hypot(*(c-b)); n1=np.array([-d1[1],d1[0]]); n2=np.array([-d2[1],d2[0]]); m=n1+n2; Q.append(b+m*r/max(1+n1@n2,.15))
        P=np.array(Q)
    d=np.full(np.shape(u),1e9); s=np.ones(np.shape(u))
    for i in range(len(P)):
        a,b=P[i],P[i-1]; e=b-a; wx,wy=u-a[0],v-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c1,c2,c3=v>=a[1],v<b[1],e[0]*wy>e[1]*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)-r
