# Fond flou façon objectif lumineux : recadrage vertical d'une photo de ville, disques de lumière, couleurs réglées, centre plus calme
import sys, cv2, numpy as np
def bokeh(src,dst,x,y,w,h,larg=1296,rayon=52,gain=9,sombre=.55,sat=1.35,teinte=(1,1,1),seuil=.5):
    im=cv2.imread(src); H,W=im.shape[:2]; im=im[max(0,y):y+h,max(0,x):x+w]; im=cv2.resize(im,(larg,int(round(larg*16/9))),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    im=cv2.GaussianBlur(im,(0,0),2.2); L=im**2.2; m=L.max(2,keepdims=True); L=L*(1+gain*np.clip((m-seuil)/(1-seuil),0,1)**2); r=rayon; n=int(np.ceil(r))+2; yy,xx=np.mgrid[-n:n+1,-n:n+1]; d=np.hypot(xx,yy); k=np.clip(r+.7-d,0,1)*(1+.35*np.clip(d/r,0,1)**8); k/=k.sum()
    B=cv2.filter2D(L,-1,k.astype(np.float32),borderType=cv2.BORDER_REFLECT_101); g=B.mean(2,keepdims=True); B=np.maximum(g+(B-g)*sat,0)*sombre*np.array(teinte[::-1],np.float32); B=B/(1+B*.35)
    cv2.imwrite(dst,(np.clip(B,0,1)**(1/2.2)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
    import os; os.makedirs('fonds',exist_ok=True)
    bokeh('brut/035.jpg','fonds/or.jpg',1350,0,1500,2667,rayon=58,gain=7,sombre=.95,teinte=(1.12,.92,.66))
    bokeh('brut/062.jpg','fonds/or2.jpg',300,0,1944,3456,rayon=62,gain=6,sombre=.8,teinte=(1.1,.9,.7))
    bokeh('brut/060.jpg','fonds/rose.jpg',560,0,1535,2730,rayon=62,gain=7,sombre=.85)
    bokeh('brut/060.jpg','fonds/rose2.jpg',2500,0,1535,2730,rayon=62,gain=7,sombre=.85)
    bokeh('brut/062.jpg','fonds/ville2.jpg',2100,0,1944,3456,rayon=62,gain=7,sombre=.9)
    bokeh('brut/062.jpg','fonds/ville3.jpg',3240,0,1944,3456,rayon=62,gain=7,sombre=.9)
