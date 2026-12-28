"""textes et pictogrammes nets, dessinés par-dessus la 3D (toutes les positions sont en 1080 x 1920)
   python habillage.py temps largeur sortie.png   -> aperçu d'une image d'habillage"""
import os,sys,json,math,numpy as np,skia
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); TX=json.load(open(D+'/config/textes.json'))
clamp=lambda x,a=0.,b=1.:min(b,max(a,x)); p=lambda t,a,b:clamp((t-a)/(b-a)); eo=lambda x,n=3:1-(1-x)**n; ei=lambda x,n=3:x**n; mix=lambda a,b,k:a+(b-a)*k
def rebond(x,s=1.70158): return 0. if x<=0 else 1. if x>=1 else 1+(s+1)*(x-1)**3+s*(x-1)**2
def _polices():
    from fontTools.ttLib import TTFont; os.makedirs(D+'/donnees/polices',exist_ok=True); R={}
    for n,f in dict(noir='montserrat-latin-900-italic',droit='montserrat-latin-900-normal',gras='montserrat-latin-800-normal',demi='montserrat-latin-600-normal').items():
        o=f'{D}/donnees/polices/{f}.ttf'
        if not os.path.exists(o): q=TTFont(f'{D}/assets/polices/{f}.woff2'); q.flavor=None; q.save(o)
        R[n]=skia.Typeface.MakeFromFile(o)
    return R
PO=_polices(); ANC=json.load(open(D+'/donnees/ancres.json')) if os.path.exists(D+'/donnees/ancres.json') else None
BL=skia.ColorSetRGB(255,255,255); BLEU=((150,214,255),(38,122,255)); BLANC=((255,255,255),(214,232,255))
def police(n,t): f=skia.Font(PO[n],t); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); return f
def largeur(tx,n,t,esp=0.): f=police(n,t); return f.measureText(tx)+esp*t*max(0,len(tx)-1)
def ajuste(tx,n,lmax,tmax,esp=0.): return min(tmax,tmax*lmax/max(1.,largeur(tx,n,tmax,esp)))
def chemin(tx,f,esp=0.):
    """contour du texte, départ en (0,0) sur la ligne de base ; esp = espacement en cadratins"""
    g=f.textToGlyphs(tx); w=f.getWidths(g); P=skia.Path(); x=0.
    for i,(a,l) in enumerate(zip(g,w)):
        q=f.getPath(a)
        if q is not None: q=skia.Path(q); q.offset(x,0); P.addPath(q)
        x+=l+esp*f.getSize()
    return P,x-esp*f.getSize()
def peinture(c1,c2=None,y0=0,y1=1,a=1.,flou=0.,filtre=None):
    q=skia.Paint(AntiAlias=True)
    if c2 is None: q.setColor(skia.ColorSetARGB(int(255*clamp(a)),*c1))
    else: q.setShader(skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[skia.ColorSetRGB(*c1),skia.ColorSetRGB(*c2)])); q.setAlphaf(clamp(a))
    if flou: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,flou))
    if filtre: q.setImageFilter(filtre)
    return q
def texte(c,tx,x,y,t,pol='noir',col=BLANC,a=1.,al='c',esp=0.,ombre=1.,lueur=.0,ech=(1.,1.),flou=(0.,0.),incl=0.,rogne=None):
    """écrit une ligne : y = ligne de base ; ech = échelle autour du centre du mot ; flou = traînée ; rogne = (haut, bas) masque"""
    if a<=.004: return 0
    f=police(pol,t); P,l=chemin(tx,f,esp); x0=x-(l/2 if al=='c' else l if al=='d' else 0); hc=t*.70; c.save()
    if rogne: c.clipRect(skia.Rect.MakeLTRB(-200,rogne[0],1280,rogne[1]),True)
    c.translate(x0+l/2,y-hc/2); c.scale(*ech); 
    if incl: c.skew(incl,0)
    c.translate(-l/2,hc/2); filt=skia.ImageFilters.Blur(max(.01,flou[0]),max(.01,flou[1])) if max(flou)>.3 else None
    if ombre: c.save(); c.translate(0,t*.045); c.drawPath(P,peinture((0,6,22),a=.62*ombre*a,flou=t*.11)); c.restore(); c.drawPath(P,peinture((0,8,30),a=.55*ombre*a,flou=t*.028))
    if lueur: c.drawPath(P,peinture((40,130,255),a=lueur*a,flou=t*.17))
    c.drawPath(P,peinture(col[0],col[1],-hc,0,a,filtre=filt)); c.restore(); return l
