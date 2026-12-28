"""plaque « BERRY 36 » et écran de bord (clins d'œil dans la citadine)"""
import os,io; from PIL import Image,ImageDraw,ImageFont; from fontTools.ttLib import TTFont
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
def police(n,t): f=TTFont(f'{D}/polices/{n}.woff2'); f.flavor=None; b=io.BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b,t)
W,H=1880,416; im=Image.new('RGB',(W,H),(245,247,250)); d=ImageDraw.Draw(im); bl=(20,66,190)
d.rectangle((0,0,190,H),fill=bl); d.rectangle((W-190,0,W,H),fill=bl); f=police('montserrat-latin-800-normal',250); d.text((W/2,H/2+4),'BERRY 36',font=f,fill=(12,14,18),anchor='mm')
g=police('montserrat-latin-800-normal',120); d.text((95,300),'F',font=g,fill='white',anchor='mm'); d.text((W-95,300),'36',font=g,fill='white',anchor='mm')
import math
for i in range(12): a=i*math.pi/6; d.ellipse((95+52*math.cos(a)-7,120+52*math.sin(a)-7,95+52*math.cos(a)+7,120+52*math.sin(a)+7),fill=(255,214,40))
d.rounded_rectangle((6,6,W-7,H-7),30,outline=(16,18,22),width=8); im.save(D+'/plaque.png')
W,H=1320,208; im=Image.new('RGB',(W,H),(3,10,26)); d=ImageDraw.Draw(im)
for x in range(W): k=x/W; d.line((x,0,x,H),fill=(int(4+10*k),int(16+40*k),int(44+90*k)))
f=police('montserrat-latin-800-normal',74); s=police('montserrat-latin-600-normal',30); d.text((120,104),'72',font=police('montserrat-latin-900-normal',120),fill=(235,245,255),anchor='mm'); d.text((252,140),'km/h',font=s,fill=(110,190,255),anchor='mm')
d.arc((20,4,220,204),150,390,fill=(80,180,255),width=8); d.text((660,80),'BERRY PARE-BRISE',font=police('montserrat-latin-800-normal',46),fill=(255,255,255),anchor='mm'); d.text((660,136),'VITRAGES OK',font=s,fill=(90,200,255),anchor='mm')
for i in range(6): d.rounded_rectangle((980+i*48,70,1016+i*48,138),8,fill=(70,170,255) if i<5 else (22,50,90))
im.save(D+'/ecran.png')
def alerte(nom,titre,sous,c1,c2):
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for x in range(W): k=abs(x/W-.5)*2; d.line((x,0,x,H),fill=tuple(int(a*(1-k)+b*k) for a,b in zip(c1,c2)))
    d.polygon([(150,38),(228,172),(72,172)],outline=(255,255,255),width=12); d.text((150,128),'!',font=police('montserrat-latin-900-normal',84),fill=(255,255,255),anchor='mm')
    # texte à droite : c'est la partie de l'écran que la caméra garde dans le cadre
    aj=lambda q,p_,mx,lg:next(f for f in (police(p_,k) for k in range(mx,20,-2)) if d.textlength(q,font=f)<=lg)
    d.text((985,80),titre,font=aj(titre,'montserrat-latin-900-normal',104,590),fill=(255,255,255),anchor='mm'); d.text((985,156),sous,font=aj(sous,'montserrat-latin-600-normal',40,560),fill=(255,226,210),anchor='mm'); im.save(D+f'/{nom}.png')
alerte('ecran_impact','IMPACT DÉTECTÉ','PARE-BRISE TOUCHÉ',(235,84,20),(120,26,8)); alerte('ecran_fissure','FISSURE !','REMPLACEMENT NÉCESSAIRE',(230,34,30),(110,8,14))
