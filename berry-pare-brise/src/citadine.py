"""Construit la citadine Berry complète (Blender) : carrosserie, chaque vitre en pièce séparée, phares, jantes, intérieur.
   python citadine.py sortie.blend [pas_en_mètres]"""
import sys,os,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy; from mathutils import Vector,Matrix; import forme as f; from materiaux import *
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sm=f.smax
# ------------------------------------------------------------------ zones de la carrosserie (négatif = dedans)
xb=lambda z:-.05-.10*(z-.95); xc=lambda z:-.80+.16*(z-.95); xd=lambda z:-1.13+.42*(z-.95)
def z_vitres(c,x,y,z):
    pb,to,vl,lu,Y=c['pb'],c['to'],c['vl'],c['lu'],c['Y']; o={}; ceint=f.z_haut(x)+.014; loin=np.where(x>-.2,0,9.); arr=np.where(x<-.2,0,9.)
    o['parebrise']=sm(sm(vl-pb+.080,to-pb+.060,.12),(.988-.02*np.exp(-(Y/.5)**2))-z,.09)+loin
    o['toit']=sm(sm(pb-to+.055,vl-to+.085,.14),lu-to+.10,.14)
    o['lunette']=sm(sm(vl-lu+.085,to-lu+.085,.14),1.045-z,.11)+arr
    lat=sm(sm(sm(pb-vl+.070,to-vl+.065,.07),ceint-z,.05),xd(z)-x,.10)
    for n,s in (('g',1),('d',-1)):
        h=np.where(y*s>0,0,9.); o['av_'+n]=sm(lat,(xb(z)+.026)-x,.035)+h; o['ar_'+n]=sm(sm(lat,x-(xb(z)-.026),.035),(xc(z)+.018)-x,.045)+h; o['custode_'+n]=sm(lat,x-(xc(z)-.018),.05)+h
    return o
def z_noir(c,x,y,z):                                        # pavillon et montants noirs, sauf le montant arrière (couleur caisse)
    Y=c['Y']; a=sm(f.z_haut(x)+.003-.055*Y**2-z,x-(1.085-.13*(Y/.72)**2),.02); cp=sm(sm(x-(xd(z)-.055),c['to']-c['vl']+.030,.05),c['lu']-c['vl']+.050,.05); return sm(a,-cp,.02)
def z_plast(c,x,y,z): return np.minimum(np.where(c['Y']>.5,np.minimum(c['rav'],c['rar'])-.372-.010-.038*c['ny'],9.),z-.300-.035*f.rampe(np.abs(x),1.35,1.60))
masque_av=lambda c,x,y,z:np.where(x>1.2,f.rect(c['Y'],z,0,.655,.665,.098,.098),9.)
masque_ar=lambda c,x,y,z:np.where(x<-1.2,f.rect(c['Y'],z,0,.715,.655,.085,.085),9.)
Y_PH,Z_PH,R_PH=.545,.655,.083; Y_FE,Z_FE,R_FE=.535,.715,.070
PORTE_AV=[(.86,1.02),(.885,.66),(.80,.318),(-.075,.318),(-.075,1.02)]
def p_av(c,x,y,z): return np.where(c['Y']>.5,f.polygone(x,z,PORTE_AV,.035),9.)
def p_ar(c,x,y,z): return np.where(c['Y']>.5,np.maximum(f.polygone(x,z,[(-.075,1.02),(-.075,.318),(-.70,.318),(-.96,.72),(-.93,1.02)],.03),-(c['rar']-.452)),9.)
capot=lambda c,x,y,z:np.where((z>.62)&(x>.7),np.maximum(f.rect(x,c['Y'],1.03,0,.655-.05*(c['Y']/.7)**2,.70,.13),.775-z),9.)
hayon=lambda c,x,y,z:np.where(x<-1.25,f.rect(c['Y'],z,0,.83,.69,.30,.10),9.)
trappe=lambda c,x,y,z:np.where((y>.5)&(x<-1),f.rect(x,z,-1.335,.862,.058,.052,.022),9.)
poignee=lambda c,x,y,z:np.where(c['Y']>.5,np.minimum(f.rect(x,z,.035,.842,.082,.0135,.0135),f.rect(x,z,-.735,.858,.072,.0135,.0135)),9.)
antibr=lambda c,x,y,z:np.where(x>1.2,f.rect(c['Y'],z,0,.415,.40,.035,.035),9.)
class Peau:
    def __init__(s,pas):
        v,t=f.polygoniser(lambda x,y,z:f.champs(x,y,z)['F'],((-1.85,1.92),(-.96,.96),(.08,1.62)),pas); s.v=f.projeter(v,4); s.t=t; s.lab=np.zeros(len(t),int); s.maj()
    def maj(s): s.c=f.champs(*s.v.T); s.c['ny']=np.abs(f.normales(s.v)[:,1])
    def val(s,phi): return phi(s.c,*s.v.T)
    def coupe(s,phi,dec=0.):
        ph=s.val(phi)-dec; n0=len(s.v); v,t,cote,o=f.couper(s.v,s.t,ph); s.lab=s.lab[o]; s.t=t
        if len(v)>n0: v[n0:]=f.projeter(v[n0:],2)
        s.v=v; s.maj(); return cote
