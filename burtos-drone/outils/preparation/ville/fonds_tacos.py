import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
from bokeh2 import bokeh
import cv2, numpy as np
D=DEPOT+'/burtos-drone/assets/fonds/'
bokeh('brut/060.jpg',D+'rose.jpg',560,0,1535,2730,rayon=60,gain=7,sombre=.72,sat=1.25,teinte=(1.05,.55,1.25))
bokeh('brut/062.jpg',D+'bleu.jpg',3100,0,1944,3456,rayon=62,gain=8,sombre=.85,sat=.8,teinte=(.42,.80,1.55))
bokeh('times-burtos.png',D+'jaune.jpg',2420,0,1944,3456,rayon=62,gain=5,sombre=.62,sat=1.1,teinte=(1.1,.92,.8))
bokeh('brut/062.jpg',D+'violet.jpg',1500,0,1944,3456,rayon=62,gain=8,sombre=.75,sat=.7,teinte=(.95,.55,1.5))
V=[cv2.resize(cv2.imread(D+n+'.jpg'),(360,640)) for n in ('rose','bleu','jaune','violet','times','braise','neige','or')]; cv2.imwrite('fonds/planche2.jpg',np.hstack(V))
