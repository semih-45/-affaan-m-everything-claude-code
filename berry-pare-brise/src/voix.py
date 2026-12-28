"""voix off (Qwen3-TTS, licence Apache 2.0) : tout le texte en une seule prise pour garder la même voix
   python voix.py dossier graine [graine...]"""
import sys,os,time,json,numpy as np,torch,soundfile as sf; torch.set_num_threads(int(os.environ.get('FILS','4')))
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); L=json.load(open(D+'/config/voix.json'))
if __name__=='__main__':
    from qwen_tts import Qwen3TTSModel; m=Qwen3TTSModel.from_pretrained('/opt/atelier/modeles/qwen-voix',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa'); os.makedirs(sys.argv[1],exist_ok=True)
    for s in sys.argv[2:]:
        T=time.time(); torch.manual_seed(int(s)); np.random.seed(int(s)); v=L['voix'][int(s)%len(L['voix'])]; w,sr=m.generate_voice_design(text=L['texte'],language='French',instruct=v,temperature=.8,subtalker_temperature=.8,max_new_tokens=700); sf.write(f'{sys.argv[1]}/v{s}.wav',w[0],sr); print('VOIX',s,round(len(w[0])/sr,1),'s de son en',round(time.time()-T),'s',flush=True)