def maillage(nom,v,t,lab,mats,nrm=None,plat=None,coll=None):
    """mats : {étiquette: matériau} ; nrm : normales par sommet ; plat : triangles à facettes"""
    k=np.isin(lab,list(mats)); t=t[k]; lab=lab[k]; plat=None if plat is None else plat[k]; v,t,u=f.nettoyer(v,t); ks=list(mats); idx=np.array([ks.index(a) for a in lab]) if len(lab) else np.zeros(0,int)
    me=bpy.data.meshes.new(nom); me.from_pydata(v.tolist(),[],t.tolist()); [me.materials.append(mats[a]) for a in ks]; me.polygons.foreach_set('material_index',idx); me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    if nrm is not None:
        N=nrm[u][t]; 
        if plat is not None and plat.any(): q=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12); N=np.where(plat[:,None,None],q[:,None],N)
        me.normals_split_custom_set(N.reshape(-1,3).tolist())
    me.update(); o=bpy.data.objects.new(nom,me); (coll or bpy.context.scene.collection).objects.link(o); return o
def par_sdf(nom,fn,bornes,pas,mat,choix=None,coll=None):
    """objet décrit par un champ de distance ; choix(p) -> indice de matériau par triangle"""
    v,t=f.polygoniser(fn,bornes,pas); g=lambda p:fn(p[:,0],p[:,1],p[:,2]); v=f.projeter(v,4,g); n=f.normales(v,g); mats=mat if isinstance(mat,(list,tuple)) else [mat]
    lab=np.zeros(len(t),int) if choix is None else choix(v[t].mean(1),n[t].mean(1)); return maillage(nom,v,t,lab,dict(enumerate(mats)),n,coll=coll)
