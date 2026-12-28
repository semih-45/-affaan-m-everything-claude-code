"""équilibre grave / médium / aigu et niveau de fichiers audio : python bandes.py fichier.wav [...]"""
import sys,numpy as np,soundfile as sf; from scipy.signal import stft
for f in sys.argv[1:]:
    x,sr=sf.read(f,always_2d=True); x=x[:32*sr]; fr,_,Z=stft(x.mean(1),sr,nperseg=8192); S=np.abs(Z)**2; b=lambda a,c:10*np.log10(S[(fr>=a)&(fr<c)].sum()/S.sum()); mono=x.mean(1); cote=(x[:,0]-x[:,-1])/2
    print(f.split('/')[-1].ljust(26),' '.join(f'{n} {b(a,c):.1f}' for n,a,c in(('<60',20,60),('60-150',60,150),('150-500',150,500),('500-2k',500,2000),('2-6k',2000,6000),('6k+',6000,20000))),'| efficace',round(20*np.log10(np.sqrt((x**2).mean())),1),'crête',round(float(np.abs(x).max()),2),'| largeur',round(10*np.log10((cote**2).mean()/(mono**2).mean()),1))
