# Couches photo propres : bords affinés (ViTMatte), couleur de bord débarrassée du fond jaune, flèches effacées (LaMa)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import numpy as np, torch, cv2, time, json, os
from PIL import Image
MOD=AT+'/modeles/'
_m={}
def vitmatte():
    if 'v' not in _m:
        from transformers import VitMatteForImageMatting, VitMatteImageProcessor, VitMatteConfig
        net=VitMatteForImageMatting(VitMatteConfig.from_pretrained(MOD+'vitmatte'))
        sd=torch.load(MOD+'vitmatte/pytorch_model.bin',map_location='cpu',weights_only=True); r=net.load_state_dict(sd,strict=False); print('vitmatte',len(r.missing_keys),len(r.unexpected_keys))
        _m['v']=(VitMatteImageProcessor.from_pretrained(MOD+'vitmatte'),net.eval())
    return _m['v']
def lama():
    if 'l' not in _m:
        import onnxruntime as ort; o=ort.SessionOptions(); o.intra_op_num_threads=4; o.log_severity_level=3
        _m['l']=ort.InferenceSession(MOD+'lama_fp32.onnx',o,providers=['CPUExecutionProvider'])
    return _m['l']
@torch.inference_mode()
def affiner(img,masque,rayon=9,tuile=768,rec=96):
    """img HxWx3 uint8, masque 0..1 -> alpha 0..1 ; seule la bande autour du contour est recalculée"""
    H,W=masque.shape; b=(masque>.5).astype(np.uint8); ker=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    sur=cv2.erode(b,ker(rayon)); peut=cv2.dilate(b,ker(rayon)); tri=np.where(sur>0,255,np.where(peut>0,128,0)).astype(np.uint8)
    out=np.where(tri==255,1.,0.).astype(np.float32); poids=np.zeros((H,W),np.float32); acc=np.zeros((H,W),np.float32); proc,net=vitmatte(); n=0
    pas=tuile-rec
    for y in range(0,max(1,H-rec),pas):
        for x in range(0,max(1,W-rec),pas):
            y1,x1=min(H,y+tuile),min(W,x+tuile); y0,x0=max(0,y1-tuile),max(0,x1-tuile); t=tri[y0:y1,x0:x1]
            if not (t==128).any(): continue
            e=proc(images=Image.fromarray(img[y0:y1,x0:x1]),trimaps=Image.fromarray(t),return_tensors='pt'); a=net(**e).alphas[0,0,:y1-y0,:x1-x0].float().numpy(); n+=1
            w=np.minimum.outer(np.minimum(np.arange(y1-y0)+1,np.arange(y1-y0)[::-1]+1),np.minimum(np.arange(x1-x0)+1,np.arange(x1-x0)[::-1]+1)).astype(np.float32); w=np.minimum(w,rec/2)
            acc[y0:y1,x0:x1]+=a*w; poids[y0:y1,x0:x1]+=w
    u=(tri==128); out[u]=(acc/np.maximum(poids,1e-6))[u]; return out.clip(0,1),n
def reboucher(img,trou,marge=110,maxi=1400):
    """LaMa (512x512) sur chaque zone à reboucher : recadrage local carré, réduit si besoin"""
    img=img.copy(); n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(trou.astype(np.uint8),np.ones((25,25))),8); H,W=trou.shape
    for i in range(1,n):
        x,y,w,h=st[i,:4]; c0=max(w,h)+2*marge; cx,cy=x+w/2,y+h/2; x0,y0=int(max(0,min(W-c0,cx-c0/2))),int(max(0,min(H-c0,cy-c0/2))); x1,y1=min(W,x0+c0),min(H,y0+c0)
        c=img[y0:y1,x0:x1]; m=((trou[y0:y1,x0:x1]>0)&(lab[y0:y1,x0:x1]==i)).astype(np.float32)
        cc=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA if c.shape[0]>512 else cv2.INTER_CUBIC); mm=(cv2.resize(m,(512,512))>.01).astype(np.float32)
        r=lama().run(None,{'image':cc.transpose(2,0,1)[None].astype(np.float32)/255,'mask':mm[None,None]})[0][0].transpose(1,2,0)
        r=cv2.resize(r.clip(0,255).astype(np.uint8),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
        d=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2.5)[...,None].clip(0,1); img[y0:y1,x0:x1]=(c*(1-d)+r*d).astype(np.uint8)
    return img
def couleur(img,a):
    """couleur de l'objet seule (sans le fond qui bave dans les bords)"""
    from pymatting import estimate_foreground_ml
    return (estimate_foreground_ml(img.astype(np.float64)/255,a.astype(np.float64))*255).clip(0,255).astype(np.uint8)