def boite(x,y,z,cx,cy,cz,hx,hy,hz,r): a,b,c=np.abs(x-cx)-hx+r,np.abs(y-cy)-hy+r,np.abs(z-cz)-hz+r; return np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(c,0)**2+1e-12)+np.minimum(np.maximum(np.maximum(a,b),c),0)-r
def tourne(x,z,cx,cz,a): X,Z=x-cx,z-cz; ca,sa=math.cos(a),math.sin(a); return X*ca+Z*sa,-X*sa+Z*ca
def carrosserie(pas):
    p=Peau(pas); passage=lambda c,x,y,z:np.where(c['Y']>.42,np.minimum(c['rav'],c['rar'])-.372,9.); q=p.coupe(passage); p.lab[q<0]=-1
    q=p.coupe(z_noir); p.lab[(q<0)&(p.lab==0)]=1
    q=p.coupe(z_plast); p.lab[(q<0)&(p.lab==0)]=2
    for m in (masque_av,masque_ar): q=p.coupe(m); p.lab[(q<0)&(p.lab>=0)]=5
    q=p.coupe(antibr); p.lab[(q<0)&(p.lab>=0)]=6
    ph=lambda c,x,y,z:np.where(x>1.2,np.hypot(c['Y']-Y_PH,z-Z_PH)-R_PH,9.); fe=lambda c,x,y,z:np.where(x<-1.2,np.hypot(c['Y']-Y_FE,z-Z_FE)-R_FE,9.)
    q=p.coupe(ph); p.lab[(q<0)&(p.lab>=0)]=20
    q=p.coupe(fe); p.lab[(q<0)&(p.lab>=0)]=21
    # rainures entre les éléments de carrosserie
    LR=[(p_av,.0026,0),(p_ar,.0026,0),(capot,.0028,1),(hayon,.0030,2),(trappe,.0018,0),(poignee,.0022,0)]; creux=[]
    for g,w,_ in LR:
        for d in (-w,0,w): p.coupe(g,d)
    for g,w,k in LR:
        d=p.val(g)[p.t]; r=(np.abs(d)<=w+2e-4).all(1)&np.isin(p.lab,(0,2)); p.lab[r]=3; creux.append((g,w))
    # vitres : ouverture, joint, verre
    V={}; noms=list(z_vitres(p.c,*p.v.T))
    for n in noms:
        g=lambda c,x,y,z,n=n:z_vitres(c,x,y,z)[n]; q=p.coupe(g,.011); jn=(q<0)&(p.lab>=0); p.lab[jn]=4; q=p.coupe(g,0.); p.lab[(q<0)&(p.lab==4)]=-2-noms.index(n)
    for i,n in enumerate(noms):
        k=p.lab==-2-i; V[n]=(p.v,p.t[k])
    N=f.normales(p.v); v=p.v.copy()
    for g,w in creux: d=np.abs(p.val(g)); s=np.zeros(len(v),bool); s[np.unique(p.t[p.lab==3])]=True; k=(d<3e-4)&s; v[k]-=N[k]*.007
    vis=p.lab>=0; t,lab=p.t[vis],p.lab[vis]; plat=(lab==3)
    # tôles : retours vers l'intérieur + garniture
    b=f.bords(t[~np.isin(lab,(20,21))]); a0,a1=b.T; haut=(v[a0,2]>.93)&(v[a0,2]<1.60); ep=np.where(haut,.034,.030)[:,None]; m=len(v); vi=np.concatenate([v[a0]-N[a0]*ep,v[a1]-N[a1]*ep]); nb=len(b); i=np.arange(nb)
    tb=np.concatenate([np.stack([a1,a0,m+i],1),np.stack([a1,m+i,m+nb+i],1)]); lb=np.where(np.r_[haut,haut],8,2)
    gar=np.isin(lab,(0,1,4,3))&(v[t].mean(1)[:,2]>.36)&(v[t].mean(1)[:,0]<1.02); m2=m+2*nb; tg=t[gar][:,::-1]+m2; vg=v-N*.034
    # doublure des passages de roue
    vv=np.concatenate([v,vi,vg]); tt=np.concatenate([t,tb,tg]); ll=np.concatenate([lab,lb,np.full(len(tg),8)]); nn=np.concatenate([N,np.zeros((2*nb,3)),-N]); pl=np.concatenate([plat,np.ones(2*nb,bool),np.zeros(len(tg),bool)])
    o=maillage('carrosserie',vv,tt,ll,{0:MAT['bleu'],1:MAT['noir'],2:MAT['plastique'],3:MAT['rainure'],4:MAT['joint'],5:MAT['masque'],6:MAT['grille'],8:MAT['garniture']},nn,pl)
    optiques(p); return V
