# Couches des tacos : le tacos entier (bords affinés) et les morceaux qui en sortiront, puis relief de chacun
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json; sys.path.insert(0,ICI+'/../photos')
from fabriquer import *
from relief import relief
L={'poulet-merguez':['merg1','merg2','merg3','pou2','pou3','pou4','fr1','fr2','fr3','fr5','fr7'],'steak-poulet':['viande','pou1','pou2','pou3','pou5','fr1','fr2','fr3','fr5'],'cordon-bleu-tenders':['cordon','ten1','ten2','fr1','fr2','fr3','fr4','fr5'],'steak-tenders':['viande','ten1','ten2','fr2','fr3','fr4','fr5','fr6','fr8']}
A=DEPOT+'/burtos-drone/assets/couches/'
for nom in sys.argv[1:]:
    img=np.asarray(Image.open(f'{nom}-sans-fleches.png').convert('RGB')); so=f'couches/{nom}'; os.makedirs(so,exist_ok=True); lire=lambda c:np.asarray(Image.open(f'masques/{nom}-{c}.png')).astype(np.float32)/255
    import glob; U=lire('tacos')
    for f in glob.glob(f'masques/{nom}-*.png'): U=np.maximum(U,np.asarray(Image.open(f)).astype(np.float32)/255) if U.shape==np.asarray(Image.open(f)).shape else U
    def plein(m):
        b=cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9))); cs,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); z=np.zeros_like(b); cv2.drawContours(z,[max(cs,key=cv2.contourArea)],-1,1,-1); return z.astype(np.float32)
    M={'tacos':plein(U)}; M.update({c:plein(lire(c)) for c in L[nom]}); cv2.imwrite(f'masques/{nom}-entier.png',(M['tacos']*255).astype(np.uint8))
    for c in M: bb=couche(nom,c,img,M,[c],None,so,rayon=9 if c=='tacos' else 6); json.dump(bb,open(f'{so}/{c}.json','w'))
    x0,y0,x1,y1=json.load(open(f'{so}/tacos.json')); ax,ay,R=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2; d=A+nom; os.makedirs(d,exist_ok=True); P=cv2.imread(f'prof-{nom}.png',-1).astype(np.float32)/65535; P=cv2.resize(P,(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC); R_=[]
    for c in [*L[nom],'tacos']:
        r=relief(nom,c,P,(ax,ay),R,d,nx=150 if c=='tacos' else 60,marge=.10 if c=='tacos' else .16,echelle=.34); R_.append(r); Image.open(f'{so}/{c}.png').save(f'{d}/{c}.webp',quality=92,method=4,alpha_quality=100)
    json.dump(dict(id=nom,couches=R_),open(f'{d}/couches.json','w')); print(nom,'relief fini',[(r['nom'],round(r['z'][0],2),round(r['z'][1],2)) for r in R_],flush=True)