def frappe(c,tx,x,y,t,T,t0,t1,col=BLANC,pol='noir',lueur=.35,al='c',sens=1,esp=0.):
    """arrivée sur un temps fort : gros, flou, puis en place ; sortie rapide sur le côté"""
    if T<t0-.10 or T>t1+.14: return
    k=p(T,t0-.10,t0+.03); e=1+.85*(1-eo(k,2)); r=1+.055*math.exp(-13*max(0,T-t0-.03))*math.cos(26*max(0,T-t0-.03))*(k>=1); a=eo(p(T,t0-.10,t0),2); o=ei(p(T,t1,t1+.14),2); sc=e*r*(1+.018*(T-t0))
    texte(c,tx,x+sens*520*o,y,t,pol,col,a*(1-o),al,esp,1.,lueur+1.1*math.exp(-7*max(0,T-t0))*(T>=t0),(sc,sc),(30*o+16*(1-k),0),-.25*o*sens)
def monte(c,tx,x,y,t,T,t0,t1,col=BLANC,pol='noir',lueur=.25,al='c',esp=0.,d=.26):
    """ligne qui monte derrière un masque, sort vers le bas"""
    if T<t0 or T>t1+.18: return
    k=eo(p(T,t0,t0+d),4); o=ei(p(T,t1,t1+.18),2); h=t*1.02; texte(c,tx,x,y+h*(1-k)+h*o,t,pol,col,min(1,k*3)*(1-o*.3),al,esp,1.,lueur,(1,1),(0,14*(1-k)+10*o),0,(y-t*1.15,y+t*.30))
def barre(c,x,y,l,h,T,t0,t1,col=((120,205,255),(30,110,255)),al='c'):
    """parallélogramme lumineux (rappel du soulignement du logo)"""
    if T<t0 or T>t1+.18: return
    k=eo(p(T,t0,t0+.30),4); o=ei(p(T,t1,t1+.18),2); w=l*k*(1-o); x0=x-(l/2 if al=='c' else 0); x1=x0+l*o; i=h*.9; P=skia.Path(); P.moveTo(x1+i,y); P.lineTo(x1+w+i,y); P.lineTo(x1+w,y+h); P.lineTo(x1,y+h); P.close(); c.drawPath(P,peinture((50,140,255),a=.75,flou=h*1.1)); q=skia.Paint(AntiAlias=True); q.setShader(skia.GradientShader.MakeLinear([(x0,0),(x0+l,0)],[skia.ColorSetRGB(*col[0]),skia.ColorSetRGB(*col[1])])); c.drawPath(P,q)
def voile(c,y0,y1,a,haut=False):
    """dégradé sombre derrière les textes"""
    q=skia.Paint(); cs=[skia.ColorSetARGB(0,1,6,20),skia.ColorSetARGB(int(255*a),1,6,20)]; q.setShader(skia.GradientShader.MakeLinear([(0,y0),(0,y1)],cs[::-1] if haut else cs)); c.drawRect(skia.Rect.MakeLTRB(0,0 if haut else y0,1080,y1 if haut else 1920),q)
def reticule(c,x,y,T,t0,t1,r=26):
    k=eo(p(T,t0,t0+.25)); o=p(T,t1,t1+.12); a=(1-o)*min(1,k*2)
    if a<=0: return
    q=peinture((190,232,255),a=a); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(4); g=peinture((60,150,255),a=a*.8,flou=9); g.setStyle(skia.Paint.kStroke_Style); g.setStrokeWidth(9); R=r*(2.4-1.4*k); c.drawCircle(x,y,R,g); c.drawCircle(x,y,R,q); c.drawCircle(x,y,6*k,peinture((255,255,255),a=a))
def trait(c,A,B,k,a):
    if k<=0 or a<=0: return
    M=(B[0],A[1]+(B[1]-A[1])*.0); P=skia.Path(); P.moveTo(*A); P.lineTo(*B); m=skia.PathMeasure(P,False); S=skia.Path(); m.getSegment(0,m.getLength()*k,S,True)
    for w,al,fl,cl in((10,.7*a,8,(50,140,255)),(3.6,a,0,(200,234,255))): q=peinture(cl,a=al,flou=fl); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(S,q)