def vitre(nom,v,t,serig,ep=.0065,jeu=.0035):
    """une vitre : face avant, face arrière, tranche, bord noir sérigraphié"""
    v,t,_=f.nettoyer(v,t); lab=np.zeros(len(t),int); g=lambda q:z_vitres(f.champs(*q.T),*q.T)[nom]
    for d,l in ((-jeu,-1),(-jeu-serig,1)):
        n0=len(v); v,t,q,o=f.couper(v,t,g(v)-d); lab=lab[o]; v[n0:]=f.projeter(v[n0:],2)
        if l<0: t=t[q<0]; lab=lab[q<0]
        else: lab[q>0]=1
    v,t,_=f.nettoyer(v,t); N=f.normales(v); n=len(v); e=f.bords(t); a,b=e.T
    ch=.0009; vf=v-N*0; T=[t,t[:,::-1]+n]; L=[lab,lab+0]                   # avant, arrière
    vv=[vf,v-N*ep]; k=np.arange(len(e)); m=2*n; vv+=[vf[a],vf[b],(v-N*ep)[a],(v-N*ep)[b]]; q=len(e); T+=[np.stack([m+q+k,m+k,m+2*q+k],1),np.stack([m+q+k,m+2*q+k,m+3*q+k],1)]; L+=[np.full(2*q,2)]
    vv=np.concatenate(vv); tt=np.concatenate(T); ll=np.concatenate(L); nn=np.concatenate([N,-N,np.zeros((4*q,3))]); pl=np.r_[np.zeros(2*len(t),bool),np.ones(2*q,bool)]
    c=v.mean(0); nm=N.mean(0); nm/=np.linalg.norm(nm); o=maillage('vitre_'+nom,vv-c,tt,ll,{0:MAT['verre_sombre' if nom[:2] in('ar','cu','lu') else 'verre_toit' if nom=='toit' else 'verre'],1:MAT['serigraphie'],2:MAT['tranche']},nn,pl); o.location=c; o['normale']=[float(q) for q in nm]; o['centre']=[float(q) for q in c]; return o
def repere(p,n):
    n=Vector(n).normalized(); u=Vector((0,0,1)); r=u.cross(n).normalized(); u=n.cross(r); return Matrix(((r.x,u.x,n.x,p[0]),(r.y,u.y,n.y,p[1]),(r.z,u.z,n.z,p[2]),(0,0,0,1)))
def tour(nom,prof,mat,n=72,M=None,fin=None):               # révolution d'un profil (r, z) autour de z
    v=[];t=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): a,b,c,d=j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i; t.append((a,b,c,d))
    me=bpy.data.meshes.new(nom); me.from_pydata(v,[],t); me.materials.append(mat); me.shade_smooth(); me.shade_smooth_by_angle(angle=math.radians(38)) if hasattr(me,'shade_smooth_by_angle') else None; o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o)
    if M is not None: o.matrix_world=M
    return o
def surf(x0,y,z):                                            # point de la carrosserie visé dans l'axe x
    s=np.linspace(1.9,.9,4001)*np.sign(x0); F=f.champs(s,np.full_like(s,y),np.full_like(s,z))['F']; i=np.argmax(F<0); p=np.array([[s[i],y,z]]); p=f.projeter(p,3); return p[0],f.normales(p)[0]
