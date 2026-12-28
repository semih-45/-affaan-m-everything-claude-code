"""Logo fourni par le client (JPEG) -> tracés vectoriels par couleur, sans rien redessiner.
   python vectoriser_logo.py  -> assets/logo/{contour,bleu,blanc}.svg, logo.json (polygones), couleurs.png (couleurs d'origine étalées)"""
import cv2,numpy as np,subprocess,json,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','logo'); E=8
im=cv2.imread(f'{D}/logo-original.jpg').astype(np.float32); H,W=im.shape[:2]
im[:, :7]=255; im[:, -8:]=255; im[-5:, :]=255; im[:2]=255                     # cadre noir de la capture d'écran
b,g,r=cv2.split(im); y=.114*b+.587*g+.299*r; up=lambda x,s:cv2.GaussianBlur(cv2.resize(x,(W*E,H*E),interpolation=cv2.INTER_CUBIC),(0,0),E*s)
Y=up(y,.30); BL=up(cv2.GaussianBlur(b-r,(0,0),.8),.5); R=Y             # la luminance est nette, la couleur du JPEG est deux fois moins fine : elle ne sert qu'à trier
teinte=BL>34; bleu=teinte&(Y>78)&(Y<205); blancT=(Y>132)&~(teinte&(Y<205))
# fond = blanc relié au bord de l'image
n,lab=cv2.connectedComponents(((Y>127)&~bleu).astype(np.uint8),connectivity=4); fond=lab==lab[E*3,E*3]
contour=~fond; blanc=blancT&contour
def propre(m,a):                                                            # retire les poussières de compression
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4); k=np.zeros(n,bool); k[1:]=s[1:,4]>a; m=k[l]
    n,l,s,_=cv2.connectedComponentsWithStats((~m).astype(np.uint8),connectivity=4); k=np.zeros(n,bool); k[:]=s[:,4]<=a; k[0]=False; return m|k[l]
out={}
for nom,m in (('contour',contour),('bleu',bleu&contour),('blanc',blanc)):
    m=propre(m,E*E*7); p=f'/tmp/_{nom}.pbm'
    with open(p,'wb') as f: f.write(f'P4\n{W*E} {H*E}\n'.encode()); f.write(np.packbits(m,axis=1).tobytes())
    subprocess.run(['potrace','-s','-a','.92','-O','1.0','-t','60','-u','10','-o',f'{D}/{nom}.svg',p],check=True); os.remove(p)
    # -> polygones en pixels du logo (y vers le bas)
    s=open(f'{D}/{nom}.svg').read(); tr=re.search(r'translate\(([-\d.]+),([-\d.]+)\) scale\(([-\d.]+),([-\d.]+)\)',s); tx,ty,sx,sy=map(float,tr.groups()); polys=[]
    for d in re.findall(r'<path d="([^"]+)"',s):
        tok=re.findall(r'[MmLlCcZz]|-?\d+\.?\d*',d); i=0; cur=np.zeros(2); pts=[]; cmd=None
        def nb(k):
            global i
        while i<len(tok):
            if re.match(r'[A-Za-z]',tok[i]): cmd=tok[i]; i+=1
            if cmd in 'Mm':
                v=np.array([float(tok[i]),float(tok[i+1])]); i+=2
                cur=v if cmd=='M' else cur+v; pts=[cur.copy()]; cmd='l' if cmd=='m' else 'L'
            elif cmd in 'Ll':
                v=np.array([float(tok[i]),float(tok[i+1])]); i+=2; cur=v if cmd=='L' else cur+v; pts.append(cur.copy())
            elif cmd in 'Cc':
                q=np.array([float(x) for x in tok[i:i+6]]).reshape(3,2); i+=6; q=q if cmd=='C' else cur+q
                L=np.linalg.norm(q[0]-cur)+np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[1]); k=int(np.clip(L*abs(sx)/E/1.6,3,40))
                for t in np.linspace(0,1,k+1)[1:]: pts.append((1-t)**3*cur+3*(1-t)**2*t*q[0]+3*(1-t)*t*t*q[1]+t**3*q[2])
                cur=q[2].copy()
            elif cmd in 'Zz':
                if len(pts)>2:
                    a=np.array(pts)*[sx,sy]+[tx,ty]; a/=E; a=a[np.r_[True,np.linalg.norm(np.diff(a,axis=0),axis=1)>1e-3]]
                    if np.linalg.norm(a[0]-a[-1])<1e-3: a=a[:-1]
                    polys.append(a.round(3).tolist())
                pts=[]
                if i<len(tok) and not re.match(r'[A-Za-z]',tok[i]): i+=1
    out[nom]=polys; print(nom,len(polys),'contours',sum(map(len,polys)),'points')
json.dump(dict(largeur=W,hauteur=H,**out),open(f'{D}/logo.json','w'))
# couleurs d'origine, étalées au-delà des bords (aucune bavure sur les arêtes 3D)
im0=cv2.imread(f'{D}/logo-original.jpg'); bl=(im0[...,0].astype(int)-im0[...,2]>120)&(im0[...,0]>215); bl=cv2.erode(bl.astype(np.uint8),np.ones((3,3)))>0; bl[:,:8]=0; bl[:,-9:]=0; bl[-6:]=0
c=np.where(bl[...,None],im0,0).astype(np.float32); a=bl.astype(np.float32); acc=np.zeros_like(c); wa=np.zeros_like(a)
for s in (2.,4.,8.,16.,40.,120.):
    k=cv2.GaussianBlur(a,(0,0),s); q=cv2.GaussianBlur(c,(0,0),s); w=np.clip(1-wa,0,1)*np.clip(k*6,0,1); acc+=q/np.maximum(k,1e-6)[...,None]*w[...,None]; wa+=w
cv2.imwrite(f'{D}/couleurs.png',np.clip(acc/np.maximum(wa,1e-6)[...,None],0,255).astype(np.uint8))