def picto(c,nom,x,y,t,a=1.):
    c.save(); c.translate(x,y); s=t/24; c.scale(s,s)
    if nom=='tel': P=svg("M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z")
    elif nom=='mail': P=svg("M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z")
    else: P=svg("M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z")
    P.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(P,peinture((40,130,255),a=.8*a,flou=3)); c.drawPath(P,peinture((255,255,255),(170,222,255),2,22,a)); c.restore()
def svg(d):
    """petit lecteur de tracé SVG (M L H V C S Z, absolu et relatif)"""
    import re; tk=re.findall(r'[MmLlHhVvCcSsZz]|-?(?:\d+\.\d+|\.\d+|\d+)',d); P=skia.Path(); i=0; x=y=sx=sy=0.; cx=cy=0.; op=None
    def n():
        nonlocal i; v=float(tk[i]); i+=1; return v
    while i<len(tk):
        if tk[i].isalpha(): op=tk[i]; i+=1
        r=op.islower(); o=op.upper(); bx,by=(x,y) if r else (0,0)
        if o=='M': x,y=bx+n(),by+n(); P.moveTo(x,y); sx,sy=x,y; op='l' if r else 'L'
        elif o=='L': x,y=bx+n(),by+n(); P.lineTo(x,y)
        elif o=='H': x=bx+n(); P.lineTo(x,y)
        elif o=='V': y=by+n(); P.lineTo(x,y)
        elif o=='C': a=[n() for _ in range(6)]; cx,cy=bx+a[2],by+a[3]; P.cubicTo(bx+a[0],by+a[1],cx,cy,bx+a[4],by+a[5]); x,y=bx+a[4],by+a[5]; continue
        elif o=='S': a=[n() for _ in range(4)]; c1=(2*x-cx,2*y-cy); cx,cy=bx+a[0],by+a[1]; P.cubicTo(*c1,cx,cy,bx+a[2],by+a[3]); x,y=bx+a[2],by+a[3]; continue
        elif o=='Z': P.close(); x,y=sx,sy
        cx,cy=x,y
    return P
def anc(sec,T,n):
    """position écran suivie (interpolée entre les images)"""
    d=ANC[sec]; i=T*30; a,b=str(int(math.floor(i))),str(int(math.floor(i))+1); u=i-math.floor(i); A=d.get(a) or d.get(b); B=d.get(b) or A
    if not A or n not in A: return None
    A,B=A[n],B[n]; return (mix(A[0],B[0],u)*1080,mix(A[1],B[1],u)*1920) if A[2]>0 else None