def optiques(p):
    for lab,nom,Yc,Zc,R,x0 in ((20,'phare',Y_PH,Z_PH,R_PH,1),(21,'feu',Y_FE,Z_FE,R_FE,-1)):
        for cote,s in (('g',1),('d',-1)):
            q,n=surf(x0,s*Yc,Zc); n=n*.35+np.array([x0,0,0])*.65; M=repere(q,n); av=nom=='phare'
            tour(f'{nom}_cuve_{cote}',[(R*1.10,.006),(R*1.02,-.004),(R*.98,-.012),(R*.80,-.040),(R*.45,-.052),(0.0005,-.052)],MAT['cuve'],96,M)
            tour(f'{nom}_led_{cote}',[(R*.93,-.012),(R*.93,-.006),(R*.89,-.002),(R*.80,-.002),(R*.76,-.006),(R*.76,-.014)],MAT['led_av' if av else 'led_ar'],96,M)
            if av: tour(f'phare_proj_{cote}',[(R*.46,-.045),(R*.46,-.022),(R*.40,-.012),(R*.28,-.004),(R*.14,0),(0.0005,.001)],MAT['lentille'],64,M); tour(f'phare_bague_{cote}',[(R*.56,-.046),(R*.56,-.018),(R*.50,-.014),(R*.47,-.020)],MAT['alu'],64,M)
            else: tour(f'feu_coeur_{cote}',[(R*.34,-.040),(R*.34,-.018),(R*.28,-.012),(0.0005,-.010)],MAT['led_ar2'],64,M)
            k=p.lab==lab; c=p.v[p.t[k]].mean(1)[:,1]*s>0; t=p.t[k][c]; maillage(f'{nom}_glace_{cote}',p.v,t,np.zeros(len(t),int),{0:MAT['glace_optique']},f.normales(p.v))
ROUE=[]
def roue(nom,av,s):
    if ROUE:
        vide=bpy.data.objects.new(nom,None); bpy.context.scene.collection.objects.link(vide)
        for n,d,M in ROUE: o=bpy.data.objects.new(nom+n,d); bpy.context.scene.collection.objects.link(o); o.parent=vide; o.matrix_local=M
        vide.location=((f.AX_AV if av else f.AX_AR),s*f.Y_ROUE,f.R_ROUE); vide.rotation_euler=(-s*math.pi/2,0,0); return vide
    """jante ajourée : cinq branches doubles, bicolore, moyeu bleu"""
    R,W=f.R_ROUE,.192; h=W/2; pn=[(.226,-h+.010),(.236,-h+.002),(.262,-h-.002),(.290,-h+.004),(.3065,-h+.020),(.3135,-h+.040)]
    for z in (-.050,-.018,.018,.050): pn+=[(.3165,z-.013),(.3165,z-.0055),(.3085,z-.0040),(.3085,z+.0040),(.3165,z+.0055),(.3165,z+.013)]
    pn+=[(.3135,h-.040),(.3065,h-.020),(.290,h-.004),(.262,h+.002),(.236,h-.002),(.226,h-.010),(.214,h-.020),(.205,h-.045),(.200,0),(.205,-h+.045),(.214,-h+.020),(.226,-h+.010)]
    vide=bpy.data.objects.new(nom,None); bpy.context.scene.collection.objects.link(vide); L=[tour(nom+'_pneu',pn[::-1],MAT['pneu'],128)]
    # disque ajouré (repère : z = extérieur)
    A=2*math.pi/5
    def jante(x,y,z):
        r=np.hypot(x,y); th=np.arctan2(y,x); a=(th+A/2)%A-A/2; u,w=r*np.cos(a),r*np.sin(a); u2,w2=u,np.abs(w)
        # ouverture principale entre deux branches + fente dans chaque branche
        b=(th)%A-A/2; U,Wd=r*np.cos(b),np.abs(r*np.sin(b)); ouv=f.polygone(U,Wd,[(.072,-.05),(.072,.004),(.112,.030),(.196,.082),(.206,.045),(.210,-.05)],.010); fente=f.polygone(u,w2,[(.098,-.03),(.098,.0035),(.196,.0125),(.196,-.03)],.0032)
        face=.080-.030*np.clip(1-r/.215,0,1)**1.5+.004*np.cos(r*24); ep=.017+.012*np.clip(1-r/.10,0,1); dsk=sm(z-face,face-ep-z,.006); dsk=sm(dsk,r-.216,.006); d=sm(dsk,-f.smin(ouv,fente,.004),.007)
        ann=sm(sm(r-.2255,.2085-r,.006),np.abs(z-.045)-.047,.008); return f.smin(d,ann,.008)
    def ch(p,n): return np.where((n[:,2]>.80)&(np.hypot(p[:,0],p[:,1])>.05),0,1)
    o=par_sdf(nom+'_jante',jante,((-.236,.236),(-.236,.236),(-.02,.105)),.0036,[MAT['alu_clair'],MAT['jante_noire']],ch); L.append(o)
    L.append(tour(nom+'_moyeu',[(.031,.045),(.031,.064),(.028,.068),(.0005,.0695)],MAT['bleu'],48)); L.append(tour(nom+'_disque',[(.150,-.012),(.150,.006),(.062,.006),(.062,.020),(.0005,.020)],MAT['disque'],96))
    et=bpy.data.objects.new(nom+'_etrier',par_sdf('tmp',lambda x,y,z:np.maximum(boite(x,y,z,0,.118,0,.070,.040,.034,.012),-(np.hypot(x,y)-.082)),((-.09,.09),(.06,.18),(-.045,.045)),.005,MAT['etrier']).data); bpy.data.objects.remove(bpy.data.objects['tmp']); bpy.context.scene.collection.objects.link(et); L.append(et)
    for q in L: q.parent=vide; ROUE.append((q.name[len(nom):],q.data,q.matrix_local.copy()))
    vide.location=((f.AX_AV if av else f.AX_AR),s*f.Y_ROUE,f.R_ROUE); vide.rotation_euler=(-s*math.pi/2,0,0)
    return vide
