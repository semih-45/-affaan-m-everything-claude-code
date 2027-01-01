"""remplace le son d'un film fini sans recalculer l'image (autre voix, autre musique) : quelques secondes au lieu d'un assemblage complet
   python outils/changer_son.py film.mp4 son.wav sortie.mp4 [début dans le son, en secondes : celui du film par défaut, comme compo.py]"""
import os,sys,subprocess,tempfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
from compo import piste,ca
film,son,sortie=sys.argv[1:4]; t0=float(sys.argv[4]) if len(sys.argv)>4 else ca.DEBUT
if os.path.abspath(film)==os.path.abspath(sortie): sys.exit('la sortie doit être un autre fichier que le film')
d=float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',film],capture_output=True,text=True,check=True).stdout)
with tempfile.TemporaryDirectory() as T:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',film,'-i',piste(son,t0,t0+d,T),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',sortie],check=True)
print(sortie,f'{d:.3f} s')
