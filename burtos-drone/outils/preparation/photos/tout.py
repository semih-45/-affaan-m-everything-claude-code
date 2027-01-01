import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, time, torch
sys.path.insert(0,ICI+'/../photos')
from agrandir import charger, agrandir
from PIL import Image
A=DEPOT+'/burtos-3d/sources/affiches/'
B={'le-big-states':(140,300,720,1045),'le-mac-10':(140,300,710,1070),'le-spicy':(190,300,670,965),'le-montagnard':(140,300,710,1015),
'poulet-merguez':(80,420,800,840),'steak-poulet':(50,400,860,860),'cordon-bleu-tenders':(80,390,810,870),'steak-tenders':(70,410,790,840)}
m=charger('../modeles/nomos2plksr.safetensors')
for k,b in B.items():
    t=time.time(); im=Image.open(A+k+'.png').convert('RGB').crop(b); agrandir(m,im,tuile=224,bord=24).save(f'{k}.png'); print(k,im.size,f'{time.time()-t:.0f}s',flush=True)