def passages():
    for ax,n in ((f.AX_AV,'av'),(f.AX_AR,'ar')):
        for s in (1,-1):
            v=[];t=[];K=40
            for i in range(K+1): a=math.pi*(-.02+1.04*i/K); v+=[(ax+.374*math.cos(a),s*.44,f.R_ROUE+.374*math.sin(a)),(ax+.374*math.cos(a),s*.800,f.R_ROUE+.374*math.sin(a))]
            t=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(K)]; m=len(v); v.append((ax,s*.44,f.R_ROUE)); t+=[(m,2*i,2*i+2) for i in range(K)]; me=bpy.data.meshes.new('passage'); me.from_pydata(v,[],t); me.materials.append(MAT['noirmat']); me.shade_smooth(); bpy.context.scene.collection.objects.link(bpy.data.objects.new(f'passage_{n}_{s}',me))
def retro(cote,s):
    cx,cy,cz=.715,s*.945,1.030
    def coque(x,y,z): return f.smin(sm(boite(x,y,z,cx,cy,cz,.052,.108,.066,.045),(cx-.042)-x+.10*(np.abs(z-cz)>9),.010),boite(x,y,z,cx+.015,s*.845,cz-.040,.030,.075,.013,.012),.035)
    par_sdf('retro_coque_'+cote,coque,((cx-.08,cx+.08),(min(s*.74,s*1.08),max(s*.74,s*1.08)),(cz-.09,cz+.09)),.0050,[MAT['bleu'],MAT['joint'],MAT['noir']],lambda p,n:np.where((n[:,0]<-.9)&(p[:,0]<cx-.036),1,np.where(np.abs(p[:,1])<.862,2,0)))
    v=[];K=64
    for i in range(K): a=2*math.pi*i/K; c_,s_=math.cos(a),math.sin(a); e=.42; v.append((0,math.copysign(abs(c_)**e,c_)*.094,math.copysign(abs(s_)**e,s_)*.053))
    ep=.004; vv=v+[(x-ep,y,z) for x,y,z in v]; t=[tuple(range(K))[::-1] if s else 0,tuple(range(K,2*K))]; t+=[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]
    me=bpy.data.meshes.new('g'); me.from_pydata(vv,[],t); me.materials.append(MAT['miroir']); me.materials.append(MAT['tranche']); me.polygons.foreach_set('material_index',[0,0]+[1]*K); me.update(); o=bpy.data.objects.new('vitre_retro_'+cote,me); o.location=(cx-.0435,cy,cz); bpy.context.scene.collection.objects.link(o); o['normale']=[-1.,0.,0.]; o['centre']=list(o.location)
