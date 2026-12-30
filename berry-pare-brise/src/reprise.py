"""redit une phrase avec la voix d'une prise déjà faite (Qwen3-TTS « Base », licence Apache 2.0) : on change une phrase sans changer de voix
   python reprise.py prise.wav "ce que dit la prise" "la nouvelle phrase" dossier graine [graine...]      -> dossier/r<graine>.wav"""
import sys,os,time,numpy as np,torch,soundfile as sf; torch.set_num_threads(int(os.environ.get('FILS','4')))
if __name__=='__main__':
    from qwen_tts import Qwen3TTSModel; prise,dit,nouveau,dos=sys.argv[1:5]; m=Qwen3TTSModel.from_pretrained('/opt/atelier/modeles/qwen-clone',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa'); x,sr=sf.read(prise); x=(x if x.ndim==1 else x.mean(1)).astype(np.float32); V=m.create_voice_clone_prompt(ref_audio=(x,sr),ref_text=dit); os.makedirs(dos,exist_ok=True)
    for s in sys.argv[5:]:
        T=time.time(); torch.manual_seed(int(s)); np.random.seed(int(s)); w,sr2=m.generate_voice_clone(text=nouveau,language='French',voice_clone_prompt=V,temperature=.8,subtalker_temperature=.8,max_new_tokens=160); sf.write(f'{dos}/r{s}.wav',w[0],sr2); print('REPRISE',s,round(len(w[0])/sr2,2),'s de son en',round(time.time()-T),'s',flush=True)
