import json, subprocess, urllib.parse, concurrent.futures as cf, re, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
Q=["office building facade at night with lit windows","skyscraper windows illuminated at night close up","apartment building facade night windows lights","glass office tower at night offices lit","building with many windows lit at night black sky","high rise building night windows pattern"]
def f(q):
    u='https://datasets-server.huggingface.co/search?'+urllib.parse.urlencode(dict(dataset='Spawning/PD12M',config='default',split='train',query=q,length=100))
    for _ in range(3):
        try:
            d=json.loads(subprocess.run(['curl','-s','--max-time','40',u],capture_output=True,text=True).stdout)
            if 'rows' in d: return q,[x['row'] for x in d['rows']]
        except Exception: pass
    return q,[]
T={}
with cf.ThreadPoolExecutor(3) as ex:
    for q,rows in ex.map(f,Q):
        for r in rows: T[r['url']]=r
S=[r for r in T.values() if re.search(r'night|illuminat|lit ',r['caption'],re.I) and re.search(r'window',r['caption'],re.I) and re.search(r'building|skyscraper|tower',r['caption'],re.I) and not re.search(r'painting|drawing|black and white|church|cathedral|store|restaurant|house',r['caption'],re.I) and max(r['width'],r['height'])>=2500]
print(len(T),len(S)); S=S[:72]; json.dump(S,open('facades.json','w')); os.makedirs('brutf',exist_ok=True)
def g(i):
    d=f'brutf/{i:03d}.jpg'; subprocess.run(['curl','-s','--max-time','40','-o',d,S[i]['url']])
    try:
        im=Image.open(d); im.draft('RGB',(700,700)); im=im.convert('RGB'); im.thumbnail((324,224)); return i,im
    except Exception as e: return i,None
p=Image.new('RGB',(6*330,12*230),(20,20,20))
from PIL import ImageDraw
d=ImageDraw.Draw(p)
with cf.ThreadPoolExecutor(12) as ex:
    for i,im in ex.map(g,range(len(S))):
        if im: p.paste(im,((i%6)*330,(i//6)*230)); d.rectangle(((i%6)*330,(i//6)*230,(i%6)*330+30,(i//6)*230+14),fill=(0,0,0)); d.text(((i%6)*330+4,(i//6)*230+1),str(i),fill=(255,220,0))
p.save('facades.jpg',quality=86)