def interieur():
    def siege(cx,cy,lg):
        def g(x,y,z):
            X,Z=tourne(x,z,cx,.44,-.10); w=np.abs(y-cy); bo=.022*f.rampe(w,lg*.52,lg*.86); a=boite(X,y-cy,Z-bo,0,0,0,.255,lg,.070,.055)
            X,Z=tourne(x,z,cx-.27,.74,.26); bo=.030*f.rampe(w,lg*.52,lg*.86); b=boite(X-bo,y-cy,Z,0,0,0,.055,lg*.97,.300,.050); return f.smin(a,b,.05)
        def tete(x,y,z): X,Z=tourne(x,z,cx-.375,1.125,.22); return boite(X,y-cy,Z,0,0,0,.042,.120,.072,.040)
        return g,tete
    for nom,cx,cy,lg in (('siege_g',.02,.355,.235),('siege_d',.02,-.355,.235),('banq_g',-.62,.30,.265),('banq_d',-.62,-.30,.265)):
        g,te=siege(cx,cy,lg); ch=lambda p,n,cy=cy,lg=lg:np.where(np.abs(p[:,1]-cy)<lg*.50,1,0)
        par_sdf(nom,g,((cx-.52,cx+.30),(cy-lg-.03,cy+lg+.03),(.32,1.10)),.013,[MAT['cuir'],MAT['cuir_bleu']],ch); par_sdf(nom+'_tete',te,((cx-.48,cx-.28),(cy-.15,cy+.15),(1.0,1.24)),.010,MAT['cuir'])
    def planche(x,y,z): return f.smin(boite(x,y,z,.835,0,.800,.175,.735,.095,.060),boite(x,y,z,.70,0,.70,.09,.70,.10,.05),.05)
    par_sdf('planche',planche,((.58,1.04),(-.76,.76),(.58,.92)),.014,MAT['planche'])
    me=bpy.data.meshes.new('ecran'); r=.012; me.from_pydata([(0,-.33,-.052),(0,.33,-.052),(0,.33,.052),(0,-.33,.052)],[],[(0,1,2,3)]); me.uv_layers.new(name='uv'); [setattr(me.uv_layers[0].data[i],'uv',q) for i,q in enumerate(((1,0),(0,0),(0,1),(1,1)))]; me.materials.append(MAT['ecran']); o=bpy.data.objects.new('ecran',me); o.location=(.640,.10,.905); o.rotation_euler=(0,-.20,0); bpy.context.scene.collection.objects.link(o)
    par_sdf('ecran_dos',lambda x,y,z:boite(x,y,z,0,0,0,.010,.340,.061,.009),((-.02,.02),(-.36,.36),(-.08,.08)),.006,MAT['noir']).matrix_world=Matrix.Translation((.652,.10,.905))@Matrix.Rotation(-.20,4,'Y')
    M=Matrix.Translation((.470,.355,.835))@Matrix.Rotation(math.radians(-68),4,'Y')
    def volant(x,y,z): r=np.hypot(x,y); a=np.hypot(r-.172,z)-.0155; b=boite(x,y,z+.02,0,0,0,.060,.055,.022,.02); c=np.minimum(boite(x,y,z+.012,0,0,0,.012,.165,.007,.006),boite(x,y,z+.012,-.085,0,0,.085,.012,.007,.006)); return f.smin(f.smin(a,c,.02),b,.025)
    par_sdf('volant',volant,((-.20,.20),(-.20,.20),(-.06,.03)),.006,MAT['volant']).matrix_world=M
    par_sdf('colonne',lambda x,y,z:np.maximum(np.hypot(x-.0,y)-.030,np.abs(z+.11)-.09),((-.05,.05),(-.05,.05),(-.21,0)),.006,MAT['planche']).matrix_world=M
    for nom,(x0,x1,y0,y1,z) in dict(plancher=(-1.30,1.05,-.78,.78,.262),tablette=(-1.42,-1.00,-.70,.70,.955)).items():
        me=bpy.data.meshes.new(nom); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]); me.materials.append(MAT['moquette']); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nom,me))
