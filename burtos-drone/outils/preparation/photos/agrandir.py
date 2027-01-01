# Agrandit x4 un recadrage d'affiche avec Real-ESRGAN (tuiles + recouvrement), sur CPU.
import sys, time, numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4)
def charger(chemin):
    m = ModelLoader(device='cpu').load_from_file(chemin); m.eval(); return m
@torch.inference_mode()
def agrandir(m, im, tuile=192, bord=16):
    a = torch.from_numpy(np.asarray(im.convert('RGB')).astype(np.float32)/255).permute(2,0,1)[None]
    _,_,H,W = a.shape; s = m.scale
    out = torch.zeros(1,3,H*s,W*s); 
    for y in range(0,H,tuile):
        for x in range(0,W,tuile):
            y0,x0 = max(0,y-bord),max(0,x-bord); y1,x1 = min(H,y+tuile+bord),min(W,x+tuile+bord)
            r = m(a[:,:,y0:y1,x0:x1])
            yy1,xx1 = min(H,y+tuile),min(W,x+tuile)
            out[:,:,y*s:yy1*s,x*s:xx1*s] = r[:,:,(y-y0)*s:(y-y0+yy1-y)*s,(x-x0)*s:(x-x0+xx1-x)*s]
    return Image.fromarray((out[0].clamp(0,1).permute(1,2,0).numpy()*255+.5).astype(np.uint8))
if __name__ == '__main__':
    modele, src, dst, x0,y0,x1,y1 = sys.argv[1:8]
    m = charger(modele); im = Image.open(src).convert('RGB').crop(tuple(int(v) for v in (x0,y0,x1,y1)))
    t = time.time(); r = agrandir(m, im); r.save(dst); print(dst, im.size, '->', r.size, f'{time.time()-t:.1f}s')
