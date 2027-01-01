import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import pickle,numpy as np,cv2
from PIL import Image
P=pickle.load(open('miettes.pkl','rb')); ids=[0,2,4,5,6,7,8,9,11,12,1,13, 3,10,15,3]; A=np.zeros((1024,1024,4),np.uint8); el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
for n,i in enumerate(ids):
    r=P[i][2]; q=(r[...,3]>128).astype(np.uint8); q[:7]=0; q[-7:]=0; q[:,:7]=0; q[:,-7:]=0; q=cv2.morphologyEx(q,cv2.MORPH_OPEN,el(13 if q.sum()>2500 else 7))
    # le jaune du fond resté collé au bord
    hsv=cv2.cvtColor(r[...,:3],cv2.COLOR_RGB2HSV); j=((hsv[...,0]>21)&(hsv[...,0]<32)&(hsv[...,1]>215)&(hsv[...,2]>225)).astype(np.uint8); bord=q-cv2.erode(q,el(9)); q[(cv2.dilate(j,el(3))>0)&(bord>0)]=0; q=cv2.morphologyEx(q,cv2.MORPH_OPEN,el(7))
    k,l,st,_=cv2.connectedComponentsWithStats(q,8); q=(l==1+np.argmax(st[1:,4])).astype(np.uint8) if k>1 else q; q=cv2.erode(q,el(3))
    a=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.3); rgb=r[...,:3].astype(np.float32); w=(a>.9).astype(np.float32)[...,None]
    for s in (2,5,12): g=cv2.GaussianBlur(rgb*w,(0,0),s); k2=cv2.GaussianBlur(w,(0,0),s)[...,None]; f=(w[...,0]<.5)&(k2[...,0]>1e-3); rgb[f]=(g/np.maximum(k2,1e-5))[f]; w=np.maximum(w,f[...,None].astype(np.float32))
    ys,xs=np.nonzero(a>.02); rgb=rgb[ys.min():ys.max()+1,xs.min():xs.max()+1]; a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,wd=a.shape; s=min(2.2,228/max(h,wd)); rgb=cv2.resize(rgb,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC).clip(0,255); a=cv2.resize(a,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1); h,wd=a.shape
    y,x=(n//4)*256+(256-h)//2,(n%4)*256+(256-wd)//2; A[y:y+h,x:x+wd]=np.dstack([rgb.astype(np.uint8),(a*255).astype(np.uint8)])
Image.fromarray(A,'RGBA').save(DEPOT+'/burtos-drone/assets/miettes/atlas.webp',quality=92,alpha_quality=100)
f=Image.new('RGB',(1024,1024),(60,60,66)); f.paste(Image.fromarray(A[...,:3]),(0,0),Image.fromarray(A[...,3])); f.resize((512,512)).save('atlas.jpg',quality=88)
