# Masques SAM2 par couche, sur des recadrages, à partir de points (coordonnées en pixels de l'image HD)
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json, time, numpy as np, torch
from PIL import Image
from transformers import Sam2Model, Sam2Processor
M=AT+'/modeles/sam2'
torch.set_num_threads(4)
proc=Sam2Processor.from_pretrained(M); net=Sam2Model.from_pretrained(M).eval()
@torch.inference_mode()
def masque(im, boite, pos, neg, marge=40):
    W,H=im.size; x0,y0,x1,y1=[int(v) for v in boite]
    x0,y0,x1,y1=max(0,x0-marge),max(0,y0-marge),min(W,x1+marge),min(H,y1+marge)
    c=im.crop((x0,y0,x1,y1))
    pts=[[ [float(x-x0),float(y-y0)] for x,y in pos+neg ]]; lab=[[1]*len(pos)+[0]*len(neg)]
    bx=[[float(boite[0]-x0),float(boite[1]-y0),float(boite[2]-x0),float(boite[3]-y0)]]
    e=proc(images=c,input_points=[pts],input_labels=[lab],input_boxes=[bx],return_tensors='pt')
    r=net(**e,multimask_output=False)
    # itération : on redonne le masque basse résolution en entrée pour l'affiner
    e2={k:v for k,v in e.items()}; r=net(**e2,input_masks=r.pred_masks[:,0],multimask_output=False)
    lo=torch.nn.functional.interpolate(r.pred_masks[:,0].float(),size=(c.size[1],c.size[0]),mode='bicubic')[0,0]
    out=np.zeros((H,W),np.float32); out[y0:y1,x0:x1]=torch.sigmoid(lo*1.5).numpy()
    return out, float(r.iou_scores.flatten()[0])
