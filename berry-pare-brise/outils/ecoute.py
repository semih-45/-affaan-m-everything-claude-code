"""vérifie une voix ou un mixage : retranscription (faster-whisper) avec l'instant de chaque mot
   python ecoute.py modèle fichier.wav [fichier.wav...]"""
import sys,numpy as np,soundfile as sf; from scipy.signal import resample_poly; from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=2)
for f in sys.argv[2:]:
    x,sr=sf.read(f,always_2d=True); x=resample_poly(x.mean(1),16000//np.gcd(16000,sr),sr//np.gcd(16000,sr)).astype(np.float32); s,_=m.transcribe(x,language='fr',word_timestamps=True,beam_size=3,vad_filter=False); print('##',f)
    for a in s: print(f'{a.start:6.2f} {a.end:6.2f} |{a.text} | '+' '.join(f'{w.word.strip()}@{w.start:.2f}' for w in a.words))
