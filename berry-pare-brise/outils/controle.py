"""contrôle d'une vidéo finie : durée, images noires / figées / en double, éclairs (3 par seconde au plus), niveau du son, clics
   python controle.py film.mp4"""
import json,subprocess,sys,numpy as np
f=sys.argv[1]; I=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout); v=next(s for s in I['streams'] if s['codec_type']=='video'); au=next((s for s in I['streams'] if s['codec_type']=='audio'),None); n,d=map(int,v['r_frame_rate'].split('/')); ips=n/d
print(f"{v['codec_name']} {v['width']}x{v['height']} {ips:g} im/s {float(I['format']['duration']):.3f} s {int(I['format']['size'])/1e6:.1f} Mo {v.get('pix_fmt')} {v.get('color_space')}",'| son',au and (au['codec_name'],au['sample_rate'],au['channels'],round(float(au['duration']),3)))
W,H=108,192; b=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; x=np.frombuffer(b,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255; N=len(x); L=(np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)*np.float32([.2126,.7152,.0722])).sum(3)
m=L.mean((1,2)); dif=np.abs(np.diff(x,axis=0)).mean((1,2,3)); print('images',N,'| luminance moyenne min',round(float(m.min()),4),'à',int(m.argmin()),'max',round(float(m.max()),3),'à',int(m.argmax())); print('noires (<0.2 %)',[int(i) for i in np.where(m<.002)[0]][:20],'| identiques à la précédente',[int(i)+1 for i in np.where(dif<2e-4)[0]][:20]); print('plus grands sauts',[(int(i)+1,round(float(dif[i]),3)) for i in np.argsort(-dif)[:14]])
G=L[:,:H//12*12,:W//12*12].reshape(N,H//12,12,W//12,12).mean((2,4)).reshape(N,-1)                    # éclairs par zone, règle des 3 par seconde
def eclairs(s):
    """instants des allers-retours de lumière d'au moins 10 %"""
    T=[]; e=s[0]; sens=0
    for i,q in enumerate(s):
        if sens>=0 and q>e: e=q; sens=1 if sens else sens
        if sens<=0 and q<e and sens: e=q
        if sens==0: sens=1 if q-s[0]>=.1 else -1 if s[0]-q>=.1 else 0; e=q if sens else s[0]; T+=[i] if sens else []
        elif sens==1 and e-q>=.1 and q<.8: T.append(i); sens=-1; e=q
        elif sens==-1 and q-e>=.1 and e<.8: T.append(i); sens=1; e=q
    return np.array(T)
Q=np.zeros((N,G.shape[1]))
for c in range(G.shape[1]):
    T=eclairs(G[:,c])
    for i in range(N): Q[i,c]=((T>=i)&(T<i+ips)).sum()/2
a=(Q>3).mean(1); print('éclairs : maximum par seconde (zone la plus agitée)',Q.max(),'| part de l’image au-dessus de 3/s',f'{a.max()*100:.0f} % vers {a.argmax()/ips:.1f} s','(limite 25 %)')
if au:
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2); r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]; g=lambda k:r.split(k)[1].split()[0]; print('son : niveau',g('I:'),'LUFS | dynamique',g('LRA:'),'LU | crête vraie',g('Peak:'),'dBFS | échantillons saturés',int((np.abs(y)>=.999).sum()),'| silence au début',round(float(np.argmax(np.abs(y).max(1)>.003)/48),0),'ms | durée',round(len(y)/48000,3),'s')
