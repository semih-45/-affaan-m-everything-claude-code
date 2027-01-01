"""retrouve chaque phrase de config/voix.json dans la prise de voix (transcription Whisper alignée lettre à lettre, puis coupe au creux du son)
   et la pose à son instant dans le film
   python placer_voix.py prise.wav sortie.wav [modèle whisper : small] [--reprend 15=1] [--reprise 7=phrase.wav]
   --reprend 15=1 : la phrase n° 15 est mal dite ; ses mots, qui ouvrent aussi la phrase n° 1, sont repris là-bas
   --reprise 7=phrase.wav : la phrase n° 7 a changé ; elle vient de ce fichier (voir reprise.py), le reste de la prise ne bouge pas"""
import sys,json,os,re,unicodedata,numpy as np,soundfile as sf,calage as ca; from scipy.signal import resample_poly,butter,sosfilt
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); SR=48000
def lettres(s):
    """« Et jusqu'à 300 € » -> « etjusquatroiscentseuros »"""
    s=s.lower().replace('300','trois cents').replace('150','cent cinquante').replace('€',' euros').replace('km',' kilometres '); return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode())
def ecoute(x,sr,modele,garde):
    """-> [(lettre, instant)] entendues dans la prise ; le résultat est gardé dans le fichier « garde » pour ne pas réécouter la même prise"""
    if os.path.exists(garde) and os.path.getmtime(garde)>os.path.getmtime(garde[:-len('.lettres.json')]): return json.load(open(garde))
    from faster_whisper import WhisperModel
    y=resample_poly(x,16000//np.gcd(16000,sr),sr//np.gcd(16000,sr)).astype(np.float32); s,_=WhisperModel(modele,device='cpu',compute_type='int8',cpu_threads=2).transcribe(y,language='fr',word_timestamps=True,beam_size=3); R=[]
    for a in s:
        for w in a.words: q=lettres(w.word); R+=[(c,float(w.start+(w.end-w.start)*(i+.5)/len(q))) for i,c in enumerate(q)]
    json.dump(R,open(garde,'w')); return R
def aligne(A,B):
    """alignement de deux suites de lettres -> pour chaque lettre de A, l'indice de la lettre de B en face (ou None)"""
    n,m=len(A),len(B); C=np.zeros((n+1,m+1)); C[:,0]=np.arange(n+1); C[0]=np.arange(m+1)
    for i in range(1,n+1):
        for j in range(1,m+1): C[i,j]=min(C[i-1,j]+1,C[i,j-1]+1,C[i-1,j-1]+(A[i-1]!=B[j-1])*1.2)
    i,j,R=n,m,[None]*n
    while i and j:
        if C[i,j]==C[i-1,j-1]+(A[i-1]!=B[j-1])*1.2: R[i-1]=j-1 if A[i-1]==B[j-1] else None; i-=1; j-=1
        elif C[i,j]==C[i-1,j]+1: i-=1
        else: j-=1
    return R
def phrases(x,sr,P,modele,garde,reprend={}):
    """[(début, fin)] de chaque phrase dans la prise, et part des lettres reconnues ; reprend={i: j} : la phrase i est lue au début de la phrase j"""
    E=ecoute(x,sr,modele,garde); T=[lettres(q['texte']) for q in P]; R=aligne(''.join(T),''.join(c for c,_ in E)); e=np.sqrt(np.convolve(x**2,np.ones(int(.02*sr))/int(.02*sr),'same')); e/=e.max(); k=0; B=[]; S=[]; M=[]
    for t in T: M.append([None if j is None else E[j][1] for j in R[k:k+len(t)]]); q=[(i,E[j][1]) for i,j in enumerate(R[k:k+len(t)]) if j is not None]; k+=len(t); B.append((q[0][1]-.055*q[0][0],q[-1][1]+.055*(len(t)-1-q[-1][0]))); S.append(len(q)/len(t))
    C=[max(0.,B[0][0]-.3)]
    for (_,f),(d,_) in zip(B,B[1:]): a,b=sorted((f,d)); a,b=int((a-.10)*sr),int((b+.10)*sr); w=e[a:b]; L=np.flatnonzero(w<w.min()+.006); C.append((a+int(np.median(L)))/sr)      # creux entre deux phrases
    C.append(min(len(x)/sr,B[-1][1]+.6)); Z=[]
    for a,b in zip(C,C[1:]): w=e[int(a*sr):int(b*sr)]; Z.append((max(a,a+np.flatnonzero(w>.035*w.max())[0]/sr-.03),min(b,a+np.flatnonzero(w>.012)[-1]/sr+.09)))      # le souffle d'avant la phrase est enlevé
    for i,j in reprend.items():      # la coupe se fait au creux du son, entre la dernière lettre voulue et la suivante
        n=len(T[i]); assert T[j].startswith(T[i]),(T[i],T[j])
        if len(T[j])==n: Z[i]=Z[j]; continue
        a=next(q for q in M[j][:n][::-1] if q); b=next(q for q in M[j][n:] if q); u,v=int((a-.02)*sr),int((b+.04)*sr); Z[i]=(Z[j][0],(u+int(np.argmin(e[u:v])))/sr)
    return Z,S
def force(x):
    """niveau de la voix sans les silences"""
    e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); return np.sqrt((e[e>e.max()*.12]**2).mean())
