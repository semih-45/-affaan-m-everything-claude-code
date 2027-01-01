# Photo de ville + carte de profondeur -> décor 3D : grille de disparités (0 = loin, 1 = près) et image
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
V=AT+'/ville/'; A=DEPOT+'/burtos-drone/assets/ville/'
def faire(nom,src,prof,fov,nx,dil=3,q=92,gain=None):
    im=Image.open(V+src).convert('RGB'); W,H=im.size; d=cv2.imread(V+prof,-1).astype(np.float32)/65535; d=cv2.medianBlur(d,5); h,w=d.shape
    if dil: d=cv2.dilate(d,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    ny=int(round(nx*H/W)); X,Y=np.meshgrid(np.linspace(0,w-1,nx+1),np.linspace(0,h-1,ny+1)); g=cv2.remap(d,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR); g.astype(np.float32).tofile(A+nom+'.bin')
    if gain is not None: im=gain(im)
    im.save(A+nom+'.jpg',quality=q,subsampling=0); f=H/2/np.tan(np.radians(fov/2)); json.dump(dict(w=W,h=H,f=float(f),nx=nx,ny=ny),open(A+nom+'.json','w')); print(nom,(W,H),(nx,ny),round(f),os.path.getsize(A+nom+'.jpg')//1024,'Ko')
import os
def chaud(im):
    """photo de rue verdâtre ramenée vers une nuit bleue et ambre"""
    a=np.asarray(im).astype(np.float32)/255; l=a.max(2,keepdims=True); o=a*np.array([1.06,.97,1.02]); h=np.clip((l-.45)/.45,0,1); o=o*(1-h*.35)+l*np.array([1.,.80,.50])*h*.35; s=1-np.clip(l/.35,0,1); o=o*(1-s*.35)+l*np.array([.62,.80,1.25])*s*.35; return Image.fromarray((o.clip(0,1)*255).astype(np.uint8))
for n in sys.argv[1:]:
    if n=='skyline': faire(n,'skyline.png','prof-skyline.png',60,420)
    if n=='vide': faire(n,'vide.png','prof-vide.png',62,400,gain=chaud)
    if n=='times': faire(n,'times-burtos.png','prof-times.png',56,420)