# ------------------------------------------------------------------ les scènes
def scene(c,T):
    X=540
    # 0-4 s : impact, fissure
    if .8<T<4.15:                                              # en haut : le bas de l'image est pris par l'écran de bord
        voile(c,360,640,.55*p(T,.9,1.05)*(1-p(T,3.85,4.)),True)
        for k,t0,t1,cl in(('impact',1.,1.88,BLANC),('fissure',2.,2.88,BLANC)): frappe(c,TX[k],X,520,ajuste(TX[k],'noir',900,172),T,t0,t1,cl,sens=-1)
        if T>2.85:
            k=p(T,3.72,4.02); e=1+2.6*ei(k,3); t=ajuste(TX['panique'],'noir',910,150)
            if T<3.72: frappe(c,TX['panique'],X,520,t,T,3.,9.,BLEU)
            elif k<1: texte(c,TX['panique'],X,520-260*ei(k,3),t,'noir',BLEU,1-k*k,ech=(e,e),lueur=.5,flou=(14*k,14*k))
    # 4-8 s : le logo, « on ouvre bientôt »
    if 5.8<T<7.6:
        voile(c,1010,1330,.62*p(T,5.9,6.2)*(1-p(T,7.25,7.5))); frappe(c,TX['ouvre_1'],X,1275,ajuste(TX['ouvre_1'],'noir',920,150),T,6.,7.22,BLANC,sens=1); frappe(c,TX['ouvre_2'],X,1408,ajuste(TX['ouvre_2'],'noir',800,122),T,6.5,7.26,BLEU,sens=-1); barre(c,X,1448,520,11,T,6.62,7.2)
    # 9-10 s : « on change tout ! »
    if 8.8<T<10.1: voile(c,1130,1420,.55*p(T,8.9,9.1)*(1-p(T,9.9,10.05))); frappe(c,TX['change_1'],X-6,1300,ajuste(TX['change_1'],'noir',700,132),T,9.,9.86,BLANC,sens=-1); frappe(c,TX['change_2'],X,1470,ajuste(TX['change_2'],'noir',640,196),T,9.5,9.86,BLEU,sens=1,lueur=.6)
    # 10-14 s : un nom par vitrage, relié à la pièce
    if 9.9<T<14.1 and ANC:
        voile(c,1150,1430,.60*p(T,9.95,10.1)*(1-p(T,13.85,14.05)))
        for i,(n,ps) in enumerate(zip(TX['vitrages'],('parebrise','ar_d','lunette','toit'))):
            t0,t1=10.+i,10.86+i; t=ajuste(n,'noir',900,138); q=anc('voiture',T,ps)
            if t0-.05<=T<=t1+.14 and q:
                A=(clamp(q[0],90,990),clamp(q[1],250,1100)); B=(X,1392-t*.86); trait(c,(A[0]+(B[0]-A[0])*.07,A[1]+(B[1]-A[1])*.07),B,eo(p(T,t0+.02,t0+.28)),1-p(T,t1,t1+.10)); reticule(c,*A,T,t0,t1)
            frappe(c,n,X,1392,t,T,t0,t1,BLANC,sens=1 if i%2 else -1); barre(c,X,1428,min(620,largeur(n,'noir',t)*.7),12,T,t0+.06,t1-.02)
        if T>13.4: monte(c,TX['retros'],X,1512,56,T,13.5,13.86,BLEU)
    # 14-18 s : « tout vitrage automobile »
    if 13.9<T<17.9: voile(c,1120,1400,.62*p(T,13.95,14.15)*(1-p(T,17.6,17.85))); frappe(c,TX['tout_1'],X,1318,ajuste(TX['tout_1'],'noir',900,150),T,14.,17.62,BLANC,sens=1); frappe(c,TX['tout_2'],X,1462,ajuste(TX['tout_2'],'noir',900,150),T,14.5,17.66,BLEU,sens=-1); barre(c,X,1502,560,12,T,14.66,17.6)
    # 18-22 s : 300 €
    if 17.85<T<22.1:
        k=eo(p(T,19.75,20.05)); voile(c,170,470,.45*p(T,17.95,18.1)*(1-k),True); y=mix(300,502,k); t=ajuste(TX['offre_1'],'noir',mix(620,560,k),mix(150,132,k)); frappe(c,TX['offre_1'],X,y,t,T,18.,21.78,BLANC,sens=-1); 
        if T>19.9: frappe(c,TX['offre_2'],X,972,ajuste(TX['offre_2'],'noir',640,140),T,20.,21.82,BLEU,sens=1,lueur=.6); barre(c,X,1006,430,12,T,20.14,21.76)
    # 22-26 s : la zone
    if 21.95<T<26.05 and ANC:
        voile(c,1110,1380,.72*p(T,22.,22.2)*(1-p(T,25.7,25.95)))
        for n,t0 in ANC['villes'].items():
            q=anc('carte',T,n)
            if q and T>t0 and T<25.75:
                a=eo(p(T,t0,t0+.18))*(1-p(T,25.45,25.7)); cl=((255,255,255),(226,240,255))
                if n in('Bourges','Montluçon'): texte(c,n,q[0],q[1]+(-24 if n=='Bourges' else 48),37,'gras',cl,a,ombre=1.4)
                else: g=q[0]<540 or n=='Guéret'; texte(c,n,q[0]+(-22 if g else 22),q[1]-4,37,'gras',cl,a,'d' if g else 'g',ombre=1.4)
        frappe(c,TX['zone_1'],X,1288,ajuste(TX['zone_1'],'noir',900,146),T,22.,25.66,BLANC,sens=-1)
        if 22.3<T<24.0: n=int(round(150*clamp(mix(ANC['avance'][str(min(780,int(T*30)))],ANC['avance'][str(min(780,int(T*30)+1))],T*30%1)))); texte(c,f'{n} KM',X,1462,150,'noir',BLEU,eo(p(T,22.3,22.5)),lueur=.5)
        monte(c,TX['zone_2'],X,1368,64,T,24.,25.66,BLANC); frappe(c,TX['zone_3'],X,1482,ajuste(TX['zone_3'],'noir',900,122),T,24.,25.7,BLEU,sens=1,lueur=.6); barre(c,X,1516,520,12,T,24.12,25.6)
    # 26-32 s : écran de fin
    if T>=26.1:
        voile(c,1130,1330,.80*p(T,26.2,26.6)); t=ajuste(TX['fin_titre'],'noir',890,104); frappe(c,TX['fin_titre'],X,306,t*(1+.04*math.exp(-6*max(0,T-30.))*(T>=30)),T,26.5,99.,BLANC,sens=1,lueur=.55+.8*math.exp(-5*max(0,T-30))*(T>=30))
        t=ajuste(TX['telephone'],'droit',760,112,.012); l=largeur(TX['telephone'],'droit',t,.012); pt=1+.035*math.exp(-6*max(0,T-28.))*(T>=28)+.045*math.exp(-6*max(0,T-30.))*(T>=30)
        if T>=26.95: k=rebond(p(T,27.0,27.3)); picto(c,'tel',X-(l+112)/2-8,1330-t*.36-43*k,86*max(.01,k)); frappe(c,TX['telephone'],X+56,1330,t*pt,T,27.,99.,BLANC,'droit',lueur=.55+.8*math.exp(-5*max(0,T-30))*(T>=30),esp=.012)
        t=ajuste(TX['email'],'gras',720,54); l=largeur(TX['email'],'gras',t)
        if T>=27.45: k=rebond(p(T,27.5,27.8)); picto(c,'mail',X-(l+66)/2-4,1412-t*.34-27*k,54*max(.01,k)); monte(c,TX['email'],X+33,1412,t,T,27.5,99.,((255,255,255),(200,230,255)),'gras')
        if T>=27.9:                                            # pastille de l'offre
            k=rebond(p(T,28.,28.28),2.2); a=p(T,28.,28.1); t=ajuste(TX['fin_offre'],'noir',640,56); l=largeur(TX['fin_offre'],'noir',t)+84; h=t*1.62; c.save(); c.translate(X,1494); c.scale(max(.01,k),max(.01,k)); P=skia.Path(); i=h*.24; P.moveTo(-l/2+i,-h/2); P.lineTo(l/2+i,-h/2); P.lineTo(l/2-i,h/2); P.lineTo(-l/2-i,h/2); P.close(); c.drawPath(P,peinture((40,130,255),a=.8*a,flou=22)); q=skia.Paint(AntiAlias=True,Alphaf=a); q.setShader(skia.GradientShader.MakeLinear([(-l/2,0),(l/2,0)],[skia.ColorSetRGB(36,120,255),skia.ColorSetRGB(20,70,214)])); c.drawPath(P,q)
            s_=((T-28.3)%2.)/.55
            if 0<s_<1 and T>28.3: c.save(); c.clipPath(P,True); xx=-l/2-120+(l+240)*s_; q=skia.Paint(AntiAlias=True); q.setShader(skia.GradientShader.MakeLinear([(xx-70,0),(xx+70,0)],[0x00FFFFFF,0x88FFFFFF,0x00FFFFFF])); c.drawPaint(q); c.restore()
            texte(c,TX['fin_offre'],0,t*.355,t,'noir',((255,255,255),(236,245,255)),a,ombre=.35); c.restore()
        monte(c,TX['fin_zone'],X,1588,ajuste(TX['fin_zone'],'gras',760,42),T,28.5,99.,((205,232,255),(150,206,255)),'gras')
def dessine(T,W=1080):
    """-> (H,W,4) uint8, couleurs prémultipliées"""
    H=W*16//9; A=np.zeros((H,W,4),np.uint8); s=skia.Surface(A,colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType) if True else None; c=s.getCanvas(); c.scale(W/1080,W/1080); scene(c,T); s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None; return A
if __name__=='__main__':
    import cv2; L=[]
    for t in sys.argv[1].split(','): A=dessine(float(t),int(sys.argv[2])).astype(np.float32); f=np.array([60,34,14],np.float32); L.append((A[...,2::-1]+f*(1-A[...,3:]/255)).clip(0,255).astype(np.uint8))
    cv2.imwrite(sys.argv[3],np.hstack(L))
