import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
from bokeh2 import bokeh
import os; D=DEPOT+'/burtos-drone/assets/fonds/'
bokeh('brut/060.jpg',D+'times.jpg',560,0,1535,2730,rayon=60,gain=7,sombre=.8,sat=1.3)
bokeh('brut/060.jpg',D+'braise.jpg',2450,0,1535,2730,rayon=60,gain=7,sombre=.85,sat=.55,teinte=(1.75,.62,.26))
bokeh('brut/062.jpg',D+'neige.jpg',2100,0,1944,3456,rayon=60,gain=7,sombre=.85,sat=.6,teinte=(.52,.86,1.5))
bokeh('brut/035.jpg',D+'or.jpg',1350,0,1500,2667,rayon=58,gain=8,sombre=.9,sat=1.1,teinte=(1.45,.84,.5))
