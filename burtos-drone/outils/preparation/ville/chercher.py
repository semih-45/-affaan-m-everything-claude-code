import json, subprocess, urllib.parse, concurrent.futures as cf, re
Q=["manhattan aerial night skyscrapers","new york city night skyline aerial view","view from the top of a skyscraper at night city lights","empire state building night aerial","times square night billboards","rooftop new york night","looking down from skyscraper city street night","aerial view of city at night streets illuminated from above","new york city street night taxi skyscrapers","manhattan skyline night brooklyn bridge","city skyscrapers looking down street traffic night lights","one world trade center night aerial","helicopter view manhattan night","street canyon skyscrapers looking up night","top of the rock night view manhattan","chrysler building night"]
def f(q):
    u='https://datasets-server.huggingface.co/search?'+urllib.parse.urlencode(dict(dataset='Spawning/PD12M',config='default',split='train',query=q,length=100))
    for _ in range(3):
        r=subprocess.run(['curl','-s','--max-time','50',u],capture_output=True,text=True).stdout
        try:
            d=json.loads(r)
            if 'rows' in d: return q,[x['row'] for x in d['rows']]
        except Exception: pass
    return q,[]
T={}
with cf.ThreadPoolExecutor(3) as ex:
    for q,rows in ex.map(f,Q):
        print(q,len(rows))
        for r in rows: T[r['url']]=r
S=[r for r in T.values() if re.search(r'night|dusk|illuminat|lights|lit ',r['caption'],re.I) and max(r['width'],r['height'])>=2800 and not re.search(r'painting|drawing|postcard|black and white|poster|engraving',r['caption'],re.I)]
json.dump(S,open('candidats.json','w')); print(len(T),'->',len(S))
