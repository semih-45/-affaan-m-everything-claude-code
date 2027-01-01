# Visuels BUR-TOS pour les écrans de Times Square : vraies affiches et versions recadrées (fond rayonnant des affiches + photo du produit + nom)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
R=DEPOT+'/'; AFF=R+'burtos-3d/sources/affiches/'; HD=AT+'/hd/'; L=json.load(open(R+'burtos-drone/assets/lettrage/lettres.json'))
def rayons(w,h,cx=.5,cy=.45,n=13,tors=.55):
    """fond des affiches : rayons orange courbés sur jaune"""
    y,x=np.mgrid[0:h,0:w].astype(np.float32); dx,dy=(x-cx*w),(y-cy*h); r=np.hypot(dx,dy)/max(w,h); a=np.arctan2(dy,dx)+tors*r; s=np.sin(a*n); m=np.clip(s*6*max(.15,1)+.0,0,1)*np.clip(r*5,0,1)
    j=np.array([255,208,3],np.float32); o=np.array([255,176,16],np.float32); return Image.fromarray((j+(o-j)*m[...,None]).astype(np.uint8))
def texte(t,cap,blanc=(255,255,255),noir=(8,6,4),cerne=.1,espace=.4,ecart=.035):
    """mot en lettres d'affiche, hauteur de capitale cap"""
    W=sum((espace if c==' ' else L['glyphes'][c]['l']+ecart) for c in t); m=.35; im=Image.new('L',(int((W+2*m)*cap*2),int((1.5+2*m)*cap*2)),0); d=ImageDraw.Draw(im); x=m
    def courbe(c):
        P=[]; 
        for i,q in enumerate(c):
            if len(q)==2 or i==0: P.append((q[0],q[1]))
            else:
                p0=P[-1]
                for k in range(1,11): u=k/10; v=1-u; P.append((v**3*p0[0]+3*v*v*u*q[0]+3*v*u*u*q[2]+u**3*q[4], v**3*p0[1]+3*v*v*u*q[1]+3*v*u*u*q[3]+u**3*q[5]))
        return P
    a=np.zeros((im.height,im.width),np.uint8)
    for c in t:
        if c==' ': x+=espace; continue
        g=L['glyphes'][c]; z=np.zeros_like(a)
        for k in g['c']: q=np.array([[(x+u)*cap*2,(m+1.2-v)*cap*2] for u,v in courbe(k)]); y=np.zeros_like(a); cv2.fillPoly(y,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4); z=cv2.absdiff(z,y)
        a=np.maximum(a,z); x+=g['l']+ecart
    r=int(cerne*cap*2); e=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))); e=cv2.GaussianBlur(e,(0,0),1.2); al=e.astype(np.float32)/255; f=a.astype(np.float32)[...,None]/255; rgb=np.array(noir)*(1-f)+np.array(blanc)*f
    o=Image.fromarray(np.dstack([rgb,al*255]).astype(np.uint8),'RGBA'); b=o.getbbox(); o=o.crop(b); return o.resize((o.width//2,o.height//2),Image.LANCZOS)
def produit(nom,h=None,w=None):
    p=Image.open(R+f'burtos-3d/assets/produits/{nom}.png').convert('RGBA'); b=p.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox(); p=p.crop(b); s=(h/p.height) if h else w/p.width; return p.resize((int(p.width*s),int(p.height*s)),Image.LANCZOS)
def poser(f,p,cx,cy): f.paste(p,(int(cx-p.width/2),int(cy-p.height/2)),p)
def ajuste(t,larg,cap): 
    o=texte(t,cap); return o if o.width<=larg else texte(t,cap*larg/o.width)
def large(nom,lignes,w=1600,h=900,cote=1):
    f=rayons(w,h,.5+.2*cote,.5); p=produit(nom,h=h*1.12) if 'le-' in nom else produit(nom,w=w*.52); poser(f,p,w*(.5+.24*cote),h*.52); H=len(lignes)
    for i,t in enumerate(lignes): o=ajuste(t,w*.46,h*.22); poser(f,o,w*(.5-.24*cote),h*(.5+(i-(H-1)/2)*.27))
    return f
def haut(nom,lignes,w=900,h=1500,ph=.66):
    f=rayons(w,h,.5,.42); p=produit(nom,h=h*ph) if 'le-' in nom else produit(nom,w=w*.95)
    if p.width>w*.9: p=p.resize((int(w*.9),int(p.height*w*.9/p.width)),Image.LANCZOS)
    poser(f,p,w*.5,h*.40); H=len(lignes)
    for i,t in enumerate(lignes): o=ajuste(t,w*.88,h*.115); poser(f,o,w*.5,h*(.86+(i-(H-1)/2)*.125))
    return f
def logo(w=1200,h=600,sous=True,fond=None):
    f=fond or rayons(w,h); g=Image.open(R+'burtos-3d/sources/logo/logo-original.png').convert('RGB').crop((400,905,1960,1345 if not sous else 1500)); s=min(w*.94/g.width,h*.9/g.height); return f,g,s
if __name__=='__main__':
    D=AT+'/ville/visuels/'
    haut('le-big-states',['LE BIG','STATES']).save(D+'h-bigstates.png'); haut('le-spicy',['LE SPICY']).save(D+'h-spicy.png'); haut('le-montagnard',['LE','MONTAGNARD']).save(D+'h-montagnard.png'); haut('le-mac-10',['LE','MAC-10']).save(D+'h-mac10.png')
    large('poulet-merguez',['POULET','MERGUEZ'],cote=-1).save(D+'l-merguez.png'); large('steak-poulet',['POULET','CURRY']).save(D+'l-curry.png') if 0 else None
    large('le-big-states',['LE BIG','STATES']).save(D+'l-bigstates.png'); large('le-montagnard',['LE','MONTAGNARD'],cote=-1).save(D+'l-montagnard.png'); large('cordon-bleu-tenders',['CORDON-BLEU','TENDERS']).save(D+'l-cordon.png')
    f=rayons(1400,520); o=texte('BUR-TOS',300); o=o.resize((int(o.width*1250/o.width),int(o.height*1250/o.width))); poser(f,o,700,260); f.save(D+'b-burtos.png')
    f=rayons(1500,420); poser(f,ajuste('LIVRAISON DE NUIT',1400,230),750,210); f.save(D+'b-nuit.png')
    f=Image.new('RGB',(1400,520),(10,9,8)); o=texte('BUR-TOS',300,blanc=(255,205,20),noir=(10,9,8)); o=o.resize((1250,int(o.height*1250/o.width))); poser(f,o,700,260); f.save(D+'n-burtos.png')
    import glob; V=sorted(glob.glob(D+'*.png')); S=Image.new('RGB',(1800,1000),(30,30,30)); x=y=0; hl=0
    for v in V:
        i=Image.open(v).convert('RGB'); i.thumbnail((360,420)); 
        if x+i.width>1800: x=0; y+=hl+8; hl=0
        S.paste(i,(x,y)); x+=i.width+8; hl=max(hl,i.height)
    S.save(D+'../visuels.jpg',quality=88)