def plaque(nom,x0,z,texture):
    q,n=surf(x0,0,z); M=repere(q+n*.010,(x0,0,.03)); me=bpy.data.meshes.new(nom); a,b=.235,.052; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); me.uv_layers.new(name='uv'); [setattr(me.uv_layers[0].data[i],'uv',k) for i,k in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(MAT['plaque']); o=bpy.data.objects.new(nom,me); o.matrix_world=M; bpy.context.scene.collection.objects.link(o)
    par_sdf(nom+'_support',lambda x,y,z:boite(x,y,z,0,0,0,.243,.060,.006,.005),((-.26,.26),(-.075,.075),(-.012,.012)),.006,MAT['plastique']).matrix_world=M@Matrix.Translation((0,0,-.007))
def etoile_logo():
    """l'étoile d'impact du logo, seule (le « Y » qui touche sa pointe basse est retiré) -> polygones centrés, rayon ~ 1"""
    from shapely.geometry import Polygon,box
    L=json.load(open(D+'/assets/logo/logo.json')); P=[Polygon(p).buffer(0) for p in L['blanc']]; z=box(715,60,1000,207.2); c=np.array([862.,157.]); ext=max((q for q in P if q.intersects(z.buffer(-20)) and q.contains(Polygon([(862+22*math.cos(t),157+20*math.sin(t)) for t in np.linspace(0,6.28,20)]).centroid.buffer(1))),key=lambda q:q.area)
    e=ext.intersection(z); e=max(e.geoms,key=lambda g:g.area) if hasattr(e,'geoms') else e; k=1/100.; tr=lambda r:[((x-c[0])*k,-(y-c[1])*k) for x,y in list(r.coords)[:-1]]
    trou=min((q for q in P if q.area<1200 and q.centroid.distance(e.centroid)<25),key=lambda q:q.centroid.distance(e.centroid),default=None); H=[tr(r) for r in e.interiors]
    return [tr(e.exterior)]+(H if H else [tr(trou.exterior)] if trou else [])
def lettres_logo(xmin,xmax,ymin,ymax,couche='blanc'):
    L=json.load(open(D+'/assets/logo/logo.json')); return [np.array(p) for p in L[couche] if xmin<np.min(np.array(p)[:,0]) and np.max(np.array(p)[:,0])<xmax and ymin<np.min(np.array(p)[:,1]) and np.max(np.array(p)[:,1])<ymax]
def enseigne(nom,polys,M,ep,mat):
    cu=bpy.data.curves.new(nom,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ep
    for p in polys: s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u=True; [setattr(s.points[i],'co',(a[0],a[1],0,1)) for i,a in enumerate(p)]
    cu.materials.append(mat); o=bpy.data.objects.new(nom,cu); o.matrix_world=M; bpy.context.scene.collection.objects.link(o); return o
def embleme():
    q,n=surf(1,0,.655); enseigne('embleme',[[(x*.062,y*.062) for x,y in p] for p in etoile_logo()],repere(q+n*.010,n),.0016,MAT['alu_clair'])
def tout(pas=.012):
    materiaux(D); V=carrosserie(pas)
    for n,(v,t) in V.items(): vitre(n,v,t,.042 if n in('parebrise','lunette') else .05 if n=='toit' else .014)
    for n,av,s in (('roue_av_g',1,1),('roue_av_d',1,-1),('roue_ar_g',0,1),('roue_ar_d',0,-1)): roue(n,av,s)
    passages(); retro('g',1); retro('d',-1); interieur(); plaque('plaque_av',1,.430,None); plaque('plaque_ar',-1,.520,None); embleme()
if __name__=='__main__':
    import time; T=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); tout(float(sys.argv[2]) if len(sys.argv)>2 else .012)
    c=bpy.data.collections.new('citadine'); bpy.context.scene.collection.children.link(c)
    for o in list(bpy.context.scene.collection.objects): bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]),compress=True); print('objets',len(c.objects),'triangles',sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'),round(time.time()-T,1),'s')
