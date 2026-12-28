"""fait « rejouer » notre musique par ACE-Step 1.5 (licence MIT) : la structure et chaque temps fort restent les nôtres,
   le son devient celui d'une vraie production (on part de notre piste, bruitée jusqu'à « départ », au lieu de partir de rien)
   python arrangement.py guide.wav dossier départ:graine[:style] [...]      départ 1 = création libre, .6 = très proche du guide"""
import sys,os,time,numpy as np,torch,soundfile as sf; torch.set_num_threads(int(os.environ.get('FILS','4')))
STYLE={'pub':"Modern cinematic electronic commercial music for a premium automotive ad, hybrid trailer and future bass, punchy four-on-the-floor kick, deep clean sub bass, huge wide supersaw chords, heroic synth lead, sharp claps, risers and massive impacts, polished professional mix, energetic, confident, instrumental",
 'electro':"High energy electro house motion design soundtrack, hard punchy kick, growling bassline, bright stabs, glitch percussion, big build-ups and drops, crisp modern master, instrumental",
 'epique':"Epic hybrid orchestral trailer with electronic drums, taiko hits, brass stabs, driving string ostinato, deep braams, pulsing synth bass, huge impacts, premium car commercial, instrumental"}
if __name__=='__main__':
    from diffusers import AceStepPipeline; T=time.time(); pipe=AceStepPipeline.from_pretrained('/opt/atelier/modeles/musique',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True); pipe.vae.to(torch.float32); pipe.set_progress_bar_config(disable=True); print('modèle chargé en',round(time.time()-T),'s',flush=True)
    x,sr=sf.read(sys.argv[1],always_2d=True,dtype='float32'); assert sr==48000; n=len(x)//1920*1920; x=x[:n]/np.abs(x).max()*.89; os.makedirs(sys.argv[2],exist_ok=True)
    with torch.no_grad(): z=pipe.vae.encode(torch.from_numpy(x.T.copy())[None]).latent_dist.mean.transpose(1,2)
    print('guide',tuple(z.shape),'écart type',round(float(z.std()),3),flush=True); base=[3*t/(1+2*t) for t in np.linspace(1,0,9)[:-1]]
    dec=pipe.vae.decode; pipe.vae.decode=lambda q,*a,**k:dec(q.to(torch.float32),*a,**k)
    for q in sys.argv[3:]:
        q=q.split(':'); d,g=float(q[0]),int(q[1]); st=q[2] if len(q)>2 else 'pub'; T=time.time(); b=torch.randn(z.shape,generator=torch.Generator().manual_seed(g)); ts=[t for t in base if t<d-.02]; ts=([d]+ts) if d<1 else base; l=d*b+(1-d)*z if d<1 else b
        with torch.no_grad(): y=pipe(prompt=STYLE[st],lyrics='[Instrumental]',vocal_language='unknown',audio_duration=n/48000,latents=l,timesteps=ts,bpm=120,keyscale='D minor',timesignature='4',guidance_scale=1.).audios[0]
        o=f"{sys.argv[2]}/m{q[0].replace('.','')}_{g}_{st}.wav"; sf.write(o,y.float().numpy().T,48000,subtype='PCM_24'); print('MUSIQUE',o,len(ts),'étapes',round(time.time()-T),'s',flush=True)