def etire(x,f):
    """accélère (f>1) sans changer la hauteur"""
    if abs(f-1)<.01: return x
    import librosa; return librosa.effects.time_stretch(x.astype(np.float32),rate=f)
def traite(x):
    """voix de pub : coupe les graves inutiles, présence, compression douce"""
    x=sosfilt(butter(2,85/(SR/2),'high',output='sos'),x); pr=sosfilt(butter(2,[2600/(SR/2),7500/(SR/2)],'band',output='sos'),x); x=x+.42*pr; e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')); g=np.maximum(e/max(1e-9,np.percentile(e[e>e.max()*.05],70)),1e-3); return np.tanh(x*np.minimum(1.8,g**-.42)/max(1e-9,np.abs(x).max())*1.5)
if __name__=='__main__':
    OPT={'--reprend':{},'--reprise':{}}
    while (k:=next((i for i,a in enumerate(sys.argv) if a in OPT),None)): i,v=sys.argv[k+1].split('=',1); OPT[sys.argv[k]][int(i)]=v; del sys.argv[k:k+2]
    REP={i:int(v) for i,v in OPT['--reprend'].items()}; NEUF=OPT['--reprise']
    P=json.load(open(D+'/config/voix.json'))['calage']; x,sr=sf.read(sys.argv[1]); x=x if x.ndim==1 else x.mean(1); Z,S=phrases(x,sr,[{'texte':q['ancien']} if i in NEUF and 'ancien' in q else q for i,q in enumerate(P)],sys.argv[3] if len(sys.argv)>3 else 'small',sys.argv[1]+'.lettres.json',REP); y=np.zeros(int(SR*(ca.DUREE+1.5))); fin=0.; F0=np.median([force(x[int(a*sr):int(b*sr)]) for a,b in Z])
    for k,(q,(a,b),r) in enumerate(zip(P,Z,S)):
        s,sr_=x[int(a*sr):int(b*sr)],sr
        if k in NEUF: s,sr_=sf.read(NEUF[k]); s=s if s.ndim==1 else s.mean(1); e=np.sqrt(np.convolve(s**2,np.ones(int(.02*sr_))/int(.02*sr_),'same')); on=np.flatnonzero(e>e.max()*.02); s=s[max(0,on[0]-int(.03*sr_)):on[-1]+int(.09*sr_)]
        s=resample_poly(s,SR//np.gcd(SR,sr_),sr_//np.gcd(SR,sr_)); d=len(s)/SR; f=max(1.,d/q['max']) if 'max' in q else 1.; s=etire(s,min(f,1.22)); g=float(np.clip(F0/force(s),.4,2.4))*10**(q.get('plus',0)/20); s=s*g; n=int(.012*SR); s[:n]*=np.linspace(0,1,n); s[-2*n:]*=np.linspace(1,0,2*n); i=int((q['t']-.03)*SR); y[i:i+len(s)]+=s[:len(y)-i]; t1=q['t']-.03+len(s)/SR
        print(f"{q['texte'][:46]:47s}prise {a:5.2f}-{b:5.2f}  reconnu {r:4.0%}  x{min(f,1.22):.2f}  niveau {20*np.log10(g):+.1f} dB  film {q['t']:.2f} à {t1:.2f}"+('  CHEVAUCHE' if q['t']-.03<fin-.02 else '')); fin=t1
    y=traite(y); sf.write(sys.argv[2],(y*.8).astype(np.float32),SR,subtype='PCM_24')
