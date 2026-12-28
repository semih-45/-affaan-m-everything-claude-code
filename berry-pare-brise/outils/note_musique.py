"""compare des musiques : note de qualité (audiobox-aesthetics, 1 à 10), tempo, respect des temps forts, équilibre du son
   python note_musique.py fichier.wav [...]"""
import sys,numpy as np,soundfile as sf,torch; torch.set_num_threads(3); import librosa; from audiobox_aesthetics.infer import initialize_predictor
P=initialize_predictor(); FORTS=[1,2,4,4.5,5,5.5,8,9,10,11,12,13,14,16,18,18.5,19,19.5,20,22,24,26,28,30]
for f in sys.argv[1:]:
    x,sr=sf.read(f,always_2d=True,dtype='float32'); x=x[:32*sr]; n=P.forward([{'path':torch.from_numpy(x.T.copy()),'sample_rate':sr}])[0]; m=librosa.resample(x.mean(1),orig_sr=sr,target_sr=22050); o=librosa.onset.onset_strength(y=m,sr=22050,hop_length=256); t=np.arange(len(o))*256/22050; z=(o-o.mean())/o.std()
    pics=[float(z[(t>a-.06)&(t<a+.09)].max()) for a in FORTS]; ph=np.array([z[np.abs(((t+d)%.5+.25)%.5-.25)<.03].mean() for d in np.arange(0,.5,.02)]); dec=-np.arange(0,.5,.02)[ph.argmax()]; dec=(dec+.25)%.5-.25
    S=np.abs(librosa.stft(x.mean(1),n_fft=4096))**2; fr=librosa.fft_frequencies(sr=sr,n_fft=4096); b=lambda a,c:10*np.log10(S[(fr>=a)&(fr<c)].sum()/S.sum()); e=[20*np.log10(np.sqrt((x[int(a*sr):int(c*sr)]**2).mean())+1e-9) for a,c in((0,2),(2,4),(4,8),(8,10),(10,18),(18,26),(26,32))]
    print(f.split('/')[-1].ljust(24),' '.join(f'{k} {v:.2f}' for k,v in n.items()),'| temps forts marqués',sum(p>1.5 for p in pics),'/',len(FORTS),'| décalage',f'{dec*1000:+.0f} ms','| <60',round(b(20,60),1),'60-150',round(b(60,150),1),'150-2k',round(b(150,2000),1),'2-8k',round(b(2000,8000),1),'8k+',round(b(8000,20000),1),'| niveau',' '.join(f'{v:.0f}' for v in e),flush=True)
