# Relief estimé à partir de la photo (Depth Anything V2 Small, licence Apache 2.0)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, numpy as np, torch, cv2, time
from PIL import Image
from transformers import AutoModelForDepthEstimation
M=AT+'/modeles/depth'; net=AutoModelForDepthEstimation.from_pretrained(M).eval()
@torch.inference_mode()
def prof(im,cote=1022):
    W,H=im.size; s=cote/max(W,H); w,h=max(14,int(round(W*s/14))*14),max(14,int(round(H*s/14))*14)
    a=np.asarray(im.convert('RGB').resize((w,h),Image.LANCZOS)).astype(np.float32)/255; a=(a-[.485,.456,.406])/[.229,.224,.225]
    d=net(torch.from_numpy(a).permute(2,0,1)[None].float()).predicted_depth[0].numpy(); return (d-d.min())/(d.max()-d.min())
if __name__=='__main__':
    for s in sys.argv[1:]:
        src,dst,cote=s.split(':'); t=time.time(); d=prof(Image.open(src),int(cote)); cv2.imwrite(dst,(d*65535).astype(np.uint16)); print(dst,d.shape,f'{time.time()-t:.0f}s')
