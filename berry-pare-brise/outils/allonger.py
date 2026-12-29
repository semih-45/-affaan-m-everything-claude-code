"""allonge une musique en rejouant un passage : « début -> fin » est répété juste après « fin » (instants en secondes, sur un début de mesure)
   le raccord est un court fondu enchaîné terminé juste avant le temps fort, qui le masque ; le tempo ne bouge pas
   python outils/allonger.py entrée sortie début fin          entrée et sortie : deux fichiers .wav, ou deux dossiers de pistes"""
import sys,os,glob,numpy as np,soundfile as sf
def allonge(x,sr,a,b,fondu=.022,avant=.006):
    i,j=int(round(a*sr)),int(round(b*sr)); q,e=int(fondu*sr),int(avant*sr); u=np.linspace(0,np.pi/2,q)[:,None]; m=x[j-e-q:j-e]*np.cos(u)+x[i-e-q:i-e]*np.sin(u); return np.concatenate([x[:j-e-q],m,x[i-e:]])
if __name__=='__main__':
    E,S,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); F=[(E,S)] if E.endswith('.wav') else [(f,os.path.join(S,os.path.basename(f))) for f in sorted(glob.glob(E+'/*.wav'))]
    if not E.endswith('.wav'): os.makedirs(S,exist_ok=True)
    for f,s in F: x,sr=sf.read(f,always_2d=True); y=allonge(x,sr,a,b); sf.write(s,y.astype(np.float32),sr,subtype='FLOAT'); print(f'{os.path.basename(f)} : {len(x)/sr:.2f} s -> {len(y)/sr:.2f} s')
