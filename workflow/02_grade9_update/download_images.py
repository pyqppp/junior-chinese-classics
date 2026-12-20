from pathlib import Path
from bs4 import BeautifulSoup
import requests, hashlib, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
from datetime import datetime, timezone

BASE=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
HTML=BASE/'raw'/'article.html'
OUT=BASE/'images'; OUT.mkdir(exist_ok=True)
soup=BeautifulSoup(HTML.read_text(errors='replace'),'html.parser')
xs=soup.select('#js_content img')
print('images found',len(xs))
records=[]
for i,img in enumerate(xs,1):
    src=img.get('data-src') or img.get('src')
    if not src: continue
    base=src.split('?')[0]
    url=base.rsplit('/',1)[0]+'/0?wx_fmt=jpeg&from=appmsg'
    records.append((i,url,src))

def fetch(rec):
    i,url,src=rec
    p=OUT/f'{i:03d}.jpg'
    for attempt in range(3):
        try:
            r=requests.get(url,timeout=90,headers={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0 Safari/537.36','Referer':'https://mp.weixin.qq.com/'})
            r.raise_for_status()
            p.write_bytes(r.content)
            im=Image.open(p); im.load()
            return {'index':i,'file':p.name,'source_url':url,'sha256':hashlib.sha256(r.content).hexdigest(),'bytes':len(r.content),'width':im.width,'height':im.height,'format':im.format}
        except Exception as e:
            if attempt==2: raise
            time.sleep(2*(attempt+1))

rs=[]
with ThreadPoolExecutor(max_workers=4) as ex:
    futs=[ex.submit(fetch,rec) for rec in records]
    for j,f in enumerate(as_completed(futs),1):
        r=f.result(); rs.append(r)
        if j%20==0: print('done',j,flush=True)
rs.sort(key=lambda x:x['index'])
manifest={'article_url':'https://mp.weixin.qq.com/s/0gNspadGuTL3_K6WDOt82g','downloaded_at':datetime.now(timezone.utc).isoformat(),'image_count':len(rs),'images':rs}
(BASE/'images_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('dimensions',sorted(set((r['width'],r['height']) for r in rs)))
print('duplicate sha',len(rs)-len(set(r['sha256'] for r in rs)))
print('total bytes',sum(r['bytes'] for r in rs))
