"""découpe la prise de voix sur ses silences et pose chaque phrase à son instant dans le film
   python placer_voix.py prise.wav sortie.wav"""
import sys,json,os,numpy as np,soundfile as sf; from scipy.signal import resample_poly,butter,sosfilt
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); SR=48000
def morceaux(x,sr,seuil=-38.,pause=.20,mini=.12):
    """[(début, fin)] des passages parlés, séparés par au moins « pause » seconde de silence"""
    e=np.sqrt(np.convolve(x**2,np.ones(int(.02*sr))/int(.02*sr),'same')); on=20*np.log10(np.maximum(e,1e-7)/e.max())>seuil; i=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); S=[[a/sr,b/sr] for a,b in zip(i[::2],i[1::2])]; R=[]
    for a,b in S:
        if R and a-R[-1][1]<pause: R[-1][1]=b
        elif b-a>=mini: R.append([a,b])
    return R
def etire(x,f):
    """accélère (f>1) sans changer la hauteur : WSOLA simple"""
    if abs(f-1)<.01: return x
    import librosa; return librosa.effects.time_stretch(x.astype(np.float32),rate=f)
def traite(x):
    """voix de pub : coupe les graves inutiles, présence, compression douce"""
    x=sosfilt(butter(2,85/(SR/2),'high',output='sos'),x); pr=sosfilt(butter(2,[2600/(SR/2),7500/(SR/2)],'band',output='sos'),x); x=x+.42*pr; e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); g=np.maximum(e/max(1e-9,np.percentile(e[e>e.max()*.05],70)),1e-3); return np.tanh(x*np.minimum(1.8,g**-.42)/max(1e-9,np.abs(x).max())*1.5)
if __name__=='__main__':
    C=json.load(open(D+'/config/voix.json')); x,sr=sf.read(sys.argv[1]); x=x if x.ndim==1 else x.mean(1); M=morceaux(x,sr); P=C['calage']; print(len(M),'morceaux :',' '.join(f'{a:.2f}-{b:.2f}' for a,b in M)); y=np.zeros(int(SR*33.5))
    if len(M)!=sum(q['morceaux'] for q in P): print('ATTENTION : attendu',sum(q['morceaux'] for q in P),'morceaux'); 
    k=0
    for q in P:
        L=M[k:k+q['morceaux']]; k+=q['morceaux']
        if q.get('muet'): continue
        s=x[max(0,int((L[0][0]-.04)*sr)):int((L[-1][1]+.10)*sr)]; s=resample_poly(s,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr)); d=len(s)/SR; f=max(1.,d/q['max']) if 'max' in q else 1.; s=etire(s,min(f,1.22)); n=int(.012*SR); s[:n]*=np.linspace(0,1,n); s[-2*n:]*=np.linspace(1,0,2*n); i=int((q['t']-.04)*SR); y[i:i+len(s)]+=s[:len(y)-i]; print(f"{q['texte'][:40]:42s} {d:.2f} s -> {len(s)/SR:.2f} s, de {q['t']:.2f} à {q['t']+len(s)/SR:.2f}")
    y=traite(y); sf.write(sys.argv[2],(y*.8).astype(np.float32),SR,subtype='PCM_24')
