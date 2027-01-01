# Times Square aux couleurs de BUR-TOS : chaque écran et panneau publicitaire reçoit un visuel tiré des affiches ; les petites enseignes sont effacées
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys; sys.path.insert(0,ICI+'/../photos'); sys.path.insert(0,ICI)
from couches import *
from fleches_tacos import tuiles
from visuels import *
Image.MAX_IMAGE_PIXELS=None
V=AT+'/ville/'; k=5184/2000
img=np.asarray(Image.open(V+'brut/062.jpg').convert('RGB')); H,W=img.shape[:2]
if 'effacer' in sys.argv:
    R=lambda L:[tuple(v) for v in L]; m=np.zeros((H,W),np.uint8)
    def rc(x0,y0,x1,y1,s=None):
        z=np.zeros((H,W),np.uint8); z[int(y0):int(y1),int(x0):int(x1)]=1
        if s: z=cv2.dilate(((img.max(2)>s)&(z>0)).astype(np.uint8),np.ones((23,23)))
        m[z>0]=1
    rc(2560,290,2735,440,60); rc(2905,370,2985,545,60)                                   # H&M
    rc(3700,1425,3765,1665,60); rc(3722,1700,3775,1925,60); rc(3750,1480,3790,1600,60)    # Ernst & Young, petits ronds
    rc(2385,1985,2545,2062,70); rc(2300,1945,2358,2045,70)                                # sunglass hut
    rc(3745,1785,3800,1960,70)
    r,n=tuiles(img,m); Image.fromarray(r).save(V+'times-net.png'); print('effacé',n); sys.exit()
