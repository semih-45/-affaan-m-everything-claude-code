import json, subprocess, os, sys, concurrent.futures as cf
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S=json.load(open('tries.json')); a,b=int(sys.argv[1]),int(sys.argv[2])
def f(i):
    u=S[i]['url']; d=f'brut/{i:03d}.jpg'
    if not os.path.exists(d): subprocess.run(['curl','-s','--max-time','60','-o',d,u])
    try:
        im=Image.open(d); im.draft('RGB',(960,960)); im=im.convert('RGB'); im.thumbnail((520,520)); im.save(f'mini/{i:03d}.jpg',quality=85); return 1
    except Exception as e: print(i,e); return 0
with cf.ThreadPoolExecutor(12) as ex: print(sum(ex.map(f,range(a,b))),'ok')
