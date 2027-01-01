"""met bout à bout des phrases dites à part (fichiers, ou passages d'une prise) pour refaire une seule prise dans l'ordre de config/voix.json, à donner ensuite à placer_voix.py
   python prise.py sortie.wav p0.wav p1.wav v4.wav:3.04-3.91 p6.wav …      « fichier:a-b » = passage de a à b secondes"""
import sys,re,numpy as np,soundfile as sf; from scipy.signal import resample_poly
SR=24000; BLANC=.45; Y=[np.zeros(int(.3*SR))]; t=.3
for m in sys.argv[2:]:
    q=re.fullmatch(r'(.+):([\d.]+)-([\d.]+)',m); f=q[1] if q else m; x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); x=x[int(float(q[2])*sr):int(float(q[3])*sr)] if q else x
    x=resample_poly(x,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr)); e=np.sqrt(np.convolve(x**2,np.ones(int(.02*SR))/int(.02*SR),'same')); on=np.flatnonzero(e>e.max()*.02); x=x[max(0,on[0]-int(.04*SR)):on[-1]+int(.10*SR)]; x=x/np.sqrt((e[e>e.max()*.12]**2).mean())*.10      # sans ses silences, toutes les phrases à la même force
    n=int(.01*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); print(f'{t:6.2f} à {t+len(x)/SR:6.2f} s  {m}'); Y+=[x,np.zeros(int(BLANC*SR))]; t+=len(x)/SR+BLANC
y=np.concatenate(Y); sf.write(sys.argv[1],(y/max(1.,np.abs(y).max()/.97)).astype(np.float32),SR,subtype='PCM_16'); print(f'prise de {len(y)/SR:.1f} s')