img=np.asarray(Image.open(V+'times-net.png')).astype(np.float32)
def pose(vis,C,lum=1.,flou=.9,halo=.10):
    """visuel (image PIL) plaqué dans le quadrilatère C (haut-gauche, haut-droite, bas-droite, bas-gauche), comme un écran allumé"""
    global img
    v=np.asarray(vis.convert('RGB')).astype(np.float32); h,w=v.shape[:2]; C=np.float32(C); L=int(max(np.linalg.norm(C[1]-C[0]),np.linalg.norm(C[2]-C[3]))); e=max(1,w/max(L,1)); v=cv2.GaussianBlur(v,(0,0),max(.3,.42*e))
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),C); p=cv2.warpPerspective(v,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=np.zeros((H,W),np.float32); cv2.fillConvexPoly(a,np.round(C*16).astype(np.int32),1,cv2.LINE_AA,4); a=cv2.GaussianBlur(a,(0,0),flou)
    img=img*(1-a[...,None])+p*lum*a[...,None]
    if halo: x0,y0,x1,y1=[int(t) for t in (*C.min(0),*C.max(0))]; s=(x1-x0)*.35; g=cv2.GaussianBlur(cv2.resize(a,(W//8,H//8)),(0,0),s/8); g=cv2.resize(g,(W,H))*(1-a); img=img+(g*halo)[...,None]*np.array([255,178,30],np.float32)*(img/255*.8+.2)
def sombre(C,f=.25,fl=14):
    global img
    a=np.zeros((H,W),np.float32); cv2.fillConvexPoly(a,np.int32(C),1); a=cv2.GaussianBlur(a,(0,0),6)[...,None]; x0,y0=np.int32(C).min(0)-40; x1,y1=np.int32(C).max(0)+40; z=img.copy(); z[y0:y1,x0:x1]=cv2.GaussianBlur(img[y0:y1,x0:x1],(0,0),fl); img=img*(1-a)+z*f*a
D=V+'visuels/'; I=lambda n:Image.open(D+n+'.png'); K=lambda L:[(x*k,y*k) for x,y in L]
sombre(K([(1812,340),(1900,340),(1900,420),(1812,425)]),.25,12); sombre(K([(535,30),(610,95),(600,135),(535,95)]),.35,10)
# --- grands panneaux de gauche (vus en biais) : coordonnées sur la vue de 2000 px
pose(large('le-montagnard',['LE','MONTAGNARD'],w=1700,h=1000,cote=-1),K([(0,0),(458,122),(403,352),(0,228)]),.95)
pose(large('le-big-states',['LE BIG','STATES'],w=1700,h=1050,cote=1),K([(588,200),(868,432),(842,650),(512,548)]),1.)
pose(haut('le-spicy',['LE SPICY'],w=900,h=1150),K([(788,62),(941,236),(938,405),(780,275)]),1.)
pose(rayons(900,420),K([(470,0),(700,0),(696,178),(560,90)]),.9)
pose(haut('le-mac-10',['LE','MAC-10'],w=900,h=1500),K([(884,420),(957,484),(940,694),(852,668)]),1.)
pose(haut('le-montagnard',['LE','MONTAGNARD'],w=900,h=1500),K([(958,484),(1032,536),(1031,723),(950,697)]),1.)
pose(haut('le-spicy',['LE SPICY'],w=900,h=1560),K([(1034,538),(1089,530),(1089,638),(1032,636)]),.95)
f=rayons(1100,1300); poser(f,ajuste('BUR',900,430),550,420); poser(f,ajuste('TOS',900,430),550,900); pose(f,K([(1031,637),(1103,641),(1103,727),(1030,722)]),.9)
pose(I('l-bigstates'),K([(1106,599),(1157,614),(1157,664),(1105,650)]),1.); sombre(K([(1105,651),(1157,666),(1157,694),(1105,676)]),.3,8)
pose(haut('le-mac-10',['LE','MAC-10']),K([(1168,652),(1187,655),(1187,720),(1168,722)]),.9); pose(haut('le-spicy',['LE SPICY'],w=900,h=900),K([(1166,732),(1188,734),(1188,775),(1167,776)]),.9)
# reflets sur la façade vitrée : couleurs des affiches, très estompées
pose(haut('le-big-states',['LE BIG','STATES'],w=620,h=1950,ph=.5),[(2890,1142),(3009,1136),(3009,1534),(2890,1532)],.95)
# FOREVER 21 : lettres, vitrine
# --- tour centrale, de haut en bas
f=Image.new('RGB',(1200,800),(10,9,8)); poser(f,ajuste('20H',900,420),600,400) if 0 else poser(f,produit('le-burtos',h=760),600,400); 
T=[('b-burtos',[(3289,1013),(3412,996),(3414,1077),(3290,1094)]),('h-mac10',[(3303,1108),(3447,1094),(3453,1326),(3303,1334)]),('n-burtos',[(3303,1341),(3453,1333),(3455,1393),(3303,1400)]),('b-nuit',[(3322,1412),(3436,1403),(3438,1479),(3322,1487)]),('h-spicy',[(3324,1490),(3452,1478),(3460,1668),(3332,1676)]),('h-bigstates',[(3334,1683),(3461,1674),(3472,1893),(3342,1897)]),('l-merguez',[(3345,1910),(3470,1905),(3474,2018),(3345,2020)]),('l-cordon',[(3352,2052),(3470,2050),(3472,2122),(3354,2124)])]
for n,C in T: pose(I(n),C,1.,.8,.12)
# --- droite
pose(large('poulet-merguez',['POULET','MERGUEZ'],cote=-1),K([(1507,553),(1686,514),(1700,626),(1513,648)]),1.)
pose(I('l-cordon'),K([(1700,500),(1908,368),(1953,660),(1702,712)]),1.); pose(rayons(500,900),K([(1922,360),(2000,304),(2000,640),(1968,650)]),.95); pose(I('l-bigstates'),K([(1648,222),(2000,-60),(2000,210),(1660,420)]),.95) 
pose(haut('le-montagnard',['LE','MONTAGNARD'],w=560,h=1500,ph=.4),K([(1472,639),(1497,637),(1507,738),(1480,752)]),.9); pose(haut('le-spicy',['LE SPICY'],w=560,h=1500,ph=.4),K([(1499,636),(1517,637),(1526,757),(1508,745)]),.8)
pose(I('n-burtos'),K([(1672,688),(1728,682),(1729,735),(1673,739)]),1.);
# lumière des écrans : elle déborde dans l'air et se reflète sur la chaussée
ec=np.clip((img[...,0]-170)/80,0,1)*np.clip((img[...,1]-120)/80,0,1)*np.clip((150-img[...,2])/90,0,1); ec[int(820*k):]=0; p=cv2.resize(ec,(W//16,H//16),interpolation=cv2.INTER_AREA)
air=cv2.resize(cv2.GaussianBlur(p,(0,0),9),(W,H)); ho=int(868*k); m=np.zeros_like(p); hh=ho//16; src=p[:hh][::-1]; n=min(m.shape[0]-hh,src.shape[0]); m[hh:hh+n]=src[:n]; m=cv2.GaussianBlur(m,(0,0),sigmaX=5,sigmaY=26); sol=cv2.resize(m,(W,H)); sol[:ho]=0; sol=cv2.GaussianBlur(sol,(0,0),12)
img=img+air[...,None]*np.array([30,20,5],np.float32)+np.clip(sol*2.6,0,1)[...,None]*np.array([255,172,38],np.float32)*(img/255*1.25+.05)
img=img.clip(0,255).astype(np.uint8); Image.fromarray(img).save(V+'times-burtos.png'); v=Image.fromarray(img).crop((int(880*k),0,int(1760*k),int(1000*k))); v.thumbnail((1700,1900)); v.save(V+'vue-times.jpg',quality=90); u=Image.fromarray(img); u.thumbnail((1800,1800)); u.save(V+'vue-times2.jpg',quality=88); print('ok')
